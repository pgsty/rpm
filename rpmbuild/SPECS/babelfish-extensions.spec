%global sname babelfish
%{!?pgmajorversion:%global pgmajorversion 17}
%if 0%{?pgmajorversion} == 18
%{!?pgversion:%global pgversion 18.6}
%{!?bbfversion:%global bbfversion 6.2.0}
%global bbf_release 4
%elif 0%{?pgmajorversion} == 19
%{!?pgversion:%global pgversion 19.0}
%{!?bbfversion:%global bbfversion 7.0.0~alpha1}
%global bbf_release 2
%elif 0%{?pgmajorversion} == 17
%{!?pgversion:%global pgversion 17.11}
%{!?bbfversion:%global bbfversion 5.7.0}
%global bbf_release 3
%else
%{error:babelfish supports pgmajorversion 17, 18 or 19}
%endif
%global sourceversion %{pgversion}-%{bbfversion}
%global pginstdir /usr/babelfish-%{pgmajorversion}
# Private PostgreSQL ABI under a fork prefix, not a system libpq provider.
%global __provides_exclude_from ^%{pginstdir}/lib/.*\\.so.*$
%global __requires_exclude ^(libecpg(_compat)?|libpgtypes|libpq|libpqwalreceiver)\\.so.*$
%global bbf_prefix_map -fmacro-prefix-map=%{_builddir}/%{name}-%{version}=.

Name:           %{sname}-%{pgmajorversion}
Version:        %{bbfversion}
Release:        %{bbf_release}PGSTY%{?dist}
Summary:        Babelfish T-SQL and TDS with matching PostgreSQL runtime
License:        Apache-2.0 AND PostgreSQL
URL:            https://github.com/babelfish-for-postgresql/babelfish_extensions
%if 0%{?pgmajorversion} == 19
Source0:        babelfish-extensions-a6e79da1.tar.gz
Source1:        babelfish-extensions-%{bbfversion}.patch.gz
%else
Source0:        babelfish-extensions-%{bbfversion}-pg%{pgmajorversion}.tar.gz
%endif
Source90:       pg-source.py
Source91:       pg-sources.json
%if 0%{?pgmajorversion} == 18
Patch0:         babelfish-6.2.0-pg18-tds-tls.patch
%endif
BuildRequires:  %{name}-devel%{?_isa} = %{version}-%{release}
BuildRequires:  gcc gcc-c++ make git-core python3 perl libicu-devel libxml2-devel
BuildRequires:  clang-devel >= 19.0, llvm-devel >= 19.0
BuildRequires:  antlr4-runtime413-devel >= 4.13.2
BuildRequires:  bison, flex, cmake
%if 0%{?rhel} >= 10
BuildRequires:  java-21-openjdk-headless
%else
BuildRequires:  java-17-openjdk-headless
%endif
Requires:       %{name}-core%{?_isa} = %{version}-%{release}
Requires:       antlr4-runtime413 >= 4.13.2

%description
The four Babelfish extensions, built together with the installed SDK.

%prep
%setup -c -T -q -n %{name}-%{version}
python3 %{SOURCE90} %{name}-extensions %{_sourcedir} .
test -s %{pginstdir}/lib/postgresql/pgxs/src/backend/parser/gram.y
%if 0%{?pgmajorversion} == 18
%patch -P 0 -p1
%endif
# Keep ANTLR off PGXS's bitcode list and out of CMake's inherited LDFLAGS.
sed -i 's|^OBJS += antlr/libantlr_tsql.a$|SHLIB_LINK += antlr/libantlr_tsql.a\nSHLIB_PREREQS += antlr/libantlr_tsql.a|' \
  contrib/babelfishpg_tsql/Makefile
sed -i -e 's/Oid[[:space:]]*function_id;/Oid			function_id = InvalidOid;/' \
  contrib/babelfishpg_tsql/src/procedures.c

%build
%set_build_flags
CFLAGS="${CFLAGS:-%optflags} %{bbf_prefix_map}"
CFLAGS=`echo $CFLAGS | xargs -n 1 | grep -v ffast-math | xargs -n 100`
%if 0%{?pgmajorversion} >= 18
CPPFLAGS="${CPPFLAGS:-} -DHAVE_OPENSSL_INIT_SSL -DHAVE_BIO_METH_NEW"
if printf 'int main(void) { return 0; }' | \
   %{__cc} -x c -Wno-error=missing-variable-declarations -c -o /dev/null - \
   >/dev/null 2>&1; then
  CFLAGS="$CFLAGS -Wno-error=missing-variable-declarations"
fi
%endif
CXXFLAGS="${CXXFLAGS:-%optflags} %{bbf_prefix_map}"
LDFLAGS="$LDFLAGS -Wl,--as-needed"; export LDFLAGS
export CFLAGS CXXFLAGS CPPFLAGS

export PATH=%{pginstdir}/bin:$PATH
export PG_CONFIG=%{pginstdir}/bin/pg_config USE_PGXS=1
export PG_SRC=%{pginstdir}/lib/postgresql/pgxs
export ANTLR4_JAVA_BIN=/usr/bin/java
export ANTLR4_RUNTIME_LIB=-lantlr4-runtime
export ANTLR4_RUNTIME_INCLUDE_DIR=%{_includedir}/antlr4-runtime
export ANTLR4_RUNTIME_LIB_DIR=%{_libdir}
export cmake=/usr/bin/cmake
export PG_CXXFLAGS="${PG_CXXFLAGS:-} %{bbf_prefix_map} -Wno-error=overloaded-virtual"
export PG_CFLAGS="${PG_CFLAGS:-} %{bbf_prefix_map} -Wno-error=date-time -Wno-error=stringop-overflow"
export CFLAGS="$CFLAGS -Wno-error=date-time -Wno-error=stringop-overflow"

