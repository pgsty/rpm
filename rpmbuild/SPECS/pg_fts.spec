%global pname pg_fts
%global sname pg_fts
%global pginstdir /usr/pgsql-%{pgmajorversion}
%global llvm_binpath /usr/bin

%if 0%{?pgmajorversion} < 17 || 0%{?pgmajorversion} > 19
%{error:pg_fts only supports PostgreSQL 17 through 19}
%endif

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
Version:	1.18.7
Release:	1PGSTY%{?dist}
Summary:	Full-text search with BM25 ranking for PostgreSQL
License:	PostgreSQL AND MIT
URL:		https://codeberg.org/gregburd/pg_fts
Source0:	%{sname}-%{version}.tar.gz
#           https://codeberg.org/gregburd/pg_fts/archive/v1.18.7.tar.gz
# Repacked with GNU tar to use a versioned archive root.

BuildRequires:	postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
BuildRequires:	gcc
%if %llvm
BuildRequires:	llvm-devel >= 19.0
BuildRequires:	clang-devel >= 19.0
%endif

Requires:	postgresql%{pgmajorversion}-server

%description
pg_fts provides BM25 and BM25F relevance ranking, a dedicated inverted-index
access method, and boolean, phrase, NEAR, prefix, fuzzy, and regex queries.

%prep
%setup -q -n %{sname}-%{version}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} %{?pgxs_rpath_arg} LLVM_BINPATH=%{llvm_binpath} %{?_smp_mflags}

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} %{?pgxs_rpath_arg} LLVM_BINPATH=%{llvm_binpath} %{?_smp_mflags} install DESTDIR=%{buildroot}

%files
%license LICENSE
%doc README.md CHANGELOG.md ROADMAP.md doc/MIGRATING_FROM_PG_TEXTSEARCH.md
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}--*.sql

%if %llvm
%{pginstdir}/lib/bitcode/%{pname}*
%endif

%changelog
* Mon Dec 14 2026 Ruohang Feng <rh@vonng.com> - 1.18.7-1PGSTY
- Update to 1.18.7 with bundled sparsemap 5.10.0.
- Omit the unused PGXS RUNPATH on EL10.

* Mon Dec 07 2026 Ruohang Feng <rh@vonng.com> - 1.18.6-1PGSTY
- Update to upstream 1.18.6.

* Sat Dec 05 2026 Ruohang Feng <rh@vonng.com> - 1.18.5-1PGSTY
- Update to upstream 1.18.5.

* Wed Nov 25 2026 Ruohang Feng <rh@vonng.com> - 1.18.1-1PGSTY
- Update to upstream 1.18.1.

* Sat Nov 21 2026 Vonng <rh@vonng.com> - 1.18.0-1PGSTY
- Update to upstream 1.18.0 with PostgreSQL 19 support

* Thu Nov 19 2026 Ruohang Feng <rh@vonng.com> - 1.17.0-1PGSTY
- Update to upstream 1.17.0.
- Use the installed LLVM tool directory for PGXS bitcode indexing.

* Thu Nov 05 2026 Ruohang Feng <rh@vonng.com> - 1.16.0-1PGSTY
- Update to upstream 1.16.0 and preserve the complete SQL upgrade chain.

* Tue Nov 03 2026 Ruohang Feng <rh@vonng.com> - 1.15.2-1PGSTY
- Update to upstream 1.15.2.

* Fri Oct 30 2026 Ruohang Feng <rh@vonng.com> - 1.15.1-1PGSTY
- Update to upstream 1.15.1.

* Thu Oct 29 2026 Ruohang Feng <rh@vonng.com> - 1.14.3-1PGSTY
- Update to upstream 1.14.3.
- Fix ranked-scan backend crashes and BM25 scorer out-of-bounds reads.

* Tue Oct 27 2026 Ruohang Feng <rh@vonng.com> - 1.14.2-1PGSTY
- Update to upstream 1.14.2.

* Wed Oct 21 2026 Ruohang Feng <rh@vonng.com> - 1.14.1-1PGSTY
- Update to upstream 1.14.1.

* Thu Oct 15 2026 Ruohang Feng <rh@vonng.com> - 1.13.0-1PGSTY
- Update to upstream 1.13.0.

* Sat Oct 10 2026 Vonng <rh@vonng.com> - 1.12.0-1PGSTY
- Update to upstream 1.12.0 and retain the complete SQL upgrade chain.

* Fri Oct 02 2026 Ruohang Feng <rh@vonng.com> - 1.9.0-1PGSTY
- Update to 1.9.0.

* Tue Sep 29 2026 Vonng <rh@vonng.com> - 1.8.5-1PGSTY
- Update to upstream 1.8.5

* Sat Sep 19 2026 Vonng <rh@vonng.com> - 1.8.3-1PGSTY
- Update to 1.8.3

* Mon Aug 31 2026 Vonng <rh@vonng.com> - 1.5.3-1PGSTY
- Align LLVM dependencies and the PGXS enablement toggle with pgrpms
- Merge extension bitcode into the main package and retire the llvmjit subpackage
- Bump to 1.5.3
- Use the official Codeberg archive root

* Mon Jul 20 2026 Vonng <rh@vonng.com> - 0.2.0-1PIGSTY
- Initial RPM release for upstream PGXN 0.2.0
- Package PostgreSQL 17 and 18 builds with LLVM bitcode subpackages
