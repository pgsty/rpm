%global component pg-stat-monitor
%global kernel_evr 19.0.2-10PGSTY%{?dist}
%define _build_id_links none
%global __provides_exclude_from ^/usr/mimus-19/lib/.*\.so.*$
%global __requires_exclude ^(libpq|pg_documentdb[a-z_]*|libpgtypes|libecpg(_compat)?)\.so.*$

Name:           mimus-19-%{component}
Version:        2.4.1
Release:        10PGSTY%{?dist}
Summary:        Query statistics from pg_stat_monitor for Mimus 19
License:        PostgreSQL
URL:            https://github.com/percona/pg_stat_monitor
Source0:        pg_stat_monitor-2.4.1.tar.gz
Source90:       mimus-extension.sh
Source91:       mimus-19.sources.lock
ExclusiveArch:  x86_64 aarch64
BuildRequires:  mimus-19-devel%{?_isa} = %{kernel_evr}
BuildRequires:  gcc make clang llvm-devel pkgconf-pkg-config
Requires:       mimus-19%{?_isa} = %{kernel_evr}

%description
Query statistics from pg_stat_monitor, built for the Mimus PostgreSQL 19 server ABI.

%prep
%setup -q -c -T -n %{name}-%{version}
cp -p %{SOURCE90} mimus-extension.sh
bash mimus-extension.sh prepare %{component} %{_sourcedir}

%build
%set_build_flags
MIMUS_JOBS=%{_smp_build_ncpus} bash mimus-extension.sh build %{component} %{_sourcedir}

%install
bash mimus-extension.sh install %{component} %{_sourcedir} %{buildroot}
test -s "%{buildroot}$(/usr/mimus-19/bin/pg_config --pkglibdir)/pg_stat_monitor.so"

%files
/usr/mimus-19

%changelog
* Mon Dec 14 2026 Ruohang Feng <rh@vonng.com> - 2.4.1-10PGSTY
- Rebuild against the Mimus 19.0.2-10PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 2.4.1-7PGSTY
- Rebuild against the released Mimus 19.0.1-7PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 2.4.1-6PGSTY
- Rebuild against the Mimus 19.0.1-6PGSTY SDK for r7.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 2.4.1-5PGSTY
- Rebuild the r6 release set with the matching 19.0.1-5PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 2.4.1-4PGSTY
- Build the r6 component against the matching Mimus 19.0.1-4PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 2.4.1-3PGSTY
- Rebuild against the Mimus 19.0.1-3PGSTY SDK.

* Fri Dec 11 2026 Ruohang Feng <rh@vonng.com> - 2.4.1-2PGSTY
- Rebuild against the Mimus 19.0.1-2PGSTY SDK.

* Sun Dec 06 2026 Ruohang Feng <rh@vonng.com> - 2.4.1-1PGSTY
- Build pg-stat-monitor from pinned sources against the Mimus SDK.
