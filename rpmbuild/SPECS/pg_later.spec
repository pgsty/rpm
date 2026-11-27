%global pname pg_later
%global sname pg_later
%global pginstdir /usr/pgsql-%{pgmajorversion}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:pg_later requires PostgreSQL 15 through 19}
%endif

Name:		%{sname}_%{pgmajorversion}
Version:	0.5.0
Release:	1PGSTY%{?dist}
Summary:	Execute SQL now and get the results later.
License:	PostgreSQL
Source0:    pg_later-%{version}.tar.gz
URL:		https://github.com/ChuckHend/pg_later

BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:	cargo clang rust rustfmt
Requires:	postgresql%{pgmajorversion}-server pgmq_%{pgmajorversion} >= 1

%description
Execute SQL now and get the results later.
A postgres extension to execute queries asynchronously. Built on pgmq.

%prep
%setup -q -n %{sname}-%{version}

%build
export RUSTUP_TOOLCHAIN="${RUSTUP_TOOLCHAIN:-1.100.0}"
export CARGO_PROFILE_RELEASE_DEBUG="${CARGO_PROFILE_RELEASE_DEBUG:-2}"
export CARGO_PROFILE_RELEASE_STRIP="${CARGO_PROFILE_RELEASE_STRIP:-none}"
cd %{_builddir}/%{sname}-%{version}
export PATH=%{pginstdir}/bin:$HOME/.cargo/bin:$PATH

PGRX_VERSION=0.20.1
CURRENT_PGRX=$(cargo pgrx --version 2>/dev/null | awk '{print $2}')
if [ "$CURRENT_PGRX" != "$PGRX_VERSION" ]; then
	echo "cargo-pgrx $PGRX_VERSION is required; run pig build pgrx -v $PGRX_VERSION before building" >&2
	exit 1
fi
cargo pgrx init --pg%{pgmajorversion}=%{pginstdir}/bin/pg_config --no-run
LOCK_BEFORE=$(sha256sum Cargo.lock | awk '{print $1}')
CARGO_NET_GIT_FETCH_WITH_CLI=true cargo fetch --locked
export RUSTFLAGS="${RUSTFLAGS:-} -C link-arg=-Wl,--no-gc-sections"
CARGO_NET_OFFLINE=true CARGO_NET_GIT_FETCH_WITH_CLI=true cargo pgrx package -v --no-default-features --features pg%{pgmajorversion} --pg-config %{pginstdir}/bin/pg_config
LOCK_AFTER=$(sha256sum Cargo.lock | awk '{print $1}')
if [ "$LOCK_BEFORE" != "$LOCK_AFTER" ]; then
	echo "Cargo.lock changed during cargo pgrx package" >&2
	exit 1
fi

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{pginstdir}/lib %{buildroot}%{pginstdir}/share/extension
cp -a %{_builddir}/%{sname}-%{version}/target/release/%{pname}-pg%{pgmajorversion}/usr/pgsql-%{pgmajorversion}/lib/%{pname}.so                  %{buildroot}%{pginstdir}/lib/
cp -a %{_builddir}/%{sname}-%{version}/target/release/%{pname}-pg%{pgmajorversion}/usr/pgsql-%{pgmajorversion}/share/extension/%{pname}.control %{buildroot}%{pginstdir}/share/extension/
cp -a %{_builddir}/%{sname}-%{version}/target/release/%{pname}-pg%{pgmajorversion}/usr/pgsql-%{pgmajorversion}/share/extension/%{pname}*.sql    %{buildroot}%{pginstdir}/share/extension/

%files
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}*sql
%exclude /usr/lib/.build-id

%changelog
* Fri Nov 27 2026 Ruohang Feng <rh@vonng.com> - 0.5.0-1PGSTY
- Update to 0.5.0 with upstream pgrx 0.20.1 and PostgreSQL 19 support.

* Mon Nov 23 2026 Ruohang Feng <rh@vonng.com> - 0.4.0-5PGSTY
- Build with pgrx and cargo-pgrx 0.20.1 on Rust 1.100.0.

* Sun Nov 22 2026 Ruohang Feng <rh@vonng.com> - 0.4.0-5PGSTY
- Rebuild for PostgreSQL 15 through 19 with pgrx 0.20.0.

* Sun Sep 06 2026 Vonng <rh@vonng.com> - 0.4.0-1PGSTY
- Build the repacked source and locked dependencies with pgrx 0.19.2

* Mon Jul 20 2026 Vonng <rh@vonng.com> - 0.4.0-4PIGSTY
- Update the Rust pgmq client to 0.30.1 for pgmq 1.10+ message-record compatibility
- Validate SQL before quote-escaping it for the pgmq payload

* Fri Jul 17 2026 Vonng <rh@vonng.com> - 0.4.0-3PIGSTY
- Migrate the direct-on-pristine source patch and fixed dependency graph to pgrx 0.19.1
- Build offline after locked fetch and reject Cargo.lock rewrites

* Mon Jun 15 2026 Vonng <rh@vonng.com> - 0.4.0-2PIGSTY
- Build with cargo-pgrx 0.18.1 and explicit pgNN features
- Use the shared pgrx 0.18.1 source patch from DEB packaging

* Mon Nov 17 2025 Vonng <rh@vonng.com> - 0.4.0-1PIGSTY
* Mon Oct 27 2025 Vonng <rh@vonng.com> - 0.3.1-1PIGSTY
* Wed Jan 08 2025 Vonng <rh@vonng.com> - 0.3.0-1PIGSTY
* Thu Oct 31 2024 Vonng <rh@vonng.com> - 0.2.0-1PIGSTY
* Mon Oct 14 2024 Vonng <rh@vonng.com> - 0.1.3-1PIGSTY
* Sat Jun 29 2024 Vonng <rh@vonng.com> - 0.1.1-1PIGSTY
* Sun May 05 2024 Vonng <rh@vonng.com> - 0.1.0-1PIGSTY
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
