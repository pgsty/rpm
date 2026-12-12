%global sname pgtde
%{!?pgmajorversion:%global pgmajorversion 18}
%global perconarelease 1
%if 0%{?pgmajorversion} == 19
%global pgversion 19.0
%global postgisversion 3.7.0
%global tigerversion 2025.2
%global pgauditversion 19.0
%global pgstatmonitorversion 2.4.1
%else
%if 0%{?pgmajorversion} != 18
%{error:pgtde supports pgmajorversion 18 or 19}
%endif
%global pgversion 18.7
%global postgisversion 3.5.7
%global pgauditversion 18.0
%global pgstatmonitorversion 2.4.0
%endif
# EL8 still ships the 18.6 kernel and its original contrib inputs.
%if 0%{?rhel} == 8 && 0%{?pgmajorversion} == 18
%global pgversion 18.6
%global statmonitor_srcdir pg_stat_monitor-%{pgstatmonitorversion}
%global wal2jsonversion 2.6
%global setuserversion 4.2.0
%global pkgrevision 4
%else
%if 0%{?pgmajorversion} == 19
%global statmonitor_srcdir pg_stat_monitor-%{pgstatmonitorversion}
%else
%global statmonitor_srcdir percona-pg_stat_monitor-%{pgstatmonitorversion}
%endif
%global wal2jsonversion 2.7
%global setuserversion 4.3.0
%global pkgrevision 5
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

Name:           pgtde-%{pgmajorversion}-contrib
Version:        %{pgversion}
Release:        %{pkgrevision}PGSTY%{?dist}
Summary:        External modules for Percona PostgreSQL
License:        PostgreSQL AND GPL-2.0-or-later AND GPL-3.0-only AND BSD-3-Clause
URL:            https://www.percona.com/postgresql/software/postgresql-distribution
BuildRequires:  pgtde-%{pgmajorversion}-devel%{?_isa} = %{version}-%{release}
Requires:       pgtde-%{pgmajorversion}-core%{?_isa} = %{version}-%{release}
ExclusiveArch:  aarch64 x86_64
Requires:       pgtde-%{pgmajorversion}%{?_isa} = %{version}-%{release}
Requires:       pgtde-%{pgmajorversion}-core-contrib%{?_isa} = %{version}-%{release}
Requires:       perl-DBD-Pg
BuildRequires:  gcc gcc-c++ make patch chrpath clang-devel >= 19.0, llvm-devel >= 19.0
BuildRequires:  cmake pkgconf-pkg-config libxml2-devel libxslt-devel json-c-devel
BuildRequires:  libcurl-devel libuuid-devel zlib-devel libzstd-devel lz4-devel krb5-devel
BuildRequires:  openldap-devel libicu-devel pam-devel libselinux-devel liburing-devel
%if 0%{?pgmajorversion} == 19
Source0:        postgis-%{postgisversion}.tar.gz
Source1:        percona-postgis-%{postgisversion}.patch.gz
Source90:       pg-source.py
Source91:       pg-sources.json
BuildRequires:  git-core python3
%else
Source0:        percona-postgis-%{postgisversion}.tar.gz
%endif
Source4:        pgvector-%{pgvectorversion}.tar.gz
%if 0%{?pgmajorversion} == 18
%global extvendor percona-
%global setprefix percona-pgaudit18_
%else
%global extvendor %{nil}
%global setprefix %{nil}
%endif
Source5:        %{?extvendor}wal2json-%{wal2jsonversion}.tar.gz
Source6:        percona-pg_repack-%{pgrepackversion}.tar.gz
Source7:        %{?extvendor}pgaudit-%{pgauditversion}.tar.gz
Source8:        %{?setprefix}set_user-%{setuserversion}.tar.gz
Source9:        %{statmonitor_srcdir}.tar.gz
Source10:       percona-pg_gather-%{pggatherversion}.tar.gz
Source11:       pgtde-sfcgal-config
Source12:       pgtde-%{pgversion}-contrib.sha256
%if 0%{?pgmajorversion} == 19
Source13:       percona-address-standardizer19-%{postgisversion}.tar.gz
Source14:       percona-postgis-tiger-geocoder19-%{tigerversion}.tar.gz
%endif
Patch0:         pg_repack-1.5.3.patch
Patch1:         pgtde-repack.patch
Patch3:         postgis-CVE-2026-144604.patch
Patch4:         postgis-CVE-2026-144605.patch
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

%description
Additional PostGIS and PGXS modules compiled with the matching Percona SDK.
The matching in-tree modules are installed through the core-contrib dependency.

