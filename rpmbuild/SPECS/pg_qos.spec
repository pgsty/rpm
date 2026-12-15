%global pname qos
%global sname pg_qos
%global pginstdir /usr/pgsql-%{pgmajorversion}
%global postgis_package postgis37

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
Version:	1.1.0
Release:	2PGSTY%{?dist}
Summary:	QoS resource governor extension for PostgreSQL
License:	GPL-3.0-only
URL:		https://github.com/procyberian/pg_qos/tree/fd3462b7fa81f8bb8aed2113a1f75bcf0e5dfe00
# Original upstream: https://github.com/appstonia/pg_qos
# Matching source tree (archive root differs):
# https://github.com/procyberian/pg_qos/archive/fd3462b7fa81f8bb8aed2113a1f75bcf0e5dfe00.tar.gz
Source0:	pg_qos-%{version}.tar.gz
Patch0:        pg_qos-1.1.0-pg19-compat.patch

BuildRequires:	binutils
BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
%if %llvm
BuildRequires:	llvm-devel >= 19.0
BuildRequires:	clang-devel >= 19.0
%endif

Requires:	postgresql%{pgmajorversion}-server
Recommends: %{postgis_package}_%{pgmajorversion}

%description
QoS is a PostgreSQL extension that provides resource governance for sessions
and queries. It can cap CPU usage, work_mem, and concurrent transaction/statement
limits per role and database.

%prep
%setup -q -n %{sname}-%{version}

%patch -P 0 -p1

%build
# qos.so has no private PostgreSQL library dependency. EL10 rejects the
# redundant PGXS RUNPATH in the extension module.
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} enable_rpath=no %{?_smp_mflags}

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} enable_rpath=no %{?_smp_mflags} install DESTDIR=%{buildroot}

%check
if readelf -d %{buildroot}%{pginstdir}/lib/%{pname}.so | grep -Eq '\((RPATH|RUNPATH)\)'; then
    exit 1
fi

%files
%doc README.md
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}*sql
%exclude /usr/lib/.build-id/*

%if %llvm
   %{pginstdir}/lib/bitcode/*
%endif

%changelog
* Tue Dec 15 2026 Ruohang Feng <rh@vonng.com> - 1.1.0-2PGSTY
- Remove the unused PGXS RUNPATH rejected by EL10.
- Record a matching source tree for the original 1.1.0 archive.

* Sat Nov 21 2026 Vonng <rh@vonng.com> - 1.1.0-1PGSTY
- Adapt PostgreSQL 19 APIs while preserving earlier PostgreSQL paths

* Mon Aug 31 2026 Vonng <rh@vonng.com> - 1.1.0-1PGSTY
- Align LLVM dependencies and the PGXS enablement toggle with pgrpms
- Merge extension bitcode into the main package and retire the llvmjit subpackage
- Bump to 1.1.0

* Wed Mar 05 2025 Vonng <rh@vonng.com> - 1.0.0
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
