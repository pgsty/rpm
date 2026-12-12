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

Name:           %{sname}-%{pgmajorversion}-core
Version:        %{bbfversion}
Release:        %{bbf_release}PGSTY%{?dist}
Summary:        Babelfish PostgreSQL %{pgmajorversion} server and native modules
License:        Apache-2.0 AND PostgreSQL
URL:            https://github.com/babelfish-for-postgresql
Source0:        postgresql-%{pgversion}.tar.gz
Source1:        postgresql-%{pgversion}-babelfish-%{bbfversion}.patch.gz
BuildRequires:  glibc-devel, bison >= 2.3, flex >= 2.5.35, gettext >= 0.10.35
BuildRequires:  gcc-c++, readline-devel, zlib-devel >= 1.0.4, clang, llvm
BuildRequires:  clang-devel >= 19.0, llvm-devel >= 19.0
BuildRequires:  libselinux-devel >= 2.0.93, libxml2-devel, libxslt-devel, libuuid-devel
BuildRequires:  lz4-devel, libzstd-devel, libicu-devel, openldap-devel, pam-devel, python3-devel, tcl-devel
BuildRequires:  systemtap-sdt-devel, openssl-devel, systemd, systemd-devel
BuildRequires:  perl, perl-ExtUtils-Embed, perl(FindBin)
Requires:       systemd, lz4-libs, libzstd >= 1.4.0, /sbin/ldconfig, libicu, openssl-libs >= 1.1.1k, libxml2, tzdata
Requires(pre):  shadow-utils

Source90:       pg-source.py
Source91:       pg-sources.json
Source92:       split-sdk.sh
BuildRequires:  git-core python3
Conflicts:      babelfish-%{pgmajorversion} < %{version}-%{release}

%description
Private PostgreSQL kernel for babelfish-%{pgmajorversion}. External modules use the matching SDK.

%package -n babelfish-%{pgmajorversion}-devel
Summary:        Server headers, static libraries and PGXS for babelfish-%{pgmajorversion}
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       openssl-devel systemtap-sdt-devel
Conflicts:      babelfish-%{pgmajorversion} < %{version}-%{release}

%description -n babelfish-%{pgmajorversion}-devel
Development files for external modules targeting babelfish-%{pgmajorversion}.

%prep
%setup -q -T -c -n %{name}-%{version}
python3 %{SOURCE90} babelfish-%{pgmajorversion} %{_sourcedir} .
# Older source bundles rewrote the product name before packaging.
display_version=$(printf '%s' '%{bbfversion}' | tr '~' '-')
sed -E -i 's/(Babelfish|PostgreSQL) \$PG_VERSION on /PostgreSQL $PG_VERSION (Babelfish '"$display_version"') on /' configure configure.ac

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

./configure --enable-rpath \
--prefix=%{pginstdir} \
--includedir=%{pginstdir}/include \
--mandir=%{pginstdir}/share/man \
--datadir=%{pginstdir}/share \
--libdir=%{pginstdir}/lib \
--docdir=%{pginstdir}/doc \
--htmldir=%{pginstdir}/doc/html \
--with-system-tzdata=/usr/share/zoneinfo \
--with-lz4 \
--with-zstd \
--with-uuid=e2fs \
--with-libxml \
--with-libxslt \
--with-icu \
--with-llvm \
--with-python \
--with-tcl \
--with-openssl \
--with-pam \
--with-ldap \
--with-selinux \
--with-systemd \
--with-includes=/usr/include \
--with-libraries=%{_libdir} \
--enable-nls \
--enable-dtrace

display_version=$(printf '%s' '%{bbfversion}' | tr '~' '-')
grep -Fq "#define PG_VERSION_STR \"PostgreSQL %{pgversion} (Babelfish $display_version) on " src/include/pg_config.h
cd src/backend
MAKELEVEL=0 %{__make} submake-generated-headers
cd ../..
MAKELEVEL=0 %{__make} %{?_smp_mflags} world-bin

%install
export QA_RPATHS=0x0003
mkdir -p .parts/{runtime,sdk} %{buildroot}
%{__make} DESTDIR="$PWD/.parts/runtime" %{?_smp_mflags} install-world-bin
bash %{SOURCE92} .parts/runtime .parts/sdk %{pginstdir}
for part in runtime sdk; do
    cp -a .parts/$part/. %{buildroot}/
    (cd .parts/$part && find usr ! -type d -printf '/%%p\n' | LC_ALL=C sort) > "$part.files"
done
(cd %{buildroot} && find .%{pginstdir} -type d -printf '%%p\n' | sed 's|^\.|%%dir |' | LC_ALL=C sort) >> runtime.files

%check
test -x %{buildroot}%{pginstdir}/bin/postgres
test -s %{buildroot}%{pginstdir}/lib/postgresql/pgxs/src/makefiles/pgxs.mk

%files -f runtime.files
%doc README*
%license COPYRIGHT LICENSE.PostgreSQL

%files -n babelfish-%{pgmajorversion}-devel -f sdk.files

%pre
getent group postgres >/dev/null 2>&1 || groupadd -g 26 -r postgres >/dev/null 2>&1 || groupadd -r postgres >/dev/null 2>&1 || :
getent passwd postgres >/dev/null 2>&1 || useradd -M -g postgres -r -d /var/lib/pgsql -s /bin/bash -c "PostgreSQL Server" -u 26 postgres >/dev/null 2>&1 || useradd -M -g postgres -r -d /var/lib/pgsql -s /bin/bash -c "PostgreSQL Server" postgres >/dev/null 2>&1 || :

%post
/sbin/ldconfig

%postun
/sbin/ldconfig

%changelog
* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 7.0.0~alpha1-2PGSTY
- Build the kernel and SDK from a verified PostgreSQL delta.

* Mon Dec 07 2026 Ruohang Feng <rh@vonng.com> - %{version}-%{bbf_release}PGSTY
- Report the PostgreSQL base and Babelfish version in the SQL banner
%if 0%{?pgmajorversion} == 19
- Package the downstream Babelfish 7 alpha port on PostgreSQL 19.0
%endif

%if 0%{?pgmajorversion} == 18
* Sat Nov 28 2026 Ruohang Feng <rh@vonng.com> - 6.2.0-2PGSTY
- Backport upstream #5091 so TDS accepts the default PG18 TLS groups and cipher suites

%endif
* Tue Oct 06 2026 Ruohang Feng <rh@vonng.com> - 5.7.0-1PGSTY
- Refresh Babelfish 5.7.0 and 6.2.0 on PostgreSQL 17.11 and 18.6
- Build the kernel and bundled extensions with LLVM support
- Pass PG18 OpenSSL macros to C and bitcode builds and link ANTLR separately

* Tue Sep 08 2026 Ruohang Feng <rh@vonng.com> - 5.7.0-1PGSTY
- Preserve DWARF source paths for complete RPM debugsource packages
- Apply standard RPM compiler and linker flags
- Request the FindBin capability without switching EL8 Perl module streams

* Tue Sep 01 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 5.7.0-1PGSTY
- Update PG17 to Babelfish 5.7.0 on its PostgreSQL 17.10 source base
- Add the PG18 Babelfish 6.2.0 on its PostgreSQL 18.4 source base

* Mon Jul 06 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 5.4.0-1PIGSTY
- Bundle Babelfish PG 17.7 kernel and 5.4.0 core extensions into babelfish-17
