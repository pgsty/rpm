%global sname postcode
%global pginstdir /usr/pgsql-%{pgmajorversion}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:postcode supports PostgreSQL 15-19 in PGSTY builds}
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        2.1.1
Release:        1PGSTY%{?dist}
Summary:        UK and international postal code types for PostgreSQL
License:        BSD-2-Clause
URL:            https://github.com/John-Cameron-Burns/pg-postcode
Source0:        %{sname}-%{version}.tar.gz
# https://github.com/John-Cameron-Burns/pg-postcode/archive/refs/tags/v2.1.1.tar.gz
%if 0%{?pgmajorversion} >= 19
Patch0:         postcode-2.1.1-pg19.patch
%endif

BuildRequires:  postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:  gcc make
Requires:       postgresql%{pgmajorversion}-server

%{!?llvm:%global llvm 1}
%if %llvm
BuildRequires:  llvm-devel >= 19.0 clang-devel >= 19.0
%global with_llvm_arg LLVM_BINPATH=%{_bindir}
%else
%global with_llvm_arg with_llvm=no
%endif

%description
postcode provides a compact UK postcode type and a country-qualified
postal_code type with validation, normalization and indexed prefix searches.

%prep
%autosetup -p1 -n pg-postcode-%{version}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} all

%install
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} install DESTDIR=%{buildroot}

%files
%license LICENSE
%doc README.md NAMED_PARTS.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}--*.sql
%if %llvm
%{pginstdir}/lib/bitcode/%{sname}/
%{pginstdir}/lib/bitcode/%{sname}.index.bc
%endif

%changelog
* Sat Nov 28 2026 Ruohang Feng <rh@vonng.com> - 2.1.1-1PGSTY
- Package upstream 2.1.1 with SQL extension version 2.1.0.
- Include the type OID header and use C11 when building against PostgreSQL 19.
