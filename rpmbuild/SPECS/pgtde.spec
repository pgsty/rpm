%global sname pgtde
%{!?pgmajorversion:%global pgmajorversion 18}
%global perconarelease 1
%if 0%{?pgmajorversion} == 19
%global pgversion 19.0
%global pgtdeversion 2.3.0
%global postgisversion 3.7.0
%global tigerversion 2025.2
%global pgauditversion 19.0
%global pgstatmonitorversion 2.4.1
%else
%if 0%{?pgmajorversion} != 18
%{error:pgtde supports pgmajorversion 18 or 19}
%endif
%global pgversion 18.7
%global pgtdeversion 2.2.2
%global postgisversion 3.5.7
%global pgauditversion 18.0
%global pgstatmonitorversion 2.4.0
%endif
# EL8 still ships the 18.6 kernel and its original contrib inputs.
%if 0%{?rhel} == 8 && 0%{?pgmajorversion} == 18
%global pgversion 18.6
%global kernel_srcdir percona-postgresql-%{pgversion}
%global statmonitor_srcdir pg_stat_monitor-%{pgstatmonitorversion}
%global wal2jsonversion 2.6
%global setuserversion 4.2.0
%global pkgrevision 3
%else
%global kernel_srcdir percona-postgresql-%{pgversion}.%{perconarelease}
%global statmonitor_srcdir percona-pg_stat_monitor-%{pgstatmonitorversion}
%global wal2jsonversion 2.7
%global setuserversion 4.3.0
%global pkgrevision 4
%endif
%global pgvectorversion 1.0.0
%global pgrepackversion 1.5.3
%global pggatherversion 33
%global pgbaseinstdir /usr/pgtde-%{pgmajorversion}
%if 0%{?rhel} == 9
%global _find_debuginfo_dwz_opts %{nil}
%endif

%define _build_id_links none

# Private PostgreSQL ABI under a flavor prefix, not a system libpq provider.
%global __provides_exclude_from ^%{pgbaseinstdir}/lib/.*\\.so.*$
%global __requires_exclude ^(libecpg(_compat)?|libpgtypes|libpq|libpqwalreceiver)\\.so.*$

Name:           %{sname}-%{pgmajorversion}
Version:        %{pgversion}
Release:        %{pkgrevision}PGSTY%{?dist}
Summary:        Percona PostgreSQL kernel with transparent data encryption
License:        PostgreSQL AND GPL-2.0-or-later AND GPL-3.0-only AND BSD-3-Clause AND (Apache-2.0 OR BSD-3-Clause)
URL:            https://www.percona.com/postgresql/software/postgresql-distribution
Source0:        %{kernel_srcdir}.tar.gz
Source1:        percona-pg_tde%{pgmajorversion}-%{pgtdeversion}.tar.gz
Source2:        pgtde-pg-config
Source3:        percona-postgis-%{postgisversion}.tar.gz
Source4:        pgvector-%{pgvectorversion}.tar.gz
Source5:        percona-wal2json-%{wal2jsonversion}.tar.gz
Source6:        percona-pg_repack-%{pgrepackversion}.tar.gz
Source7:        percona-pgaudit-%{pgauditversion}.tar.gz
Source8:        percona-pgaudit%{pgmajorversion}_set_user-%{setuserversion}.tar.gz
Source9:        %{statmonitor_srcdir}.tar.gz
Source10:       percona-pg_gather-%{pggatherversion}.tar.gz
Source11:       pgtde-sfcgal-config
Source12:       pgtde-%{pgversion}-vector-1.0.0.sources.sha256
%if 0%{?pgmajorversion} == 19
Source13:       percona-address-standardizer19-%{postgisversion}.tar.gz
Source14:       percona-postgis-tiger-geocoder19-%{tigerversion}.tar.gz
%endif
Patch0:         pg_repack-1.5.3.patch
Patch1:         pgtde-18.6.patch
Patch2:         pgtde-upgrade-backend.patch
Patch3:         postgis-CVE-2026-144604.patch
Patch4:         postgis-CVE-2026-144605.patch

ExclusiveArch:  aarch64 x86_64

