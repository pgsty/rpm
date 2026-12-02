%global pname pgrdf
%global sname pgrdf
%global srcdir pgRDF-%{version}
%global pginstdir /usr/pgsql-%{pgmajorversion}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:pgrdf requires PostgreSQL 15 through 19}
%endif

Name:		%{sname}_%{pgmajorversion}
Version:	0.6.44
Release:	1PGSTY%{?dist}
Summary:	RDF, SPARQL, SHACL, and OWL reasoning for PostgreSQL
License:	MIT
URL:		https://github.com/styk-tv/pgRDF
Source0:	%{sname}-%{version}.tar.gz
%if 0%{?pgmajorversion} <= 17
Patch0:         pgrdf-0.6.43-pg15-17-getstruct.patch
%endif
#           https://github.com/styk-tv/pgRDF/archive/refs/tags/v0.6.44.tar.gz

BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:	cargo clang rust rustfmt git
Requires:	postgresql%{pgmajorversion}-server

%description
pgrdf is a Rust-native PostgreSQL extension for RDF storage, SPARQL queries,
SHACL validation, and OWL reasoning.
For production deployments that use its shared-memory cache and hooks, load
pgrdf through shared_preload_libraries before starting PostgreSQL.

%prep
%setup -q -n %{srcdir}
%if 0%{?pgmajorversion} <= 17
%patch -P0 -p1
%endif

%build
export RUSTUP_TOOLCHAIN="${RUSTUP_TOOLCHAIN:-1.100.0}"
export CARGO_PROFILE_RELEASE_DEBUG="${CARGO_PROFILE_RELEASE_DEBUG:-2}"
export CARGO_PROFILE_RELEASE_STRIP="${CARGO_PROFILE_RELEASE_STRIP:-none}"
cd %{_builddir}/%{srcdir}
export PATH=%{pginstdir}/bin:$HOME/.cargo/bin:$PATH
export CARGO_TARGET_DIR="${CARGO_TARGET_DIR:-%{_builddir}/%{srcdir}/target}"

PGRX_VERSION=0.20.1
CURRENT_PGRX=$(cargo pgrx --version 2>/dev/null | awk '{print $2}')
if [ "$CURRENT_PGRX" != "$PGRX_VERSION" ]; then
	echo "cargo-pgrx $PGRX_VERSION is required; run pig build pgrx -v $PGRX_VERSION before building" >&2
	exit 1
fi
cargo pgrx init --pg%{pgmajorversion}=%{pginstdir}/bin/pg_config --no-run
LOCK_BEFORE=$(sha256sum Cargo.lock | awk '{print $1}')
CARGO_NET_GIT_FETCH_WITH_CLI=true CARGO_HTTP_TIMEOUT=600 CARGO_NET_RETRY=10 cargo fetch --locked

export RUSTFLAGS="${RUSTFLAGS:-} -C link-arg=-Wl,--no-gc-sections"
CARGO_NET_OFFLINE=true CARGO_NET_GIT_FETCH_WITH_CLI=true CARGO_HTTP_TIMEOUT=600 CARGO_NET_RETRY=10 cargo pgrx package -v --no-default-features --features pg%{pgmajorversion} --pg-config %{pginstdir}/bin/pg_config
EXT_DIR="$CARGO_TARGET_DIR/release/%{pname}-pg%{pgmajorversion}%{pginstdir}/share/extension"
cp -f sql/%{pname}--*--*.sql "$EXT_DIR/"
test "$LOCK_BEFORE" = "$(sha256sum Cargo.lock | awk '{print $1}')" || {
	echo "Cargo.lock changed during package" >&2
	exit 1
}

