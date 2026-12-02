%global pname pgelog
%global sname pgelog
%global pginstdir /usr/pgsql-%{pgmajorversion}

Name:		%{sname}_%{pgmajorversion}
Version:	1.0.2
%if 0%{?pgmajorversion} == 19
Release:	2PGSTY%{?dist}
%else
Release:	1PGSTY%{?dist}
%endif
Summary:	Extended PostgreSQL logging via pseudo-autonomous transactions
License:	PostgreSQL
URL:		https://github.com/anfiau/pgelog
Source0:	%{sname}-%{version}.tar.gz
BuildArch:	noarch
#           official source tarball mirrored from the upstream GitHub tag archive
#           Supported: PostgreSQL 11+

BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
Requires:	postgresql%{pgmajorversion}-server postgresql%{pgmajorversion}-contrib pg_variables_%{pgmajorversion}

%description
pgelog is a PostgreSQL extension for extended logging through
pseudo-autonomous transactions using dblink into a log table.

%prep
%{__rm} -rf %{_builddir}/%{sname}-%{version}
mkdir -p %{_builddir}/%{sname}-%{version}
tar -C %{_builddir}/%{sname}-%{version} --strip-components=1 -xzf %{SOURCE0}

%build
# Pure SQL extension, nothing to compile.

%install
%{__rm} -rf %{buildroot}
cd %{_builddir}/%{sname}-%{version}
%{__mkdir_p} %{buildroot}%{pginstdir}/share/extension
%{__mkdir_p} %{buildroot}%{_docdir}/%{name}
%{__mkdir_p} %{buildroot}%{_licensedir}/%{name}
PATH=%{pginstdir}/bin:$PATH %{__make} PG_CONFIG=%{pginstdir}/bin/pg_config install DESTDIR=%{buildroot}
install -m 644 README.md %{buildroot}%{_docdir}/%{name}/
install -m 644 LICENSE %{buildroot}%{_licensedir}/%{name}/

%files
%license %{_licensedir}/%{name}/LICENSE
%doc %{_docdir}/%{name}/README.md
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}*sql

%changelog
* Sat Nov 28 2026 Ruohang Feng <rh@vonng.com> - 1.0.2-2PGSTY
- Rebuild the PG19 package with pg_variables available on EL9 and EL10.

* Sun Apr 05 2026 Vonng <rh@vonng.com> - 1.0.2-1PIGSTY
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