BuildRequires:  glibc-devel bison flex gettext chrpath gcc gcc-c++ make patch
BuildRequires:  readline-devel zlib-devel libselinux-devel libxml2-devel libxslt-devel
BuildRequires:  libuuid-devel lz4-devel libzstd-devel libicu-devel openldap-devel
BuildRequires:  pam-devel krb5-devel python3-devel tcl-devel systemtap-sdt-devel
BuildRequires:  openssl-devel systemd-devel libcurl-devel liburing-devel json-c-devel
BuildRequires:  cmake meson ninja-build pkgconf-pkg-config
BuildRequires:  perl perl-ExtUtils-Embed
BuildRequires:  llvm-devel >= 19.0, clang-devel >= 19.0
# PostGIS dependencies. Pigsty builders resolve these from the OS, EPEL, and
# PGDG repositories; the private PostgreSQL ABI itself remains self-contained.
BuildRequires:  autoconf automake libtool gmp-devel pcre2-devel
%if 0%{?rhel} == 8
BuildRequires:  gcc-toolset-13-gcc-c++
BuildRequires:  gcc-toolset-13-gcc-plugin-annobin
# Match Percona's PostGIS 3.5 SRPM dependency set on EL8.
BuildRequires:  geos311-devel proj95-devel gdal38-devel libgeotiff-devel
%else
BuildRequires:  geos-devel proj-devel gdal-devel libgeotiff-devel
%endif
BuildRequires:  SFCGAL-devel protobuf-c-devel xerces-c-devel
Requires:       tzdata
Requires(pre):  shadow-utils

%description
Pigsty private-prefix build of Percona Server for PostgreSQL %{pgversion}.%{perconarelease}
with pg_tde %{pgtdeversion}. The server, clients, development files, PGXS,
procedural languages, pg_tde, and TDE-aware PostgreSQL utilities are installed
below %{pgbaseinstdir}. The utilities use their canonical PostgreSQL names.

%package contrib
Summary:        Percona PostgreSQL extensions for %{name}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       perl-DBD-Pg

%description contrib
The PostgreSQL bundled contrib modules and the Percona Distribution for
PostgreSQL %{pgmajorversion} key extension set: PostGIS (including client and utils),
pgvector, wal2json, pg_repack, pgaudit, pgaudit set_user, pg_stat_monitor,
and pg_gather. pg_tde is intentionally part of the main %{name} package.

%prep
(cd %{_sourcedir} && sha256sum --check %{SOURCE12})
%setup -q -n %{kernel_srcdir}
sed -i 's/"PostgreSQL \$PG_VERSION on /"PostgreSQL %{pgversion} (Percona Server for PostgreSQL %{pgversion}.%{perconarelease}) on /' configure configure.ac
%{__tar} -xzf %{SOURCE1}
%{__mv} percona-pg_tde%{pgmajorversion}-%{pgtdeversion} .pg_tde-src
%{__tar} -xzf %{SOURCE3}
%{__mv} percona-postgis-%{postgisversion} .postgis-src
patch -d .postgis-src -p1 --fuzz=0 < %{PATCH3}
patch -d .postgis-src -p1 --fuzz=0 < %{PATCH4}
%{__tar} -xzf %{SOURCE4}
%{__mv} pgvector-%{pgvectorversion} .pgvector-src
%{__tar} -xzf %{SOURCE5}
%{__mv} percona-wal2json-%{wal2jsonversion} .wal2json-src
%{__tar} -xzf %{SOURCE6}
%{__mv} percona-pg_repack-%{pgrepackversion} .pg_repack-src
patch -p1 --fuzz=0 < %{PATCH0}
patch -p1 --fuzz=0 < %{PATCH1}
patch -p1 --fuzz=0 < %{PATCH2}
%{__tar} -xzf %{SOURCE7}
%{__mv} percona-pgaudit-%{pgauditversion} .pgaudit-src
%{__tar} -xzf %{SOURCE8}
%{__mv} percona-pgaudit%{pgmajorversion}_set_user-%{setuserversion} .set_user-src
%{__tar} -xzf %{SOURCE9}
%{__mv} %{statmonitor_srcdir} .pg_stat_monitor-src
%{__tar} -xzf %{SOURCE10}
%{__mv} percona-pg_gather-%{pggatherversion} .pg_gather-src
%if 0%{?pgmajorversion} == 19
%{__tar} -xzf %{SOURCE13}
%{__mv} percona-address-standardizer19-%{postgisversion} .address-standardizer-src
%{__tar} -xzf %{SOURCE14}
%{__mv} percona-postgis-tiger-geocoder19-%{tigerversion} .tiger-geocoder-src
%endif
sed 's|^prefix=/usr/pgtde-18$|prefix=%{pgbaseinstdir}|' %{SOURCE2} > .pgtde-pg-config
%{__chmod} 0755 .pgtde-pg-config
%{__cp} -p %{SOURCE11} .pgtde-sfcgal-config
%{__chmod} 0755 .pgtde-sfcgal-config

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

