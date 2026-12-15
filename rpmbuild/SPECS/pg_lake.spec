# Use --with spatial_only to add PostGIS support to an existing lake release.
%bcond_with spatial_only
%global _build_id_links none
%global pname pg_lake
%global sname pg_lake
%global pginstdir /usr/pgsql-%{pgmajorversion}
%global vcpkg_version 2025.10.17
%global vcpkg_commit 74e6536215718009aae747d86d84b78376bf9e09
# Override with --define 'pg_lake_build_jobs N' on builders with more memory.
%{!?pg_lake_build_jobs:%global pg_lake_build_jobs 2}

# DuckDB and Avro are intentionally identical across PostgreSQL majors.  RPM
# build-id symlinks would therefore collide while pointing at different
# /usr/pgsql-NN paths; retain ELF build-id notes but do not package the links.

%if 0%{?rhel} && 0%{?rhel} < 9
%{error:pg_lake 3.7.5 requires EL9 or later because its DuckDB build requires system OpenSSL 3}
%endif

# The bundled runtimes are private implementation details.  Do not let their
# generic SONAMEs satisfy unrelated packages, and do not emit external
# requirements for the two libraries resolved by the package's RUNPATHs.
%global __provides_exclude_from ^%{pginstdir}/lib/pg_lake/.*\\.so.*$
%global __requires_exclude ^(libduckdb\\.so|libavro\\.so\\.24).*$

%if 0%{?pgmajorversion} < 16 || 0%{?pgmajorversion} > 19
%{error:pg_lake 3.7.5 only supports PostgreSQL 16 through 19}
%endif

%{!?llvm:%global llvm 1}

%if %llvm
%global with_llvm_arg %{nil}
%else
%global with_llvm_arg with_llvm=no
%endif

%if %{with spatial_only}
# Give a standalone build its own SRPM and debugsource package. It does
# not contain the debug sources for the existing lake installation.
Name:           pg_lake_spatial_%{pgmajorversion}
%else
Name:           %{sname}_%{pgmajorversion}
%endif
Version:        3.7.5
Release:        1PGSTY%{?dist}
%if %{without spatial_only}
Summary:        PostgreSQL lakehouse extensions powered by DuckDB
License:        Apache-2.0 AND MIT AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ICU AND ISC AND PostgreSQL AND Unicode-3.0 AND Zlib AND curl AND OpenSSL AND LicenseRef-TPC-EULA-2.2
%endif
URL:            https://github.com/Snowflake-Labs/pg_lake
# Repacked upstream release with the pinned Avro, DuckDB, and duckdb-postgres
# submodules required by the build.
Source0:        %{sname}-%{version}.tar.gz
Patch0:         pg_lake-3.7.0-packaging.patch
# Avoid a distinct httpfs type with the same C++ name during LTO.
Patch2:         pg_lake-3.7.0-s3-odr.patch

BuildRequires:  postgresql%{pgmajorversion}-devel
BuildRequires:  pgdg-srpm-macros >= 1.0.27
BuildRequires:  gcc make patch patchelf binutils
%if %{without spatial_only}
%if 0%{?pgmajorversion} >= 19
# PG19 splits the frontend support archives used by pgduck_server from -devel.
BuildRequires:  postgresql%{pgmajorversion}-static
%endif
BuildRequires:  autoconf automake bison ca-certificates cmake curl
BuildRequires:  diffutils file flex gcc-c++ git jq libtool sed ccache
BuildRequires:  ninja-build perl python3 unzip which zip
BuildRequires:  pkgconf-pkg-config
BuildRequires:  jansson-devel krb5-devel libcurl-devel libselinux-devel
BuildRequires:  libxml2-devel libxslt-devel lz4-devel libzstd-devel
BuildRequires:  numactl-devel openssl-devel pam-devel readline-devel
BuildRequires:  snappy-devel xz-devel
%if 0%{?rhel} >= 10
BuildRequires:  zlib-ng-compat-devel
%else
BuildRequires:  zlib-devel
%endif
%endif
%if %llvm
BuildRequires:	llvm-devel >= 19.0
BuildRequires:	clang-devel >= 19.0
%if %{with spatial_only}
%global with_llvm_arg LLVM_BINPATH=%{_bindir}
%endif
%endif

