%global sname plprofiler
%global pginstdir /usr/pgsql-%{pgmajorversion}
%{!?llvm:%global llvm 1}

%if 0%{?pgmajorversion} != 19
%{error:this fallback package targets PostgreSQL 19}
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        4.2.5
Release:        1PGSTY%{?dist}
Summary:        PL/pgSQL function profiler for PostgreSQL
License:        Artistic-1.0
URL:            https://github.com/bigsql/plprofiler
Source0:        https://github.com/bigsql/plprofiler/archive/refs/tags/REL4_2_5.tar.gz#/%{sname}-%{version}.tar.gz
# Upstream commit 3177286, also shipped by Debian in plprofiler 4.2.5-6.
Patch0:         plprofiler-4.2.5-pg19.patch

BuildRequires:  postgresql%{pgmajorversion}-devel
%if %llvm
BuildRequires:  llvm-devel >= 19.0
BuildRequires:  clang-devel >= 19.0
%global llvm_args LLVM_BINPATH=%{_bindir}
%else
%global llvm_args with_llvm=no
%endif
Requires:       %{name}-server%{?_isa} = %{version}-%{release}

%description
The PL/pgSQL profiler records execution times and call stacks for functions.
This package installs the server module and its documentation.

%package server
Summary:        PostgreSQL server module for plprofiler
Requires:       postgresql%{pgmajorversion}-server

%description server
Server library and SQL definitions for collecting PL/pgSQL profiling data.

%prep
%setup -q -n %{sname}-REL4_2_5
patch -p1 --fuzz=0 < %{PATCH0}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} USE_PGXS=1 %{llvm_args} enable_rpath=no

%install
PATH=%{pginstdir}/bin:$PATH %{__make} USE_PGXS=1 %{llvm_args} enable_rpath=no install DESTDIR=%{buildroot}

%files
%license LICENSE
%doc README.md plprofiler.conf.sample
%if %llvm
%{pginstdir}/lib/bitcode/%{sname}/
%{pginstdir}/lib/bitcode/%{sname}.index.bc
%endif

%files server
%license LICENSE
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}--*.sql

%changelog
* Tue Dec 08 2026 Ruohang Feng <rh@vonng.com> - 4.2.5-1PGSTY
- Package the server extension with upstream PostgreSQL 19 support.
