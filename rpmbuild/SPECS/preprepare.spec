%global pname pre_prepare
%global sname preprepare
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

Name:		%{sname}_%{pgmajorversion}
Version:	0.10
Release:	1PGSTY%{?dist}
Summary:	PostgreSQL prepare statements made pooling friendly
License:	PostgreSQL
URL:		https://github.com/dimitri/preprepare
Source0:	preprepare-%{version}.tar.gz

BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
%if %llvm
BuildRequires:	llvm-devel >= 19.0
BuildRequires:	clang-devel >= 19.0
%endif

Requires:	postgresql%{pgmajorversion}-server

%description
The pre_prepare module aims to prepare all your statements as soon as possible and in a way
that allows client queries not to bother at all and just call EXECUTE.

%prep
%setup -q -n %{sname}-%{version}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} %{?_smp_mflags}

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} %{?_smp_mflags} install DESTDIR=%{buildroot}

%files
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}*sql
%exclude /usr/lib/.build-id/*

%if %llvm
   %{pginstdir}/lib/bitcode/*
%endif

%changelog
* Fri Nov 27 2026 Ruohang Feng <rh@vonng.com> - 0.10-1PGSTY
- Update to upstream 0.10.

* Mon Nov 23 2026 Vonng <rh@vonng.com> - 0.9-3PGSTY
- Supersede the published split-bitcode build with a distinct RPM release.

* Fri Aug 14 2026 Vonng <rh@vonng.com> - 0.9-2PGSTY
- Align LLVM dependencies and the PGXS enablement toggle with pgrpms
- Merge extension bitcode into the main package and retire the llvmjit subpackage
- Rebuild with corrected license metadata.

* Mon Jul 29 2024 Vonng <rh@vonng.com> - 0.9
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
