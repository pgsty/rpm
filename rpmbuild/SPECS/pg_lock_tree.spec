%global sname pg_lock_tree
%global pginstdir /usr/pgsql-%{pgmajorversion}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:pg_lock_tree is packaged for PostgreSQL 15 through 19}
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        1.5.2
Release:        1PGSTY%{?dist}
Summary:        PostgreSQL lock wait trees and blocker history
License:        PostgreSQL
URL:            https://github.com/apjapj/pg_lock_tree
Source0:        %{sname}-%{version}.tar.gz
# https://github.com/apjapj/pg_lock_tree/archive/refs/tags/v1.5.2.tar.gz
# SHA256: 1dddac6401634c1e273a0e7e6cf0f54eaa6bda4103d66a7ddf9f58db823faf86
BuildArch:      noarch
Requires:       postgresql%{pgmajorversion}-server

%description
pg_lock_tree displays lock waits and root blockers as trees. Its SQL
functions can also sample blocking history and generate alerts when called
by an external scheduler.

%prep
%setup -q -n %{sname}-%{version}

%install
# Include all upstream install and update paths, including empty updates.
install -d %{buildroot}%{pginstdir}/share/extension
install -m 0644 %{sname}.control %{sname}--*.sql %{buildroot}%{pginstdir}/share/extension/

%files
%license LICENSE
%doc README.md INSTALL.md
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}--*.sql

%changelog
* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 1.5.2-1PGSTY
- Package pg_lock_tree for PostgreSQL 15 through 19.
