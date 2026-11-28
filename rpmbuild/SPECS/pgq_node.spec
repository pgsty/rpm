%global sname pgq_node
%global pginstdir /usr/pgsql-%{pgmajorversion}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:pgq_node supports PostgreSQL 15-19 in PGSTY builds}
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        3.5
Release:        1PGSTY%{?dist}
Summary:        Cascaded queue coordination for PgQ
License:        ISC
URL:            https://github.com/pgq/pgq-node
Source0:        %{sname}-%{version}.tar.gz
# https://github.com/pgq/pgq-node/releases/download/v3.5/pgq_node-3.5.tar.gz
# Upstream added its license file after the 3.5 release.
Patch0:         pgq_node-3.5-license.patch
BuildArch:      noarch

BuildRequires:  postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:  make /usr/bin/python3
Requires:       postgresql%{pgmajorversion}-server
Requires:       pgq_%{pgmajorversion}

%description
pgq_node registers nodes, subscribers and consumers for cascaded PgQ queues
and tracks their watermarks.

%prep
%autosetup -p1 -n %{sname}-%{version}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} all

%install
PATH=%{pginstdir}/bin:$PATH %{__make} install DESTDIR=%{buildroot}

%files
%license LICENSE
%doc README.rst
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}--*.sql
%{pginstdir}/share/contrib/%{sname}.sql
%{pginstdir}/share/contrib/%{sname}.upgrade.sql
%{pginstdir}/share/contrib/newgrants_%{sname}.sql
%{pginstdir}/share/contrib/oldgrants_%{sname}.sql

%changelog
* Sat Nov 28 2026 Ruohang Feng <rh@vonng.com> - 3.5-1PGSTY
- Package the upstream pgq_node extension separately from PgQ.