%if %{without spatial_only}
Requires:       postgresql%{pgmajorversion}-server
Requires:       postgresql%{pgmajorversion}-contrib
Suggests:       awscli2

%description
pg_lake integrates Iceberg tables and Parquet, CSV, and JSON data lake files
with PostgreSQL. It provides transactional Iceberg access and delegates
analytical execution to a bundled DuckDB engine through pgduck_server.

This package is self-contained for one PostgreSQL major version. Its DuckDB
and Avro libraries live in a pg_lake-private directory so that pg_duckdb can
be installed for the same PostgreSQL major without a file collision. Before
use, add pg_extension_base to shared_preload_libraries and start the versioned
pgduck_server binary. Its first start may download the DuckDB spatial extension.

%package -n pg_lake_spatial_%{pgmajorversion}
%endif
Summary:        Geospatial file access for pg_lake with PostGIS
License:        Apache-2.0
Requires:       %{sname}_%{pgmajorversion}%{?_isa} = %{version}
Requires:       postgis3_%{pgmajorversion}

%description -n pg_lake_spatial_%{pgmajorversion}
Use PostGIS geometry types and push spatial queries down to pgduck_server.
The server must have its matching DuckDB spatial extension available.

%prep
%autosetup -N -n %{sname}-%{version}
patch -p1 --fuzz=0 < %{PATCH0}
patch -p1 --fuzz=0 < %{PATCH2}

%if %{without spatial_only}
rm -rf .rpm-licenses
mkdir -p .rpm-licenses
cp LICENSE .rpm-licenses/pg_lake-LICENSE
cp avro/lang/c/LICENSE .rpm-licenses/avro-LICENSE
cp avro/lang/c/NOTICE .rpm-licenses/avro-NOTICE
cp duckdb_pglake/LICENSE .rpm-licenses/duckdb-pglake-LICENSE
cp duckdb_pglake/duckdb-postgres/LICENSE .rpm-licenses/duckdb-postgres-LICENSE
find duckdb_pglake/duckdb -type f \( -iname 'LICENSE*' -o -iname 'NOTICE*' \) -print | LC_ALL=C sort | while IFS= read -r license; do
    name="$(printf '%s' "${license#duckdb_pglake/duckdb/}" | tr '/' '-')"
    cp "$license" ".rpm-licenses/duckdb-$name"
done
# TPC EULA 2.2 clause 9 permits redistribution only without charge and
# requires this legend at the top of the distributed label and license.
{
    printf '%s\n\n' 'THE TPC SOFTWARE IS AVAILABLE WITHOUT CHARGE FROM TPC.'
    cat duckdb_pglake/duckdb/extension/tpch/dbgen/LICENSE
} > .rpm-licenses/duckdb-extension-tpch-dbgen-LICENSE
# The vendored miniz license is text despite its executable source mode and
# CRLF line endings. Normalize the packaged documentation only.
sed -i 's/\r$//' .rpm-licenses/duckdb-third_party-miniz-LICENSE
%endif

%build
%set_build_flags
%if %{without spatial_only}
# Preserve distribution debug and hardening flags in all bundled dependencies.
VCPKG_ROOT="$HOME/.cache/pg_lake/vcpkg-%{vcpkg_version}"
# Key the vcpkg binary cache by the build flags so that a flag change never
# reuses dependency archives built with different debug information.
VCPKG_BINARY_CACHE="$HOME/.cache/pg_lake/vcpkg-archives-$(printf '%s\n' "$CFLAGS" "$CXXFLAGS" "$LDFLAGS" | sha256sum | cut -c1-12)"
%ifarch aarch64
VCPKG_RELEASE_ARCH=arm64
%else
VCPKG_RELEASE_ARCH=x64
%endif
VCPKG_TARGET_TRIPLET="${VCPKG_TARGET_TRIPLET:-${VCPKG_RELEASE_ARCH}-linux-release}"
VCPKG_HOST_TRIPLET="${VCPKG_HOST_TRIPLET:-${VCPKG_RELEASE_ARCH}-linux-release}"
if [ ! -d "$VCPKG_ROOT/.git" ]; then
    rm -rf "$VCPKG_ROOT"
    mkdir -p "$(dirname "$VCPKG_ROOT")"
    git clone --depth 1 --branch "%{vcpkg_version}" \
        https://github.com/microsoft/vcpkg.git "$VCPKG_ROOT"
fi
test "$(git -C "$VCPKG_ROOT" describe --tags --exact-match)" = "%{vcpkg_version}"
test "$(git -C "$VCPKG_ROOT" rev-parse HEAD)" = "%{vcpkg_commit}"
test -z "$(git -C "$VCPKG_ROOT" status --porcelain --untracked-files=all --ignore-submodules=dirty)"
if [ ! -x "$VCPKG_ROOT/vcpkg" ]; then
    (cd "$VCPKG_ROOT" && ./bootstrap-vcpkg.sh -disableMetrics)
fi
mkdir -p "$VCPKG_BINARY_CACHE"
(cd duckdb_pglake && \
    VCPKG_DISABLE_METRICS=1 \
    VCPKG_MAX_CONCURRENCY="${VCPKG_MAX_CONCURRENCY:-2}" \
    VCPKG_KEEP_ENV_VARS='CPPFLAGS;CFLAGS;CXXFLAGS;LDFLAGS' \
    VCPKG_DEFAULT_BINARY_CACHE="$VCPKG_BINARY_CACHE" \
    "$VCPKG_ROOT/vcpkg" install \
        --triplet "$VCPKG_TARGET_TRIPLET" \
        --host-triplet "$VCPKG_HOST_TRIPLET" \
        ${VCPKG_INSTALL_FLAGS:-})

find duckdb_pglake/vcpkg_installed -path '*/share/*/copyright' -type f -print | LC_ALL=C sort | while IFS= read -r license; do
    component="$(basename "$(dirname "$license")")"
    case "$component" in vcpkg-cmake|vcpkg-cmake-config) continue ;; esac
    cp "$license" ".rpm-licenses/vcpkg-$component-copyright"
