%global pname pgroonga
%global sname pgroonga
%global pginstdir /usr/pgsql-%{pgmajorversion}

%global groonga_min_version 16.2.0-1PGSTY

%if 0%{?pgmajorversion} < 15 || 0%{?pgmajorversion} > 19
%{error:pgroonga supports PostgreSQL 15 through 19}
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

Name:		%{sname}_%{pgmajorversion}
Version:	4.1.1
Release:	3PGSTY%{?dist}
Summary:	Fast full-text search plugin for PostgreSQL based on Groonga
Group:		Applications/Text
License:	PostgreSQL
URL:		https://pgroonga.github.io/
Source0:	pgroonga-%{version}.tar.gz

BuildRequires:	ccache
BuildRequires:	gcc
%if 0%{?rhel} == 8
BuildRequires:	gcc-toolset-15-gcc gcc-toolset-15-annobin-plugin-gcc
%endif
BuildRequires:	groonga-devel >= %{groonga_min_version}
BuildRequires:	make
BuildRequires:	meson
BuildRequires:	msgpack-devel
BuildRequires:	ninja-build
BuildRequires:	postgresql%{pgmajorversion}-devel
BuildRequires:	xxhash-devel
#BuildRequires:	libpq-devel

Requires:	groonga-libs >= %{groonga_min_version}
Requires:	msgpack
Requires:	postgresql%{pgmajorversion}-server
Requires:	xxhash-libs

%description
This package provides a fast full-text search plugin for PostgreSQL based on Groonga

%prep
%setup -q -n pgroonga-%{version}

%build
%if 0%{?rhel} == 8
# Match the compiler used by Groonga headers (including __bf16).
source /opt/rh/gcc-toolset-15/enable
export CC=/opt/rh/gcc-toolset-15/root/usr/bin/gcc
%endif
%set_build_flags
%if 0%{?rhel} == 8
export CFLAGS="$CFLAGS -std=gnu17"
%endif
# Upstream Meson builds shared modules only; it has no LLVM bitcode target.
meson setup build \
  -Dinstall_to_postgresql=true \
  -Dmessage_pack=enabled \
  -Dtest=false \
  -Dxxhash=enabled \
  -Dpg_config=%{pginstdir}/bin/pg_config
meson compile -C build %{?_smp_mflags}

%install
DESTDIR=$RPM_BUILD_ROOT meson install -C build

mkdir -p $RPM_BUILD_ROOT%{_sysconfdir}/logrotate.d/
cat > $RPM_BUILD_ROOT%{_sysconfdir}/logrotate.d/%{sname}_%{pgmajorversion} <<EOF
/var/lib/pgsql/*/data/pgroonga.log {
    weekly
    missingok
    rotate 10
    compress
    delaycompress
    notifempty
    su postgres postgres
}
EOF

%files
%doc README.md COPYING
%config(noreplace) %{_sysconfdir}/logrotate.d/%{sname}_%{pgmajorversion}
%{pginstdir}/bin/pgroonga-generate-primary-maintainer-service.sh
%{pginstdir}/bin/pgroonga-generate-primary-maintainer-timer.sh
%{pginstdir}/bin/pgroonga-primary-maintainer.sh
%{pginstdir}/share/extension/*.control
%{pginstdir}/share/extension/*.sql
%{pginstdir}/share/pgroonga/
%{pginstdir}/lib/*.so

%changelog
* Fri Dec 18 2026 Ruohang Feng <rh@vonng.com> - 4.1.1-3PGSTY
- Rebuild PGroonga and pgroonga_database against Groonga 16.2.0.

* Tue Dec 15 2026 Ruohang Feng <rh@vonng.com> - 4.1.1-2PGSTY
- Rebuild PGroonga and pgroonga_database against Groonga 16.1.9.

* Fri Dec 11 2026 Ruohang Feng <rh@vonng.com> - 4.1.1-1PGSTY
- Update pgroonga and pgroonga_database to upstream 4.1.1.
- Use the Groonga build linked to Arrow and Arrow Compute 26.

* Tue Dec 01 2026 Ruohang Feng <rh@vonng.com> - 4.1.0-5PGSTY
- Rebuild against Groonga 16.1.8.

* Fri Oct 30 2026 Ruohang Feng <rh@vonng.com> - 4.1.0-4PGSTY
- Rebuild against Groonga 16.1.5 on EL8, EL9 and EL10.
- Use release 4 on EL9 and release 2 on EL8/EL10 after prior publication.
- Match GCC Toolset 15 on EL8 to the rebuilt Groonga headers.

* Thu Oct 22 2026 Ruohang Feng <rh@vonng.com> - 4.1.0-3PGSTY
- Rebuild on EL9 against Groonga 16.1.4.

* Thu Oct 15 2026 Vonng <rh@vonng.com> - 4.1.0-2PGSTY
- Rebuild EL9 packages against the repaired Groonga system simdjson ABI.
- Require the fixed EL9 Groonga release and allow later upstream releases.

* Sat Oct 10 2026 Vonng <rh@vonng.com> - 4.1.0-1PGSTY
- Update pgroonga and pgroonga_database to upstream 4.1.0.
- Retain the Meson build and the supported Groonga 15.1 ABI baseline.

* Fri Oct 02 2026 Ruohang Feng <rh@vonng.com> - 4.0.9-1PGSTY
- Update to 4.0.9.

* Mon Aug 31 2026 Vonng <rh@vonng.com> - 4.0.8-1PGSTY
- Build with the upstream Meson workflow and retain Groonga 15.1 ABI support
* Wed Oct 29 2025 Vonng <rh@vonng.com> - 4.0.4-1PIGSTY
* Tue Feb 11 2025 Vonng <rh@vonng.com> - 4.0.0-1PIGSTY
* Sat Dec 21 2024 Vonng <rh@vonng.com> - 3.2.5-1PIGSTY
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