%install
%{__rm} -rf %{buildroot}
%{__mkdir_p} %{buildroot}%{pginstdir}/lib %{buildroot}%{pginstdir}/share/extension
%{__mkdir_p} %{buildroot}%{_docdir}/%{name} %{buildroot}%{_licensedir}/%{name}
TARGET_DIR="${CARGO_TARGET_DIR:-%{_builddir}/%{srcdir}/target}"
cp -a "$TARGET_DIR"/release/%{pname}-pg%{pgmajorversion}/usr/pgsql-%{pgmajorversion}/lib/%{pname}.so %{buildroot}%{pginstdir}/lib/
cp -a "$TARGET_DIR"/release/%{pname}-pg%{pgmajorversion}/usr/pgsql-%{pgmajorversion}/share/extension/%{pname}.control %{buildroot}%{pginstdir}/share/extension/
cp -a "$TARGET_DIR"/release/%{pname}-pg%{pgmajorversion}/usr/pgsql-%{pgmajorversion}/share/extension/%{pname}*.sql %{buildroot}%{pginstdir}/share/extension/
install -m 644 %{_builddir}/%{srcdir}/README.pgxn.md %{buildroot}%{_docdir}/%{name}/
install -m 644 %{_builddir}/%{srcdir}/LICENSE %{buildroot}%{_licensedir}/%{name}/

%files
%doc %{_docdir}/%{name}/README.pgxn.md
%license %{_licensedir}/%{name}/LICENSE
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}*sql
%exclude /usr/lib/.build-id/*

%changelog
* Tue Dec 01 2026 Ruohang Feng <rh@vonng.com> - 0.6.44-1PGSTY
- Update to upstream 0.6.44.

* Mon Nov 30 2026 Ruohang Feng <rh@vonng.com> - 0.6.43-1PGSTY
- Update to upstream 0.6.43 with native pgrx 0.20.1 support.

* Wed Nov 25 2026 Ruohang Feng <rh@vonng.com> - 0.6.41-1PGSTY
- Update to upstream 0.6.41.

* Mon Nov 23 2026 Ruohang Feng <rh@vonng.com> - 0.6.40-2PGSTY
- Build with pgrx and cargo-pgrx 0.20.1 on Rust 1.100.0.

* Sun Nov 22 2026 Ruohang Feng <rh@vonng.com> - 0.6.40-2PGSTY
- Rebuild for PostgreSQL 15 through 19 with pgrx 0.20.0.

* Sat Oct 10 2026 Vonng <rh@vonng.com> - 0.6.40-1PGSTY
- Align pgrx and cargo-pgrx with the 0.19.3 Docker builder toolchain.
- Update to upstream 0.6.40 with its graph-id sequence ownership repair.
- Package upstream SQL without a downstream historical upgrade bridge.

* Sun Oct 04 2026 Vonng <rh@vonng.com> - 0.6.39-1PGSTY
- Update to upstream 0.6.39.
- Build with pgrx and cargo-pgrx 0.19.3; retain a locked dependency graph.

* Sat Sep 19 2026 Vonng <rh@vonng.com> - 0.6.36-1PGSTY
- Update to 0.6.36

* Wed Sep 02 2026 Vonng <rh@vonng.com> - 0.6.34-1PGSTY
- Update to upstream 0.6.34 with pgrx 0.19.2 for PostgreSQL 14-18
- Pin the reasonable fork commit and preserve the locked dependency graph
- Add the missing 0.6.20 to 0.6.22 bridge before the upstream upgrade chain

* Fri Jul 17 2026 Vonng <rh@vonng.com> - 0.6.20-1PIGSTY
- Update to upstream v0.6.20 with native pgrx 0.19.1 and PostgreSQL 18 support
- Align the manifest MSRV with pgrx 0.19 and build from the committed Cargo.lock

* Mon Jun 15 2026 Vonng <rh@vonng.com> - 0.6.4-1PIGSTY
- Package upstream release 0.6.4 for PostgreSQL 14-17
- Patch Cargo metadata to build with cargo-pgrx 0.18.1

* Thu Jun 04 2026 Vonng <rh@vonng.com> - 0.5.0-1PIGSTY
- Initial RPM release for upstream PGXN 0.5.0
- Document the shared_preload_libraries requirement for production hook setup
