%global sname iban
%global pginstdir /usr/pgsql-%{pgmajorversion}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 18
%{error:iban 1.2.0 supports PostgreSQL 15-18 in PGSTY builds}
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        1.2.0
Release:        1PGSTY%{?dist}
Summary:        International Bank Account Number data type for PostgreSQL
License:        GPL-3.0-or-later
URL:            https://github.com/yorickdewid/PostgreSQL-IBAN
Source0:        %{sname}-%{version}.tar.gz
# https://github.com/yorickdewid/PostgreSQL-IBAN/archive/refs/tags/1.2.0.tar.gz

BuildRequires:  postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:  gcc-c++ make
Requires:       postgresql%{pgmajorversion}-server

%{!?llvm:%global llvm 1}
%if %llvm
BuildRequires:  llvm-devel >= 19.0 clang-devel >= 19.0
%global with_llvm_arg LLVM_BINPATH=%{_bindir}
%else
%global with_llvm_arg with_llvm=no
%endif

%description
The iban type normalizes and validates International Bank Account Numbers.
It checks country-specific formats and check digits and supports B-tree and
hash indexes.

%prep
%setup -q -n PostgreSQL-IBAN-%{version}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} %{with_llvm_arg} CXXFLAGS="%{build_cxxflags}"

%install
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} install DESTDIR=%{buildroot}

%files
%license LICENSE
%doc README.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}--*.sql
%if %llvm
%{pginstdir}/lib/bitcode/%{sname}/
%{pginstdir}/lib/bitcode/%{sname}.index.bc
%endif

%changelog
* Sat Nov 28 2026 Ruohang Feng <rh@vonng.com> - 1.2.0-1PGSTY
- Package upstream 1.2.0 with SQL extension version 1.2.
