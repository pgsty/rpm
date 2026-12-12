%global sname pgtde
%{!?pgmajorversion:%global pgmajorversion 18}
%global perconarelease 1
%if 0%{?pgmajorversion} == 19
%global pgversion 19.0
%else
%if 0%{?pgmajorversion} != 18
%{error:pgtde supports pgmajorversion 18 or 19}
%endif
%global pgversion 18.7
%endif
# EL8 still ships the 18.6 kernel and its original contrib inputs.
%if 0%{?rhel} == 8 && 0%{?pgmajorversion} == 18
%global pgversion 18.6
%global product pgtde-18-el8
%global delta percona-postgresql-18.6-el8.patch.gz
%else
%global product pgtde-%{pgmajorversion}
%global delta percona-postgresql-%{pgversion}.%{perconarelease}.patch.gz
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

Name:           %{sname}-%{pgmajorversion}-core
Version:        %{pgversion}
Release:        %{pkgrevision}PGSTY%{?dist}
Summary:        Percona PostgreSQL kernel with transparent data encryption
License:        PostgreSQL
URL:            https://www.percona.com/postgresql/software/postgresql-distribution
Source0:        postgresql-%{pgversion}.tar.gz
Source1:        %{delta}
Patch0:         pgtde-llvm.patch

ExclusiveArch:  aarch64 x86_64

BuildRequires:  glibc-devel bison flex gettext chrpath gcc gcc-c++ make patch
BuildRequires:  readline-devel zlib-devel libselinux-devel libxml2-devel libxslt-devel
BuildRequires:  libuuid-devel lz4-devel libzstd-devel libicu-devel openldap-devel
BuildRequires:  pam-devel krb5-devel python3-devel tcl-devel systemtap-sdt-devel
BuildRequires:  openssl-devel systemd-devel libcurl-devel liburing-devel json-c-devel
BuildRequires:  perl perl-ExtUtils-Embed
BuildRequires:  llvm-devel >= 19.0, clang-devel >= 19.0
%if 0%{?rhel} == 8
BuildRequires:  gcc-toolset-13-gcc-c++ gcc-toolset-13-gcc-plugin-annobin
%endif
Requires:       tzdata
Requires(pre):  shadow-utils

Source90:       pg-source.py
Source91:       pg-sources.json
Source92:       split-sdk.sh
BuildRequires:  git-core python3
Conflicts:      pgtde-%{pgmajorversion} < %{version}-%{release}

%description
Private PostgreSQL kernel for pgtde-%{pgmajorversion}. External modules use the matching SDK.

%package -n pgtde-%{pgmajorversion}-devel
Summary:        Server headers, static libraries and PGXS for pgtde-%{pgmajorversion}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       openssl-devel systemtap-sdt-devel
Conflicts:      pgtde-%{pgmajorversion} < %{version}-%{release}

%description -n pgtde-%{pgmajorversion}-devel
Development files for external modules targeting pgtde-%{pgmajorversion}.

%package contrib
Summary:        PostgreSQL in-tree modules for pgtde-%{pgmajorversion}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Conflicts:      pgtde-%{pgmajorversion}-contrib < %{version}-%{release}

%description contrib
Contributed modules from the matching Percona Server tree.

%prep
%setup -q -T -c -n %{name}-%{version}
python3 %{SOURCE90} %{product} %{_sourcedir} .
%patch -P 0 -p1
sed -i 's/"PostgreSQL \$PG_VERSION on /"PostgreSQL %{pgversion} (Percona Server for PostgreSQL %{pgversion}.%{perconarelease}) on /' configure configure.ac

