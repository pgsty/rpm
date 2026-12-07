%global sname pg_promise_guard
%global pginstdir /usr/pgsql-%{pgmajorversion}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:pg_promise_guard supports PostgreSQL 15-19 in PGSTY builds}
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        0.2.12
Release:        1PGSTY%{?dist}
Summary:        Find PostgreSQL constraints, indexes and triggers that are no longer enforced
License:        Apache-2.0
URL:            https://github.com/Manuelreyesbravo/pg_promise_guard
Source0:        %{sname}-%{version}.tar.gz
# https://github.com/Manuelreyesbravo/pg_promise_guard/archive/refs/tags/v0.2.12.tar.gz
BuildArch:      noarch

BuildRequires:  postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:  make
Requires:       postgresql%{pgmajorversion}-server
Suggests:       pg_living_assertions_%{pgmajorversion} >= 0.5.6

%description
pg_promise_guard reads the PostgreSQL catalogs to find invalid indexes,
unvalidated constraints, disabled triggers and gaps in row-level security.
The optional watch() function records scans with pg_living_assertions.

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
* Mon Dec 07 2026 Ruohang Feng <rh@vonng.com> - 0.2.12-1PGSTY
- Update to upstream 0.2.12.

* Sat Nov 28 2026 Ruohang Feng <rh@vonng.com> - 0.2.11-1PGSTY
- Package pg_promise_guard and its SQL upgrade scripts.
