%global component cron
%global kernel_evr 19.0.1-2PGSTY%{?dist}
%define _build_id_links none
%global __provides_exclude_from ^/usr/mimus-19/lib/.*\.so.*$
%global __requires_exclude ^(libpq|pg_documentdb[a-z_]*|libpgtypes|libecpg(_compat)?)\.so.*$

Name:           mimus-19-%{component}
Version:        1.6.8
Release:        2PGSTY%{?dist}
Summary:        Job scheduling with pg_cron for Mimus 19
License:        PostgreSQL
URL:            https://github.com/citusdata/pg_cron
Source0:        mimus-pg_cron-1.6.8.tar.gz
Source90:       mimus-extension.sh
Source91:       mimus-19.sources.lock
ExclusiveArch:  x86_64 aarch64
BuildRequires:  mimus-19-devel%{?_isa} = %{kernel_evr}
BuildRequires:  gcc make clang llvm-devel pkgconf-pkg-config
Requires:       mimus-19%{?_isa} = %{kernel_evr}

%description
Job scheduling with pg_cron, built for the Mimus PostgreSQL 19 server ABI.

%prep
%setup -q -c -T -n %{name}-%{version}
cp -p %{SOURCE90} mimus-extension.sh
bash mimus-extension.sh prepare %{component} %{_sourcedir}

%build
%set_build_flags
MIMUS_JOBS=%{_smp_build_ncpus} bash mimus-extension.sh build %{component} %{_sourcedir}

%install
bash mimus-extension.sh install %{component} %{_sourcedir} %{buildroot}
test -s "%{buildroot}$(/usr/mimus-19/bin/pg_config --pkglibdir)/pg_cron.so"

%files
/usr/mimus-19

%changelog
* Fri Dec 11 2026 Ruohang Feng <rh@vonng.com> - 1.6.8-2PGSTY
- Rebuild against the Mimus 19.0.1-2PGSTY SDK.

* Sun Dec 06 2026 Ruohang Feng <rh@vonng.com> - 1.6.8-1PGSTY
- Build cron from pinned sources against the Mimus SDK.
