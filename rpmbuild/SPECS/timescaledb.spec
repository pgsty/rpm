%global sname timescaledb
%global pginstdir /usr/pgsql-%{pgmajorversion}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:timescaledb is packaged for PostgreSQL 15 through 19}
%endif

Summary:	PostgreSQL based time-series database
Name:		%{sname}-tsl_%{pgmajorversion}
# PostgreSQL 15 stays on the 2.28 maintenance branch.
%if 0%{?pgmajorversion} == 15
Version:	2.28.5
%global pg_min_version 15.20
%else
Version:	2.32.3
%endif
Release:        1PGSTY%{?dist}
License:	Apache-2.0 AND LicenseRef-Timescale AND PostgreSQL
Source0:	%{sname}-%{version}.tar.gz
URL:		https://github.com/timescale/timescaledb
# Upstream still gates PostgreSQL 19 behind the experimental version check.
%if 0%{?pgmajorversion} == 19
%global pg_min_version 19.0
%global ts_experimental -DEXPERIMENTAL=ON
%endif
# New composite datum symbols require the November 2026 security minors.
%if 0%{?pgmajorversion} == 18
%global pg_min_version 18.7
%endif
%if 0%{?pgmajorversion} == 17
%global pg_min_version 17.12
%endif
%if 0%{?pgmajorversion} == 16
%global pg_min_version 16.16
%endif

BuildRequires:	postgresql%{pgmajorversion}-devel >= %{pg_min_version}
BuildRequires:	openssl-devel
BuildRequires:	cmake >= 3.15
Requires:	postgresql%{pgmajorversion}-server >= %{pg_min_version}
Conflicts:	%{sname}_%{pgmajorversion}

%description
TimescaleDB is an open-source database designed to make SQL scalable for time-series data.

%prep
%setup -q -n %{sname}-%{version}

sed -i 's/^version = %{version}-dev$/version = %{version}/' version.config
grep -qx 'version = %{version}' version.config

# Disable telemetry
export PATH=%{pginstdir}/bin:$PATH
%set_build_flags
./bootstrap -DSEND_TELEMETRY_DEFAULT=NO -DREGRESS_CHECKS=OFF %{?ts_experimental}

%build
export PATH=%{pginstdir}/bin:$PATH
CFLAGS="$RPM_OPT_FLAGS -fPIC -pie"
CXXFLAGS="$RPM_OPT_FLAGS -fPIC -pie"
export CFLAGS
export CXXFLAGS

cd build; %{__make} %{?_smp_mflags}

%install
export PATH=%{pginstdir}/bin:$PATH
cd build; %{__make} %{?_smp_mflags} DESTDIR=%{buildroot} install

# Remove test perl modules that shouldn't be packaged
rm -rf %{buildroot}%{pginstdir}/lib/pgxs/src/test/perl/

%files
%defattr(-, root, root)
%doc README.md
%license LICENSE
%{pginstdir}/lib/%{sname}*.so
%{pginstdir}/share/extension/%{sname}--*.sql
%{pginstdir}/share/extension/%{sname}.control

%changelog
* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 2.28.5-1PGSTY
- Update the PostgreSQL 15 branch to 2.28.5 to fix scheduled jobs on 15.20.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 2.32.3-1PGSTY
- Update to upstream 2.32.3.
- Enable experimental support for PostgreSQL 19 only.

* Sat Dec 05 2026 Ruohang Feng <rh@vonng.com> - 2.32.2-1PGSTY
- Update to upstream 2.32.2.

* Sat Nov 21 2026 Ruohang Feng <rh@vonng.com> - 2.32.1-1PGSTY
- Update to upstream 2.32.1.
- Use PG version conditionals supported by EL8 RPM.

* Thu Nov 19 2026 Ruohang Feng <rh@vonng.com> - 2.32.0-1PGSTY
- Update to upstream 2.32.0.
- Require PostgreSQL security minors providing the composite datum API.

