%global prefixdir /usr/mimus-19
%define _build_id_links none
%global __provides_exclude_from ^%{prefixdir}/lib/.*\.so.*$
%global __requires_exclude ^(libecpg(_compat)?|libpgtypes|libpq|libpqwalreceiver)\.so.*$

Name:           mimus-19
Version:        19.0.1
Release:        2PGSTY%{?dist}
Summary:        Mimus PostgreSQL 19 server and clients
License:        PostgreSQL
URL:            https://github.com/pgsty/mimus
Source0:        mimus-19.0.1-r4-kernel.tgz
Source1:        mimus-kernel.sh
ExclusiveArch:  x86_64 aarch64
BuildRequires:  gcc gcc-c++ make perl bison flex readline-devel zlib-devel
BuildRequires:  openssl-devel libxml2-devel libxslt-devel libicu-devel
BuildRequires:  libuuid-devel lz4-devel libzstd-devel llvm-devel clang-devel
BuildRequires:  pkgconf-pkg-config liburing-devel numactl-devel libcurl-devel
BuildRequires:  krb5-devel openldap-devel pam-devel libselinux-devel systemd-devel
BuildRequires:  perl-ExtUtils-Embed python3-devel tcl-devel gettext systemtap-sdt-devel
BuildRequires:  perl-Test-Harness perl-IPC-Run perl-Test-Simple perl-Time-HiRes
Requires:       tzdata

%description
Mimus 19 server, client tools and private runtime libraries in /usr/mimus-19.

%package devel
Summary:        Headers and PGXS for building Mimus 19 extensions
Requires:       %{name}%{?_isa} = %{version}-%{release}
Requires:       krb5-devel openssl-devel systemtap-sdt-devel

%description devel
Server headers, static libraries and PGXS from this Mimus build.

%package contrib
Summary:        Upstream PostgreSQL contrib modules for Mimus 19
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description contrib
Contributed modules from this kernel, including uuid-ossp and tsm_system_rows.

%prep
echo 'b60407013e942d233cb6ac6ecccd656b2610920e7a9cd6ca86bb63c106de5461  %{SOURCE0}' | sha256sum -c -
%setup -q -n kernel
sed -i 's|"PostgreSQL \$PG_VERSION on |"PostgreSQL $PG_VERSION (Mimus %{version}) on |' configure configure.ac

%build
%set_build_flags
bash %{SOURCE1} build %{_smp_build_ncpus}

%install
bash %{SOURCE1} install %{_smp_build_ncpus}
# Each nondirectory payload path appears in exactly one package.
mkdir -p %{buildroot}
for part in runtime sdk contrib; do
    root="$PWD/.mimus-install/$part"
    cp -a "$root/." "%{buildroot}/"
    (cd "$root" && find usr ! -type d -printf '/%%p\n' | LC_ALL=C sort) > "$part.files"
done
(cd %{buildroot} && find usr/mimus-19 -type d -print | LC_ALL=C sort | sed 's|^|%%dir /|') >> runtime.files

%files -f runtime.files
%license COPYRIGHT

%files devel -f sdk.files

%files contrib -f contrib.files

%changelog
* Fri Dec 11 2026 Ruohang Feng <rh@vonng.com> - 19.0.1-2PGSTY
- Enable io_uring and align optional build features with PGDG PostgreSQL 19.

* Sun Dec 06 2026 Ruohang Feng <rh@vonng.com> - 19.0.1-1PGSTY
- Identify Mimus in the PostgreSQL version banner.
- Package the frozen Mimus 19.0.1 kernel, development kit and upstream contrib.
