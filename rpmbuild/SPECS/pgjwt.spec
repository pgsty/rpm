%global pname pgjwt
%global sname pgjwt
%global pginstdir /usr/pgsql-%{pgmajorversion}

Name:		%{sname}_%{pgmajorversion}
Version:	0.2.0
Release:	2PGSTY%{?dist}
Summary:	PostgreSQL implementation of JSON Web Tokens
License:	MIT
URL:		https://github.com/michelp/pgjwt
Source0:	pgjwt-%{version}.tar.gz
BuildArch:	noarch
BuildRequires:	postgresql%{pgmajorversion}-devel
Requires:	postgresql%{pgmajorversion}-server
Requires:	postgresql%{pgmajorversion}-contrib

%description
PostgreSQL implementation of JSON Web Tokens, pure SQL

%prep
%setup -q -n %{sname}-%{version}

%build
PATH=%{pginstdir}/bin:$PATH make

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH make install DESTDIR=%{buildroot}

%files
%license LICENSE
%doc README.md
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}*sql

%changelog
* Thu Dec 03 2026 Ruohang Feng <rh@vonng.com> - 0.2.0-2PGSTY
- Require the PostgreSQL contrib package that supplies pgcrypto.
- Package the upstream license.

* Mon Sep 18 2023 Vonng <rh@vonng.com> - 0.2.0
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