# Install the kernel and procedural languages separately from contrib so the
# two binary package payloads have an unambiguous boundary.
export PGTDE_STAGE="$(pwd)/.pgtde-stage"
export PGTDE_CONTRIB_STAGE="$(pwd)/.pgtde-contrib-stage"
%{__rm} -rf "$PGTDE_STAGE" "$PGTDE_CONTRIB_STAGE"
%{__mkdir_p} "$PGTDE_STAGE" "$PGTDE_CONTRIB_STAGE"
%{__make} DESTDIR="$PGTDE_STAGE" %{?_smp_mflags} install
%{__make} -C contrib DESTDIR="$PGTDE_CONTRIB_STAGE" %{?_smp_mflags} install

# pg_tde is part of the main package. Its Meson build needs staged headers and
# libraries, so use the build-only pg_config wrapper.
PGTDE_PG_CONFIG_MODE=stage meson setup .pgtde-build .pg_tde-src \
  --buildtype=release \
  -Dpg_config="$(pwd)/.pgtde-pg-config"
meson compile -C .pgtde-build -j %{_smp_build_ncpus}
meson install -C .pgtde-build

%{__install} -D -m 0644 \
  .pg_tde-src/ci_scripts/perl/PostgreSQL/Test/TdeCluster.pm \
  "$PGTDE_STAGE%{pgbaseinstdir}/lib/postgresql/pgxs/src/test/perl/PostgreSQL/Test/TdeCluster.pm"

find "$PGTDE_STAGE%{pgbaseinstdir}" -type f \
  \( -name 'pg_tde*' -o -name 'pg_tde.so' \) -perm /111 -print0 | \
  xargs -0 -r -n 1 chrpath --replace %{pgbaseinstdir}/lib 2>/dev/null || :

# The wrapper resolves compile inputs inside the
# staged kernel while retaining final installation directories for DESTDIR.
export PGTDE_BUILD_PG_CONFIG="$(pwd)/.pgtde-pg-config"
export CPPFLAGS="-I$PGTDE_STAGE%{pgbaseinstdir}/include/server -I$PGTDE_STAGE%{pgbaseinstdir}/include ${CPPFLAGS:-}"
export LDFLAGS="-L$PGTDE_STAGE%{pgbaseinstdir}/lib -Wl,-rpath,%{pgbaseinstdir}/lib -Wl,--as-needed"
%if 0%{?rhel} == 8
export CPPFLAGS="$CPPFLAGS -I/usr/geos311/include -I/usr/proj95/include -I/usr/gdal38/include"
export LDFLAGS="$LDFLAGS -L/usr/geos311/lib64 -L/usr/proj95/lib64 -L/usr/gdal38/lib64"
export PKG_CONFIG_PATH="/usr/proj95/lib64/pkgconfig:/usr/gdal38/lib64/pkgconfig:${PKG_CONFIG_PATH:-}"
%endif

build_pgxs() {
  srcdir="$1"
  shift
  MAKELEVEL=0 %{__make} -C "$srcdir" %{?_smp_mflags} \
    USE_PGXS=1 PG_CONFIG="$PGTDE_BUILD_PG_CONFIG" "$@"
  MAKELEVEL=0 %{__make} -C "$srcdir" \
    USE_PGXS=1 PG_CONFIG="$PGTDE_BUILD_PG_CONFIG" "$@" \
    DESTDIR="$PGTDE_CONTRIB_STAGE" install
}

build_pgxs .pgvector-src OPTFLAGS=
build_pgxs .wal2json-src
build_pgxs .pg_repack-src
build_pgxs .pgaudit-src
build_pgxs .set_user-src
build_pgxs .pg_stat_monitor-src
%if 0%{?pgmajorversion} == 19
build_pgxs .address-standardizer-src
build_pgxs .tiger-geocoder-src
%endif

