# 自编译内核的 SELECT version() 清单

2026-12-07。RPM 和 DEB 共用下面的 SQL 验收值。固定前缀为 `PostgreSQL <PG 基线> (<产品名> <产品版本>)`，随后接 ` on …` 和平台信息。产品标签只出现一次。

## 全平台构建与取回

17 组内核覆盖 7 种系统的 x86_64 和 aarch64，238 个组合均通过安装验证。212 个组合在生产批次中新建，26 个复用了同一镜像上已验证的代表性构建，复用时逐项核对源码、有效配方及二进制 SHA-256。

| 系统 | x86_64 | aarch64 | 两架构取回合计 |
|---|---:|---:|---:|
| Rocky Linux 9.9 | 17/17 | 17/17 | 118 RPM |
| Rocky Linux 10.3 | 17/17 | 17/17 | 118 RPM |
| Debian 12.15 | 17/17 | 17/17 | 84 DEB/DDEB |
| Debian 13.7 | 17/17 | 17/17 | 84 DEB/DDEB |
| Ubuntu 22.04.5 | 17/17 | 17/17 | 84 DEB/DDEB |
| Ubuntu 24.04.5 | 17/17 | 17/17 | 84 DEB/DDEB |
| Ubuntu 26.04.1 | 17/17 | 17/17 | 84 DEB/DDEB |

RPM 仓库的 `yum/` 收到 236 个包，含 84 个 debuginfo 和 68 个 debugsource。DEB 仓库的 `apt/` 收到 420 个包，其中 210 个是 dbgsym。656 个文件共 14.32 GiB。取回后逐包核对元数据和 SHA-256，各内核均核对实测 SQL 长版本、短版本、`server_version_num`、服务端 ELF build ID 和对应的 DWARF 调试符号。

IvorySQL 2.3 的 RPM 和 DEB 均应用了 PostgreSQL 15 对 libxml2 错误回调的兼容修复。在 Rocky 10.3 双架构上，GCC 14 和 libxml2 2.12 构建通过，XML 检查对有效文档返回 `t`，对无效文档返回 `f`。

Babelfish 的 DEB 配方为默认使用 C++14 的 Clang 显式指定 C++17，使其能够编译依赖 ANTLR 的 T-SQL bitcode。Ubuntu 26.04 的 TDS 源码适配只给缺少 `const` 的声明补上限定符。Babelfish 17、18、19 的 42 个组合均通过 FreeTDS 登录查询。

## 各内核版本与首轮验证

首轮验证覆盖 5 组新增内核、10 组横幅修订，并复用了同日 IvorySQL 18、19 的代表性构建。下表列出全平台通用的 SQL 前缀和首轮验证所用的架构。包版本的 `PGSTY` 后附加 RPM 发行版后缀或 DEB 系统代号，例如 `.el9` 和 `~noble`。

| 内核包 | 包版本及修订 | SELECT version() 实测前缀 | Rocky Linux 9.9 RPM | Ubuntu 24.04.5 DEB |
|---|---|---|---|---|
| `ivorysql-15` | `2.3-1PGSTY` | `PostgreSQL 15.3 (IvorySQL 2.3)` | aarch64 | x86_64 |
| `ivorysql-16` | `3.4-1PGSTY` | `PostgreSQL 16.4 (IvorySQL 3.4)` | aarch64 | x86_64 |
| `ivorysql-17` | `4.6-1PGSTY` | `PostgreSQL 17.6 (IvorySQL 4.6)` | aarch64 | aarch64 |
| `ivorysql-18` | `5.6-2PGSTY` | `PostgreSQL 18.6 (IvorySQL 5.6)` | x86_64 | x86_64 |
| `ivorysql-19` | `6.0-2PGSTY` | `PostgreSQL 19.0 (IvorySQL 6.0)` | aarch64 | aarch64 |
| `babelfish-17` | `5.7.0-2PGSTY` | `PostgreSQL 17.11 (Babelfish 5.7.0)` | aarch64 | aarch64 |
| `babelfish-18` | `6.2.0-3PGSTY` | `PostgreSQL 18.6 (Babelfish 6.2.0)` | x86_64 | x86_64 |
| `babelfish-19` | `7.0.0~alpha1-1PGSTY` | `PostgreSQL 19.0 (Babelfish 7.0.0-alpha1)` | aarch64、x86_64 | x86_64 |
| `pgedge-19` | `19.0-1PGSTY` | `PostgreSQL 19.0 (pgEdge 5.0.15)` | aarch64 | aarch64 |
| `orioledb-16` | `1.10.3-2PGSTY` | `PostgreSQL 16.15 (OrioleDB 1.10.3)` | x86_64 | x86_64 |
| `orioledb-17` | `1.10.3-2PGSTY` | `PostgreSQL 17.11 (OrioleDB 1.10.3)` | x86_64 | x86_64 |
| `orioledb-18` | `1.10.3-2PGSTY` | `PostgreSQL 18.6 (OrioleDB 1.10.3)` | x86_64 | x86_64 |
| `pgtde-18` | `18.7-2PGSTY` | `PostgreSQL 18.7 (Percona Server for PostgreSQL 18.7.1)` | x86_64 | x86_64 |
| `pgtde-19` | `19.0-2PGSTY` | `PostgreSQL 19.0 (Percona Server for PostgreSQL 19.0.1)` | x86_64 | x86_64 |
| `openhalodb-19` | `19.0.0-2PGSTY` | `PostgreSQL 19.0 (openHalo 19.0.0)` | aarch64 | aarch64 |
| `mimus-19` | `19.0.1-1PGSTY` | `PostgreSQL 19.0 (Mimus 19.0.1)` | aarch64 | aarch64 |
| `polardb-17` | `17.12.1.0-2PGSTY` | `PostgreSQL 17.12 (PolarDB 17.12.1.0)` | aarch64 | aarch64 |

