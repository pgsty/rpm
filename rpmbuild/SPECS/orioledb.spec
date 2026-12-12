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

Name:		%{sname}-%{pgmajorversion}-core
Version:	1.10.3
Release:	3PGSTY%{?dist}
Summary:        PostgreSQL %{upstream_pgver} with OrioleDB patchset %{orioledb_patchset}
License:	PostgreSQL
URL:		https://github.com/orioledb/orioledb
Source0:        postgresql-%{upstream_pgver}.tar.gz
Source1:        postgresql-%{upstream_pgver}-orioledb-%{pgmajorversion}_%{orioledb_patchset}.patch.gz
Patch0:		oriolepg-postgresql-branding.patch

BuildRequires:  glibc-devel, bison >= 2.3, flex >= 2.5.35, gettext >= 0.10.35, chrpath
BuildRequires:  gcc-c++, readline-devel, zlib-devel >= 1.0.4
BuildRequires:  clang-devel >= 19.0, llvm-devel >= 19.0
BuildRequires:  libselinux-devel >= 2.0.93, libxml2-devel, libxslt-devel, libuuid-devel
BuildRequires:  lz4-devel, libzstd-devel, libicu-devel, openldap-devel, pam-devel, python3-devel, tcl-devel
BuildRequires:  systemtap-sdt-devel, openssl-devel, systemd, systemd-devel, libcurl-devel
%if 0%{?rhel} >= 10
BuildRequires:  perl, perl-ExtUtils-Embed, perl-FindBin, perl-interpreter
%elif 0%{?rhel} == 9
BuildRequires:  perl, perl-ExtUtils-Embed, perl-FindBin
%else
BuildRequires:  perl-interpreter < 4:5.30
%endif
Requires:       tzdata
Requires(pre):  shadow-utils

Source90:       pg-source.py
Source91:       pg-sources.json
Source92:       split-sdk.sh
BuildRequires:  git-core python3
Conflicts:      orioledb-%{pgmajorversion} < %{version}-%{release}

%description
Private PostgreSQL kernel for orioledb-%{pgmajorversion}. External modules use the matching SDK.

%package -n orioledb-%{pgmajorversion}-devel
Summary:        Server headers, static libraries and PGXS for orioledb-%{pgmajorversion}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       openssl-devel systemtap-sdt-devel
Conflicts:      orioledb-%{pgmajorversion} < %{version}-%{release}

%description -n orioledb-%{pgmajorversion}-devel
Development files for external modules targeting orioledb-%{pgmajorversion}.

%prep
%setup -q -T -c -n %{name}-%{version}
python3 %{SOURCE90} orioledb-%{pgmajorversion} %{_sourcedir} .
%patch -P 0 -p1

%build
%set_build_flags
CFLAGS="${CFLAGS:-%optflags}"
CFLAGS=`echo $CFLAGS|xargs -n 1|grep -v ffast-math|xargs -n 100`
LDFLAGS="$LDFLAGS -Wl,--as-needed"; export LDFLAGS
export CFLAGS

ORIOLEDB_VERSION=%{version} ./configure --enable-rpath \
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
--with-llvm \
--with-python \
--with-tcl \
--with-openssl \
--with-pam \
--with-ldap \
--with-selinux \
--with-systemd \
--with-includes=/usr/include \
--enable-nls \
--enable-dtrace

# Source tarball build has no git metadata, export the pinned patchset through PGXS.
sed -ri 's|^ORIOLEDB_PATCHSET_VERSION =.*|ORIOLEDB_PATCHSET_VERSION = %{orioledb_patchset}|' src/Makefile.global

cd src/backend
MAKELEVEL=0 %{__make} submake-generated-headers
cd ../..
MAKELEVEL=0 %{__make} %{?_smp_mflags} world-bin

