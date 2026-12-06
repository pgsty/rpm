# Mimus 19 RPM

在 PGSTY 的 EL builder 进入 `rpmbuild/`。使用 `SPECS/mimus.spec` 构建主包、`mimus-19-devel` 和 `mimus-19-contrib`。

```sh
export MIMUS_INPUT=/var/tmp/mimus-r4-20261205/candidate/input
make mimus-19
dnf install ./RPMS/$(uname -m)/mimus-19-19*.rpm ./RPMS/$(uname -m)/mimus-19-devel-19*.rpm
```

源码按需从 builder 的 `SOURCES/`、`MIMUS_INPUT`、仓库的 `src` 镜像和 `SPECS/patches/` 取得。源码镜像的额外归档在远程 builder 上不可见时，只带入当前组件所需的文件。安装配方声明的 BuildRequires，按常规启用 PGSTY 构建仓库。RPM 与 SRPM 分别产出到 `RPMS/` 和 `SRPMS/`。[来源清单](mimus-19.sources.lock)

主包安装到 `/usr/mimus-19`。由部署方准备非 root 运行账户和 PGDATA。

来源清单记录 r4 原件或共享源码镜像文件及 SHA-256。