done
%endif

%install
rm -rf %{buildroot}
%set_build_flags
%if %{without spatial_only}
mkdir -p %{buildroot}%{pginstdir}/lib %{buildroot}%{pginstdir}/include

VCPKG_ROOT="$HOME/.cache/pg_lake/vcpkg-%{vcpkg_version}"
# Key the vcpkg binary cache by the build flags so that a flag change never
# reuses dependency archives built with different debug information.
VCPKG_BINARY_CACHE="$HOME/.cache/pg_lake/vcpkg-archives-$(printf '%s\n' "$CFLAGS" "$CXXFLAGS" "$LDFLAGS" | sha256sum | cut -c1-12)"
%ifarch aarch64
VCPKG_RELEASE_ARCH=arm64
%else
VCPKG_RELEASE_ARCH=x64
%endif
VCPKG_TARGET_TRIPLET="${VCPKG_TARGET_TRIPLET:-${VCPKG_RELEASE_ARCH}-linux-release}"
VCPKG_HOST_TRIPLET="${VCPKG_HOST_TRIPLET:-${VCPKG_RELEASE_ARCH}-linux-release}"
test -f "$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake"
test -d "$VCPKG_BINARY_CACHE"
PG_CPPFLAGS="$(%{pginstdir}/bin/pg_config --cppflags)"
PG_LAKE_PREFIX_MAP="-ffile-prefix-map=%{buildroot}="

# Avro and DuckDB headers/libraries must be staged before their dependants are
# linked, so upstream's build and install are intentionally one ordered step.
%{__make} clean \
    PG_CONFIG=%{pginstdir}/bin/pg_config \
    PG_LIBDIR=%{pginstdir}/lib

