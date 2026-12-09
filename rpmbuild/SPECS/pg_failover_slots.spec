%if 0%{?pgmajorversion} > 19
%{error:unsupported PostgreSQL major version}
%endif

%global pname pg_failover_slots
%global sname pg_failover_slots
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
Version:	1.2.1
Release:	2PGSTY%{?dist}
Summary:	PG Failover Slots extension
License:	PostgreSQL
URL:		https://github.com/EnterpriseDB/pg_failover_slots
Source0:	pg_failover_slots-%{version}.tar.gz
%if 0%{?pgmajorversion} == 19
# Upstream PR 68, also shipped by Debian in pg-failover-slots 1.2.1-3.
Patch0:		pg_failover_slots-1.2.1-pg19.patch
%global pg19_make_args enable_rpath=no
%endif

BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
%if %llvm
BuildRequires:	llvm-devel >= 19.0
BuildRequires:	clang-devel >= 19.0
%endif

Requires:	postgresql%{pgmajorversion}-server

%description
PG Failover Slots is for anyone with Logical Replication Slots on
Postgres databases that are also part of a Physical Streaming Replication architecture.

Since logical replication slots are only maintained on the primary node,
 downstream subscribers don't receive any new changes from a newly promoted primary until the slot is created,
which is unsafe because the information that includes which data a subscriber has confirmed receiving and
which log data still needs to be retained for the subscriber will have been lost, resulting in an unknown gap
in data changes. PG Failover Slots makes logical replication slots usable across a physical failover using the following features:

Copies any missing replication slots from the primary to the standby
Removes any slots from the standby that aren't found on the primary
Periodically synchronizes the position of slots on the standby based on the primary
Ensures that selected standbys receive data before any of the logical slot walsenders can send data to consumers
PostgreSQL 11 or higher is required.

%prep
%setup -q -n %{sname}-%{version}
%if 0%{?pgmajorversion} == 19
patch -p1 --fuzz=0 < %{PATCH0}
%endif

%build
PATH=%{pginstdir}/bin:$PATH %{__make} %{?pg19_make_args} %{with_llvm_arg} %{?_smp_mflags}

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH %{__make} %{?pg19_make_args} %{with_llvm_arg} %{?_smp_mflags} install DESTDIR=%{buildroot}

%files
%doc README.md
%{pginstdir}/lib/%{pname}.so
%exclude /usr/lib/.build-id/*
%exclude %{pginstdir}/doc/extension/README.md

%if %llvm
   %{pginstdir}/lib/bitcode/*
%endif

%changelog
* Tue Dec 08 2026 Ruohang Feng <rh@vonng.com> - 1.2.1-2PGSTY
- Backport the PostgreSQL 19 slot API changes for the PG19 build.

* Sat Nov 21 2026 Ruohang Feng <rh@vonng.com> - 1.2.1-2PGSTY
- Keep PostgreSQL 19 disabled after regression review; omit the unaccepted patch.

* Fri Aug 14 2026 Vonng <rh@vonng.com> - 1.2.1-2PGSTY
- Align LLVM dependencies and the PGXS enablement toggle with pgrpms
- Merge extension bitcode into the main package and retire the llvmjit subpackage
- Align the RPM release with the Debian license metadata rebuild.

* Sun Apr 12 2026 Vonng <rh@vonng.com> - 1.2.1-1PIGSTY
- Fix assertion failure while synchronizing logical replication slots on standby
- https://github.com/EnterpriseDB/pg_failover_slots/releases/tag/v1.2.1
* Mon Oct 27 2025 Vonng <rh@vonng.com> - 1.2.0-1PIGSTY
* Mon Oct 14 2024 Vonng <rh@vonng.com> - 1.1.0-1PIGSTY
* Sat Aug 10 2024 Vonng <rh@vonng.com> - 1.0.1-1PIGSTY
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