%build
%if 0%{?rhel} == 8
source /opt/rh/gcc-toolset-13/enable
export CC=/opt/rh/gcc-toolset-13/root/usr/bin/gcc
export CXX=/opt/rh/gcc-toolset-13/root/usr/bin/g++
%endif
%set_build_flags
%if 0%{?rhel} == 8
# EL8's system annobin spec names the GCC 8 plugin. Use Toolset 13's own plugin.
annobin_plugin="$("$CC" -print-file-name=plugin)/gts-gcc-annobin.so"
test -f "$annobin_plugin"
CFLAGS="${CFLAGS//-specs=\/usr\/lib\/rpm\/redhat\/redhat-annobin-cc1/-fplugin=$annobin_plugin}"
CXXFLAGS="${CXXFLAGS//-specs=\/usr\/lib\/rpm\/redhat\/redhat-annobin-cc1/-fplugin=$annobin_plugin}"
%endif
CFLAGS="${CFLAGS:-%optflags}"
CFLAGS=`echo "$CFLAGS" | xargs -n 1 | grep -v ffast-math | xargs -n 100`
LDFLAGS="${LDFLAGS:-} -Wl,--as-needed"
export CFLAGS CXXFLAGS LDFLAGS

./configure --enable-rpath \
--prefix=%{pgbaseinstdir} \
--includedir=%{pgbaseinstdir}/include \
--mandir=%{pgbaseinstdir}/share/man \
--datadir=%{pgbaseinstdir}/share \
--libdir=%{pgbaseinstdir}/lib \
--docdir=%{pgbaseinstdir}/doc \
--htmldir=%{pgbaseinstdir}/doc/html \
--with-system-tzdata=/usr/share/zoneinfo \
--with-lz4 \
--with-zstd \
--with-uuid=e2fs \
--with-libxml \
--with-libxslt \
--with-icu \
--with-gssapi \
--with-liburing \
--with-llvm \
--with-python \
--with-perl \
--with-tcl \
--with-openssl \
--with-pam \
--with-ldap \
--with-selinux \
--with-systemd \
--with-libcurl \
--with-includes=/usr/include \
--enable-nls \
--enable-dtrace

%if 0%{?rhel} == 8
# PostGIS also passes compiler flags through PG_CPPFLAGS. The GCC annobin
# plugin must stay on native builds but cannot be loaded by Clang for bitcode.
sed -i '/^COMPILE\.c.*\.bc =/s/$(CPPFLAGS)/$(filter-out -fplugin=%%,$(CPPFLAGS))/' src/Makefile.global
%endif

cd src/backend
MAKELEVEL=0 %{__make} submake-generated-headers
cd ../..
MAKELEVEL=0 %{__make} %{?_smp_mflags} world-bin

%install
export QA_RPATHS=0x0003
mkdir -p .parts/{runtime,sdk} %{buildroot}
%{__make} DESTDIR="$PWD/.parts/runtime" %{?_smp_mflags} install
%{__make} -C contrib DESTDIR="$PWD/.parts/contrib" %{?_smp_mflags} install
find .parts/runtime%{pgbaseinstdir}/lib/postgresql .parts/contrib%{pgbaseinstdir}/lib/postgresql \
  -type f -name '*.so' -print0 | xargs -0 -r -n 1 sh -c 'if chrpath -l "$1" >/dev/null 2>&1; then chrpath -d "$1"; fi' sh
bash %{SOURCE92} .parts/runtime .parts/sdk %{pgbaseinstdir}
for part in runtime sdk contrib; do
    cp -a .parts/$part/. %{buildroot}/
    (cd .parts/$part && find usr ! -type d -printf '/%%p\n' | LC_ALL=C sort) > "$part.files"
done
(cd %{buildroot} && find .%{pgbaseinstdir} -type d -printf '%%p\n' | sed 's|^\.|%%dir |' | LC_ALL=C sort) >> runtime.files

%check
test -x %{buildroot}%{pgbaseinstdir}/bin/postgres
test -s %{buildroot}%{pgbaseinstdir}/lib/postgresql/pgxs/src/makefiles/pgxs.mk
test -x %{buildroot}%{pgbaseinstdir}/bin/pg_upgrade-core
test ! -e %{buildroot}%{pgbaseinstdir}/bin/pg_basebackup
test "$(%{buildroot}%{pgbaseinstdir}/bin/pg_config --version)" = "PostgreSQL %{pgversion} - Percona Server for PostgreSQL %{pgversion}.%{perconarelease}"

