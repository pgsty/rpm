%global sname aiven_extras
%global pginstdir /usr/pgsql-%{pgmajorversion}
%{!?llvm:%global llvm 1}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 18
%{error:aiven_extras is packaged for PostgreSQL 15 through 18}
%endif

%if %llvm
%global with_llvm_arg LLVM_BINPATH=%{_bindir}
%else
%global with_llvm_arg with_llvm=no
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        1.1.22
Release:        1PGSTY%{?dist}
Summary:        PostgreSQL administration functions for delegated roles
License:        Apache-2.0
URL:            https://github.com/aiven/aiven-extras
Source0:        aiven-extras-%{version}.tar.gz
# https://github.com/aiven/aiven-extras/archive/refs/tags/1.1.22.tar.gz
# SHA256: 32ad02e5428de42e023bbc80795214c76d70a3f690668bdbce2ffa60ccc2de5f

BuildRequires:  gcc make
BuildRequires:  postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
%if %llvm
BuildRequires:  llvm-devel >= 19.0
BuildRequires:  clang-devel >= 19.0
%endif
Requires:       postgresql%{pgmajorversion}-server
# The install script binds functions directly to $libdir/dblink.
Requires:       postgresql%{pgmajorversion}-contrib

%description
aiven_extras lets administrators delegate selected logical replication
and session-level auto_explain operations to non-superusers. Review the
function grants before delegating access.

%prep
%setup -q -n aiven-extras-%{version}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} %{?_smp_mflags}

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
%exclude /usr/lib/.build-id

%changelog
* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 1.1.22-1PGSTY
- Package aiven_extras for PostgreSQL 15 through 18.
