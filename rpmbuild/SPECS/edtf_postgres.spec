%global pname edtf_postgres
%global sname edtf_postgres
%global pgrx_version 0.20.1
%global pginstdir /usr/pgsql-%{pgmajorversion}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:edtf_postgres requires PostgreSQL 15 through 19}
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        2.0.4
Release:        1PGSTY%{?dist}
Summary:        Extended Date Time Format functions for PostgreSQL
License:        MIT OR Apache-2.0
URL:            https://github.com/monumental-archive/edtf
Source0:        edtf_postgres-%{version}.tar.gz

BuildRequires:  postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:  cargo rust rustfmt clang clang-devel llvm
Requires:       postgresql%{pgmajorversion}-server

%description
Extended Date Time Format functions for PostgreSQL.

%prep
%setup -q -n edtf-%{version}

%build
export RUSTUP_TOOLCHAIN="${RUSTUP_TOOLCHAIN:-1.100.0}"
export CARGO_PROFILE_RELEASE_DEBUG=2
export CARGO_PROFILE_RELEASE_STRIP=none
export CARGO_BUILD_JOBS=4
export PATH=/opt/pgrx-%{pgrx_version}/bin:%{pginstdir}/bin:$HOME/.cargo/bin:$PATH
CURRENT_PGRX=$(cargo pgrx --version | awk '{print $2}')
test "$CURRENT_PGRX" = "%{pgrx_version}"
cargo pgrx init --pg%{pgmajorversion}=%{pginstdir}/bin/pg_config --no-run
LOCK_BEFORE=$(sha256sum Cargo.lock | awk '{print $1}')
cargo fetch --locked
export RUSTFLAGS="${RUSTFLAGS:-} -C link-arg=-Wl,--no-gc-sections"
cd crates/edtf-postgres
CARGO_NET_OFFLINE=true cargo pgrx package -v --no-default-features --features pg%{pgmajorversion} --pg-config %{pginstdir}/bin/pg_config --out-dir %{_builddir}/%{sname}-package
cd ../..
LOCK_AFTER=$(sha256sum Cargo.lock | awk '{print $1}')
test "$LOCK_BEFORE" = "$LOCK_AFTER"

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{pginstdir}
cp -a %{_builddir}/%{sname}-package%{pginstdir}/. %{buildroot}%{pginstdir}/

%files
%license LICENSE-APACHE LICENSE-MIT
%doc README.md
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}--*.sql

%changelog
* Fri Dec 11 2026 Ruohang Feng <rh@vonng.com> - 2.0.4-1PGSTY
- Update to upstream 2.0.4.
- Upstream provides no SQL upgrade path from 2.0.1 to 2.0.4.

* Wed Dec 09 2026 Ruohang Feng <rh@vonng.com> - 2.0.1-1PGSTY
- Update to upstream 2.0.1.

* Wed Nov 25 2026 Ruohang Feng <rh@vonng.com> - 2.0.0-1PGSTY
- Update to upstream 2.0.0.

* Mon Nov 23 2026 Ruohang Feng <rh@vonng.com> - 1.3.5-1PGSTY
- Build with pgrx and cargo-pgrx 0.20.1 on Rust 1.100.0.

* Sun Nov 22 2026 Ruohang Feng <rh@vonng.com> - 1.3.5-1PGSTY
- Update to 1.3.5 and build for PostgreSQL 15 through 19 with pgrx 0.20.0.

* Tue Oct 27 2026 Vonng <rh@vonng.com> - 1.3.2-1PGSTY
- Update edtf_postgres to 1.3.2 and build with pgrx 0.19.3.
- Install the Apache and MIT license files shipped in the release.

* Sun Oct 04 2026 Vonng <rh@vonng.com> - 1.2.3-1PGSTY
- Initial RPM package with pinned dependencies and native debug packages