CPATH="%{buildroot}%{pginstdir}/include${CPATH:+:$CPATH}" \
LIBRARY_PATH="%{buildroot}%{pginstdir}/lib${LIBRARY_PATH:+:$LIBRARY_PATH}" \
VCPKG_TOOLCHAIN_PATH="$VCPKG_ROOT/scripts/buildsystems/vcpkg.cmake" \
VCPKG_DISABLE_METRICS=1 \
VCPKG_MAX_CONCURRENCY="${VCPKG_MAX_CONCURRENCY:-2}" \
CMAKE_BUILD_PARALLEL_LEVEL=%{pg_lake_build_jobs} \
VCPKG_TARGET_TRIPLET="$VCPKG_TARGET_TRIPLET" \
VCPKG_HOST_TRIPLET="$VCPKG_HOST_TRIPLET" \
VCPKG_DEFAULT_BINARY_CACHE="$VCPKG_BINARY_CACHE" \
CCACHE_DIR="$HOME/.cache/pg_lake/ccache" \
CCACHE_COMPILERCHECK=content \
CCACHE_MAXSIZE="${CCACHE_MAXSIZE:-6G}" \
PG_LAKE_GIT_VERSION="v%{version}" \
PG_LAKE_DELTA_SUPPORT=0 \
PGCOMPAT_BUILD_CONFIG=Release \
DUCKDB_BUILD_USE_CACHE=0 \
%{__make} -j%{pg_lake_build_jobs} %{with_llvm_arg} \
    NCORES=%{pg_lake_build_jobs} \
    CLANG='$(LLVM_BINPATH)/clang' \
    PG_CONFIG=%{pginstdir}/bin/pg_config \
    PG_LIBDIR=%{pginstdir}/lib \
    CPPFLAGS="$PG_CPPFLAGS $PG_LAKE_PREFIX_MAP" \
    EXT_RELEASE_FLAGS="-DBUILD_UNITTESTS=OFF -DBUILD_SHELL=OFF -DCMAKE_SKIP_BUILD_RPATH=ON -DCMAKE_C_COMPILER_LAUNCHER=ccache -DCMAKE_CXX_COMPILER_LAUNCHER=ccache -DVCPKG_TARGET_TRIPLET=$VCPKG_TARGET_TRIPLET -DVCPKG_HOST_TRIPLET=$VCPKG_HOST_TRIPLET" \
    DESTDIR=%{buildroot} install

# Headers are only an intermediate dependency for this build. The runtime
# libraries remain self-contained but are isolated from pg_duckdb's SONAME.
rm -rf %{buildroot}%{pginstdir}/include
mkdir -p %{buildroot}%{pginstdir}/lib/pg_lake
mv %{buildroot}%{pginstdir}/lib/libduckdb.so \
   %{buildroot}%{pginstdir}/lib/pg_lake/
mv %{buildroot}%{pginstdir}/lib/libavro.so* \
   %{buildroot}%{pginstdir}/lib/pg_lake/

# PGXS adds the versioned PostgreSQL library directory to RUNPATH.  It is a
# normal loader path at runtime, but EL10 check-rpaths rejects it while the
# package is staged.  Keep only the two relative paths required for the
# private pg_lake runtimes and remove the redundant path from the other SOs.
patchelf --set-rpath '$ORIGIN/../lib/pg_lake' \
    %{buildroot}%{pginstdir}/bin/pgduck_server
patchelf --set-rpath '$ORIGIN/pg_lake' \
    %{buildroot}%{pginstdir}/lib/pg_lake_iceberg.so
for module in \
    pg_extension_base pg_extension_updater pg_map pg_lake_engine \
    pg_lake_table pg_lake_copy pg_lake; do
    patchelf --remove-rpath %{buildroot}%{pginstdir}/lib/$module.so
done

# DuckDB's generated parser retains #line paths rooted at the CMake build
# directory.  Upstream removes that transient source alias before RPM's
# find-debuginfo pass, which otherwise leaves parser sources out of the
# debugsource package.  Recreate the alias from this release's vendored
# libpg_query sources.  grammar_out.cpp is the exact pre-postprocessing form
# of the shipped src_backend_parser_gram.cpp: upstream's generator performs
# one deterministic yynerrs replacement after moving the generated file.
pg_query_source=duckdb_pglake/duckdb/third_party/libpg_query
pg_query_debug_alias=duckdb_pglake/build/release/third_party/libpg_query/third_party/libpg_query
mkdir -p "$pg_query_debug_alias"
cp -a "$pg_query_source/grammar" "$pg_query_debug_alias/"
# The generated header is renamed without changes by generate_grammar.py.
cp "$pg_query_source/include/parser/gram.hpp" \
   "$pg_query_debug_alias/grammar/grammar_out.hpp"
