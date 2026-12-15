# Mimus 19 RPM

[共享源码、构建顺序和实包测试](../kernels/README.md)

在 PGSTY 的 EL builder 进入 `rpmbuild/`。使用 `SPECS/mimus.spec` 构建主包、`mimus-19-devel` 和 `mimus-19-contrib`。每个外部扩展有自己的 `SPECS/mimus-<组件>.spec` 和同名功能包目标，以已装 SDK 独立构建。

```sh
make mimus-19-core
make mimus-19-install-sdk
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

`mimus-19-devel` 依赖 `redhat-rpm-config`，为 PGXS 提供发行版的编译与加固配置。在普通 shell 里用 `/usr/mimus-19/bin/pg_config` 构建外部插件，无需设置 `RPM_ARCH` 等打包变量。EL10 上通过 rpmbuild 构建 PGXS 扩展时，链接器仍写入扩展自身的 RPM 包名、版本和架构。

EL9、EL10 的 Mimus PostGIS 与 PGDG 的 `postgis37_19` 使用相同的 `geos315` 和 `proj98`。构建时从这两个版本的目录读取头文件与链接库，运行时也从对应目录加载。

从 `19.0.1-2PGSTY` 起，内核按 PGDG PostgreSQL 19 的配置编入 `io_uring`。Pigsty 的 `pg_io_method: auto` 为 Mimus 选择 `worker`，兼容已发布的 `19.0.1-1PGSTY`。使用新修订且运行环境允许 `io_uring` 时，可显式设置 `pg_io_method: io_uring`，启动后用 `SHOW io_method` 确认。

主包安装到 `/usr/mimus-19`。由部署方准备非 root 运行账户和 PGDATA。扩展保留上游版本，包管理器精确匹配它们构建时使用的内核包版本。安装后由实例管理员按需配置预加载并创建 SQL 扩展。MySQL、TDS 和 DocumentDB 各用独立实例。

## 19.0.2 正式版取源和包修订

主源码为社区 PostgreSQL 19.0。直接应用 [Mimus v19.0.2 发布的压缩补丁](https://github.com/pgsty/mimus/releases/download/v19.0.2/mimus-19.0.2.patch.gz)，重放后必须匹配签名标签的源码树。上游 [BUILD_DIGESTS.json](https://github.com/pgsty/mimus/releases/download/v19.0.2/BUILD_DIGESTS.json) 记录内核提交 `2b12cab18309`、PostgreSQL 基线、测试用扩展和校验值。内核的完整导出归档只用于核对。

正式配方统一使用 `10PGSTY`。内核合入 Babelfish 索引和选择性 pg_dump 修复。Babelfish 汇总补丁增加登录映射修复。pg_tde 和 Spock 沿用已核验的 r7 差异。所有扩展保持各自版本，并依赖当批内核和 SDK。

| 构建单元 | 共享源码 | Mimus 增量 | 编译前校验的 Git 树 |
| --- | --- | --- | --- |
| 内核、SDK、contrib | `postgresql-19.0.tar.gz` | `mimus-19.0.2.patch.gz` | `3d6f51aa6baf` |
| pg_tde | `percona-pg_tde19-2.3.0.tar.gz` | `mimus-19.0.1-r7-pg_tde.patch.gz` | `80c6eaeec31f` |
| Spock | `spock-5.0.15.tar.gz` | `mimus-19.0.1-r7-spock.patch.gz` | `91a1e1a44400` |
| Babelfish | `babelfish-extensions-a6e79da1.tar.gz` | `mimus-19.0.2-babelfish.patch.gz` | `a8c5d28bf379` |

[组件来源锁](mimus-19.sources.lock) 每组第一项是原包，后续 `.patch.gz` 按顺序重放。[重放锁](../kernels/pg-sources.json) 记录基线和增量的 SHA-256，以及应用打包适配前的完整结果树。pg_tde 的维护树 `291eb6f096ac` 包含 libkmip 提交引用 `1bf36d7ecdb8`，上表记录展开子模块后的树。标准工具归主包，`pg_tde_*` 专用工具归扩展包。

[pg_mysql 1.0](https://github.com/pgsty/pg_mysql/tree/1.0) 独立取源，使用 `pg_mysql-1.0.tar.gz`，提交 `56b7dcb6`，源码树 `ff5755dab978`。内核联测记录中的 `350a4d84` 缺少单表 UPDATE 的赋值顺序和行数修复，不能作为此归档的别名。pg_cron 仍允许使用校验值相同的旧文件名。

DocumentDB 保留备份补丁、libbson 和 jsonsl 声明。anon 3.4.0 和 vchord 1.5.0 使用各自的 Cargo.lock，可预填 Rust 1.100.1 的 Cargo 缓存后离线构建。anon 还需 cargo-pgrx 0.20.1。

只编 Spock 时，在已装配套 SDK 的 builder 上执行以下命令。按输出逐个运行 `pig build get -m <文件名>`，缺失项从本地权威目录补齐。将目标换成 `mimus-19-bundle` 可列出整套去重输入。

```sh
make -s kernel-inputs TARGETS=mimus-19-spock
make mimus-19-spock
```

扩展 spec 的 `Release` 独立于 `kernel_evr`。只修扩展时可单独递增该扩展修订，构建和运行仍精确匹配原 SDK 与内核。更换内核修订时须更新全部绑定并重建。整批候选按各自的发行约定统一修订。

在 RPM 仓库根目录用 `python3 bin/freeze-mimus.py src --deb ../deb` 核对两边配方。候选导出和离线复建见[来源与小版本升级](../kernels/README.md#来源与小版本升级)。

接入新的 PGXS 扩展时，登记源码摘要，为它添加独立 `mimus-<组件>.spec` 并注册 Makefile 目标。普通 C 扩展复用 `mimus-extension.sh` 的 PGXS 构建段。
