%global pname pg_tre
%global sname pg_tre
%global pginstdir /usr/pgsql-%{pgmajorversion}
%{!?llvm:%global llvm 1}

%if 0%{?pgmajorversion} < 17 || 0%{?pgmajorversion} > 19
%{error:pg_tre is packaged for PostgreSQL 17 through 19}
%endif

%if %llvm
%global with_llvm_arg LLVM_BINPATH=%{_bindir}
%else
%global with_llvm_arg with_llvm=no
%endif

%if 0%{?rhel} >= 10
# TRE is linked statically; no private PostgreSQL library search path is needed.
# EL10 RPM payload checks reject the absolute RUNPATH supplied by PGXS.
%global pgxs_rpath_arg enable_rpath=no
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        4.6.7
Release:        1PGSTY%{?dist}
Summary:        Native index access method for approximate regular expressions
License:        MIT AND BSD-2-Clause
URL:            https://codeberg.org/gregburd/pg_tre
Source0:        %{sname}-%{version}.tar.gz
# Complete upstream release archive, including the pinned TRE and Lime sources:
# https://api.pgxn.org/dist/pg_tre/4.6.7/pg_tre-4.6.7.zip (normalized with GNU tar)
Patch0:         pg_tre-4.6.5-build-flags.patch

BuildRequires:  gcc make git autoconf automake libtool gettext-devel m4
BuildRequires:  postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
%if %llvm
BuildRequires:  llvm-devel >= 19.0
BuildRequires:  clang-devel >= 19.0
%endif
Requires:       postgresql%{pgmajorversion}-server
Provides:       bundled(tre) = 0.9.0

%description
pg_tre provides a native text index access method for approximate regular
expression matching, backed by compressed trigram postings and the TRE
matcher. It also supports regular expressions, LIKE and edit-distance
ordering. It uses generic WAL and needs no shared preload.

%prep
%setup -q -n %{sname}-%{version}
%patch0 -p1
cp vendor/tre/LICENSE LICENSE.tre
sed -n '1,/^ \*\//p' include/pg_tre/sparsemap.h > LICENSE.sparsemap

%build
%set_build_flags
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} %{?pgxs_rpath_arg} %{?_smp_mflags} \
    PG_CFLAGS="%{build_cflags}" PG_LDFLAGS="%{build_ldflags}"

%install
rm -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} %{?pgxs_rpath_arg} install DESTDIR=%{buildroot}

%files
%license LICENSE LICENSE.tre LICENSE.sparsemap NOTICE
%doc README.md CHANGELOG.md LIMITATIONS.md doc/pg_tre.md
%{pginstdir}/lib/%{pname}.so
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}--*.sql
%exclude /usr/lib/.build-id
%if %llvm
%{pginstdir}/lib/bitcode/%{pname}
%{pginstdir}/lib/bitcode/%{pname}.index.bc
%endif

%changelog
* Mon Dec 07 2026 Ruohang Feng <rh@vonng.com> - 4.6.7-1PGSTY
- Update to upstream 4.6.7.
- Keep distribution build flags for bundled TRE and Lime.

* Wed Nov 25 2026 Ruohang Feng <rh@vonng.com> - 4.6.6-1PGSTY
- Update to upstream 4.6.6.

* Sat Nov 21 2026 Ruohang Feng <rh@vonng.com> - 4.6.5-1PGSTY
- Update to upstream 4.6.5 for PostgreSQL 17 through 19.
- Rebase the vendored build flags patch with a canonical extension filename.

* Sat Nov 21 2026 Vonng <rh@vonng.com> - 4.6.4-1PGSTY
- Update to upstream 4.6.4 with PostgreSQL 19 support
- Use the complete PGXN source archive with pinned TRE and Lime

* Sat Nov 07 2026 Ruohang Feng <rh@vonng.com> - 4.6.2-1PGSTY
- Update to upstream 4.6.2 with the sparsemap cursor fix.
- Retain the build flags patch for the vendored TRE and Lime sources.

* Wed Nov 04 2026 Ruohang Feng <rh@vonng.com> - 4.6.1-1PGSTY
- Update to upstream 4.6.1.
- Disable the unused PGXS RUNPATH on EL10 for RPM payload checks.

* Thu Oct 29 2026 Ruohang Feng <rh@vonng.com> - 4.5.3-1PGSTY
- Update to upstream 4.5.3.
- Fix the bundled TRE approximate matcher denial of service.

* Sat Oct 24 2026 Ruohang Feng <rh@vonng.com> - 4.5.2-1PGSTY
- Update to upstream 4.5.2 with newline-anchor and release archive fixes.

* Fri Oct 23 2026 Vonng <rh@vonng.com> - 4.5.1-1PGSTY
- Initial RPM release for PostgreSQL 17 and 18
- Honor build flags for vendored components and preserve debug information
- Include PGXS bitcode in the main package
