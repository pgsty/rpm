%global component postgis
%global kernel_evr 19.0.2-10PGSTY%{?dist}
%global geos_package geos315
%global proj_package proj98
%define _build_id_links none
%global __provides_exclude_from ^/usr/mimus-19/lib/.*\.so.*$
%global __requires_exclude ^(libpq|pg_documentdb[a-z_]*|libpgtypes|libecpg(_compat)?)\.so.*$

Name:           mimus-19-%{component}
Version:        3.7.0
Release:        10PGSTY%{?dist}
Summary:        PostGIS geometry and topology for Mimus 19
License:        GPL-2.0-or-later
URL:            https://postgis.net
Source0:        postgis-3.7.0.tar.gz
Source90:       mimus-extension.sh
Source91:       mimus-19.sources.lock
ExclusiveArch:  x86_64 aarch64
BuildRequires:  mimus-19-devel%{?_isa} = %{kernel_evr}
BuildRequires:  gcc make clang llvm-devel pkgconf-pkg-config
BuildRequires:  gcc-c++ gmp-devel json-c-devel libxml2-devel protobuf-c-devel protobuf-c-compiler
BuildRequires:  %{geos_package}-devel >= 3.15.0, %{proj_package}-devel >= 9.8.1
# proj.pc uses these private dependencies when pkg-config resolves its Cflags.
BuildRequires:  pkgconfig(sqlite3) pkgconfig(libtiff-4) pkgconfig(libcurl)
Requires:       mimus-19%{?_isa} = %{kernel_evr}
Requires:       %{geos_package}%{?_isa} >= 3.15.0, %{proj_package}%{?_isa} >= 9.8.1

%description
PostGIS geometry and topology, built for the Mimus PostgreSQL 19 server ABI.

%prep
%setup -q -c -T -n %{name}-%{version}
cp -p %{SOURCE90} mimus-extension.sh
bash mimus-extension.sh prepare %{component} %{_sourcedir}

%build
%set_build_flags
# Match PGDG postgis37_19 even when other libraries with the same SONAMEs coexist.
export PKG_CONFIG_PATH="/usr/%{geos_package}/%{_lib}/pkgconfig:/usr/%{proj_package}/%{_lib}/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}"
export LDFLAGS="$LDFLAGS -Wl,-rpath,/usr/mimus-19/lib:/usr/%{geos_package}/%{_lib}:/usr/%{proj_package}/%{_lib}"
MIMUS_JOBS=%{_smp_build_ncpus} bash mimus-extension.sh build %{component} %{_sourcedir}

%install
bash mimus-extension.sh install %{component} %{_sourcedir} %{buildroot}
test -s "%{buildroot}$(/usr/mimus-19/bin/pg_config --pkglibdir)/postgis-3.so"

%files
/usr/mimus-19

%changelog
* Mon Dec 14 2026 Ruohang Feng <rh@vonng.com> - 3.7.0-10PGSTY
- Rebuild against the Mimus 19.0.2-10PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 3.7.0-7PGSTY
- Rebuild against the released Mimus 19.0.1-7PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 3.7.0-6PGSTY
- Rebuild against the Mimus 19.0.1-6PGSTY SDK for r7.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 3.7.0-5PGSTY
- Rebuild the r6 release set with the matching 19.0.1-5PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 3.7.0-4PGSTY
- Build the r6 component against the matching Mimus 19.0.1-4PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 3.7.0-3PGSTY
- Rebuild against the Mimus 19.0.1-3PGSTY SDK.

* Fri Dec 11 2026 Ruohang Feng <rh@vonng.com> - 3.7.0-2PGSTY
- Rebuild against the Mimus 19.0.1-2PGSTY SDK.
- Build and load the same PGDG GEOS and PROJ libraries as postgis37_19.
- Declare the pkg-config dependencies needed to discover PGDG PROJ.

* Sun Dec 06 2026 Ruohang Feng <rh@vonng.com> - 3.7.0-1PGSTY
- Build postgis from pinned sources against the Mimus SDK.
