%global sname kyber
%global pginstdir /usr/pgsql-%{pgmajorversion}
%{!?llvm:%global llvm 1}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:kyber is packaged for PostgreSQL 15 through 19}
%endif

%if %llvm
%global with_llvm_arg LLVM_BINPATH=%{_bindir}
%else
%global with_llvm_arg with_llvm=no
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        0.2.0
Release:        1PGSTY%{?dist}
Summary:        Live queries for PostgreSQL
License:        MIT
URL:            https://github.com/reylosql/kyber
Source0:        %{sname}-%{version}.tar.gz
# https://github.com/reylosql/kyber/archive/refs/tags/v0.2.0.tar.gz
# SHA256: adabe838f9b7d2b90438ff46cad77725df954e4908eff363d41826cf1dc297a8

BuildRequires:  gcc make
BuildRequires:  postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
%if %llvm
BuildRequires:  llvm-devel >= 19.0
BuildRequires:  clang-devel >= 19.0
%endif
Requires:       postgresql%{pgmajorversion}-server

%description
Kyber streams changes to SELECT results over SQL. A background worker
decodes WAL and updates affected queries under each subscriber's role.
Run CREATE EXTENSION kyber as a superuser in each database. Live queries
require wal_level = logical before PostgreSQL 19. Preloading is optional.

%prep
%setup -q -n %{sname}-%{version}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} -C extension %{with_llvm_arg} enable_rpath=no %{?_smp_mflags}

%install
PATH=%{pginstdir}/bin:$PATH %{__make} -C extension %{with_llvm_arg} enable_rpath=no install DESTDIR=%{buildroot}

%files
%license extension/LICENSE
%doc extension/README.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}--*.sql
%if %llvm
%{pginstdir}/lib/bitcode/%{sname}/
%{pginstdir}/lib/bitcode/%{sname}.index.bc
%endif

%changelog
* Fri Dec 18 2026 Ruohang Feng <rh@vonng.com> - 0.2.0-1PGSTY
- Update to 0.2.0 with upstream upgrade scripts through 0.1.2.

* Wed Dec 16 2026 Ruohang Feng <rh@vonng.com> - 0.1.1-1PGSTY
- Package Kyber for PostgreSQL 15 through 19.
