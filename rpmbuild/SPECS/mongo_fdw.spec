%global sname mongo_fdw

%global mongofdwmajver 5
%global mongofdwmidver 6
%global mongofdwminver 0
%global relver %{mongofdwmajver}_%{mongofdwmidver}_%{mongofdwminver}
%global pginstdir /usr/pgsql-%{pgmajorversion}

%{!?llvm:%global llvm 1}

%if %llvm
%global with_llvm_arg LLVM_BINPATH=%{_bindir}
%else
%global with_llvm_arg with_llvm=no
%endif

Name:		%{sname}_%{pgmajorversion}
Version:	%{mongofdwmajver}.%{mongofdwmidver}.%{mongofdwminver}
Release:	1PGSTY%{?dist}
License:	PostgreSQL AND LGPL-3.0-only
Summary:	PostgreSQL foreign data wrapper for MongoDB
URL:		https://github.com/EnterpriseDB/%{sname}
Source0:	%{sname}-REL-%{relver}.tar.gz
Patch0:		mongo_fdw-5.6.0-system-libraries.patch

BuildRequires:	postgresql%{pgmajorversion}-devel
BuildRequires:	json-c-devel pkgconfig

%if 0%{?suse_version} >= 1499
Requires:		libsnappy1 libbson-1_0-0 libmongoc-1_0-0
BuildRequires:		snappy-devel libbson-1_0-0-devel libmongoc-1_0-0-devel
BuildRequires:		libopenssl-devel
%else
Requires:	snappy
Requires:	mongo-c-driver-libs libbson
BuildRequires:	mongo-c-driver-devel snappy-devel
BuildRequires:	openssl-devel cyrus-sasl-devel krb5-devel
BuildRequires:	libbson-devel
%endif

%if %llvm
BuildRequires:	llvm-devel >= 19.0
BuildRequires:	clang-devel >= 19.0
%endif

Requires:	postgresql%{pgmajorversion}-server cyrus-sasl-lib

%description
This PostgreSQL extension implements a Foreign Data Wrapper (FDW) for MongoDB.

%prep
%setup -q -n %{sname}-REL-%{relver}
patch -p1 --fuzz=0 < %{PATCH0}

%build
# Use the packaged MongoDB and JSON libraries; autogen.sh downloads and
# installs additional libraries outside the RPM buildroot.

%if 0%{?fedora} || 0%{?rhel} >= 8
sed -i "s:^\(PG_CPPFLAGS.*\):\1 -I/usr/include/json-c -fPIC:g" Makefile
sed -i "s:\(^#include \"bson.h\"\):#include <bson.h>:g" mongo_fdw.c
sed -i "s:\(^#include \"bson.h\"\):#include <bson.h>:g" mongo_fdw.h
sed -i "s:\(^#include \"bson.h\"\)://\1:g" mongo_wrapper.h
%endif

PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} -f Makefile USE_PGXS=1 %{?_smp_mflags}

%install
%{__rm} -rf %{buildroot}

PATH=%{pginstdir}/bin:$PATH %{__make} %{with_llvm_arg} -f Makefile USE_PGXS=1 %{?_smp_mflags} install DESTDIR=%{buildroot}

# Install README file under PostgreSQL installation directory:
%{__install} -d %{buildroot}%{pginstdir}/share/extension
%{__install} -m 755 README.md %{buildroot}%{pginstdir}/share/extension/README-%{sname}.md
%{__rm} -f %{buildroot}%{_docdir}/pgsql/extension/README.md

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files
%defattr(644,root,root,755)
%doc LICENSE
%{pginstdir}/lib/%{sname}.so
%{pginstdir}/share/extension/README-%{sname}.md
%{pginstdir}/share/extension/%{sname}--*.sql
%{pginstdir}/share/extension/%{sname}.control

%if %llvm
%{pginstdir}/lib/bitcode/%{sname}.index.bc
%{pginstdir}/lib/bitcode/%{sname}/
%endif

%changelog
* Fri Nov 27 2026 Ruohang Feng <rh@vonng.com> - 5.6.0-1PGSTY
- Update to upstream 5.6.0.

* Sat Nov 21 2026 Vonng <rh@vonng.com> - 5.5.3-1PGSTY
- Support PostgreSQL 19 compilation and preserve legacy MongoDB JSON output.

* Thu Nov 19 2026 Ruohang Feng <rh@vonng.com> - 5.5.3-1PGSTY
- Use system MongoDB and JSON libraries without autogen network downloads.
- Use the installed LLVM tool directory for PGXS bitcode indexing.

* Fri Sep 04 2026 Vonng <rh@vonng.com> - %{mongofdwmajver}.%{mongofdwmidver}.%{mongofdwminver}-1PGSTY
- Align LLVM dependencies and the PGXS enablement toggle with pgrpms
- Merge extension bitcode into the main package and retire the llvmjit subpackage

* Mon Oct 27 2025 Vonng <rh@vonng.com> - 5.5.3
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
