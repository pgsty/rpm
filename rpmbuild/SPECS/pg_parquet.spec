%global pname pg_parquet
%global sname pg_parquet
%global pginstdir /usr/pgsql-%{pgmajorversion}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:pg_parquet requires PostgreSQL 15 through 19}
%endif

Name:		%{sname}_%{pgmajorversion}
Version:	0.6.2
Release:	1PGSTY%{?dist}
Summary:	Copy to/from Parquet in S3 from within PostgreSQL
License:	PostgreSQL
URL:		https://github.com/CrunchyData/pg_parquet
Source0:	pg_parquet-v%{version}.tar.gz
Patch0:		pg-parquet-0.6.2-pgrx-0.20.1.patch

BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:	cargo clang clang-devel rust rustfmt gcc gcc-c++ make cmake openssl-devel pkgconfig
Requires:	postgresql%{pgmajorversion}-server

%description
pg_parquet is a PostgreSQL extension that allows you to read and write Parquet files, which are located in S3 or file system,
 from PostgreSQL via COPY TO/FROM commands. It depends on Apache Arrow project to read and write Parquet files and pgrx project to extend PostgreSQL's COPY command.

%prep
%setup -q -n %{sname}-%{version}
%patch -P 0 -p1

%build
export RUSTUP_TOOLCHAIN="${RUSTUP_TOOLCHAIN:-1.100.0}"
export CARGO_PROFILE_RELEASE_DEBUG="${CARGO_PROFILE_RELEASE_DEBUG:-2}"
export CARGO_PROFILE_RELEASE_STRIP="${CARGO_PROFILE_RELEASE_STRIP:-none}"
%if 0%{?rhel} >= 10
export CFLAGS=$(echo "${CFLAGS:-}" | sed -e 's/-flto=auto//g' -e 's/-flto[^ ]*//g' -e 's/-ffat-lto-objects//g')
export CXXFLAGS=$(echo "${CXXFLAGS:-}" | sed -e 's/-flto=auto//g' -e 's/-flto[^ ]*//g' -e 's/-ffat-lto-objects//g')
export LDFLAGS=$(echo "${LDFLAGS:-}" | sed -e 's/-flto=auto//g' -e 's/-flto[^ ]*//g')
%endif
cd %{_builddir}/%{sname}-%{version}
export PATH=%{pginstdir}/bin:$HOME/.cargo/bin:$PATH

PGRX_VERSION=0.20.1
CURRENT_PGRX=$(cargo pgrx --version 2>/dev/null | awk '{print $2}')
if [ "$CURRENT_PGRX" != "$PGRX_VERSION" ]; then
	echo "cargo-pgrx $PGRX_VERSION is required; run pig build pgrx -v $PGRX_VERSION before building" >&2
	exit 1
fi
LOCK_EXPECTED=526b8bc4aaac9868cef71eca5ca3ba21e1ea861a4fc4f975c5ca10f14c42b9e6
LOCK_BEFORE=$(sha256sum Cargo.lock | cut -d ' ' -f1)
if [ "$LOCK_BEFORE" != "$LOCK_EXPECTED" ]; then
	echo "unexpected Cargo.lock checksum: $LOCK_BEFORE" >&2
	exit 1
fi
cargo pgrx init --pg%{pgmajorversion}=%{pginstdir}/bin/pg_config --no-run
CARGO_NET_GIT_FETCH_WITH_CLI=true cargo fetch --locked
export RUSTFLAGS="${RUSTFLAGS:-} -C link-arg=-Wl,--no-gc-sections"
CARGO_NET_OFFLINE=true CARGO_NET_GIT_FETCH_WITH_CLI=true cargo pgrx package -v --no-default-features --features pg%{pgmajorversion} --pg-config %{pginstdir}/bin/pg_config
LOCK_AFTER=$(sha256sum Cargo.lock | cut -d ' ' -f1)
if [ "$LOCK_BEFORE" != "$LOCK_AFTER" ]; then
	echo "Cargo.lock changed during cargo pgrx package" >&2
	exit 1
fi

%install
rm -rf %{buildroot}
mkdir -p %{buildroot}%{pginstdir}/lib %{buildroot}%{pginstdir}/share/extension
cd %{_builddir}/%{sname}-%{version}
PACKAGE_DIR="${CARGO_TARGET_DIR:-target}/release/%{pname}-pg%{pgmajorversion}%{pginstdir}"
cp -a "$PACKAGE_DIR/lib/%{pname}.so" %{buildroot}%{pginstdir}/lib/
cp -a "$PACKAGE_DIR/share/extension/%{pname}.control" %{buildroot}%{pginstdir}/share/extension/
cp -a "$PACKAGE_DIR/share/extension/"%{pname}*.sql %{buildroot}%{pginstdir}/share/extension/

%files
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}*sql
%license LICENSE
%exclude /usr/lib/.build-id

%changelog
* Fri Nov 27 2026 Ruohang Feng <rh@vonng.com> - 0.6.2-1PGSTY
- Update to upstream 0.6.2.

* Mon Nov 23 2026 Ruohang Feng <rh@vonng.com> - 0.6.1-1PGSTY
- Build with pgrx and cargo-pgrx 0.20.1 on Rust 1.100.0.

* Sun Nov 22 2026 Ruohang Feng <rh@vonng.com> - 0.6.1-1PGSTY
- Update to 0.6.1 and build for PostgreSQL 15 through 19 with pgrx 0.20.0.

* Thu Nov 05 2026 Vonng <rh@vonng.com> - 0.5.1-4PGSTY
- Backport upstream #178 to fix temporary file leaks in streaming COPY
- Patch official sources with pgrx 0.19.3 and refreshed locked dependencies
- Supersede the previously published 0.5.1-3PIGSTY packages

* Sun Sep 06 2026 Vonng <rh@vonng.com> - 0.5.1-1PGSTY
- Build the repacked source and locked dependencies with pgrx 0.19.2

* Fri Jul 17 2026 Vonng <rh@vonng.com> - 0.5.1-3PIGSTY
- Build with cargo-pgrx 0.19.1 and a locked dependency graph
- Keep the PG18 COPY hook build and linker metadata retention flags

* Mon Jun 15 2026 Vonng <rh@vonng.com> - 0.5.1-2PIGSTY
- Build with cargo-pgrx 0.18.1 and explicit pgNN features
- Use the shared pgrx 0.18.1 source patch from DEB packaging

* Sun Oct 26 2025 Vonng <rh@vonng.com> - 0.5.1-1PIGSTY
* Thu Sep 04 2025 Vonng <rh@vonng.com> - 0.4.3-1PIGSTY
* Wed May 07 2025 Vonng <rh@vonng.com> - 0.4.0-1PIGSTY
* Thu Mar 20 2025 Vonng <rh@vonng.com> - 0.3.1-1PIGSTY
* Wed Jan 08 2025 Vonng <rh@vonng.com> - 0.2.0-1PIGSTY
* Tue Dec 10 2024 Vonng <rh@vonng.com> - 0.1.1-1PIGSTY
* Sat Oct 19 2024 Vonng <rh@vonng.com> - 0.1.0-1PIGSTY
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
