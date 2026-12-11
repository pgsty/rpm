# Mimus 19 RPM

在 PGSTY 的 EL builder 进入 `rpmbuild/`。使用 `SPECS/mimus.spec` 构建主包、`mimus-19-devel` 和 `mimus-19-contrib`。每个外部扩展有自己的 `SPECS/mimus-<组件>.spec` 和同名功能包目标，以已装 SDK 独立构建。

```sh
make mimus-19
dnf install ./RPMS/$(uname -m)/mimus-19-19*.rpm ./RPMS/$(uname -m)/mimus-19-devel-19*.rpm
make mimus-19-vector
```

源码按需从 builder 的 `SOURCES/`、`MIMUS_INPUT`、仓库的 `src` 镜像和 `SPECS/patches/` 取得。源码镜像的额外归档在远程 builder 上不可见时，只带入当前组件所需的文件。安装配方声明的 BuildRequires，按常规启用 PGSTY 构建仓库。RPM 与 SRPM 分别产出到 `RPMS/` 和 `SRPMS/`。切换扩展使用相同的 `make mimus-19-<组件>` 入口。[来源清单](mimus-19.sources.lock)

| 按需安装 | 额外的 Mimus 运行依赖 |
| --- | --- |
| `mimus-19-pgtde`、`mimus-19-mysql`、`mimus-19-spock` | 仅主包。TDE 专用工具随 pgtde，Spock 的输出插件和 spockctrl 随 spock |
| `mimus-19-babelfish` | contrib 提供 uuid-ossp，系统仓库提供 ANTLR 4.13.2 |
| `mimus-19-documentdb` | cron、contrib、vector、postgis。包含单节点引擎、Extended RUM 和已冻结的逻辑备份修复。MongoDB 协议网关另行部署 |
| `mimus-19-postgis`、`mimus-19-vector`、`mimus-19-anon`、`mimus-19-wal2json` | 仅主包。PostGIS 交付 geometry 和 topology，wal2json 由逻辑槽加载 |
| `mimus-19-vchord` | mimus-19-vector ≥ 0.8.0 |
| `mimus-19-cron`、`mimus-19-lolor`、`mimus-19-snowflake`、`mimus-19-pgaudit`、`mimus-19-pg-stat-monitor`、`mimus-19-set-user`、`mimus-19-credcheck` | 仅主包 |

安装匹配的 SDK 后，`make mimus-19-extensions` 可按清单构建全部 17 个外部组件。

EL9、EL10 的 Mimus PostGIS 与 PGDG 的 `postgis37_19` 使用相同的 `geos315` 和 `proj98`。构建时从这两个版本的目录读取头文件与链接库，运行时也从对应目录加载。

从 `19.0.1-2PGSTY` 起，内核按 PGDG PostgreSQL 19 的配置编入 `io_uring`。Pigsty 的 `pg_io_method: auto` 为 Mimus 选择 `worker`，兼容已发布的 `19.0.1-1PGSTY`。使用新修订且运行环境允许 `io_uring` 时，可显式设置 `pg_io_method: io_uring`，启动后用 `SHOW io_method` 确认。

主包安装到 `/usr/mimus-19`。由部署方准备非 root 运行账户和 PGDATA。扩展保留上游版本，包管理器精确匹配它们构建时使用的内核包版本。安装后由实例管理员按需配置预加载并创建 SQL 扩展。MySQL、TDS 和 DocumentDB 各用独立实例。

来源清单记录 r4 原件或共享源码镜像文件及 SHA-256。Spock 使用与 r4 同树的 `spock-5.0.15.tar.gz`。anon 和 vchord 使用共享镜像的 3.4.0 和 1.5.0 源码，19.0.1-2 批次使用 Rust 1.100.1。anon 还需 cargo-pgrx 0.20.1。两个 Rust 配方沿用 Cargo.lock，可预填 Cargo 缓存后离线构建。

接入新的 PGXS 扩展时，登记源码摘要，为它添加独立 `mimus-<组件>.spec` 并注册 Makefile 目标。普通 C 扩展复用 `mimus-extension.sh` 的 PGXS 构建段。