IvorySQL 的上游源码已经在 SQL 长版本串中加入产品标签。原配方的 `--with-extra-version` 又给 PostgreSQL 的短版本加了一次标签。两侧移除该参数后，6.0 与官方 arm64 镜像的 SQL 前缀和短版本均一致。2.3 分别初始化 PostgreSQL 和 Oracle 模式的实例，3.4 至 6.0 在两个协议端口验证。2.3、3.4、4.6 采用对应 PostgreSQL 稳定分支的 JIT 兼容补丁，验证了 LLVM JIT 和 Oracle 序列语法。

Babelfish 19 使用移植到 PostgreSQL 19.0 正式版的 7.x 开发代码。包版本的 `~alpha1` 参与 RPM 和 DEB 的预发布排序，SQL 显示 `-alpha1`。17、18、19 均已创建四个捆绑扩展，初始化 Babelfish 数据库并通过 FreeTDS 查询。独立移植与扩展基线固定在源码归档脚本中。[归档脚本](../bin/babelfish.sh)

pgEdge 19 的产品标签沿用 Spock 的版本。实测可在该内核创建 Spock 5.0.15、LOLOR 1.2.3 和 Snowflake 2.6.1。OrioleDB 的 DEB 默认目标已修正，`make PG_MAJOR=16` 和 `make PG_MAJOR=17` 会构建指定的主版本。三个 OrioleDB 版本均已用 OrioleDB 表完成写入和读取。Percona 的括号列出完整的 Server 版本。PolarDB 的构建号 `479fdbb0` 位于平台字段之后。

## 已有包中 SQL 前缀符合的组合

| 内核包 | 包 Version | SELECT version() 实测前缀 | 处理 |
|---|---|---|---|
| `agensgraph-17` | 2.17.0 | `PostgreSQL 17.10 (AgensGraph 2.17.0)` | 复用已有包 |
| `agensgraph-18` | 2.18.6.1 | `PostgreSQL 18.6 (AgensGraph 2.18.6.1)` | 复用已有包 |
| `pgedge-15` | 15.20 | `PostgreSQL 15.20 (pgEdge 5.0.15)` | 复用已有包 |
| `pgedge-16` | 16.16 | `PostgreSQL 16.16 (pgEdge 5.0.15)` | 复用已有包 |
| `pgedge-17` | 17.12 | `PostgreSQL 17.12 (pgEdge 5.0.15)` | 复用已有包 |
| `pgedge-18` | 18.7 | `PostgreSQL 18.7 (pgEdge 5.0.15)` | 复用已有包 |

pgEdge 15–18 现有包的 `SHOW server_version` 和 `pg_config --version` 也带 Spock 标签。若将这两个接口另行统一为纯 PG 版本，四个 pgEdge 包都需重建，表中的 SQL 前缀相同。

## 本轮暂缓

Apache Cloudberry 2.2.0 使用 PostgreSQL 14.10，本轮暂缓内核及关联 PXF 包。拟定前缀为 `PostgreSQL 14.10 (Apache Cloudberry 2.2.0-incubating)`，构建号为 `13d3c58eaa0`。

### Neon 独立 RPM

`neon` 的 EL9 x86_64 配方一次生成主包和四个 compute 子包。产品版本采用整套源码的快照号 `20260525`，各 PG 子模块的提交号可保留在横幅尾部。下列目标由源码和子模块清单核对，仓库中只有 RPM 配方。[Neon 构建记录](neon.md)

| 内核包 | 包 Version | SELECT version() 目标前缀 | 处理 |
|---|---|---|---|
| `neon-compute14` | 20260525 | `PostgreSQL 14.18 (Neon 20260525)` | 暂缓 |
| `neon-compute15` | 20260525 | `PostgreSQL 15.13 (Neon 20260525)` | 暂缓 |
| `neon-compute16` | 20260525 | `PostgreSQL 16.9 (Neon 20260525)` | 暂缓 |
| `neon-compute17` | 20260525 | `PostgreSQL 17.5 (Neon 20260525)` | 暂缓 |

## 关联包和历史包

- Cloudberry 升包修订号时，同步构建相同修订的 `cloudberry-pxf`。RPM 和 DEB 均精确依赖内核版本及修订号。备份工具 `cloudberry-backup` 使用版本下限。[PXF 配方](../rpmbuild/SPECS/cloudberry-pxf.spec)
- Mimus 的 `19.0.1-1PGSTY` 是首次发布前的试构建，本次沿用该修订。内核包与同源开发包、contrib 包配套。17 个独立组件精确依赖内核版本及修订号。[组件构建入口](../rpmbuild/Makefile) · [Spock 组件配方](../rpmbuild/SPECS/mimus-spock.spec)
- 历史包 `openhalodb-14` 1.0 的实测前缀为 `openHalo 14.18`。两个仓库的当前构建入口均已切换到 `openhalodb-19`，本次保留 PG14 历史包。
