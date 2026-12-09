%if 0%{?pgmajorversion} > 19
%{error:unsupported PostgreSQL major version}
%endif

%global sname pllua
%global pginstdir /usr/pgsql-%{pgmajorversion}
%global plluangmajver 2
%global plluangmidver 0
%global plluangminver 12

%{!?llvm:%global llvm 1}

%if %llvm
%global with_llvm_arg %{nil}
%else
%global with_llvm_arg with_llvm=no
%endif

Summary:	Procedural language interface between PostgreSQL and Lua
Name:		%{sname}_%{pgmajorversion}
Version:	%{plluangmajver}.%{plluangmidver}.%{plluangminver}
Release:	1PGSTY%{?dist}
License:	MIT
Source0:	%{sname}-%{version}.tar.gz
%if 0%{?pgmajorversion} >= 18
Patch0:		pllua-2.0.12.patch
%endif
%if 0%{?pgmajorversion} == 19
# From postgresql-pllua 2.0.12-9 in the PGDG Debian repository.
Patch1:		pllua-2.0.12-trigger-spi.patch
Patch2:		pllua-2.0.12-pg19.patch
%global pg19_make_args enable_rpath=no LLVM_BINPATH=%{_bindir}
%endif
URL:		https://github.com/%{sname}/%{sname}

BuildRequires:	postgresql%{pgmajorversion}-devel
BuildRequires:	lua lua-devel
%if %llvm
BuildRequires:	llvm-devel >= 19.0
BuildRequires:	clang-devel >= 19.0
%endif

Requires:	postgresql%{pgmajorversion}-server
Requires:	postgresql%{pgmajorversion}-contrib
Requires:	lua-libs

%description
PL/Lua is a procedural language module for PostgreSQL that allows
server-side functions to be written in Lua.

%package devel
Summary:	PL/Lua development header files and libraries
Requires:	%{name}%{?_isa} = %{version}-%{release}

%description devel
This package includes development libraries for PL/Lua.

%prep
%setup -q -n %{sname}-REL_%{plluangmajver}_%{plluangmidver}_%{plluangminver}
%if 0%{?pgmajorversion} >= 18
%patch -P 0 -p1
%endif
%if 0%{?pgmajorversion} == 19
patch -p1 --fuzz=0 < %{PATCH1}
patch -p1 --fuzz=0 < %{PATCH2}
%endif

%build
export LUA_INCDIR="%{_includedir}"
LUALIB="-L%{libdir} -l lua" LUAC="%{_bindir}/luac" LUA="%{_bindir}/lua" \
	PATH=%{pginstdir}/bin:$PATH %{__make} %{?pg19_make_args} %{with_llvm_arg} USE_PGXS=1 %{?_smp_mflags}
LUALIB="-L%{libdir} -l lua" LUAC="%{_bindir}/luac" LUA="%{_bindir}/lua" \
	PATH=%{pginstdir}/bin:$PATH %{__make} %{?pg19_make_args} %{with_llvm_arg} -C hstore USE_PGXS=1 %{?_smp_mflags}

%install
%{__rm} -rf %{buildroot}
export LUA_INCDIR="%{_includedir}"
LUALIB="-L%{libdir} -l lua" LUAC="%{_bindir}/luac" LUA="%{_bindir}/lua" \
	PATH=%{pginstdir}/bin:$PATH %{__make} %{?pg19_make_args} %{with_llvm_arg} USE_PGXS=1 %{?_smp_mflags} \
	install DESTDIR=%{buildroot}
LUALIB="-L%{libdir} -l lua" LUAC="%{_bindir}/luac" LUA="%{_bindir}/lua" \
	PATH=%{pginstdir}/bin:$PATH %{__make} %{?pg19_make_args} %{with_llvm_arg} -C hstore USE_PGXS=1 %{?_smp_mflags} \
	install DESTDIR=%{buildroot}
%{__mkdir} -p %{buildroot}%{pginstdir}/doc/extension/
%{__cp} README.md %{buildroot}%{pginstdir}/doc/extension/README-%{sname}.md

%files
%license LICENSE
%defattr(644,root,root,755)
%{pginstdir}/doc/extension/README-%{sname}.md
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/%{sname}-*.sql
%{pginstdir}/share/extension/%{sname}.control
%{pginstdir}/share/extension/%{sname}u*.sql
%{pginstdir}/share/extension/%{sname}u.control
%{pginstdir}/lib/hstore_%{sname}.so
%{pginstdir}/share/extension/hstore_%{sname}-*.sql
%{pginstdir}/share/extension/hstore_%{sname}.control
%{pginstdir}/share/extension/hstore_%{sname}u-*.sql
%{pginstdir}/share/extension/hstore_%{sname}u.control

%if %llvm
%{pginstdir}/lib/bitcode/%{sname}*.bc
%dir %{pginstdir}/lib/bitcode/%{sname}
%{pginstdir}/lib/bitcode/%{sname}/*
%{pginstdir}/lib/bitcode/hstore_%{sname}.index.bc
%dir %{pginstdir}/lib/bitcode/hstore_%{sname}
%{pginstdir}/lib/bitcode/hstore_%{sname}/*
%endif

%files devel
%dir %{pginstdir}/include/server/extension/%{sname}
%{pginstdir}/include/server/extension/%{sname}/*

%changelog
* Tue Dec 08 2026 Ruohang Feng <rh@vonng.com> - 2.0.12-1PGSTY
- Backport PostgreSQL 19 and trigger transition table support for the PG19 build.

* Fri Sep 04 2026 Vonng <rh@vonng.com> - 2.0.12-1PGSTY
- Align LLVM dependencies and the PGXS enablement toggle with pgrpms
- Merge extension bitcode into the main package and retire the llvmjit subpackage

* Wed Jul 22 2026 Vonng <rh@vonng.com> - 2.0.12-7PIGSTY
- Build and package hstore transforms

* Tue Jul 21 2026 Vonng <rh@vonng.com> - 2.0.12-4PIGSTY
- Add PostgreSQL 18 compatibility

* Mon Jul 29 2024 Devrim Gündüz <devrim@gunduz.org> - 2.0.12-3PGDG
- Update LLVM dependencies
- Remove RHEL 7 support
