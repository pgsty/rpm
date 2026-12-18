%global pname pg_stat_backtrace
%global sname pg_stat_backtrace
%global pginstdir /usr/pgsql-%{pgmajorversion}
%{!?llvm:%global llvm 1}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:pg_stat_backtrace only supports PostgreSQL 15 through 19 in PGSTY builds}
%endif

Name:		%{sname}_%{pgmajorversion}
Version:	1.0.1
Release:	1PGSTY%{?dist}
Summary:	Capture C-level backtraces of PostgreSQL processes
License:	PostgreSQL
URL:		https://github.com/Nickyoung0/pg_stat_backtrace
Source0:	%{sname}-%{version}.tar.gz
#           https://github.com/Nickyoung0/pg_stat_backtrace/archive/refs/tags/v1.0.1.tar.gz

BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:	gcc make pkgconf-pkg-config libunwind-devel
%if %llvm
BuildRequires:  llvm-devel >= 19.0
BuildRequires:  clang-devel >= 19.0
%global with_llvm_arg LLVM_BINPATH=%{_bindir}
%else
%global with_llvm_arg with_llvm=no
%endif
Requires:	postgresql%{pgmajorversion}-server
Requires:	libunwind

%description
pg_stat_backtrace exposes SQL functions to capture or log the C-level stack
backtrace of PostgreSQL processes on Linux using ptrace and libunwind. Runtime
use depends on host ptrace policy such as kernel.yama.ptrace_scope.

%prep
%setup -q -n %{sname}-%{version}

# EL x86_64 ships libunwind-ptrace.a with PC-relative references to
# _UPT_reg_offset. Bind these locally for both the link probe and PGXS.
%ifarch x86_64
%global unwind_ldflags PG_LDFLAGS=-Wl,-Bsymbolic
%endif

%build
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} PG_CONFIG=%{pginstdir}/bin/pg_config %{with_llvm_arg} enable_rpath=no %{?unwind_ldflags}

%install
%{__rm} -rf %{buildroot}
USE_PGXS=1 PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} install PG_CONFIG=%{pginstdir}/bin/pg_config %{with_llvm_arg} enable_rpath=no %{?unwind_ldflags} DESTDIR=%{buildroot}

%files
%license LICENSE
%doc README.md CHANGELOG.md SECURITY.md
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}--*.sql
%if %llvm
%{pginstdir}/lib/bitcode/%{pname}/
%{pginstdir}/lib/bitcode/%{pname}.index.bc
%endif
%exclude /usr/lib/.build-id
%exclude /usr/lib/.build-id/*
%exclude /usr/lib/.build-id/*/*

%changelog
* Fri Dec 18 2026 Ruohang Feng <rh@vonng.com> - 1.0.1-1PGSTY
- Update to 1.0.1 with upstream libunwind probing and PGXS bitcode.

* Sun Jun 14 2026 Vonng <rh@vonng.com> - 1.0.0-1PIGSTY
- Initial RPM release for upstream v1.0.0
