%global sname orioledb
%define _build_id_links none
%{!?pgmajorversion:%global pgmajorversion 18}
%if 0%{?pgmajorversion} == 18
%global orioledb_patchset 4
%global upstream_pgver 18.6
%else
%if 0%{?pgmajorversion} == 17
%global orioledb_patchset 23
%global upstream_pgver 17.11
%else
%if 0%{?pgmajorversion} == 16
%global orioledb_patchset 50
%global upstream_pgver 16.15
%else
%{error:orioledb packaging supports PostgreSQL 16, 17, and 18 only}
%endif
%endif
%endif
%global pgbaseinstdir	/usr/oriole-%{pgmajorversion}
%global srcdir postgres-patches%{pgmajorversion}_%{orioledb_patchset}
# Private PostgreSQL ABI under a fork prefix, not a system libpq provider.
%global __provides_exclude_from ^%{pgbaseinstdir}/lib/.*\\.so.*$
%global __requires_exclude ^(libecpg(_compat)?|libpgtypes|libpq|libpqwalreceiver)\\.so.*$

Name:		%{sname}-%{pgmajorversion}
Version:	1.10.3
Release:	3PGSTY%{?dist}
Summary:        OrioleDB storage engine and matching PostgreSQL runtime
License:        Apache-2.0 AND PostgreSQL
URL:            https://github.com/orioledb/orioledb
Source0:        orioledb-%{version}.tar.gz
Source90:       pg-source.py
Source91:       pg-sources.json
BuildRequires:  python3 git-core
BuildRequires:  %{name}-devel%{?_isa} = %{version}-%{release}
BuildRequires:  gcc make libcurl-devel libzstd-devel openssl-devel
BuildRequires:  clang-devel >= 19.0, llvm-devel >= 19.0
Requires:       %{name}-core%{?_isa} = %{version}-%{release}

%description
OrioleDB engine for PostgreSQL %{upstream_pgver}, patchset %{orioledb_patchset}.

%prep
%setup -q -c -T -n %{name}-%{version}
python3 %{SOURCE90} orioledb-engine %{_sourcedir} .
grep -Fx '%{pgmajorversion}: patches%{pgmajorversion}_%{orioledb_patchset}' .pgtags

%build
%set_build_flags
%{__make} %{?_smp_mflags} USE_PGXS=1 PG_CONFIG=%{pgbaseinstdir}/bin/pg_config

%install
%{__make} USE_PGXS=1 PG_CONFIG=%{pgbaseinstdir}/bin/pg_config DESTDIR=%{buildroot} install

%check
test -s %{buildroot}%{pgbaseinstdir}/lib/postgresql/orioledb.so

%files
%doc README.md
%license LICENSE-APACHE.txt LICENSE-POSTGRESQL.txt PATENTS.txt
%{pgbaseinstdir}

%changelog
* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - %{version}-%{release}
- Build the engine with PGXS from the exact matching SDK.
