%global pname aws_s3
%global sname aws_s3
%global pginstdir /usr/pgsql-%{pgmajorversion}

Name:		%{sname}_%{pgmajorversion}
Version:	0.0.1
Release:	2PGSTY%{?dist}
Summary:	aws_s3 postgres extension to import/export data from/to s3
License:	Apache-2.0
URL:		https://github.com/chimpler/postgres-aws-s3
Source0:	%{sname}-%{version}.tar.gz
BuildArch:	noarch

BuildRequires:	postgresql%{pgmajorversion}-devel
Requires:	postgresql%{pgmajorversion}-server
Requires:	postgresql%{pgmajorversion}-plpython3
Requires:	python3-boto3

%description
Starting on Postgres version 11.1, AWS RDS added support for S3 import using the extension aws_s3.
It allows to import data from S3 within Postgres using the function aws_s3.table_import_from_s3 and export the data to S3 using the function aws_s3.query_export_to_s3.
In order to support development either on RDS or locally, we implemented our own aws_s3 extension that is
similar to the one provided in RDS. It was implemented in Python using the boto3 library.

%prep
%setup -q -n %{sname}-%{version}
echo "requires = 'plpython3u'" >> %{sname}.control

%build
PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags}

%install
%{__rm} -rf %{buildroot}
PATH=%{pginstdir}/bin:$PATH %{__make} %{?_smp_mflags} install DESTDIR=%{buildroot}

%files
%license LICENSE
%doc README.md
%{pginstdir}/share/extension/%{pname}.control
%{pginstdir}/share/extension/%{pname}*sql

%changelog
* Thu Dec 03 2026 Ruohang Feng <rh@vonng.com> - 0.0.1-2PGSTY
- Require PL/Python and boto3 and declare plpython3u in the extension control file.
- Package the upstream license and README.
- The 2024 entry labeled 1.0 packaged upstream version 0.0.1.

* Sat Aug 10 2024 Vonng <rh@vonng.com> - 1.0
- Initial RPM release, used by PGSTY/PIGSTY <https://pgsty.com>
