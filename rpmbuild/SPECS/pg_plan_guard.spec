%global sname pg_plan_guard
%global pginstdir /usr/pgsql-%{pgmajorversion}

%if 0%{?pgmajorversion} != 19
%{error:pg_plan_guard 1.2.0 requires PostgreSQL 19 in PGSTY builds}
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        1.2.0
Release:        1PGSTY%{?dist}
Summary:        Track drift from approved PostgreSQL query plans
License:        Apache-2.0
URL:            https://github.com/Manuelreyesbravo/pg_plan_guard
Source0:        %{sname}-%{version}.tar.gz
# https://github.com/Manuelreyesbravo/pg_plan_guard/archive/refs/tags/v1.2.0.tar.gz
BuildArch:      noarch

BuildRequires:  postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:  make
Requires:       postgresql%{pgmajorversion}-server
Requires:       postgresql%{pgmajorversion}-contrib
Suggests:       pg_living_assertions_%{pgmajorversion} >= 0.5.6

%description
pg_plan_guard captures and verifies query plan baselines using the
PostgreSQL 19 pg_plan_advice module. It records changes in a drift log.

%prep
%setup -q -n %{sname}-%{version}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} all

%install
PATH=%{pginstdir}/bin:$PATH %{__make} install DESTDIR=%{buildroot}

%files
%license LICENSE NOTICE
%doc README.md
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}--*.sql

%changelog
* Mon Dec 07 2026 Ruohang Feng <rh@vonng.com> - 1.2.0-1PGSTY
- Update to upstream 1.2.0.

* Sat Nov 28 2026 Ruohang Feng <rh@vonng.com> - 1.1.12-1PGSTY
- Package the SQL extension and require the PGDG contrib module for plan capture.
