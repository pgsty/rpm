%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:pljs supports PostgreSQL 15 through 19}
%endif

%global pname pljs
%global sname pljs
%global pginstdir /usr/pgsql-%{pgmajorversion}

%ifarch ppc64 ppc64le s390 s390x armv7hl
 %if 0%{?rhel} && 0%{?rhel} == 7
  %{!?llvm:%global llvm 0}
 %else
  %{!?llvm:%global llvm 1}
 %endif
%else
 %{!?llvm:%global llvm 1}
%endif

%if %llvm
%global with_llvm_arg LLVM_BINPATH=%{_bindir}
%else
%global with_llvm_arg with_llvm=no
%endif

%if 0%{?rhel} >= 10
# EL10 rejects the unused PostgreSQL library RUNPATH added by PGXS.
%global pgxs_rpath_arg enable_rpath=no
%endif

Name:		%{sname}_%{pgmajorversion}
Version:	1.0.7
Release:	1PGSTY%{?dist}
Summary:	Trusted JavaScript Language Extension for PostgreSQL
License:	PostgreSQL AND MIT
URL:		https://github.com/plv8/%{sname}
Source0:	%{sname}-%{version}.tar.gz
#           https://api.pgxn.org/dist/pljs/1.0.7/pljs-1.0.7.zip

BuildRequires:	patch
BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
%if %llvm
BuildRequires:	llvm-devel >= 19.0
BuildRequires:	clang-devel >= 19.0
%endif

Requires:	postgresql%{pgmajorversion}-server

%description
PLJS is a trusted JavaScript language extension for PostgreSQL.
It is compact, lightweight, and fast, using the QuickJS JavaScript engine.
PLJS can be used for stored procedures, triggers, and more.

%prep
%setup -q -n %{sname}-%{version}
cp -p deps/quickjs/LICENSE LICENSE.quickjs

%build
%set_build_flags
# The upstream stamp applies the bundled patches before building QuickJS.
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} %{?pgxs_rpath_arg} %{?_smp_mflags}

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} %{?pgxs_rpath_arg} %{?_smp_mflags} install DESTDIR=%{buildroot}

%files
%license LICENSE LICENSE.quickjs
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}*sql
%exclude /usr/lib/.build-id/*

%if %llvm
   %{pginstdir}/lib/bitcode/*
%endif

%changelog
* Mon Dec 14 2026 Ruohang Feng <rh@vonng.com> - 1.0.7-1PGSTY
- Update to 1.0.7 and let upstream apply all three bundled QuickJS patches.
- Omit the unused PGXS RUNPATH on EL10.

* Sat Dec 05 2026 Ruohang Feng <rh@vonng.com> - 1.0.6-1PGSTY
- Update to 1.0.6 and enable PostgreSQL 19.
- Apply the two bundled upstream QuickJS patches to the PGXN sources.

* Fri Sep 04 2026 Vonng <rh@vonng.com> - 1.0.5-1PGSTY
- Align LLVM dependencies and the PGXS enablement toggle with pgrpms
- Merge extension bitcode into the main package and retire the llvmjit subpackage

* Sat Feb 07 2026 Vonng <rh@vonng.com> - 1.0.5-1PIGSTY
- https://github.com/plv8/pljs/releases/tag/v1.0.5
* Fri Jan 16 2026 Vonng <rh@vonng.com> - 1.0.4-1PIGSTY
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
