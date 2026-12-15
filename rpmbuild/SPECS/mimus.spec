%global prefixdir /usr/mimus-19
%define _build_id_links none
%global __provides_exclude_from ^%{prefixdir}/lib/.*\.so.*$
%global __requires_exclude ^(libecpg(_compat)?|libpgtypes|libpq|libpqwalreceiver)\.so.*$

Name:           mimus-19
Version:        19.0.2
Release:        10PGSTY%{?dist}
Summary:        Mimus PostgreSQL 19 server and clients
License:        PostgreSQL
URL:            https://github.com/pgsty/mimus
Source0:        postgresql-19.0.tar.gz
Source2:        mimus-19.0.2.patch.gz
Source92:       pg-source.py
Source93:       pg-sources.json
Source94:       split-sdk.sh
BuildRequires:  python3 git-core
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
Requires:       krb5-devel openssl-devel systemtap-sdt-devel redhat-rpm-config

%description devel
Server headers, static libraries and PGXS from this Mimus build.

%package contrib
Summary:        Upstream PostgreSQL contrib modules for Mimus 19
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description contrib
Contributed modules from this kernel, including uuid-ossp and tsm_system_rows.

%prep
%setup -q -c -T -n kernel
python3 %{SOURCE92} mimus-19 %{_sourcedir} .
sed -i 's|"PostgreSQL \$PG_VERSION on |"PostgreSQL $PG_VERSION (Mimus %{version}) on |' configure configure.ac
# Keep RPM metadata on the binaries, but don't export the build-only GCC
# spec via pg_config --ldflags. It needs rpmbuild's RPM_ARCH and package EVR.
sed -i '/^STD_LDFLAGS :=/s|filter-out |filter-out -specs=/usr/lib/rpm/redhat/redhat-package-notes |' src/common/Makefile

%build
%set_build_flags
bash %{SOURCE1} build %{_smp_build_ncpus}

%install
bash %{SOURCE1} install %{_smp_build_ncpus} %{SOURCE94}
# PGXS extensions built by rpmbuild still get their own package notes.
sed -i 's|-specs=/usr/lib/rpm/redhat/redhat-package-notes|$(if $(RPM_PACKAGE_NAME),&)|g' \
    .mimus-install/sdk%{prefixdir}/lib/postgresql/pgxs/src/Makefile.global
# Each nondirectory payload path appears in exactly one package.
mkdir -p %{buildroot}
for part in runtime sdk contrib; do
    root="$PWD/.mimus-install/$part"
    cp -a "$root/." "%{buildroot}/"
    (cd "$root" && find usr ! -type d -printf '/%%p\n' | LC_ALL=C sort) > "$part.files"
done
(cd %{buildroot} && find usr/mimus-19 -type d -print | LC_ALL=C sort | sed 's|^|%%dir /|') >> runtime.files

%check
flags=$(%{buildroot}%{prefixdir}/bin/pg_config --ldflags)
case "$flags" in *redhat-package-notes*) echo "RPM metadata leaked into pg_config" >&2; exit 1 ;; esac

%files -f runtime.files
%license COPYRIGHT LICENSE

%files devel -f sdk.files

%files contrib -f contrib.files

%changelog
* Mon Dec 14 2026 Ruohang Feng <rh@vonng.com> - 19.0.2-10PGSTY
- Apply Mimus v19.0.2 with the Babelfish index and selective pg_dump fixes.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 19.0.1-7PGSTY
- Apply the official Mimus v19.0.1 patch to PostgreSQL 19.0.
- Keep build-only RPM package notes out of external SDK links.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 19.0.1-6PGSTY
- Keep the kernel, SDK and contrib together for the r7 release.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 19.0.1-5PGSTY
- Keep the kernel and SDK aligned with the repackaged r6 extensions.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 19.0.1-4PGSTY
- Package recovery and encrypted backup fixes from the verified r6 sources.

* Sat Dec 12 2026 Ruohang Feng <rh@vonng.com> - 19.0.1-3PGSTY
- Reproduce the frozen r4 kernel from PostgreSQL 19.0 and a verified delta.

* Fri Dec 11 2026 Ruohang Feng <rh@vonng.com> - 19.0.1-2PGSTY
- Enable io_uring and align optional build features with PGDG PostgreSQL 19.

* Sun Dec 06 2026 Ruohang Feng <rh@vonng.com> - 19.0.1-1PGSTY
- Identify Mimus in the PostgreSQL version banner.
- Package the frozen Mimus 19.0.1 kernel, development kit and upstream contrib.
