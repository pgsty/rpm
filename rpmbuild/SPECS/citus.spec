%global pginstdir /usr/pgsql-%{pgmajorversion}
%global _build_id_links none
%global sname citus

%{!?llvm:%global llvm 1}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:citus supports PostgreSQL 15 through 19}
%endif

%if 0%{?pgmajorversion} >= 17
%global citus_version 15.0.0
%global citus_release 1
%else
%global citus_release 9
%if 0%{?pgmajorversion} == 15
%global citus_version 13.6.0
%else
%global citus_version 14.4.1
%endif
%endif

%if %llvm
%global with_llvm_arg LLVM_BINPATH=%{_bindir}
%else
%global with_llvm_arg with_llvm=no
%endif

Summary:	PostgreSQL extension that transforms Postgres into a distributed database
Name:		%{sname}_%{pgmajorversion}
Version:	%{citus_version}
Release:	%{citus_release}PGSTY%{?dist}
License:	AGPL-3.0-only
URL:		https://github.com/citusdata/%{sname}
Source0:    %{sname}-%{version}.tar.gz
#Source0:	https://github.com/citusdata/%%{sname}/archive/v%%{version}.tar.gz

BuildRequires:	postgresql%{pgmajorversion}-devel libxml2-devel
BuildRequires:	libxslt-devel openssl-devel pam-devel readline-devel
BuildRequires:	libcurl-devel pgdg-srpm-macros lz4-devel libzstd-devel krb5-devel
%if %llvm
BuildRequires:	llvm-devel >= 19.0
BuildRequires:	clang-devel >= 19.0
%endif

Requires:	postgresql%{pgmajorversion}-server

%description
Citus horizontally scales PostgreSQL across commodity servers
using sharding and replication. Its query engine parallelizes
incoming SQL queries across these servers to enable real-time
responses on large datasets.

Citus extends the underlying database rather than forking it,
which gives developers and enterprises the power and familiarity
of a traditional relational database. As an extension, Citus
supports new PostgreSQL releases, allowing users to benefit from
new features while maintaining compatibility with existing
PostgreSQL tools. Note that Citus supports many (but not all) SQL
commands.

%package devel
Summary:	Citus development header files and libraries
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description devel
This package includes development libraries for Citus.

%prep
%setup -q -n %{sname}-%{version}

%build
%configure PG_CONFIG=%{pginstdir}/bin/pg_config
%ifarch x86_64
%if 0%{?rhel} == 9
# EL9 x86_64 PGXS injects -flto=auto, which can trip nested make jobserver
# handling in the columnar build.
echo 'override CFLAGS += -fno-lto' >> Makefile.global
%endif
%endif
make %{with_llvm_arg} %{?_smp_mflags}

%install
make %{with_llvm_arg} install DESTDIR=%{buildroot}
# Install documentation with a better name:
%{__mkdir} -p %{buildroot}%{pginstdir}/doc/extension
%{__cp} README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%files
%defattr(-,root,root,-)
%doc CHANGELOG.md
%license LICENSE
%doc %{pginstdir}/doc/extension/README-%{sname}.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/lib/%{sname}_columnar.so
%{pginstdir}/lib/%{sname}_pgoutput.so
%{pginstdir}/lib/%{sname}_wal2json.so
%dir %{pginstdir}/lib/%{sname}_decoders/
%{pginstdir}/lib/%{sname}_decoders/pgoutput.so
%{pginstdir}/lib/%{sname}_decoders/wal2json.so
%{pginstdir}/share/extension/%{sname}-*.sql
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}_columnar-*.sql
%{pginstdir}/share/extension/columnar-*.sql
%{pginstdir}/share/extension/%{sname}_columnar.control

