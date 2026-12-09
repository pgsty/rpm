%global pname ash
%global sname pg_ash
%global pginstdir /usr/pgsql-%{pgmajorversion}

Name:		%{sname}_%{pgmajorversion}
Version:	2.0
Release:	1PGSTY%{?dist}
Summary:	Active Session History for PostgreSQL with a pure SQL implementation
License:	Apache-2.0
URL:		https://github.com/NikolayS/pg_ash
Source0:	%{sname}-%{version}.tar.gz
#           https://github.com/NikolayS/pg_ash/archive/refs/tags/v%{version}.tar.gz
Source1:        pg_ash-1.4.tar.gz
Source2:        pg_ash-1.5.tar.gz
Patch0:         pg_ash-2.0-extension-scripts.patch
BuildArch:	noarch

BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
Requires:	postgresql%{pgmajorversion}-server pg_cron_%{pgmajorversion}

%description
pg_ash (ash extension) provides Active Session History for PostgreSQL as a pure SQL/PLpgSQL implementation.
It samples pg_stat_activity and stores historical wait data without requiring shared_preload_libraries.

%prep
%setup -q -n %{sname}-%{version}
%patch -P 0 -p1
tar -xOzf %{SOURCE1} pg_ash-1.4/sql/ash-install.sql > sql/ash-install-1.4.sql
tar -xOzf %{SOURCE2} pg_ash-1.5/sql/ash-install.sql > sql/ash-install-1.5.sql

%build
# Pure SQL extension, no compilation required.

%install
sh install-extension.sh %{buildroot}%{pginstdir}/share/extension

%files
%doc README.md RELEASE_NOTES.md
%license LICENSE
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}*sql

%changelog
* Wed Dec 09 2026 Ruohang Feng <rh@vonng.com> - 2.0-1PGSTY
- Update to upstream 2.0.

* Mon Aug 31 2026 Vonng <rh@vonng.com> - 1.5-1PGSTY
- Upgrade to upstream release v1.5
- Package the complete SQL upgrade chain through 1.5
- Let the installer create its ash schema, as required by upstream SQL

* Wed Feb 18 2026 Vonng <rh@vonng.com> - 1.2-1PIGSTY
- https://github.com/NikolayS/pg_ash/releases/tag/v1.2
- Package pg_ash as SQL extension scripts with generated control file