%files -f runtime.files
%doc README*
%license COPYRIGHT

%files -n pgtde-%{pgmajorversion}-devel -f sdk.files

%files contrib -f contrib.files

%pre
getent group postgres >/dev/null 2>&1 || groupadd -g 26 -r postgres >/dev/null 2>&1 || groupadd -r postgres >/dev/null 2>&1 || :
getent passwd postgres >/dev/null 2>&1 || useradd -M -g postgres -r -d /var/lib/pgsql -s /bin/bash -c "PostgreSQL Server" -u 26 postgres >/dev/null 2>&1 || useradd -M -g postgres -r -d /var/lib/pgsql -s /bin/bash -c "PostgreSQL Server" postgres >/dev/null 2>&1 || :

%changelog
* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 19.0-5PGSTY
- Build the kernel and SDK from a verified PostgreSQL delta.
- Backport PG-2963 for PG18 and PG19 and reject unencrypted streaming of protected WAL.
- Only allow staged pg_tde metadata in the destination of an encrypted backup.
- Use release 4 for the EL8 PostgreSQL 18.6 bundle.

* Fri Dec 11 2026 Ruohang Feng <rh@vonng.com> - 19.0-4PGSTY
- Backport CVE-2026-144604 and CVE-2026-144605 to bundled PostGIS on PG18 and PG19.
- Use release 3 for the EL8 PostgreSQL 18.6 bundle.

* Wed Dec 09 2026 Ruohang Feng <rh@vonng.com> - %{pgversion}-%{pkgrevision}PGSTY
- Build the bundled vector extension from pgvector 1.0.0.

* Mon Dec 07 2026 Ruohang Feng <rh@vonng.com> - %{pgversion}-2PGSTY
- Use the Percona Server release in the PostgreSQL version banner.

* Mon Nov 23 2026 Ruohang Feng <rh@vonng.com> - 19.0-1PGSTY
- Package Percona Server 19.0.1 with pg_tde 2.3.0 and its frontend tools
- Bundle PostGIS 3.7.0 and the standalone address standardizer and TIGER geocoder
- Retain the core executable required by the TDE upgrade frontend
- Preserve compiler-generated DWARF for both server versions on EL9

* Mon Nov 23 2026 Ruohang Feng <rh@vonng.com> - 18.7-1PGSTY
- Update Percona Server to 18.7.1 with pg_tde 2.2.2
- Update pgvector to 0.8.7, wal2json to 2.7, and set_user to 4.3.0

* Tue Oct 06 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 18.6-1PGSTY
- Update bundled pg_stat_monitor to 2.4.0
- Enable LLVM and retain core and extension bitcode in the existing packages
- Link the system LLVM shared library and fix bundled pg_repack version parsing
- Keep the EL8 GCC annobin plugin out of Clang bitcode compilation

* Wed Sep 09 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 18.6-1PGSTY
- Use GCC Toolset 13 for libkmip's C++20 requirements on EL8
- Preserve distribution C++ flags and debug information in the KMIP client
- Use the matching Toolset 13 annobin plugin while retaining hardening flags

* Mon Aug 31 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 18.6-1PGSTY
- Update Percona Server for PostgreSQL to 18.6.1
- Update pg_tde to 2.2.2 and pgvector to 0.8.6
- Refresh the complete bundle from the Percona 18.6 vendor SRPM set

* Wed Jul 22 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 18.4-2PIGSTY
- Move pg_tde into the main kernel package
- Bundle the Percona PostgreSQL 18 key extension set in the contrib package
- Preserve the source table access method when pg_repack rebuilds TDE tables

* Wed Jul 22 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 18.4-1PIGSTY
- Add the Percona PostgreSQL 18.4.2 kernel and pg_tde 2.2.1 under /usr/pgtde-18
- Promote TDE-aware frontend tools to canonical PostgreSQL command names
