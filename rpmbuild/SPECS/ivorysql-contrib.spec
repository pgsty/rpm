%global sname ivorysql-18-contrib
%global ivoryversion 5.6
%global pgmajorversion 18
%global pgbaseinstdir /usr/ivory-18

# PostgreSQL modules export extension entry points. They are private to the
# IvorySQL server ABI and must not become system-wide ELF providers.
%global __provides_exclude_from ^%{pgbaseinstdir}/lib/postgresql/.*\\.so.*$

%define _build_id_links none

Name:           %{sname}
Version:        %{ivoryversion}
%if 0%{?rhel} == 8
Release:        4PGSTY%{?dist}
%else
Release:        7PGSTY%{?dist}
%endif
Summary:        External extensions for IvorySQL 5 / PostgreSQL 18
License:        Apache-2.0 AND BSD-2-Clause AND BSD-3-Clause AND GPL-2.0-or-later AND ISC AND MIT AND PostgreSQL
URL:            https://github.com/IvorySQL/IvorySQL
Source0:        %{sname}-%{version}-sources-pgroonga-4.1.1.tar.gz
Source1:        ivorysql-contrib-build-%{version}-pgroonga-4.1.1.sh
Source2:        ivorysql-18-contrib-%{version}-pgroonga-4.1.1-extensions.md
Source3:        sfcgal-config-pkgconf
Patch0:         ivorysql-contrib-5.6-pgdg-geo.patch
Patch1:         ivorysql-postgis-3.5.4-gdal313.patch
Patch4:         postgis-CVE-2026-144604.patch
Patch5:         postgis-CVE-2026-144605.patch
%if 0%{?rhel} >= 10
Patch2:         private-prefix-rpaths.patch
BuildRequires:  patchelf
%endif
%if 0%{?rhel} == 8
Patch3:         ivorysql-contrib-5.6-el8-pgroonga-gcc.patch
BuildRequires:  gcc-toolset-15-gcc gcc-toolset-15-annobin-plugin-gcc
%endif

ExclusiveArch:  aarch64 x86_64

BuildRequires:  ivorysql-18 >= 5.0
BuildRequires:  ivorysql-18 < 6.0
BuildRequires:  autoconf automake bison boost-devel cmake flex gcc gcc-c++ git
BuildRequires:  libtool make meson ninja-build pkgconf-pkg-config
BuildRequires:  cargo rust rustfmt
# pg_bulkload/pg_repack clients use the private core PGXS link inputs.
BuildRequires:  openssl-devel pam-devel libselinux-devel readline-devel krb5-devel
BuildRequires:  numactl-devel liburing-devel libicu-devel libuuid-devel lz4-devel libzstd-devel
%if 0%{?rhel} == 8
# IvorySQL's EL8 PL/Perl module links Perl 5.26. Request the matching module
# packages instead of DNF's newest Perl 5.32 modular stream. FindBin is part
# of perl-interpreter on EL8 and must not pull the incompatible split package.
BuildRequires:  perl-interpreter < 4:5.30
BuildRequires:  perl-version = 6:0.99.24-1.el8
%else
BuildRequires:  perl-interpreter
BuildRequires:  perl(version)
BuildRequires:  perl(FindBin)
%endif
BuildRequires:  clang-devel >= 19.0
BuildRequires:  llvm-devel >= 19.0
BuildRequires:  SFCGAL-devel
%if 0%{?rhel} == 8
BuildRequires:  geos314-devel gdal38-devel proj96-devel
%else
BuildRequires:  geos315-devel gdal313-devel proj99-devel
%endif
BuildRequires:  gmp-devel json-c-devel libgeotiff17-devel libxml2-devel libxslt-devel
BuildRequires:  pcre2-devel protobuf-c-devel xerces-c-devel
%if 0%{?rhel} == 8
BuildRequires:  groonga-devel >= 16.1.8-2PGSTY
Requires:       groonga-libs >= 16.1.8-2PGSTY
%else
BuildRequires:  groonga-devel >= 16.2.0-1PGSTY
Requires:       groonga-libs >= 16.2.0-1PGSTY
%endif
BuildRequires:  hiredis-devel libcurl-devel msgpack-devel scws xxhash-devel

Requires:       ivorysql-18%{?_isa} >= 5.0
Requires:       ivorysql-18%{?_isa} < 6.0
Requires:       python3-psycopg2

%description
External extensions compiled against the IvorySQL 5 / PostgreSQL 18 ABI and
installed below %{pgbaseinstdir}. This package fills the complete extension
gap between Pigsty's ivorysql-18 kernel RPM and the official IvorySQL 5.6
bundle: 39 extension controls from 31 projects, plus the wal2json output
plugin. Non-PostgreSQL runtime libraries remain normal RPM dependencies.

%prep
%setup -q -n %{sname}-%{version}-sources
%{__cp} -p %{SOURCE1} ivorysql-contrib-build.sh
patch -p1 --fuzz=0 < %{PATCH0}
%if 0%{?rhel} == 8
patch -p1 --fuzz=0 < %{PATCH3}
%endif
%if 0%{?rhel} >= 10
patch -p1 --fuzz=0 < %{PATCH2}
%endif
%{__cp} -p %{PATCH1} ivorysql-postgis-3.5.4-gdal313.patch
%{__cp} -p %{PATCH4} %{PATCH5} .
%{__cp} -p %{SOURCE2} EXTENSIONS.md
%{__cp} -p %{SOURCE3} sfcgal-config-pkgconf
%{__chmod} +x ivorysql-contrib-build.sh sfcgal-config-pkgconf

