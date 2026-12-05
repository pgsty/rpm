%{!?pgmajorversion:%global pgmajorversion 19}
%if 0%{?pgmajorversion} == 19
%global pgversion 19.0
%global ivoryversion 6.0
%else
%if 0%{?pgmajorversion} != 18
%{error:IvorySQL kernels are packaged for PostgreSQL 18 and 19}
%endif
%global pgversion 18.6
%global ivoryversion 5.6
%endif
%global sname ivorysql-%{pgmajorversion}
%global pgbaseinstdir /usr/ivory-%{pgmajorversion}
# Private PostgreSQL ABI under a fork prefix, not a system libpq provider.
%global __provides_exclude_from ^%{pgbaseinstdir}/lib/.*\\.so.*$
%global __requires_exclude ^(libecpg(_compat)?|libpgtypes|libpq|libpqwalreceiver)\\.so.*$
%global ivory_contrib ivorysql_ora ora_btree_gin ora_btree_gist

%define _build_id_links none

Name:           %{sname}
Version:        %{ivoryversion}
Release:        1PGSTY%{?dist}
Summary:        IvorySQL %{ivoryversion} PostgreSQL %{pgmajorversion} kernel
License:        Apache-2.0 AND PostgreSQL
URL:            https://github.com/IvorySQL/IvorySQL
Source0:        ivorysql-%{ivoryversion}.tar.gz
Patch0:         ivorysql-sequence-parser-mode.patch

BuildRequires:  glibc-devel, bison >= 2.3, flex >= 2.5.35, gettext >= 0.10.35
BuildRequires:  gcc-c++, readline-devel, zlib-devel >= 1.0.4
BuildRequires:  libselinux-devel >= 2.0.93, libxml2-devel, libxslt-devel, libuuid-devel
BuildRequires:  lz4-devel, libzstd-devel, libicu-devel, openldap-devel, pam-devel, python3-devel, tcl-devel
BuildRequires:  liburing-devel, numactl-devel
BuildRequires:  systemtap-sdt-devel, openssl-devel, systemd, systemd-devel, krb5-devel
BuildRequires:  clang, llvm, clang-devel, llvm-devel
%if 0%{?rhel} >= 10
BuildRequires:  perl, perl-ExtUtils-Embed, perl-FindBin, perl-interpreter
%elif 0%{?rhel} == 9
BuildRequires:  perl, perl-ExtUtils-Embed, perl-FindBin
%else
BuildRequires:  perl-interpreter < 4:5.30
BuildRequires:  perl-devel, perl(ExtUtils::Embed), perl(ExtUtils::MakeMaker)
%endif
Requires:       systemd, lz4-libs, libzstd >= 1.4.0, liburing, numactl-libs, /sbin/ldconfig, libicu, openssl-libs >= 1.1.1k, libxml2, tzdata
Requires:       krb5-libs, openldap, pam, readline, zlib
Requires(pre):  shadow-utils

%description
IvorySQL %{ivoryversion} is an Oracle-compatible PostgreSQL fork based on
PostgreSQL %{pgversion}. This package ships a single complete IvorySQL
runtime, development headers, PGXS files, and bundled contrib extensions under
%{pgbaseinstdir}.

%prep
%setup -q -c -T
tar --strip-components=1 -xzf %{SOURCE0}
%patch -P 0 -p1

%build
%set_build_flags
CFLAGS="${CFLAGS:-%optflags}"
CFLAGS=`echo $CFLAGS | xargs -n 1 | grep -v ffast-math | xargs -n 100`
LDFLAGS="$LDFLAGS -Wl,--as-needed"; export LDFLAGS
export CFLAGS

./configure --enable-rpath \
--prefix=%{pgbaseinstdir} \
--bindir=%{pgbaseinstdir}/bin \
--includedir=%{pgbaseinstdir}/include \
--mandir=%{pgbaseinstdir}/share/man \
--datadir=%{pgbaseinstdir}/share \
--libdir=%{pgbaseinstdir}/lib \
--docdir=%{pgbaseinstdir}/doc \
--htmldir=%{pgbaseinstdir}/doc/html \
--with-extra-version=" (IvorySQL %{ivoryversion})" \
--with-system-tzdata=/usr/share/zoneinfo \
--with-lz4 \
--with-zstd \
--with-liburing \
--with-libnuma \
--with-uuid=e2fs \
--with-libxml \
--with-libxslt \
--with-icu \
--with-llvm \
--with-gssapi \
--with-perl \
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

cd src/backend
MAKELEVEL=0 %{__make} submake-generated-headers
cd ../..
MAKELEVEL=0 %{__make} %{?_smp_mflags} world-bin
MAKELEVEL=0 %{__make} %{?_smp_mflags} -C contrib
for dir in %{ivory_contrib}; do
    MAKELEVEL=0 %{__make} %{?_smp_mflags} -C contrib/${dir} all
done

%install
%{__rm} -rf %{buildroot}
%{__make} DESTDIR=%{buildroot} VERBOSE=1 %{?_smp_mflags} install-world-bin
%{__make} DESTDIR=%{buildroot} VERBOSE=1 %{?_smp_mflags} -C contrib install
for dir in %{ivory_contrib}; do
    %{__make} DESTDIR=%{buildroot} VERBOSE=1 -C contrib/${dir} install
done

%files
%doc README.md README_CN.md HISTORY Notice
%license COPYRIGHT LICENSE
%{pgbaseinstdir}/lib/*
%{pgbaseinstdir}/bin/*
%{pgbaseinstdir}/share/*
%{pgbaseinstdir}/include/*
%doc %{pgbaseinstdir}/doc/*

%pre
getent group postgres >/dev/null 2>&1 || groupadd -g 26 -r postgres >/dev/null 2>&1 || groupadd -r postgres >/dev/null 2>&1 || :
getent passwd postgres >/dev/null 2>&1 || useradd -M -g postgres -r -d /var/lib/pgsql -s /bin/bash -c "PostgreSQL Server" -u 26 postgres >/dev/null 2>&1 || useradd -M -g postgres -r -d /var/lib/pgsql -s /bin/bash -c "PostgreSQL Server" postgres >/dev/null 2>&1 || :

%post
/sbin/ldconfig

%postun
/sbin/ldconfig

%changelog
* Sat Dec 05 2026 Ruohang Feng <rh@vonng.com> - 6.0-1PGSTY
- Add the IvorySQL 6.0 kernel and bundled contrib for PostgreSQL 19.
- Preserve the sequence syntax guard in PostgreSQL parser mode.

* Sat Sep 19 2026 Ruohang Feng <rh@vonng.com> - 5.6-1PGSTY
- Update to IvorySQL 5.6 based on PostgreSQL 18.6

* Wed Sep 09 2026 Ruohang Feng <rh@vonng.com> - 5.4-1PGSTY
- Restrict Oracle sequence syntax to the Oracle parser mode

* Wed Sep 09 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 5.4-1PGSTY
- Install embedded Perl build dependencies from the existing EL8 module stream

* Sun Jul 05 2026 Ruohang Feng (Vonng) <rh@vonng.com> - 5.4-1PIGSTY
- Add IvorySQL 5.4 PostgreSQL 18 kernel package
- Build a single complete package under /usr/ivory-18 with PGDG-like options
