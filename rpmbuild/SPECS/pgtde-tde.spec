%global sname pgtde
%{!?pgmajorversion:%global pgmajorversion 18}
%global perconarelease 1
%if 0%{?pgmajorversion} == 19
%global pgversion 19.0
%global pgtdeversion 2.3.0
%else
%if 0%{?pgmajorversion} != 18
%{error:pgtde supports pgmajorversion 18 or 19}
%endif
%global pgversion 18.7
%global pgtdeversion 2.2.2
%if 0%{?rhel} == 8
%global pgversion 18.6
%endif
%endif
%if 0%{?rhel} == 8 && 0%{?pgmajorversion} == 18
%global pkgrevision 4
%else
%global pkgrevision 5
%endif
%global pgbaseinstdir /usr/pgtde-%{pgmajorversion}
%if 0%{?rhel} == 9
%global _find_debuginfo_dwz_opts %{nil}
%endif

%define _build_id_links none

# Private PostgreSQL ABI under a flavor prefix, not a system libpq provider.
%global __provides_exclude_from ^%{pgbaseinstdir}/lib/.*\\.so.*$
%global __requires_exclude ^(libecpg(_compat)?|libpgtypes|libpq|libpqwalreceiver)\\.so.*$

Name:           pgtde-%{pgmajorversion}
Version:        %{pgversion}
Release:        %{pkgrevision}PGSTY%{?dist}
Summary:        Transparent data encryption for Percona PostgreSQL
License:        PostgreSQL AND (Apache-2.0 OR BSD-3-Clause)
URL:            https://www.percona.com/postgresql/software/postgresql-distribution
BuildRequires:  pgtde-%{pgmajorversion}-devel%{?_isa} = %{version}-%{release}
Requires:       pgtde-%{pgmajorversion}-core%{?_isa} = %{version}-%{release}
ExclusiveArch:  aarch64 x86_64
Source90:       pg-source.py
Source91:       pg-sources.json
BuildRequires:  python3 git-core
Source0:        percona-pg_tde%{pgmajorversion}-%{pgtdeversion}.tar.gz
Patch0:         pgtde-wal-state.patch
Patch1:         pgtde-backup.patch
Patch2:         pgtde-upgrade-backend.patch
BuildRequires:  gcc gcc-c++ make cmake ninja-build meson pkgconf-pkg-config chrpath
BuildRequires:  libcurl-devel openssl-devel zlib-devel libzstd-devel lz4-devel json-c-devel

%description
Percona PostgreSQL with pg_tde and TDE-aware client tools. The runtime and
this component together provide the original private prefix.

%prep
%setup -c -T -q -n %{name}-%{version}
python3 %{SOURCE90} pgtde-%{pgmajorversion}-tde %{_sourcedir} .pg_tde-src
patch -d .pg_tde-src -p1 --fuzz=0 < %{PATCH0}
patch -d .pg_tde-src/fetools/pg%{pgmajorversion} -p1 --fuzz=0 --no-backup-if-mismatch < %{PATCH1}
%patch -P 2 -p1

%build
%set_build_flags
meson setup .pgtde-build .pg_tde-src --buildtype=plain -Dpg_config=%{pgbaseinstdir}/bin/pg_config
meson compile -C .pgtde-build -j %{_smp_build_ncpus}

%install
export QA_RPATHS=0x0003
DESTDIR=%{buildroot} meson install -C .pgtde-build
%{__install} -D -m 0644 .pg_tde-src/ci_scripts/perl/PostgreSQL/Test/TdeCluster.pm \
  %{buildroot}%{pgbaseinstdir}/lib/postgresql/pgxs/src/test/perl/PostgreSQL/Test/TdeCluster.pm
%{__install} -D -m 0644 .pg_tde-src/COPYRIGHT \
  %{buildroot}%{_licensedir}/%{name}/pg_tde-COPYRIGHT
for license_file in LICENSE LICENSE.APACHE LICENSE.BSD; do
  %{__install} -D -m 0644 ".pg_tde-src/subprojects/libkmip/${license_file}" \
    "%{buildroot}%{_licensedir}/%{name}/libkmip-${license_file}"
done
for mapping in \
  pg_tde_basebackup:pg_basebackup \
  pg_tde_checksums:pg_checksums \
  pg_tde_resetwal:pg_resetwal \
  pg_tde_rewind:pg_rewind \
  pg_tde_waldump:pg_waldump \
  pg_tde_upgrade:pg_upgrade; do
  source_name=${mapping%%:*}
  target_name=${mapping##*:}
  test -x "%{buildroot}%{pgbaseinstdir}/bin/${source_name}"
  %{__mv} \
    "%{buildroot}%{pgbaseinstdir}/bin/${source_name}" \
    "%{buildroot}%{pgbaseinstdir}/bin/${target_name}"
  ln -s "${target_name}" "%{buildroot}%{pgbaseinstdir}/bin/${source_name}"
done


%check
test -f %{buildroot}%{pgbaseinstdir}/lib/postgresql/pg_tde.so
test -f %{buildroot}%{pgbaseinstdir}/share/postgresql/extension/pg_tde.control
test -x %{pgbaseinstdir}/bin/pg_upgrade-core
for mapping in \
  pg_tde_basebackup:pg_basebackup \
  pg_tde_checksums:pg_checksums \
  pg_tde_resetwal:pg_resetwal \
  pg_tde_rewind:pg_rewind \
  pg_tde_waldump:pg_waldump \
  pg_tde_upgrade:pg_upgrade; do
  source_name=${mapping%%:*}
  target_name=${mapping##*:}
  test -x "%{buildroot}%{pgbaseinstdir}/bin/${target_name}"
  test "$(readlink "%{buildroot}%{pgbaseinstdir}/bin/${source_name}")" = "${target_name}"
done

%files
%{pgbaseinstdir}
%license %{_licensedir}/%{name}/*

%changelog
* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - %{version}-%{release}
- Build pg_tde and all six CLI tools against the installed Percona SDK.
