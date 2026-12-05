%global pname timescaledb_toolkit
%global sname timescaledb-toolkit
%global srcdir timescaledb-toolkit-%{version}
%global pginstdir /usr/pgsql-%{pgmajorversion}
%if 0%{?pgmajorversion} < 16 || 0%{?pgmajorversion} > 19
%{error:timescaledb_toolkit requires PostgreSQL 16 through 19}
%endif

Name:		%{sname}_%{pgmajorversion}
Version:	1.30.0
Release:	1PGSTY%{?dist}
Summary:	Analytical hyperfunctions for PostgreSQL and TimescaleDB
License:	LicenseRef-Timescale
URL:		https://github.com/timescale/timescaledb-toolkit
Source0:	%{sname}-%{version}.tar.gz
#           https://codeload.github.com/timescale/timescaledb-toolkit/tar.gz/refs/tags/1.30.0
Patch0:		timescaledb-toolkit-1.30.0-pgrx-0.20.1.patch

BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:	cargo clang rust rustfmt gcc make pkgconfig openssl-devel
Requires:	postgresql%{pgmajorversion}-server

%description
TimescaleDB Toolkit provides approximate aggregates, counter and gauge
analysis, time-weighted averages, state tracking, downsampling, and SQL
pipeline utilities for PostgreSQL and TimescaleDB. This package supports
PostgreSQL 16 through 19.

%prep
%setup -q -n %{srcdir}
patch -p1 --fuzz=0 < %{PATCH0}

%build
export CARGO_PROFILE_RELEASE_DEBUG="${CARGO_PROFILE_RELEASE_DEBUG:-2}"
export CARGO_PROFILE_RELEASE_STRIP="${CARGO_PROFILE_RELEASE_STRIP:-none}"
cd %{_builddir}/%{srcdir}
export PATH=%{pginstdir}/bin:$HOME/.cargo/bin:$PATH
export RUSTUP_TOOLCHAIN="${RUSTUP_TOOLCHAIN:-1.100.0}"
export CARGO_INCREMENTAL=0

PGRX_VERSION=0.20.1
CURRENT_PGRX=$(cargo pgrx --version 2>/dev/null | awk '{print $2}')
if [ "$CURRENT_PGRX" != "$PGRX_VERSION" ]; then
	echo "cargo-pgrx $PGRX_VERSION is required; run pig build pgrx -v $PGRX_VERSION before building" >&2
	exit 1
fi
LOCK_BEFORE=$(sha256sum Cargo.lock | cut -d ' ' -f1)
(cd extension && cargo pgrx init --pg%{pgmajorversion}=%{pginstdir}/bin/pg_config --no-run)
cargo fetch --locked

export RUSTFLAGS="${RUSTFLAGS:-} -C link-arg=-Wl,--no-gc-sections"
(cd extension && CARGO_NET_OFFLINE=true cargo pgrx package -v --no-default-features --features pg%{pgmajorversion} --pg-config %{pginstdir}/bin/pg_config)
PKGROOT=target/release/%{pname}-pg%{pgmajorversion}
CARGO_NET_OFFLINE=true cargo run --locked --manifest-path tools/post-install/Cargo.toml -- --dir "$PKGROOT"
LOCK_AFTER=$(sha256sum Cargo.lock | cut -d ' ' -f1)
if [ "$LOCK_BEFORE" != "$LOCK_AFTER" ]; then
	echo "Cargo.lock changed during cargo pgrx package" >&2
	exit 1
fi

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{pginstdir}/lib %{buildroot}%{pginstdir}/share/extension
mkdir -p %{buildroot}%{_docdir}/%{name} %{buildroot}%{_licensedir}/%{name}
PKGROOT=%{_builddir}/%{srcdir}/target/release/%{pname}-pg%{pgmajorversion}
cp -a "$PKGROOT%{pginstdir}/lib/%{pname}-%{version}.so" %{buildroot}%{pginstdir}/lib/
cp -a "$PKGROOT%{pginstdir}/share/extension/%{pname}.control" %{buildroot}%{pginstdir}/share/extension/
cp -a "$PKGROOT%{pginstdir}/share/extension/%{pname}"--*.sql %{buildroot}%{pginstdir}/share/extension/
install -m 644 README.md CHANGELOG.md %{buildroot}%{_docdir}/%{name}/
install -m 644 LICENSE NOTICE %{buildroot}%{_licensedir}/%{name}/

%files
%doc %{_docdir}/%{name}/README.md
%doc %{_docdir}/%{name}/CHANGELOG.md
%license %{_licensedir}/%{name}/LICENSE
%license %{_licensedir}/%{name}/NOTICE
%{pginstdir}/lib/%{pname}-%{version}.so
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}--*.sql
%exclude /usr/lib/.build-id

%changelog
* Sat Dec 05 2026 Ruohang Feng <rh@vonng.com> - 1.30.0-1PGSTY
- Update to 1.30.0 and refresh the pgrx 0.20.1 adaptation.

* Fri Nov 27 2026 Ruohang Feng <rh@vonng.com> - 1.29.0-1PGSTY
- Update to upstream 1.29.0.

* Mon Nov 23 2026 Ruohang Feng <rh@vonng.com> - 1.28.0-1PGSTY
- Build with pgrx and cargo-pgrx 0.20.1 on Rust 1.100.0.

* Sun Nov 22 2026 Ruohang Feng <rh@vonng.com> - 1.28.0-1PGSTY
- Update to 1.28.0 and build for PostgreSQL 16 through 19 with pgrx 0.20.0.

* Thu Nov 05 2026 Vonng <rh@vonng.com> - 1.27.0-1PGSTY
- Update to upstream 1.27.0 with pgrx 0.19.3 and PostgreSQL 15 through 18
- Apply the release version to the tagged Cargo metadata before upstream SQL generation
- Ship all 22 upstream direct upgrade paths

* Wed Sep 02 2026 Vonng <rh@vonng.com> - 1.26.0-1PGSTY
- Update to upstream 1.26.0 for PostgreSQL 16 through 18
- Build with pgrx and cargo-pgrx 0.19.2 using the locked dependency graph
- Run the upstream post-install generator and ship all 21 direct upgrade paths
- Install the versioned shared library together with README, LICENSE, and NOTICE

* Fri Jul 17 2026 Vonng <rh@vonng.com> - 1.23.0-2PIGSTY
- Build with cargo-pgrx 0.19.1 and a locked dependency graph
- Keep release debuginfo disabled and preserve linker metadata retention
- Synchronize the upstream pgrx version helper and install documentation

* Mon Jun 15 2026 Vonng <rh@vonng.com> - 1.23.0-1PIGSTY
- https://github.com/timescale/timescaledb-toolkit/releases/tag/1.23.0
- Patch Cargo metadata to build with cargo-pgrx 0.18.1
- Disable release debuginfo to keep EL builder memory bounded

* Mon Oct 27 2025 Vonng <rh@vonng.com> - 1.22.0-1PIGSTY
* Wed May 07 2025 Vonng <rh@vonng.com> - 1.21.0-1PIGSTY
* Thu Jan 23 2025 Vonng <rh@vonng.com> - 1.19.0-1PIGSTY
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