cp -a "$pg_query_source/scan.l" \
      "$pg_query_source/src_backend_parser_scan.cpp" \
      "$pg_query_debug_alias/"
parser="$pg_query_source/src_backend_parser_gram.cpp"
generated="$pg_query_debug_alias/grammar/grammar_out.cpp"
test "$(grep -Fo 'yynerrs = 0; (void)yynerrs;' "$parser" | wc -l)" -eq 1
sed 's/yynerrs = 0; (void)yynerrs;/yynerrs = 0;/' "$parser" > "$generated"
test "$(grep -Fo 'yynerrs = 0; (void)yynerrs;' "$generated" | wc -l)" -eq 0
sed 's/yynerrs = 0;/yynerrs = 0; (void)yynerrs;/' "$generated" | cmp - "$parser"

find duckdb_pglake/build -path '*/_deps/*_extension_fc-src/*' -type f \( -iname 'LICENSE*' -o -iname 'NOTICE*' \) -print | LC_ALL=C sort | while IFS= read -r license; do
    component="$(basename "$(dirname "$license")")"
    cp "$license" ".rpm-licenses/$component-$(basename "$license")"
done
find .rpm-licenses -type f -exec chmod 0644 {} +
%endif

# The upstream top-level spatial target also rebuilds the entire lake stack.
# Its PGXS subdirectory needs only PostgreSQL headers and shared.mk.
%{__make} -C pg_lake_spatial %{with_llvm_arg} \
    PG_CONFIG=%{pginstdir}/bin/pg_config CLANG='$(LLVM_BINPATH)/clang' \
    DESTDIR=%{buildroot} install
patchelf --remove-rpath %{buildroot}%{pginstdir}/lib/pg_lake_spatial.so

%check
spatial=%{buildroot}%{pginstdir}/lib/pg_lake_spatial.so
test -s "$spatial"
test -z "$(patchelf --print-rpath "$spatial")"
%if %{without spatial_only}
private=%{buildroot}%{pginstdir}/lib/pg_lake
server=%{buildroot}%{pginstdir}/bin/pgduck_server
iceberg=%{buildroot}%{pginstdir}/lib/pg_lake_iceberg.so

test -x "$server"
test -f "$private/libduckdb.so"
test -f "$private/libavro.so.24.0.1"
test "$(readlink "$private/libavro.so")" = 'libavro.so.24'
test "$(readlink "$private/libavro.so.24")" = 'libavro.so.24.0.1'
test ! -e %{buildroot}%{pginstdir}/lib/libduckdb.so
test ! -e %{buildroot}%{pginstdir}/lib/libavro.so
test ! -e %{buildroot}%{pginstdir}/include

elf_runpath() {
    readelf -d "$1" | sed -n \
        's/.*Library runpath: \[\(.*\)\].*/\1/p;s/.*Library rpath: \[\(.*\)\].*/\1/p'
}

# The staged binaries need only the private relative paths.  PostgreSQL itself
# loads extension modules, so the other SOs require no explicit RUNPATH.
server_runpath="$(elf_runpath "$server")"
iceberg_runpath="$(elf_runpath "$iceberg")"
case "$server_runpath" in
    '$ORIGIN/../lib/pg_lake') ;;
    *) echo "unexpected pgduck_server RUNPATH: $server_runpath" >&2; exit 1 ;;
esac
case "$iceberg_runpath" in
    '$ORIGIN/pg_lake') ;;
    *) echo "unexpected pg_lake_iceberg RUNPATH: $iceberg_runpath" >&2; exit 1 ;;
esac