%if %llvm
    %{pginstdir}/lib/bitcode/%{sname}*.bc
    %{pginstdir}/lib/bitcode/%{sname}/*.bc
    %{pginstdir}/lib/bitcode/%{sname}/*/*.bc
    %{pginstdir}/lib/bitcode/%{sname}_columnar/*
    %{pginstdir}/lib/bitcode/%{sname}_pgoutput/*
    %{pginstdir}/lib/bitcode/%{sname}_wal2json/*
%endif

%files devel
%defattr(-,root,root,-)
%{pginstdir}/include/server/citus_version.h
%{pginstdir}/include/server/distributed/*.h

%changelog
* Sat Dec 05 2026 Ruohang Feng <rh@vonng.com> - 15.0.0-1PGSTY
- Build Citus 15.0.0 and columnar for PostgreSQL 17 through 19.
- Upstream has no extension update path from 14.3-1 to 15.0-1 for
  either citus or citus_columnar.

* Sat Dec 05 2026 Ruohang Feng <rh@vonng.com> - 14.4.1-9PGSTY
- Build upstream 14.4.1 for PostgreSQL 16.

* Sat Dec 05 2026 Ruohang Feng <rh@vonng.com> - 13.6.0-9PGSTY
- Build upstream 13.6.0 for PostgreSQL 15.

* Sat Oct 24 2026 Vonng <rh@vonng.com> - 14.3.0-9PGSTY
- Update PostgreSQL 16-18 to upstream 14.3.0
- Keep PostgreSQL 15 on Citus 13.5.0

* Sat Oct 24 2026 Vonng <rh@vonng.com> - 13.5.0-9PGSTY
- Package upstream 13.5.0 with the established 9PGSTY release revision
- Align supported PostgreSQL versions with upstream 15-17
- Declare the LZ4 build dependency required by the default configuration

* Sun Sep 06 2026 Vonng <rh@vonng.com> - 14.2.0-9PGSTY
- Preserve the established Citus release revision for the production matrix
- Align LLVM dependencies and the PGXS enablement toggle with pgrpms
- Merge extension bitcode into the main package and retire the llvmjit subpackage

* Fri Aug 07 2026 Vonng <rh@vonng.com> - 14.2.0-1PIGSTY
- Update to upstream 14.2.0

* Wed Jul 01 2026 Vonng <rh@vonng.com> - 14.1.0-1PIGSTY
- Update to upstream 14.1.0 with PostgreSQL 18 support
- Use system llvm-lto path for builder LLVM version compatibility
- Disable GCC LTO on EL9 x86_64 to avoid columnar nested make jobserver failures

* Wed Feb 18 2026 Vonng <rh@vonng.com> - 14.0.0-4PIGSTY
- Rebuild release for latest packaging updates
* Thu Feb 12 2026 Vonng <rh@vonng.com> - 14.0.0-3PIGSTY
* Sun Jan 25 2026 Vonng <rh@vonng.com> - 14.0.0-2PIGSTY
* Fri Jan 16 2026 Vonng <rh@vonng.com> - 14.0.0-1PIGSTY
* Tue Nov 11 2025 Vonng <rh@vonng.com> - 13.2.0-8PIGSTY
* Tue Jun 24 2025 Vonng <rh@vonng.com> - 13.1.0-9PIGSTY
* Sat Apr 05 2025 Vonng <rh@vonng.com> - 13.0.3-9PIGSTY
* Thu Mar 20 2025 Vonng <rh@vonng.com> - 13.0.2-9PIGSTY
- https://github.com/citusdata/citus/blob/release-13.0/CHANGELOG.md
* Sun Feb 09 2025 Vonng <rh@vonng.com> - 13.0.1-9PIGSTY
- Bump to 13.0.1 and drop PostgreSQL 14 support
* Thu Jan 23 2025 Vonng <rh@vonng.com> - 13.0.0-9PIGSTY
- Bump to 13.0.0 with PostgreSQL 17 support
* Tue Dec 24 2024 Vonng <rh@vonng.com> - 12.1.6-9PIGSTY
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