sed -ri 's#SET \(MYDIR /usr/local/include/antlr4-runtime/\)#SET (MYDIR %{_includedir}/antlr4-runtime/)#' \
  contrib/babelfishpg_tsql/antlr/CMakeLists.txt
sed -ri 's#^export ANTLR4_RUNTIME_INCLUDE_DIR=.*#export ANTLR4_RUNTIME_INCLUDE_DIR=%{_includedir}/antlr4-runtime#' \
  contrib/babelfishpg_tsql/Makefile
sed -ri 's#^export ANTLR4_RUNTIME_LIB_DIR=.*#export ANTLR4_RUNTIME_LIB_DIR=%{_libdir}#' \
  contrib/babelfishpg_tsql/Makefile

# Replace the fault injection test object with a runtime stub. PGXS auto-discovers
# all C files here, and PG18 links the test object into the main TDS module.
cat > contrib/babelfishpg_tds/src/backend/fault_injection/fault_injection_stub.c <<'EOF'
#include "postgres.h"
#include "src/include/faultinjection.h"

static void
noop_fault(void *arg, int *num_occurrences)
{
	(void) arg;
	if (num_occurrences != NULL && *num_occurrences > 0)
		(*num_occurrences)--;
}

TEST_TYPE_LIST =
{
	{ TestType, "Test", NIL },
	{ ParseHeaderType, "TDS request header", NIL },
	{ PreParsingType, "TDS pre-parsing", NIL },
	{ ParseRpcType, "TDS RPC Parsing", NIL },
	{ PostParsingType, "TDS post-parsing", NIL },
	{ InvalidType, "", NIL }
};

TEST_LIST =
{
	{ "noop_fault", TestType, 0, &noop_fault },
	{ "", InvalidType, 0, NULL }
};
EOF
if [ -f contrib/babelfishpg_tds/src/backend/fault_injection/fault_injection_tests.c ]; then
  mv contrib/babelfishpg_tds/src/backend/fault_injection/fault_injection_tests.c \
     contrib/babelfishpg_tds/src/backend/fault_injection/fault_injection_tests.c.disabled
fi

%{__make} -C contrib/babelfishpg_tsql src/pltsql_node/pltsql_nodetags.h src/pl_gram.h src/backend_parser/gram-backend.h src/backend_parser/kwlist_d.h
%{__make} -C contrib/babelfishpg_money %{?_smp_mflags}
%{__make} -C contrib/babelfishpg_common %{?_smp_mflags}
%{__make} -C contrib/babelfishpg_tds %{?_smp_mflags}
%{__make} -C contrib/babelfishpg_tsql antlr/libantlr_tsql.a cmake=/usr/bin/cmake
if [ ! -d contrib/babelfishpg_tsql/antlr/antlr4cpp_generated_src/TSqlLexer ]; then
  mkdir -p contrib/babelfishpg_tsql/antlr/antlr4cpp_generated_src
  cp -a contrib/babelfishpg_tsql/antlr/CMakeFiles/antlr_tsql.dir/antlr4cpp_generated_src/TSqlLexer \
        contrib/babelfishpg_tsql/antlr/CMakeFiles/antlr_tsql.dir/antlr4cpp_generated_src/TSqlParser \
        contrib/babelfishpg_tsql/antlr/antlr4cpp_generated_src/
fi
%{__make} -C contrib/babelfishpg_tsql cmake=/usr/bin/cmake

%install
%if 0%{?rhel} >= 10
# Keep the private libpq RUNPATH and the standard libdir used by PL/Python.
export QA_RPATHS=0x0003
%endif
%{__rm} -rf %{buildroot}

export PATH=%{pginstdir}/bin:$PATH
export PG_CONFIG=%{pginstdir}/bin/pg_config USE_PGXS=1
export PG_SRC=%{pginstdir}/lib/postgresql/pgxs
export ANTLR4_JAVA_BIN=/usr/bin/java
export ANTLR4_RUNTIME_LIB=-lantlr4-runtime
export ANTLR4_RUNTIME_INCLUDE_DIR=%{_includedir}/antlr4-runtime
export ANTLR4_RUNTIME_LIB_DIR=%{_libdir}
export cmake=/usr/bin/cmake

%{__make} -C contrib/babelfishpg_money install DESTDIR=%{buildroot} \
  pkglibdir=%{pginstdir}/lib/postgresql datadir=%{pginstdir}/share/postgresql
%{__make} -C contrib/babelfishpg_common install DESTDIR=%{buildroot} \
  pkglibdir=%{pginstdir}/lib/postgresql datadir=%{pginstdir}/share/postgresql
%{__make} -C contrib/babelfishpg_tsql install DESTDIR=%{buildroot} \
  pkglibdir=%{pginstdir}/lib/postgresql datadir=%{pginstdir}/share/postgresql
%{__make} -C contrib/babelfishpg_tds install DESTDIR=%{buildroot} \
  pkglibdir=%{pginstdir}/lib/postgresql datadir=%{pginstdir}/share/postgresql

%check
for ext in money common tds tsql; do
  test -s %{buildroot}%{pginstdir}/share/postgresql/extension/babelfishpg_$ext.control
done

%files
%license LICENSE*
%{pginstdir}

%changelog
* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - %{version}-%{bbf_release}PGSTY
- Build the four Babelfish extensions with the matching installed SDK.