for module in \
    pg_extension_base pg_extension_updater pg_map pg_lake_engine \
    pg_lake_table pg_lake_copy pg_lake; do
    runpath="$(elf_runpath "%{buildroot}%{pginstdir}/lib/$module.so")"
    test -z "$runpath" || {
        echo "unexpected $module RUNPATH: $runpath" >&2
        exit 1
    }
done

for runtime in "$private/libduckdb.so" "$private/libavro.so.24.0.1"; do
    runpath="$(elf_runpath "$runtime")"
    test -z "$runpath" || {
        echo "unexpected private runtime RUNPATH for $runtime: $runpath" >&2
        exit 1
    }
done

for elf in "$server" "$iceberg" "$private/libduckdb.so" \
           "$private/libavro.so.24.0.1" \
           %{buildroot}%{pginstdir}/lib/pg_*.so; do
    runpath="$(elf_runpath "$elf")"
    case "$runpath" in
        *%{buildroot}*|*%{_builddir}*)
            echo "build path leaked into RUNPATH for $elf: $runpath" >&2
            exit 1
            ;;
    esac
    ldd_out="$(ldd "$elf")"
    printf '%s\n' "$ldd_out"
    ! printf '%s\n' "$ldd_out" | grep -q 'not found'
done

duckdb_resolved="$(ldd "$server" | awk '/libduckdb\.so =>/ {print $3}')"
avro_resolved="$(ldd "$iceberg" | awk '/libavro\.so\.24 =>/ {print $3}')"
test "$(readlink -f "$duckdb_resolved")" = "$(readlink -f "$private/libduckdb.so")"
test "$(readlink -f "$avro_resolved")" = "$(readlink -f "$private/libavro.so.24")"

