%global component postgis
%global kernel_evr 19.0.1-1PGSTY%{?dist}
%define _build_id_links none
%global __provides_exclude_from ^/usr/mimus-19/lib/.*\.so.*$
%global __requires_exclude ^(libpq|pg_documentdb[a-z_]*|libpgtypes|libecpg(_compat)?)\.so.*$

Name:           mimus-19-%{component}
Version:        3.7.0
Release:        1PGSTY%{?dist}
Summary:        PostGIS geometry and topology for Mimus 19
License:        GPL-2.0-or-later
URL:            https://postgis.net
Source0:        postgis-3.7.0.tar.gz
Source90:       mimus-extension.sh
Source91:       mimus-19.sources.lock
ExclusiveArch:  x86_64 aarch64
BuildRequires:  mimus-19-devel%{?_isa} = %{kernel_evr}
BuildRequires:  gcc make clang llvm-devel pkgconf-pkg-config
BuildRequires:  gcc-c++ gmp-devel geos-devel proj-devel json-c-devel libxml2-devel protobuf-c-devel protobuf-c-compiler
Requires:       mimus-19%{?_isa} = %{kernel_evr}

%description
PostGIS geometry and topology, built for the Mimus PostgreSQL 19 server ABI.

%prep
%setup -q -c -T -n %{name}-%{version}
cp -p %{SOURCE90} mimus-extension.sh
bash mimus-extension.sh prepare %{component} %{_sourcedir}

%build
%set_build_flags
MIMUS_JOBS=%{_smp_build_ncpus} bash mimus-extension.sh build %{component} %{_sourcedir}

%install
bash mimus-extension.sh install %{component} %{_sourcedir} %{buildroot}
test -s "%{buildroot}$(/usr/mimus-19/bin/pg_config --pkglibdir)/postgis-3.so"

%files
/usr/mimus-19

%changelog
* Sun Dec 06 2026 Ruohang Feng <rh@vonng.com> - 3.7.0-1PGSTY
- Build postgis from pinned sources against the Mimus SDK.
