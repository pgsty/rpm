%global pname pg_ducklake
%global sname pg_ducklake
%global pginstdir /usr/pgsql-%{pgmajorversion}
# DuckDB's nested Ninja build is substantially more memory-intensive than the
# PGXS bridge. Keep its own concurrency below the outer RPM build parallelism.
# Override with --define 'duckdb_core_jobs N' on builders with more memory.
%{!?duckdb_core_jobs:%global duckdb_core_jobs 2}

%if 0%{?rhel} && 0%{?rhel} < 9
%{error:pg_ducklake 1.1.0 is currently supported on EL9 and later; EL8 GCC8 filesystem compatibility is not validated}
%endif

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:pg_ducklake 1.1.0 only supports PostgreSQL 15 through 19}
%endif

%{!?llvm:%global llvm 1}

%if %llvm
%global with_llvm_arg CLANG='$(LLVM_BINPATH)/clang'
%else
%global with_llvm_arg with_llvm=no
%endif

Name:		%{sname}_%{pgmajorversion}
Version:	1.1.0
Release:	1PGSTY%{?dist}
Summary:	DuckLake lakehouse extension for PostgreSQL
License:	MIT
URL:		https://github.com/relytcloud/pg_ducklake
# Source0 is a normalized v1.1.0 release tarball with all build-time sources:
# pg_ducklake deb1f2f3b96e28939d9ab2d87a351da1373fe567
# duckdb 8d78114e90a53823803660bf821f6073ac87da8c
# pg_ducklake/third_party/ducklake 1f386d5185002281360be5b51771da273a72f1d5
# pg_ducklake/third_party/duckdb-postgres 8b9d0bbe8de4c57fb90d9e2530f9ce39f8c4baf3
# pg_ducklake/third_party/duckdb-postgres/database-connector c305670b5729cc6dbda8d395eeb63b4d1487c064
# pg_ducklake/third_party/duckdb-postgres/postgres REL_18_7
Source0:	%{sname}-%{version}.tar.gz
# Use CRoaring 4.7.2 from the upstream vcpkg baseline 9e593bb1.
Source1:	CRoaring-4.7.2-amalgamation.tar.gz
Patch0:		pg_ducklake-1.1.0-packaged-build.patch
%if 0%{?rhel} == 9
Patch1:		pg_ducklake-1.1.0-gcc11.patch
%endif

BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:	gcc gcc-c++ make cmake ninja-build patch pkgconf-pkg-config ccache
BuildRequires:	bison flex zlib-devel readline-devel libxml2-devel libxslt-devel
BuildRequires:	openssl-devel libcurl-devel lz4-devel
%if %llvm
BuildRequires:	llvm-devel >= 19.0
BuildRequires:	clang-devel >= 19.0
%endif

Requires:	postgresql%{pgmajorversion}-server

%description
pg_ducklake is a PostgreSQL extension for managed DuckLake tables, backed by
DuckDB and Parquet files. It requires shared_preload_libraries = 'pg_ducklake'
before CREATE EXTENSION.

%prep
echo "7ccc652e50554fb75b36beacc5c150850b36b5e89b594750f4be5f6e756960e1  %{SOURCE0}" | sha256sum -c -
echo "8ec789b599d367c6a31108b68821a759a3d2227ec3797f0200b4690e745db915  %{SOURCE1}" | sha256sum -c -
%setup -q -n %{sname}-%{version}
patch -p1 --fuzz=0 < %{PATCH0}
%if 0%{?rhel} == 9
# GCC 11 needs an explicit move when converting a returned DuckDB unique_ptr.
patch -p1 --fuzz=0 < %{PATCH1}
%endif
tar -xzf %{SOURCE1}
mkdir -p .rpm-licenses
cp LICENSE .rpm-licenses/%{sname}-LICENSE
cp duckdb/LICENSE .rpm-licenses/duckdb-LICENSE
cp pg_ducklake/third_party/ducklake/LICENSE .rpm-licenses/ducklake-LICENSE
cp CRoaring-4.7.2/LICENSE .rpm-licenses/CRoaring-LICENSE
cp pg_ducklake/third_party/duckdb-postgres/LICENSE .rpm-licenses/duckdb-postgres-LICENSE
cp pg_ducklake/third_party/duckdb-postgres/database-connector/LICENSE .rpm-licenses/database-connector-LICENSE
cp pg_ducklake/third_party/duckdb-postgres/postgres/COPYRIGHT .rpm-licenses/postgresql-COPYRIGHT