%install
export QA_RPATHS=0x0003
mkdir -p .parts/{runtime,sdk} %{buildroot}
%{__make} DESTDIR="$PWD/.parts/runtime" %{?_smp_mflags} install-world-bin
for library in .parts/runtime%{pgbaseinstdir}/lib/postgresql/*plpython3*.so; do
  [ -e "$library" ] || continue
  chrpath -d "$library"
done
bash %{SOURCE92} .parts/runtime .parts/sdk %{pgbaseinstdir}
for part in runtime sdk; do
    cp -a .parts/$part/. %{buildroot}/
    (cd .parts/$part && find usr ! -type d -printf '/%%p\n' | LC_ALL=C sort) > "$part.files"
done
(cd %{buildroot} && find .%{pgbaseinstdir} -type d -printf '%%p\n' | sed 's|^\.|%%dir |' | LC_ALL=C sort) >> runtime.files

%check
test -x %{buildroot}%{pgbaseinstdir}/bin/postgres
test -s %{buildroot}%{pgbaseinstdir}/lib/postgresql/pgxs/src/makefiles/pgxs.mk

%files -f runtime.files
%doc README*
%license COPYRIGHT

%files -n orioledb-%{pgmajorversion}-devel -f sdk.files

%pre
getent group postgres >/dev/null 2>&1 || groupadd -g 26 -r postgres >/dev/null 2>&1 || groupadd -r postgres >/dev/null 2>&1 || :
getent passwd postgres >/dev/null 2>&1 || useradd -M -g postgres -r -d /var/lib/pgsql -s /bin/bash -c "PostgreSQL Server" -u 26 postgres >/dev/null 2>&1 || useradd -M -g postgres -r -d /var/lib/pgsql -s /bin/bash -c "PostgreSQL Server" postgres >/dev/null 2>&1 || :

%changelog
* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 1.10.3-3PGSTY
- Build the kernel and SDK from a verified PostgreSQL delta.

* Mon Dec 07 2026 Ruohang Feng <rh@vonng.com> - 1.10.3-2PGSTY
- Identify the kernel once in the PostgreSQL version banner.

* Mon Nov 09 2026 Vonng <rh@vonng.com> - 1.10.3-1PGSTY
- Update to OrioleDB 1.10.3, fixing skipped ON CONFLICT updates after foreign key locks.
- Retain SQL version 1.10 and PostgreSQL 18/17/16 patchsets 4/23/50.

* Sat Nov 07 2026 Vonng <rh@vonng.com> - 1.10.2-1PGSTY
- Update to OrioleDB 1.10.2 with the corrected runtime version string.
- Retain SQL version 1.10 and PostgreSQL 18/17/16 patchsets 4/23/50.

* Tue Nov 03 2026 Vonng <rh@vonng.com> - 1.10.1-1PGSTY
- Update to the numbered OrioleDB 1.10.1 release; SQL version remains 1.10.
- Bundle PostgreSQL 18/17/16 patchsets 4/23/50 with full contrib, LLVM, and debug payload.
- Include the upstream patent grant alongside both license texts.

* Tue Oct 06 2026 Ruohang Feng <rh@vonng.com> - 1.10~beta19-1PGSTY
- Update to OrioleDB beta19 and PostgreSQL 16/17/18 patchsets 49/22/3
- Bundle extension SQL version 1.10 and retain LLVM and debug packages

* Tue Sep 08 2026 Ruohang Feng <rh@vonng.com> - 1.9~beta17-1PGSTY
- Update to OrioleDB beta17 with PostgreSQL 16.15, 17.11, and 18.6 patchsets
- Preserve package build flags and enable LLVM for the bundled kernel

* Thu Aug 13 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 1.8~beta16-1PGSTY
- Encode beta16 in Version and normalize Release

* Mon Jul 06 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 1.8-beta16PIGSTY
- Merge the OriolePG kernel and OrioleDB extension into bundled orioledb packages
- Rename package output to orioledb-PGMAJOR

* Fri Jun 19 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 1.8-beta16PIGSTY
- Update to upstream beta16
- Require matching OriolePG beta16 patchsets for PG16/PG17/PG18

* Thu Apr 16 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 1.7-0.beta15PIGSTY
- Update to upstream beta15
- Require OriolePG 17.18 built from the PostgreSQL 17.7-based OrioleDB patchset

* Thu Feb 26 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 1.6-0.beta14PIGSTY
* Thu Jul 24 2025 Ruohang Feng (Vonng) <rh@vonng.com> - 1.5-0.beta12PIGSTY
* Tue May 27 2025 Ruohang Feng (Vonng) <rh@vonng.com> - 1.4-0.beta11PIGSTY
* Sat Apr 05 2025 Ruohang Feng (Vonng) <rh@vonng.com> - 1.4-0.beta10PIGSTY
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
