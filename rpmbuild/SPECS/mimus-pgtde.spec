%global component pgtde
%global kernel_evr 19.0.2-10PGSTY%{?dist}
%define _build_id_links none
%global __provides_exclude_from ^/usr/mimus-19/lib/.*\.so.*$
%global __requires_exclude ^(libpq|pg_documentdb[a-z_]*|libpgtypes|libecpg(_compat)?)\.so.*$

Name:           mimus-19-%{component}
Version:        2.3.0
Release:        10PGSTY%{?dist}
Summary:        Transparent data encryption and TDE-aware tools for Mimus 19
License:        PostgreSQL AND (Apache-2.0 OR BSD-3-Clause)
URL:            https://github.com/percona/pg_tde
Source0:        percona-pg_tde19-2.3.0.tar.gz
Source1:        mimus-19.0.1-r7-pg_tde.patch.gz
Source92:       pg-source.py
Source93:       pg-sources.json
BuildRequires:  python3 git-core
Source90:       mimus-extension.sh
Source91:       mimus-19.sources.lock
ExclusiveArch:  x86_64 aarch64
BuildRequires:  mimus-19-devel%{?_isa} = %{kernel_evr}
BuildRequires:  gcc make clang llvm-devel pkgconf-pkg-config
BuildRequires:  meson ninja-build cmake gcc-c++ openssl-devel libcurl-devel zlib-devel libzstd-devel lz4-devel
Requires:       mimus-19%{?_isa} = %{kernel_evr}

%description
Transparent data encryption and TDE-aware tools, built for the Mimus PostgreSQL 19 server ABI.

%prep
%setup -q -c -T -n %{name}-%{version}
cp -p %{SOURCE90} mimus-extension.sh
bash mimus-extension.sh prepare %{component} %{_sourcedir}

%build
%set_build_flags
MIMUS_JOBS=%{_smp_build_ncpus} bash mimus-extension.sh build %{component} %{_sourcedir}

%install
bash mimus-extension.sh install %{component} %{_sourcedir} %{buildroot}
test -s "%{buildroot}$(/usr/mimus-19/bin/pg_config --pkglibdir)/pg_tde.so"

%files
/usr/mimus-19

%changelog
* Mon Dec 14 2026 Ruohang Feng <rh@vonng.com> - 2.3.0-10PGSTY
- Rebuild against the Mimus 19.0.2-10PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 2.3.0-7PGSTY
- Rebuild against the released Mimus 19.0.1-7PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 2.3.0-6PGSTY
- Replay the r7 pg_tde upgrade fix on the shared Percona sources.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 2.3.0-5PGSTY
- Rebuild the r6 release set with the matching 19.0.1-5PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 2.3.0-4PGSTY
- Build the r6 component against the matching Mimus 19.0.1-4PGSTY SDK.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 2.3.0-3PGSTY
- Rebuild against the Mimus 19.0.1-3PGSTY SDK.

* Fri Dec 11 2026 Ruohang Feng <rh@vonng.com> - 2.3.0-2PGSTY
- Rebuild against the Mimus 19.0.1-2PGSTY SDK.

* Sun Dec 06 2026 Ruohang Feng <rh@vonng.com> - 2.3.0-1PGSTY
- Build pgtde from pinned sources against the Mimus SDK.