%files
%doc README.md SOURCE_MANIFEST docs/
%license .rpm-licenses/*
%{pginstdir}/bin/pgduck_server
%dir %{pginstdir}/lib/pg_lake
%{pginstdir}/lib/pg_lake/libduckdb.so
%{pginstdir}/lib/pg_lake/libavro.so*
%{pginstdir}/lib/pg_extension_base.so
%{pginstdir}/lib/pg_extension_updater.so
%{pginstdir}/lib/pg_map.so
%{pginstdir}/lib/pg_lake_engine.so
%{pginstdir}/lib/pg_lake_iceberg.so
%{pginstdir}/lib/pg_lake_table.so
%{pginstdir}/lib/pg_lake_copy.so
%{pginstdir}/lib/pg_lake.so
%{pginstdir}/share/extension/pg_extension_base*
%{pginstdir}/share/extension/pg_extension_updater*
%{pginstdir}/share/extension/pg_map*
%{pginstdir}/share/extension/pg_lake_engine*
%{pginstdir}/share/extension/pg_lake_iceberg*
%{pginstdir}/share/extension/pg_lake_table*
%{pginstdir}/share/extension/pg_lake_copy*
%{pginstdir}/share/extension/pg_lake.control
%{pginstdir}/share/extension/pg_lake--*.sql

%if %llvm
%{pginstdir}/lib/bitcode/*
%exclude %{pginstdir}/lib/bitcode/pg_lake_spatial/
%exclude %{pginstdir}/lib/bitcode/pg_lake_spatial.index.bc
%endif
%endif

%files -n pg_lake_spatial_%{pgmajorversion}
%license LICENSE
%{pginstdir}/lib/pg_lake_spatial.so
%{pginstdir}/share/extension/pg_lake_spatial.control
%{pginstdir}/share/extension/pg_lake_spatial--*.sql
%if %llvm
%{pginstdir}/lib/bitcode/pg_lake_spatial/
%{pginstdir}/lib/bitcode/pg_lake_spatial.index.bc
%endif

%changelog
* Tue Dec 15 2026 Ruohang Feng <rh@vonng.com> - 3.7.5-1PGSTY
- Update to 3.7.5 with upstream permission checks and compaction fixes.
- Use the LLVM toolchain selected by the installed PGXS.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 3.7.4-2PGSTY
- Ship pg_lake_spatial as an optional PostGIS-dependent subpackage.

* Sat Dec 05 2026 Ruohang Feng <rh@vonng.com> - 3.7.4-1PGSTY
- Update to upstream 3.7.4 with the pinned DuckDB and Avro sources.

* Fri Nov 27 2026 Ruohang Feng <rh@vonng.com> - 3.7.3-1PGSTY
- Update to upstream 3.7.3.

* Wed Nov 25 2026 Ruohang Feng <rh@vonng.com> - 3.7.1-1PGSTY
- Update to upstream 3.7.1.
- Require the LLVM tools selected by PGDG PGXS on EL10.

* Sat Nov 21 2026 Ruohang Feng <rh@vonng.com> - 3.7.0-1PGSTY
- Update to pg_lake 3.7.0 with unchanged pinned DuckDB and Avro sources.
- Rebase archive/private-library packaging and retain scoped Brotli/ODR fixes.
- Enable PostgreSQL 19 using the upstream compatibility implementation.
- Preserve full distribution DWARF in bundled libraries and use PGXS LLVM tools.
- Require the PG19 static frontend support archives for pgduck_server.
- Retain the generated parser header in the RPM debugsource package.

* Thu Nov 05 2026 Vonng <rh@vonng.com> - 3.6.0-1PGSTY
- Update to upstream 3.6.0 with pinned DuckDB 1.5.6 and httpfs.
- Rebase private-library packaging; retain PostgreSQL 16 through 18.
- Apply overlapping scanner patches once using a verified input manifest.
- Retain the upstream Brotli 1.1.1 block-switch fix and regression test.
- Give the region-aware S3 deletion batch a distinct internal C++ type name.

* Tue Nov 03 2026 Vonng <rh@vonng.com> - 3.5.10-1PGSTY
- Update to pg_lake 3.5.10 with the upstream Brotli 1.1.1 security fix.
- Regenerate packaging patches with valid unified diff context.

* Tue Oct 27 2026 Vonng <rh@vonng.com> - 3.5.9-1PGSTY
- Update to pg_lake 3.5.9 with the pinned DuckDB and Avro runtimes.

* Fri Oct 02 2026 Ruohang Feng <rh@vonng.com> - 3.5.3-1PGSTY
- Update to 3.5.3.

* Sat Sep 19 2026 Vonng <rh@vonng.com> - 3.5.1-1PGSTY
- Update to 3.5.1

* Sun Sep 06 2026 Vonng <rh@vonng.com> - 3.4.4-1PGSTY
- Remove redundant absolute PostgreSQL RUNPATHs while retaining private relative runtime paths
- Propagate distribution debug and hardening flags into vcpkg dependencies
- Bound vcpkg dependency parallelism to a two-job task default
- Build only the release target and host vcpkg triplets
- Allow the verified download cache to be enforced with vcpkg --no-downloads
- Limit the outer extension build to two jobs as well
- Pass that limit through the nested DuckDB install rebuild
- Cache nested DuckDB compilation with full command and compiler-content keys
- Keep PostgreSQL bridge, LLVM bitcode, private-runtime linking, and debug maps per major
- Build vcpkg dependencies and the bundled DuckDB with line-table debug information only (-g1)
- Key the vcpkg binary cache by the distribution build flags
- Align LLVM dependencies and the PGXS enablement toggle with pgrpms
- Merge extension bitcode into the main package and retire the llvmjit subpackage
- Update to the upstream pg_lake 3.4.4 bugfix release
- Keep the pinned Avro, DuckDB, and duckdb-postgres source revisions unchanged

* Mon Aug 31 2026 Vonng <rh@vonng.com> - 3.4.3-1PGSTY
- Update to upstream pg_lake 3.4.3 with unchanged pinned submodule revisions
- Verify the deterministic full-source manifest and private runtime RUNPATHs

* Sat Jul 11 2026 Vonng <rh@vonng.com> - 3.4.0-2PIGSTY
- Disable global build-id links so PostgreSQL-major packages can coexist
- Require EL9+ and verify the bundled patch checksum

* Fri Jul 10 2026 Vonng <rh@vonng.com> - 3.4.0-1PIGSTY
- Package the complete pg_lake 3.4.0 extension family and pgduck_server
- Bundle pinned DuckDB and Avro runtimes in a PostgreSQL-major private path
