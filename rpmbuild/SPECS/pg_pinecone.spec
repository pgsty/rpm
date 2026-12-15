%global sname pg_pinecone
%global pginstdir /usr/pgsql-%{pgmajorversion}
# dwz cannot process rustc's .debug_addr. Keep the full split DWARF.
%global _find_debuginfo_dwz_opts %{nil}

%if 0%{?pgmajorversion} < 17 || 0%{?pgmajorversion} > 19
%{error:pg_pinecone requires PostgreSQL 17 through 19}
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        0.15.0
Release:        1PGSTY%{?dist}
Summary:        Pinecone vector and full-text search for PostgreSQL
License:        Apache-2.0
URL:            https://github.com/pinecone-io/pg_pinecone
Source0:        %{sname}-%{version}.tar.gz
# https://github.com/pinecone-io/pg_pinecone/archive/refs/tags/v0.15.0.tar.gz
Patch0:         pg-pinecone-%{version}-pgrx-0.20.1.patch
Patch1:         pg-pinecone-%{version}-compat.patch

BuildRequires:  postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:  cargo clang clang-devel cmake gcc gcc-c++ make patch rust rustfmt
Requires:       postgresql%{pgmajorversion}-server pgvector_%{pgmajorversion}

%description
pg_pinecone adds a native vector index, pgvector integration and a remote
Pinecone engine to PostgreSQL. Create the vector extension first. The remote
worker requires pg_pinecone in shared_preload_libraries and a server restart.

%prep
%setup -q -n %{sname}-%{version}
patch -p1 --fuzz=0 < %{PATCH0}
patch -p1 --fuzz=0 < %{PATCH1}

%build
export PATH=%{pginstdir}/bin:$HOME/.cargo/bin:$PATH
export RUSTUP_TOOLCHAIN="${RUSTUP_TOOLCHAIN:-1.100.1}"
export CARGO_PROFILE_RELEASE_DEBUG="${CARGO_PROFILE_RELEASE_DEBUG:-2}"
export CARGO_PROFILE_RELEASE_STRIP="${CARGO_PROFILE_RELEASE_STRIP:-none}"
PGRX_VERSION=0.20.1
if [ "$(cargo pgrx --version)" != "cargo-pgrx $PGRX_VERSION" ]; then
    echo "cargo-pgrx $PGRX_VERSION is required" >&2
    exit 1
fi
cargo pgrx init --pg%{pgmajorversion}=%{pginstdir}/bin/pg_config --no-run
sha256sum Cargo.lock > Cargo.lock.sha256
cargo fetch --locked
export RUSTFLAGS="${RUSTFLAGS:-} -C link-arg=-Wl,--no-gc-sections"
%if 0%{?rhel} >= 10
# Match the EL10 PIE link flags when aws-lc-sys probes the C compiler.
export LDFLAGS="${LDFLAGS:-} -fPIE"
%endif
cd %{sname}
CARGO_NET_OFFLINE=true cargo pgrx package --cargo=--locked --no-default-features \
    --features pg%{pgmajorversion} --pg-config %{pginstdir}/bin/pg_config \
    --out-dir "$PWD/../package"
cd ..
sha256sum -c Cargo.lock.sha256

%install
install -Dm755 package%{pginstdir}/lib/%{sname}.so %{buildroot}%{pginstdir}/lib/%{sname}.so
install -d %{buildroot}%{pginstdir}/share/extension
install -m644 package%{pginstdir}/share/extension/%{sname}.control \
    package%{pginstdir}/share/extension/%{sname}--*.sql %{buildroot}%{pginstdir}/share/extension/

%check
test -s %{buildroot}%{pginstdir}/share/extension/%{sname}--%{version}.sql
for script in %{sname}/sql/%{sname}--*--*.sql; do
    cmp "$script" "%{buildroot}%{pginstdir}/share/extension/${script##*/}"
done

%files
%license LICENSE
%doc README.md CHANGELOG.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}--*.sql

%changelog
* Wed Dec 16 2026 Ruohang Feng <rh@vonng.com> - 0.15.0-1PGSTY
- Package pg_pinecone 0.15.0 for PostgreSQL 17 through 19.
- Update pgrx to 0.20.1 and adapt the index access method for PostgreSQL 19.