%prep
(cd %{_sourcedir} && sha256sum --check %{SOURCE12})
%setup -c -T -q -n %{name}-%{version}
%if 0%{?pgmajorversion} == 19
python3 %{SOURCE90} pgtde-19-postgis %{_sourcedir} .postgis-src
%else
mkdir .postgis-src
%{__tar} -xzf %{SOURCE0} --strip-components=1 -C .postgis-src
%endif
patch -d .postgis-src -p1 --fuzz=0 < %{PATCH3}
patch -d .postgis-src -p1 --fuzz=0 < %{PATCH4}
mkdir .pgvector-src
%{__tar} -xzf %{SOURCE4} --strip-components=1 -C .pgvector-src
mkdir .wal2json-src
%{__tar} -xzf %{SOURCE5} --strip-components=1 -C .wal2json-src
mkdir .pg_repack-src
%{__tar} -xzf %{SOURCE6} --strip-components=1 -C .pg_repack-src
patch -p1 --fuzz=0 < %{PATCH0}
patch -p1 --fuzz=0 < %{PATCH1}
mkdir .pgaudit-src
%{__tar} -xzf %{SOURCE7} --strip-components=1 -C .pgaudit-src
mkdir .set_user-src
%{__tar} -xzf %{SOURCE8} --strip-components=1 -C .set_user-src
mkdir .pg_stat_monitor-src
%{__tar} -xzf %{SOURCE9} --strip-components=1 -C .pg_stat_monitor-src
mkdir .pg_gather-src
%{__tar} -xzf %{SOURCE10} --strip-components=1 -C .pg_gather-src
%if 0%{?pgmajorversion} == 19
mkdir .address-standardizer-src
%{__tar} -xzf %{SOURCE13} --strip-components=1 -C .address-standardizer-src
mkdir .tiger-geocoder-src
%{__tar} -xzf %{SOURCE14} --strip-components=1 -C .tiger-geocoder-src
%endif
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

export PGTDE_CONTRIB_STAGE="$PWD/.pgtde-contrib-stage"
export PGTDE_BUILD_PG_CONFIG=%{pgbaseinstdir}/bin/pg_config
mkdir -p "$PGTDE_CONTRIB_STAGE"
export CPPFLAGS="-I%{pgbaseinstdir}/include/server -I%{pgbaseinstdir}/include ${CPPFLAGS:-}"
export LDFLAGS="-L%{pgbaseinstdir}/lib -Wl,-rpath,%{pgbaseinstdir}/lib -Wl,--as-needed"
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

for binary in "$PGTDE_CONTRIB_STAGE%{pgbaseinstdir}"/bin/*; do
  if chrpath -l "$binary" >/dev/null 2>&1; then chrpath --replace '$ORIGIN/../lib' "$binary"; fi
done
for module in "$PGTDE_CONTRIB_STAGE%{pgbaseinstdir}"/lib/postgresql/*.so; do
  if chrpath -l "$module" >/dev/null 2>&1; then chrpath --delete "$module"; fi
done
%{__install} -D -m 0644 .pg_gather-src/gather.sql \
  "$PGTDE_CONTRIB_STAGE%{pgbaseinstdir}/share/postgresql/contrib/gather.sql"

%install
# EL10 classifies an absolute non-system RUNPATH as QA_RPATHS 0x0002. The
# private kernel intentionally needs this path to resolve its own libpq ABI.
export QA_RPATHS=0x0002
%{__rm} -rf %{buildroot}
%{__mkdir_p} %{buildroot}
cp -a .pgtde-contrib-stage/usr %{buildroot}/
%{__install} -D -m 0644 .postgis-src/COPYING \
  %{buildroot}%{_licensedir}/%{name}/postgis-COPYING
%{__install} -D -m 0644 .postgis-src/LICENSE.TXT \
  %{buildroot}%{_licensedir}/%{name}/postgis-LICENSE
%if 0%{?pgmajorversion} == 19
%{__install} -D -m 0644 .address-standardizer-src/COPYING \
  %{buildroot}%{_licensedir}/%{name}/address-standardizer-COPYING
%{__install} -D -m 0644 .tiger-geocoder-src/COPYING \
  %{buildroot}%{_licensedir}/%{name}/tiger-geocoder-COPYING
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
    "%{buildroot}%{_licensedir}/%{name}/${license_name}-LICENSE"
done

%check
test ! -e .pgtde-contrib-stage/root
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

%files
%{pgbaseinstdir}
%doc .postgis-src/README.postgis .pgvector-src/README.md .pg_repack-src/README.rst
%license %{_licensedir}/%{name}/*

%changelog
* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - %{version}-%{release}
- Build external modules independently of the server and pg_tde.
