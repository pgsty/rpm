%global sname jsquery
%global pginstdir /usr/pgsql-%{pgmajorversion}
%global commit f43eabd5c5dad311894fb131a62999928743c726
%{!?llvm:%global llvm 1}

%if 0%{?pgmajorversion} != 19
%{error:this fallback package targets PostgreSQL 19}
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        1.2
Release:        1PGSTY%{?dist}
Summary:        JSON query language with GIN indexing for PostgreSQL
License:        PostgreSQL
URL:            https://github.com/postgrespro/jsquery
# Upstream PR 61 adds PG19 support after the ver_1.2 release.
Source0:        https://github.com/postgrespro/jsquery/archive/%{commit}.tar.gz#/%{sname}-%{version}-f43eabd.tar.gz

BuildRequires:  postgresql%{pgmajorversion}-devel bison flex
%if %llvm
BuildRequires:  llvm-devel >= 19.0
BuildRequires:  clang-devel >= 19.0
%global llvm_args LLVM_BINPATH=%{_bindir}
%else
%global llvm_args with_llvm=no
%endif
Requires:       postgresql%{pgmajorversion}-server

%description
JsQuery adds a query language and GIN operator classes for searching nested
PostgreSQL jsonb objects and arrays.

%package devel
Summary:        Development header for JsQuery
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
Header for extensions that use the JsQuery data type.

%prep
%setup -q -n %{sname}-%{commit}

%build
export PATH=%{pginstdir}/bin:$PATH
%{__make} USE_PGXS=1 %{llvm_args} distprep
%{__make} %{?_smp_mflags} USE_PGXS=1 %{llvm_args} enable_rpath=no

%install
mkdir -p %{buildroot}%{pginstdir}/include/server
PATH=%{pginstdir}/bin:$PATH %{__make} USE_PGXS=1 %{llvm_args} enable_rpath=no install DESTDIR=%{buildroot}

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

%files devel
%{pginstdir}/include/server/%{sname}.h

%changelog
* Tue Dec 08 2026 Ruohang Feng <rh@vonng.com> - 1.2-1PGSTY
- Package upstream commit f43eabd for the PostgreSQL 19 RPM gap.
