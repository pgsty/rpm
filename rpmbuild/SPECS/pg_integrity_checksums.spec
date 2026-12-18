%global pname pg_integrity_checksums
%global sname pg_integrity_checksums
%global pginstdir /usr/pgsql-%{pgmajorversion}
%{!?llvm:%global llvm 1}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:pg_integrity_checksums is packaged for PostgreSQL 15 through 19}
%endif

%if %llvm
%global with_llvm_arg LLVM_BINPATH=%{_bindir}
%else
%global with_llvm_arg with_llvm=no
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        2.10.0
Release:        1PGSTY%{?dist}
Summary:        Physical and logical data checksums for PostgreSQL
License:        PostgreSQL AND BSD-2-Clause
URL:            https://github.com/VictorNagibator/pg_integrity_checksums
Source0:        %{sname}-%{version}.tar.gz
# Official archive: https://github.com/VictorNagibator/pg_integrity_checksums/archive/refs/tags/v2.10.0.tar.gz
# SHA256: 29b0b8acc87b739f90b187c0ec87cddb67e602f916ead687fed1de09e297370b

BuildRequires:  gcc make
BuildRequires:  postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
%if %llvm
BuildRequires:  llvm-devel >= 19.0
BuildRequires:  clang-devel >= 19.0
%endif
Requires:       postgresql%{pgmajorversion}-server

%description
Compute physical and logical checksums for pages, cells, rows, tables,
indexes and databases. This is the renamed continuation of the SQL extension
pg_checksums, unrelated to the PostgreSQL and PGDG command-line utilities.
Follow upstream docs/upgrading.md when moving from the old extension name.

%prep
%setup -q -n %{sname}-%{version}
cp -p third_party/xxhash/LICENSE LICENSE.xxhash
# xxhash.h carries a later copyright notice than the standalone license.
sed -n '1,/^ \*\//p' third_party/xxhash/xxhash.h >> LICENSE.xxhash

%build
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} enable_rpath=no %{?_smp_mflags}

%install
rm -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} enable_rpath=no install DESTDIR=%{buildroot}

%files
%license LICENSE LICENSE.xxhash
%doc README.md Changes docs/upgrading.md
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}--*.sql
%if %llvm
%{pginstdir}/lib/bitcode/%{pname}/
%{pginstdir}/lib/bitcode/%{pname}.index.bc
%endif
%exclude /usr/lib/.build-id

%changelog
* Fri Dec 18 2026 Ruohang Feng <rh@vonng.com> - 2.10.0-1PGSTY
- Update to 2.10.0 and install the renamed upstream upgrade guide.

* Thu Nov 26 2026 Ruohang Feng <rh@vonng.com> - 2.9.2-2PGSTY
- Correct the project license and ship the bundled xxHash license.

* Wed Nov 25 2026 Ruohang Feng <rh@vonng.com> - 2.9.2-1PGSTY
- Update to upstream 2.9.2.

* Sat Nov 21 2026 Ruohang Feng <rh@vonng.com> - 2.9.1-1PGSTY
- Update to upstream 2.9.1.

* Tue Nov 10 2026 Ruohang Feng <rh@vonng.com> - 2.2.0-1PGSTY
- Update to 2.2.0 with generic algorithms and parallel 64-bit checksums.
- Install the upstream 2.1.0 to 2.2.0 upgrade script.

* Tue Nov 03 2026 Vonng <rh@vonng.com> - 2.1.0-1PGSTY
- Update to 2.1.0 with canonical logical checksum byte order.
- https://github.com/VictorNagibator/pg_integrity_checksums/releases/tag/v2.1.0

* Fri Oct 30 2026 Ruohang Feng <rh@vonng.com> - 2.0.2-1PGSTY
- Update to upstream 2.0.2.

* Wed Oct 28 2026 Ruohang Feng <rh@vonng.com> - 2.0.0-1PGSTY
- Initial RPM release for PostgreSQL 14 through 18.
- Preserve native debug information and PGXS bitcode in the main package.