* Wed Oct 21 2026 Ruohang Feng <rh@vonng.com> - 2.31.0-1PGSTY
- Update to upstream 2.31.0.

* Fri Oct 02 2026 Ruohang Feng <rh@vonng.com> - 2.30.2-1PGSTY
- Update to 2.30.2.

* Sat Sep 19 2026 Vonng <rh@vonng.com> - 2.30.1-1PGSTY
- Update to 2.30.1

* Mon Aug 31 2026 Vonng <rh@vonng.com> - 2.29.2-1PGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.29.2
- Retain PostgreSQL 16 through 18, per upstream 2.29 release support policy

* Sat Aug 08 2026 Vonng <rh@vonng.com> - 2.29.1-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.29.1

* Thu Jul 30 2026 Vonng <rh@vonng.com> - 2.29.0-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.29.0
- Drop PostgreSQL 15, which is no longer supported upstream

* Mon Jul 20 2026 Vonng <rh@vonng.com> - 2.28.3-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.28.3
* Wed Jul 01 2026 Vonng <rh@vonng.com> - 2.28.2-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.28.2
* Thu Jun 18 2026 Vonng <rh@vonng.com> - 2.28.0-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.28.0
* Sat Jun 06 2026 Vonng <rh@vonng.com> - 2.27.2-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.27.2
* Sun May 24 2026 Vonng <rh@vonng.com> - 2.27.1-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.27.1
* Thu May 14 2026 Vonng <rh@vonng.com> - 2.27.0-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.27.0
- Normalize the upstream tag tarball version metadata to package the 2.27.0 release
* Thu Apr 30 2026 Vonng <rh@vonng.com> - 2.26.4-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.26.4
* Thu Apr 16 2026 Vonng <rh@vonng.com> - 2.26.3-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.26.3
* Fri Apr 10 2026 Vonng <rh@vonng.com> - 2.26.2-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.26.2
* Mon Apr 06 2026 Vonng <rh@vonng.com> - 2.26.0-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.26.0
* Wed Mar 04 2026 Vonng <rh@vonng.com> - 2.25.2-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.25.2
* Wed Feb 18 2026 Vonng <rh@vonng.com> - 2.25.1-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.25.1
* Sat Feb 07 2026 Vonng <rh@vonng.com> - 2.25.0-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.25.0
* Mon Dec 15 2025 Vonng <rh@vonng.com> - 2.24.0-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.24.0
* Fri Oct 31 2025 Vonng <rh@vonng.com> - 2.23.1-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.23.1
* Fri Oct 31 2025 Vonng <rh@vonng.com> - 2.23.0-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.23.0
* Sat Oct 25 2025 Vonng <rh@vonng.com> - 2.22.1-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.22.1
* Thu Sep 04 2025 Vonng <rh@vonng.com> - 2.22.0-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.22.0
* Wed Jul 23 2025 Vonng <rh@vonng.com> - 2.21.1-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.21.1
* Tue Jun 24 2025 Vonng <rh@vonng.com> - 2.20.3-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.20.3
* Fri May 23 2025 Vonng <rh@vonng.com> - 2.20.0-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.20.0
* Wed May 07 2025 Vonng <rh@vonng.com> - 2.19.3-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.19.3
* Sat Apr 05 2025 Vonng <rh@vonng.com> - 2.19.1-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.19.1
* Thu Mar 20 2025 Vonng <rh@vonng.com> - 2.19.0-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.19.0
* Fri Feb 21 2025 Vonng <rh@vonng.com> - 2.18.2-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.18.2
* Tue Feb 11 2025 Vonng <rh@vonng.com> - 2.18.1-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.18.1
* Sun Feb 09 2025 Vonng <rh@vonng.com> - 2.18.0-1PIGSTY
- https://github.com/timescale/timescaledb/releases/tag/2.18.0
* Mon Dec 16 2024 Vonng <rh@vonng.com> - 2.17.2-1PIGSTY
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