%build
%set_build_flags
# PGXS also feeds C/C++ flags to Clang when producing extension bitcode.
# The scanner partial link needs native objects to localize libpq symbols.
pg_cflags="${CFLAGS//-flto=auto/-flto}"
pg_cxxflags="${CXXFLAGS//-flto=auto/-flto}"
duckdb_cflags="${CFLAGS//-flto=auto/-flto=1} -fno-lto"
duckdb_cxxflags="${CXXFLAGS//-flto=auto/-flto=1} -fno-lto"
duckdb_ldflags="${LDFLAGS//-flto=auto/-flto=1}"
# Never run final GCC LTO across the isolated libpq and the PGXS bridge.
if [[ "$CFLAGS $CXXFLAGS $LDFLAGS" == *-flto* ]]; then
	duckdb_ldflags="$duckdb_ldflags -fno-lto"
fi
croaring_prefix="$(pwd)/.croaring"
croaring_src="$(pwd)/CRoaring-4.7.2"
mkdir -p "$croaring_prefix/include/roaring" "$croaring_prefix/lib/cmake/roaring" "$croaring_src/build"
cp -a "$croaring_src/include/roaring/." "$croaring_prefix/include/roaring/"
cp -a "$croaring_src/cpp/roaring/." "$croaring_prefix/include/roaring/"
for src in $(find "$croaring_src/src" -name '*.c' | sort); do
	obj="$(echo "${src#$croaring_src/}" | tr '/.' '__').o"
	%{__cc} %{optflags} -fPIC -I"$croaring_src/include" -c "$src" -o "$croaring_src/build/$obj"
done
ar cr "$croaring_prefix/lib/libroaring.a" "$croaring_src"/build/*.o
cat > "$croaring_prefix/lib/cmake/roaring/roaringConfig.cmake" <<'EOF'
get_filename_component(_roaring_prefix "${CMAKE_CURRENT_LIST_DIR}/../../.." ABSOLUTE)
add_library(roaring::roaring STATIC IMPORTED)
set_target_properties(roaring::roaring PROPERTIES
  IMPORTED_LOCATION "${_roaring_prefix}/lib/libroaring.a"
  INTERFACE_INCLUDE_DIRECTORIES "${_roaring_prefix}/include")
add_library(roaring::roaring-headers INTERFACE IMPORTED)
set_target_properties(roaring::roaring-headers PROPERTIES
  INTERFACE_INCLUDE_DIRECTORIES "${_roaring_prefix}/include")
add_library(roaring::roaring-headers-cpp INTERFACE IMPORTED)
set_target_properties(roaring::roaring-headers-cpp PROPERTIES
  INTERFACE_INCLUDE_DIRECTORIES "${_roaring_prefix}/include")
EOF
cp "$croaring_prefix/lib/cmake/roaring/roaringConfig.cmake" "$croaring_prefix/lib/cmake/roaring/roaring-config.cmake"

sh build-private-libpq.sh "$croaring_prefix" %{duckdb_core_jobs}

CMAKE_PREFIX_PATH="$croaring_prefix" PATH=%{pginstdir}/bin:$PATH PG_CONFIG=%{pginstdir}/bin/pg_config \
	CMAKE_BUILD_PARALLEL_LEVEL=%{duckdb_core_jobs} \
	CCACHE_DIR="$HOME/.cache/pg_ducklake/ccache" CCACHE_COMPILERCHECK=content CCACHE_MAXSIZE=16G \
	%{__make} -j%{duckdb_core_jobs} %{with_llvm_arg} COMPILER_LAUNCHER=ccache ROARING_LIB_DIR="$croaring_prefix/lib" \
	PG_CFLAGS="$pg_cflags" PG_CXXFLAGS="$pg_cxxflags" LDFLAGS="$duckdb_ldflags" \
	DUCKDB_C_FLAGS="$duckdb_cflags" DUCKDB_CXX_FLAGS="$duckdb_cxxflags"

%install
%set_build_flags
pg_cflags="${CFLAGS//-flto=auto/-flto}"
pg_cxxflags="${CXXFLAGS//-flto=auto/-flto}"
duckdb_cflags="${CFLAGS//-flto=auto/-flto=1} -fno-lto"
duckdb_cxxflags="${CXXFLAGS//-flto=auto/-flto=1} -fno-lto"
duckdb_ldflags="${LDFLAGS//-flto=auto/-flto=1}"
# Never run final GCC LTO across the isolated libpq and the PGXS bridge.
if [[ "$CFLAGS $CXXFLAGS $LDFLAGS" == *-flto* ]]; then
	duckdb_ldflags="$duckdb_ldflags -fno-lto"
fi
%{__rm} -rf %{buildroot}
CMAKE_PREFIX_PATH="$(pwd)/.croaring" PATH=%{pginstdir}/bin:$PATH PG_CONFIG=%{pginstdir}/bin/pg_config \
	CMAKE_BUILD_PARALLEL_LEVEL=%{duckdb_core_jobs} \
	%{__make} -j%{duckdb_core_jobs} %{with_llvm_arg} ROARING_LIB_DIR="$(pwd)/.croaring/lib" install DESTDIR=%{buildroot} \
	PG_CFLAGS="$pg_cflags" PG_CXXFLAGS="$pg_cxxflags" LDFLAGS="$duckdb_ldflags" \
	DUCKDB_C_FLAGS="$duckdb_cflags" DUCKDB_CXX_FLAGS="$duckdb_cxxflags"

%files
%doc README.md SOURCE_MANIFEST pg_ducklake/docs
%license .rpm-licenses/*
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}--*.sql

%if %llvm
%{pginstdir}/lib/bitcode/*
%endif

%changelog
* Tue Dec 15 2026 Ruohang Feng <rh@vonng.com> - 1.1.0-1PGSTY
- Update to 1.1.0 with DuckDB 2.0.1 and PostgreSQL 19 support.
- Use CRoaring 4.7.2 and isolate the scanner with private libpq 18.7.

* Sat Nov 21 2026 Vonng <rh@vonng.com> - 1.0.3-2PGSTY
- Repair and document the packaged-source build patch; verify source checksums.
- Order LLVM objects after upstream patches and isolate bundled libpq configure flags.
- Explicitly bound final-link LTO workers when PGXS contributes distribution CFLAGS.
- Match the bitcode compiler to the PGXS LLVM reader; require the EL9 parallel tools.
- Retire PostgreSQL 14; retain PostgreSQL 15-18 after the PG19 API audit.

* Tue Oct 27 2026 Vonng <rh@vonng.com> - 1.0.3-1PGSTY
- Update to pg_ducklake 1.0.3 with the bundled source manifest.
- Build only the bundled static archives used by the PostgreSQL module.

* Tue Sep 01 2026 Vonng <rh@vonng.com> - 1.0.2-1PGSTY
- Align LLVM dependencies and the PGXS enablement toggle with pgrpms
- Merge extension bitcode into the main package and retire the llvmjit subpackage
- Keep LLVM and PGXS bitcode enabled by default on every supported PG major
- Upgrade to pg_ducklake 1.0.2 with a checksummed complete source bundle
- Retain CRoaring 4.7.1 after validating the 5.1.1 API and serialization
- Build PostgreSQL LLVM bitcode into the main package on supported EL9 builders
- Limit the nested DuckDB Ninja build to two memory-safe jobs
- Pass distribution debug flags into the nested DuckDB CMake build
- Cache nested DuckDB compilation using full command and compiler-content keys
- Ignore only PostgreSQL's unrelated package-build debug map in that cache key
- Keep Clang bitcode on generic LTO and each bundled GCC link to one worker
- Build the bundled DuckDB core with line-table debug information only (-g1)
- Feed distribution flags to the PGXS bridge through PG_CFLAGS and PG_CXXFLAGS
- Merge the DuckDB flag plumbing into pg_ducklake-1.0.2.patch

* Sat Jul 11 2026 Vonng <rh@vonng.com> - 1.0.0-2PIGSTY
- Mark the current package as EL9+ pending EL8 GCC8 filesystem support
- Enforce the supported PostgreSQL 14 through 18 range

* Fri Jun 19 2026 Vonng <rh@vonng.com> - 1.0.0-1PIGSTY
- Initial RPM release for pg_ducklake 1.0.0
