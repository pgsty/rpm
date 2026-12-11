%global sname mobilitydb
%global pginstdir /usr/pgsql-%{pgmajorversion}
%global postgis_package postgis37
%if 0%{?rhel} >= 9
%global geos_package geos315
%global proj_package proj98
%else
%global geos_package geos314
%global proj_package proj96
%endif

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:mobilitydb only supports PostgreSQL 15 through 19}
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        1.3.3
Release:        2PGSTY%{?dist}
Summary:        Geospatial trajectory data management and analysis platform
# The shared library embeds PostGIS objects, including the MIT geohash code.
License:        PostgreSQL AND GPL-2.0-or-later AND MIT
URL:            https://mobilitydb.com/
Source0:        %{sname}-%{version}.tar.gz
# https://github.com/MobilityDB/MobilityDB/archive/refs/tags/v1.3.3.tar.gz

# Upstream fix for in-place mutation of stored geometry inputs.
Patch0:         mobilitydb-1.3.2-preserve-geometry-input.patch
# Attribution from liblwgeom/lwalgorithm.c and the Debian copyright file.
Patch1:         mobilitydb-1.3.3-geohash-license.patch

# Debian limits builds to 64-bit little-endian architectures. These are the two
# such architectures in the PGSTY RPM matrix.
ExclusiveArch:  x86_64 aarch64

BuildRequires:  postgresql%{pgmajorversion}-devel
BuildRequires:  pgdg-srpm-macros >= 1.0.27
BuildRequires:  %{postgis_package}_%{pgmajorversion}
BuildRequires:  cmake >= 3.12
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  %{geos_package}-devel
BuildRequires:  %{proj_package}-devel
BuildRequires:  json-c-devel
BuildRequires:  gsl-devel

Requires:       postgresql%{pgmajorversion}-server
Requires:       %{postgis_package}_%{pgmajorversion}

%description
MobilityDB is a database management system for moving-object geospatial
trajectories. It extends PostgreSQL and PostGIS with temporal and
spatiotemporal types, indexes, and functions. This package also includes the
mobilitydb_datagen companion extension.

%prep
%autosetup -p1 -n MobilityDB-%{version}

%build
%set_build_flags
export PATH=%{pginstdir}/bin:$PATH
# Release mode supplies -DNDEBUG, matching Debian's maintainer CPPFLAGS.
# Use the same GEOS/PROJ ABI generation as the packaged PostGIS build.
cmake -S . -B build \
    -DCMAKE_BUILD_TYPE=Release \
    -DPOSTGRESQL_PG_CONFIG=%{pginstdir}/bin/pg_config \
    -DGEOS_CONFIG=/usr/%{geos_package}/bin/geos-config \
    -DGEOS_INCLUDE_DIR=/usr/%{geos_package}/include \
    -DGEOS_LIBRARY=/usr/%{geos_package}/lib64/libgeos_c.so \
    -DPROJ_INCLUDE_DIRS=/usr/%{proj_package}/include \
    -DPROJ_LIBRARIES=/usr/%{proj_package}/lib64/libproj.so
cmake --build build -- %{?_smp_mflags}

# Upstream regression tests require a live PostgreSQL cluster. As in Debian,
# they are run against the installed package rather than inside the build root.

%install
%{__rm} -rf %{buildroot}
DESTDIR=%{buildroot} cmake --install build

%files
%license LICENSE.txt LICENSE.geohash
%doc README.md
%{pginstdir}/lib/libMobilityDB-1.3.so
%{pginstdir}/share/extension/mobilitydb.control
%{pginstdir}/share/extension/mobilitydb--*.sql
%{pginstdir}/share/extension/mobilitydb_datagen.control
%{pginstdir}/share/extension/mobilitydb_datagen--*.sql

%changelog
* Fri Dec 11 2026 Ruohang Feng <rh@vonng.com> - 1.3.3-2PGSTY
- Include the MIT notice for the geohash code embedded from PostGIS.

* Mon Dec 07 2026 Ruohang Feng <rh@vonng.com> - 1.3.3-1PGSTY
- Update to upstream 1.3.3.
- Keep the geometry input fix and drop the obsolete build patches.
- Upstream provides fresh-install SQL only for mobilitydb_datagen 1.3.3.

* Sat Nov 21 2026 Vonng <rh@vonng.com> - 1.3.2-1PGSTY
- Update to 1.3.2 and retain the validated packaging fixes
- Include explicit math and heap tuple declarations for PostgreSQL 19

* Sat Nov 07 2026 Ruohang Feng <rh@vonng.com> - 1.3.1-2PGSTY
- Rebuild with the PostGIS 3.7 runtime dependency.
- Match GEOS and PROJ to the PostGIS provider on each EL major.
- Backport upstream input preservation for transform, affine, scale and reverse.

* Fri Oct 02 2026 Ruohang Feng <rh@vonng.com> - 1.3.1-1PGSTY
- Update to 1.3.1.

* Sat Jul 11 2026 Vonng <rh@vonng.com> - 1.3.0-1PIGSTY
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
