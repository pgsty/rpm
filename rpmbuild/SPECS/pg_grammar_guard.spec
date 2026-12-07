%global sname pg_grammar_guard
%global pginstdir /usr/pgsql-%{pgmajorversion}

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:pg_grammar_guard supports PostgreSQL 15-19}
%endif

Name:           %{sname}_%{pgmajorversion}
Version:        0.5.0
Release:        1PGSTY%{?dist}
Summary:        Catalog-derived grammars and schema drift checks
License:        Apache-2.0
URL:            https://github.com/Manuelreyesbravo/pg_grammar_guard
Source0:        %{sname}-%{version}.tar.gz
# https://github.com/Manuelreyesbravo/pg_grammar_guard/archive/refs/tags/v0.5.0.tar.gz
BuildArch:      noarch

BuildRequires:  postgresql%{pgmajorversion}-devel pgdg-srpm-macros >= 1.0.27
Requires:       postgresql%{pgmajorversion}-server
Requires:       pg_living_assertions_%{pgmajorversion} >= 0.5.9

%description
pg_grammar_guard builds GBNF grammars and JSON Schema from PostgreSQL
catalog identifiers and detects changes to approved grammar definitions.
It uses pg_living_assertions to store and check approved baselines.
Constraining identifiers does not establish query semantic correctness.

%prep
%setup -q -n %{sname}-%{version}

%build
PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} all DOCS=

%install
PATH=%{pginstdir}/bin:$PATH %{__make} install DESTDIR=%{buildroot} DOCS=

%files
%license LICENSE
%doc README.md
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}--*.sql

%changelog
* Mon Dec 07 2026 Ruohang Feng <rh@vonng.com> - 0.5.0-1PGSTY
- Update to upstream 0.5.0.

* Fri Nov 27 2026 Ruohang Feng <rh@vonng.com> - 0.4.10-1PGSTY
- Update to upstream 0.4.10.

* Sat Oct 10 2026 Vonng <rh@vonng.com> - 0.4.9-1PGSTY
- Update to upstream 0.4.9 and its Apache-2.0 license.
- Require pg_living_assertions 0.5.9 or newer and retain all upgrade scripts.
- Select the PGXS all target instead of the upstream test-cluster default.

* Sat Sep 19 2026 Vonng <rh@vonng.com> - 0.4.1-1PGSTY
- Package upstream 0.4.1 for PostgreSQL 14 through 18