%build
%set_build_flags
# The installed IvorySQL PGXS can refer to the LLVM version of its build host.
export MAKEFLAGS="${MAKEFLAGS:+$MAKEFLAGS }LLVM_BINPATH=$(llvm-config --bindir) CLANG=%{_bindir}/clang"
%if 0%{?rhel} >= 9
# PGXS adds the system library directory before PostGIS's GDAL flags.
export MAKEFLAGS="$MAKEFLAGS LIBGDAL_LDFLAGS=/usr/gdal313/lib/libgdal.so"
%endif
RPM_BUILD_NCPUS=%{_smp_build_ncpus} ./ivorysql-contrib-build.sh

%install
# Nested source archives are unpacked during the build. Remove group/other
# write permission before find-debuginfo copies them into debugsource.
find work -type f -perm /022 -exec chmod go-w {} +
%{__mkdir_p} %{buildroot}
%{__cp} -a stage/usr %{buildroot}/
%if 0%{?rhel} >= 10
bash pgsty-private-rpaths.sh %{buildroot} %{pgbaseinstdir}
%endif
# pg_partman's maintenance tools are Python 3 programs. EL rejects the
# ambiguous legacy /usr/bin/env python shebang.
find %{buildroot}%{pgbaseinstdir}/bin -maxdepth 1 -type f -name '*.py' \
    -exec sed -i '1s|^#!/usr/bin/env python$|#!/usr/bin/python3|' {} +

%check
%if 0%{?rhel} >= 9
gdal_soname=$(objdump -p /usr/gdal313/lib/libgdal.so | awk '$1 == "SONAME" {print $2}')
test -n "$gdal_soname"
for elf in %{buildroot}%{pgbaseinstdir}/lib/postgresql/postgis_raster-3.so %{buildroot}%{pgbaseinstdir}/bin/raster2pgsql; do
    objdump -p "$elf" | awk '$1 == "NEEDED" {print $2}' | grep -Fx "$gdal_soname"
done
%endif
test "$(find %{buildroot}%{pgbaseinstdir}/share/postgresql/extension -maxdepth 1 -name '*.control' | wc -l)" -eq 39
test "$(find %{buildroot}%{pgbaseinstdir}/lib/postgresql -maxdepth 1 -type f -name '*.so' | wc -l)" -eq 39
test -f %{buildroot}%{pgbaseinstdir}/lib/postgresql/wal2json.so
grep -Eq "^default_version[[:space:]]*=[[:space:]]*'?2[.]8'?" \
  %{buildroot}%{pgbaseinstdir}/share/postgresql/extension/plpgsql_check.control

%files
%doc EXTENSIONS.md SOURCES.sha256 FILES.sha256 sources.json expected-controls.txt expected-modules.txt
%{pgbaseinstdir}

%changelog
* Fri Dec 18 2026 Ruohang Feng <rh@vonng.com> - 5.6-7PGSTY
- Rebuild bundled PGroonga 4.1.1 against Groonga 16.2.0.

* Tue Dec 15 2026 Ruohang Feng <rh@vonng.com> - 5.6-6PGSTY
- Rebuild bundled PGroonga 4.1.1 against Groonga 16.1.9 on EL9 and EL10.

* Fri Dec 11 2026 Ruohang Feng <rh@vonng.com> - 5.6-5PGSTY
- Update bundled PGroonga to 4.1.1 (release 4 on EL8).
- Build PGroonga with the Groonga libraries linked to Arrow and Arrow Compute 26.
- Backport CVE-2026-144604 and CVE-2026-144605 to PostGIS 3.5.4.
- Link the raster module and loader to PGDG GDAL on EL9 and EL10.

* Wed Dec 09 2026 Ruohang Feng <rh@vonng.com> - 5.6-4PGSTY
- Rebuild the contrib bundle with pgvector 1.0.0 (release 3 on EL8).

* Tue Dec 01 2026 Ruohang Feng <rh@vonng.com> - 5.6-3PGSTY
- Rebuild against Groonga 16.1.8 and use GCC Toolset 15 for its headers on EL8.

* Sat Nov 28 2026 Ruohang Feng <rh@vonng.com> - 5.6-2PGSTY
- Build PostGIS against the current PGDG GDAL, PROJ and GEOS stack.

* Fri Oct 23 2026 Ruohang Feng <rh@vonng.com> - 5.6-1PGSTY
- Remove group and other write permissions from bundled debug sources

* Thu Oct 22 2026 Ruohang Feng <rh@vonng.com> - 5.6-1PGSTY
- Match the verified IvorySQL 5.6 extension payload with 31 source projects
- Add eight projects, update PGroonga and pgvector, retain the GIS and plpgsql_check ABI pins
- Preserve native and Rust debug information and install only upstream SQL

* Wed Sep 09 2026 Ruohang Feng <rh@vonng.com> - 5.4-1PGSTY
- Build pgvector with portable CPU flags instead of the build host instruction set

* Tue Sep 08 2026 Ruohang Feng <rh@vonng.com> - 5.4-1PGSTY
- Require the split FindBin module for the AGE keyword generator on EL9 and EL10

* Mon Jul 20 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 5.4-2PIGSTY
- Build all 23 upstream projects from source on each target OS and architecture
- Require the IvorySQL 5.x ABI range instead of one exact kernel release
- Pin plpgsql_check to the official 2.8 ABI for official-database compatibility
- Select the PGDG GDAL and PROJ development stacks appropriate for EL8 or EL9+

* Mon Jul 20 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 5.4-1PIGSTY
- Add all 29 extensions missing from Pigsty's IvorySQL 5.4 kernel package
- Add wal2json and the complete PostGIS, pgRouting, PGroonga, and FTS payloads
- Reuse EL system libraries instead of embedding private dependency copies
