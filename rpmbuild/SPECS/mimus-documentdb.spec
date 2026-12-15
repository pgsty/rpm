%global component documentdb
%global kernel_evr 19.0.2-10PGSTY%{?dist}
%define _build_id_links none
%global __provides_exclude_from ^/usr/mimus-19/lib/.*\.so.*$
%global __requires_exclude ^(libpq|pg_documentdb[a-z_]*|libpgtypes|libecpg(_compat)?)\.so.*$

Name:           mimus-19-%{component}
Version:        1.2
Release:        10PGSTY%{?dist}
Summary:        Single-node DocumentDB engine and extended RUM for Mimus 19
License:        MIT AND BSD-3-Clause AND Apache-2.0
URL:            https://github.com/documentdb/documentdb
Source0:        documentdb-1.2-0.tar.gz
Source1:        intelrdfpmath-applied-2.0u3-1.tar.gz
Source2:        mongo-c-driver-1.28.0.tar.gz
Source3:        ext-documentdb-001-extension-config-dump.patch
Source90:       mimus-extension.sh
Source91:       mimus-19.sources.lock
ExclusiveArch:  x86_64 aarch64
BuildRequires:  mimus-19-devel%{?_isa} = %{kernel_evr}
BuildRequires:  gcc make clang llvm-devel pkgconf-pkg-config
BuildRequires:  gcc-c++ cmake libicu-devel openssl-devel krb5-devel pcre2-devel
Requires:       mimus-19%{?_isa} = %{kernel_evr}
Requires:       mimus-19-contrib%{?_isa}
Requires:       mimus-19-cron%{?_isa}
Requires:       mimus-19-vector%{?_isa}
Requires:       mimus-19-postgis%{?_isa}

%description
Single-node DocumentDB engine and extended RUM, built for the Mimus PostgreSQL 19 server ABI.

%prep
%setup -q -c -T -n %{name}-%{version}
cp -p %{SOURCE90} mimus-extension.sh
bash mimus-extension.sh prepare %{component} %{_sourcedir}

%build
%set_build_flags
MIMUS_JOBS=%{_smp_build_ncpus} bash mimus-extension.sh build %{component} %{_sourcedir}

%install
bash mimus-extension.sh install %{component} %{_sourcedir} %{buildroot}
test -s "%{buildroot}$(/usr/mimus-19/bin/pg_config --pkglibdir)/pg_documentdb.so"

%files
/usr/mimus-19

%changelog
* Mon Dec 14 2026 Ruohang Feng <rh@vonng.com> - 1.2-10PGSTY
- Rebuild against the Mimus 19.0.2-10PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 1.2-7PGSTY
- Rebuild against the released Mimus 19.0.1-7PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 1.2-6PGSTY
- Rebuild against the Mimus 19.0.1-6PGSTY SDK for r7.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 1.2-5PGSTY
- Install the driver, libbson and jsonsl notices with DocumentDB.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 1.2-4PGSTY
- Build the r6 component against the matching Mimus 19.0.1-4PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 1.2-3PGSTY
- Rebuild against the Mimus 19.0.1-3PGSTY SDK.

* Fri Dec 11 2026 Ruohang Feng <rh@vonng.com> - 1.2-2PGSTY
- Rebuild against the Mimus 19.0.1-2PGSTY SDK.

* Sun Dec 06 2026 Ruohang Feng <rh@vonng.com> - 1.2-1PGSTY
- Build documentdb from pinned sources against the Mimus SDK.