cd .postgis-src
./autogen.sh
CPPFLAGS="$CPPFLAGS" LDFLAGS="$LDFLAGS" ./configure \
  --prefix=%{pgbaseinstdir} \
  --bindir=%{pgbaseinstdir}/bin \
  --datadir=%{pgbaseinstdir}/share/postgresql \
  --libdir=%{pgbaseinstdir}/lib/postgresql \
  --mandir=%{pgbaseinstdir}/share/man \
  --with-pgconfig="$PGTDE_BUILD_PG_CONFIG" \
%if 0%{?rhel} == 8
  --with-geosconfig=/usr/geos311/bin/geos-config \
  --with-projdir=/usr/proj95 \
  --with-gdalconfig=/usr/gdal38/bin/gdal-config \
%endif
  --with-sfcgal="$(pwd)/../.pgtde-sfcgal-config" \
  --with-protobuf \
  --without-gui \
  --enable-rpath
%{__make} %{?_smp_mflags}
%{__make} DESTDIR="$PGTDE_CONTRIB_STAGE" install
%{__install} -d "$PGTDE_CONTRIB_STAGE%{pgbaseinstdir}/share/postgresql/postgis-utils"
%{__install} -m 0755 utils/*.pl \
  "$PGTDE_CONTRIB_STAGE%{pgbaseinstdir}/share/postgresql/postgis-utils/"
cd ..

# A few PGXS projects use build-time include/doc queries as install targets.
# Merge those files out of the duplicated absolute stage root, then require a
# single usr/ payload root before packaging.
nested_stage="$PGTDE_CONTRIB_STAGE$PGTDE_STAGE"
if test -d "$nested_stage"; then
  %{__cp} -a "$nested_stage/." "$PGTDE_CONTRIB_STAGE/"
fi
find "$PGTDE_CONTRIB_STAGE" -mindepth 1 -maxdepth 1 ! -name usr \
  -exec %{__rm} -rf -- {} +

# PostGIS emits DT_RPATH for its client tools. Keep private libpq discoverable
# without an RPM-invalid custom absolute RPATH.
find "$PGTDE_CONTRIB_STAGE%{pgbaseinstdir}/bin" -type f -perm /111 -print0 | \
  xargs -0 -r -n 1 chrpath --replace '$ORIGIN/../lib' 2>/dev/null || :
find "$PGTDE_CONTRIB_STAGE%{pgbaseinstdir}/lib/postgresql" \
  -type f -name '*.so' -print0 | \
  xargs -0 -r -n 1 chrpath --delete 2>/dev/null || :

%{__install} -D -m 0644 .pg_gather-src/gather.sql \
  "$PGTDE_CONTRIB_STAGE%{pgbaseinstdir}/share/postgresql/contrib/gather.sql"

%install
# EL10 classifies an absolute non-system RUNPATH as QA_RPATHS 0x0002. The
# private kernel intentionally needs this path to resolve its own libpq ABI.
export QA_RPATHS=0x0002
%{__rm} -rf %{buildroot}
%{__mkdir_p} %{buildroot}
%{__cp} -a .pgtde-stage/usr %{buildroot}/
%{__cp} -a .pgtde-contrib-stage/usr %{buildroot}/
%{__install} -D -m 0644 COPYRIGHT \
  %{buildroot}%{_licensedir}/%{name}/core-COPYRIGHT
%{__install} -D -m 0644 .pg_tde-src/COPYRIGHT \
  %{buildroot}%{_licensedir}/%{name}/pg_tde-COPYRIGHT
for license_file in LICENSE LICENSE.APACHE LICENSE.BSD; do
  %{__install} -D -m 0644 ".pg_tde-src/subprojects/libkmip/${license_file}" \
    "%{buildroot}%{_licensedir}/%{name}/libkmip-${license_file}"
done
%{__install} -D -m 0644 .postgis-src/COPYING \
  %{buildroot}%{_licensedir}/%{name}-contrib/postgis-COPYING
%{__install} -D -m 0644 .postgis-src/LICENSE.TXT \
  %{buildroot}%{_licensedir}/%{name}-contrib/postgis-LICENSE
%if 0%{?pgmajorversion} == 19
%{__install} -D -m 0644 .address-standardizer-src/COPYING \
  %{buildroot}%{_licensedir}/%{name}-contrib/address-standardizer-COPYING
%{__install} -D -m 0644 .tiger-geocoder-src/COPYING \
  %{buildroot}%{_licensedir}/%{name}-contrib/tiger-geocoder-COPYING
%endif
for license_source in \
  pgvector:.pgvector-src/LICENSE \
  wal2json:.wal2json-src/LICENSE \
  pg_repack:.pg_repack-src/COPYRIGHT \
  pgaudit:.pgaudit-src/LICENSE \
  set_user:.set_user-src/LICENSE \
  pg_stat_monitor:.pg_stat_monitor-src/LICENSE; do
  license_name=${license_source%%:*}
  license_path=${license_source#*:}
  %{__install} -D -m 0644 "$license_path" \
    "%{buildroot}%{_licensedir}/%{name}-contrib/${license_name}-LICENSE"
done
find "%{buildroot}%{pgbaseinstdir}/lib/postgresql" \
  -type f -name '*.so' -print0 | \
  xargs -0 -r -n 1 chrpath --delete 2>/dev/null || :

# A private PostgreSQL flavor must make its TDE-aware utilities the safe
# defaults. Retain Percona's names as compatibility symlinks.
%{__mv} %{buildroot}%{pgbaseinstdir}/bin/pg_upgrade %{buildroot}%{pgbaseinstdir}/bin/pg_upgrade-core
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
  %{__mv} -f \
    "%{buildroot}%{pgbaseinstdir}/bin/${source_name}" \
    "%{buildroot}%{pgbaseinstdir}/bin/${target_name}"
  ln -s "${target_name}" "%{buildroot}%{pgbaseinstdir}/bin/${source_name}"
done

# The main manifest owns its complete directory tree. The contrib manifest
# only lists files and symlinks, avoiding duplicate directory ownership.
(cd .pgtde-stage && find .%{pgbaseinstdir} -mindepth 1 \
  -type d -printf '%%%%dir %{pgbaseinstdir}/%%P\n'; \
  find .%{pgbaseinstdir} -mindepth 1 ! -type d \
  -printf '%{pgbaseinstdir}/%%P\n') | sort \
  > pgtde-main.files
(cd .pgtde-contrib-stage && find .%{pgbaseinstdir} -mindepth 1 \
  \( -type f -o -type l \) -printf '%{pgbaseinstdir}/%%P\n' | sort) \
  > pgtde-contrib.files

%check
test ! -e .pgtde-contrib-stage/root
test "$({ .pgtde-stage%{pgbaseinstdir}/bin/pg_config --version; })" = \
  "PostgreSQL %{pgversion} - Percona Server for PostgreSQL %{pgversion}.%{perconarelease}"
test -f %{buildroot}%{pgbaseinstdir}/lib/postgresql/pg_tde.so
test -f %{buildroot}%{pgbaseinstdir}/share/postgresql/extension/pg_tde.control
for extension in \
  postgis postgis_raster postgis_sfcgal postgis_tiger_geocoder postgis_topology \
  address_standardizer address_standardizer_data_us vector pg_repack pgaudit \
  set_user pg_stat_monitor; do
  test -f "%{buildroot}%{pgbaseinstdir}/share/postgresql/extension/${extension}.control"
done
test -x %{buildroot}%{pgbaseinstdir}/bin/pg_repack
test -x %{buildroot}%{pgbaseinstdir}/bin/shp2pgsql
test -f %{buildroot}%{pgbaseinstdir}/lib/postgresql/wal2json.so
test -f %{buildroot}%{pgbaseinstdir}/share/postgresql/contrib/gather.sql
test "$(find %{buildroot}%{pgbaseinstdir}/share/postgresql/extension \
  -maxdepth 1 -name '*.control' | wc -l)" -ge 70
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

%files -f pgtde-main.files
%{pgbaseinstdir}/bin/pg_upgrade-core
%doc README* HISTORY
%license %{_licensedir}/%{name}/*

%files contrib -f pgtde-contrib.files
%doc .postgis-src/README.postgis .pgvector-src/README.md .pg_repack-src/README.rst
%license %{_licensedir}/%{name}-contrib/*

%pre
getent group postgres >/dev/null 2>&1 || groupadd -g 26 -r postgres >/dev/null 2>&1 || groupadd -r postgres >/dev/null 2>&1 || :
getent passwd postgres >/dev/null 2>&1 || useradd -M -g postgres -r -d /var/lib/pgsql -s /bin/bash -c "PostgreSQL Server" -u 26 postgres >/dev/null 2>&1 || useradd -M -g postgres -r -d /var/lib/pgsql -s /bin/bash -c "PostgreSQL Server" postgres >/dev/null 2>&1 || :

%changelog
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
