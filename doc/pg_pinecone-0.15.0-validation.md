# pg_pinecone 0.15.0 验证记录

2026-12-16，RPM `0.15.0-1PGSTY`。[上游 v0.15.0](https://github.com/pinecone-io/pg_pinecone/releases/tag/v0.15.0)
使用 pgrx 0.19.2，支持 PostgreSQL 17、18。PGSTY 使用 pgrx 0.20.1，PG19 由下游补丁适配。
上游没有 PG15、16 的构建特性，配方限制在 PG17–19。

## 构建输入

- [官方源码](https://github.com/pinecone-io/pg_pinecone/archive/refs/tags/v0.15.0.tar.gz)对应提交
  `f68b1a28bc2d0283f7b61144783e65cfca8ce601`，许可证为 Apache-2.0。
  归档 `pg_pinecone-0.15.0.tar.gz` 的 SHA256 为
  `c5ecadd09cf9578f9d4f8e55267b690d7891176cb5a48848b7441ba7fec17fae`。
- [pgrx 补丁](../rpmbuild/SPECS/patches/pg-pinecone-0.15.0-pgrx-0.20.1.patch)
  同步更新扩展的 `pgrx`、`pgrx-tests` 及工作区锁文件，增加 `pg19` 特性。
  使用 Rust 1.100.1 和 cargo-pgrx 0.20.1。补丁后 `Cargo.lock` 的 SHA256 为
  `85c855fa08ffd2f6b8a2ebeabe59dd3670e5dde88baf2c157d6d179f069a7541`。
- [兼容补丁](../rpmbuild/SPECS/patches/pg-pinecone-0.15.0-compat.patch)
  处理首错 `E0432: unresolved import pgrx::is_a`（`pg_pinecone/src/am.rs:2424`）。
  使用 `PgNode::is_a_ptr`、`GETSTRUCT!` 及新的中断检查接口，统一 TID 构造并调整关系名借用。
  PG19 适配缓冲区锁、系统缓存、表扫描参数、元组描述、规划器和 VACUUM 回调。
  测试专用的 `IndexVacuumInfo` 增加 `is_autovacuum`。保留 PG18 独有的 `isset_offset` 分支。
- PG19 首次完整回归有一项失败。空库执行 `SET standard_conforming_strings = off` 也会报
  `non-standard string literals are not supported`。测试在 PG19 使用标准字符串，PG17、18
  仍设置为 `off`。三个版本都保留原始过滤结果和表行数断言，扩展的过滤实现没有改动。
- 先在各 builder 运行 `pig build get pg_pinecone`。镜像返回 404，逐台只补入经校验的源码归档。
  运行 `./dep pg_pinecone 17 18 19` 和 `make pg_pinecone`。配方用 `--locked` 取依赖，
  离线打包并校验锁文件未变。保留完整 DWARF，跳过无法处理 Rust `.debug_addr` 的 dwz 去重。

## 运行条件

按 PG 大版本依赖 `postgresqlNN-server` 和 PGDG 的 `pgvector_NN`。
在空库中先执行 `CREATE EXTENSION vector`，再执行 `CREATE EXTENSION pg_pinecone`。
原生索引和本地 pgvector 引擎无需预加载。远程同步需将 `pg_pinecone` 加入
`shared_preload_libraries` 并重启。测试没有向真实 Pinecone 云服务发送数据。

安装 RPM 后，可在独立空库中用超级用户运行
`psql -X -v ON_ERROR_STOP=1 -f bin/qa/pg-pinecone.sql`。
[验证脚本](../bin/qa/pg-pinecone.sql)同时断言执行计划使用目标索引及过滤查询返回正确的最近邻，
覆盖小表、聚类索引、插入、删除、VACUUM、REINDEX 和末尾带反斜杠的元数据值。
脚本结束时会删除测试表和两个扩展。

## 试点回归

在 `pgsty/el9a:build`（Rocky Linux 9.9，aarch64）上，分别用 PostgreSQL 17.12、18.7、19.0
和 pgvector 1.0.0 运行以下检查。回归实例安装对应的 `postgresqlNN-contrib` 以使用 dblink。
这项依赖仅用于测试。运行用户为 `postgres`，需显式设置 `USER`，先初始化全部 PG 版本再并行测试，
避免生成绑定时重写共享的 pgrx 配置。

| 检查 | PG17 | PG18 | PG19 |
| --- | ---: | ---: | ---: |
| 默认回归通过 | 1,755 | 1,755 | 1,755 |
| 默认跳过后单独运行通过 | 5 | 5 | 5 |
| 未运行 | 1 | 1 | 1 |
| 失败 | 0 | 0 | 0 |

在扩展子目录运行 `cargo pgrx test pg19 --profile ci-test --cargo=--locked`，其他大版本替换
`pg19`。默认跳过六项，其中跨连接模式切换、删除后 VACUUM 和三项后台进程测试在独立实例中
用 `--ignored --test-threads=1` 单独验证。剩下的 `am_ambulkdelete_purges_dead_tuple_via_real_vacuum`
受测试外层事务的快照限制，上游替代演练需要真实云资源。已验证本地 VACUUM，未验证真实远端清理。

客户端 `cargo test --locked -p pg_pinecone-client --profile ci-test` 通过 253 项，跳过三项在线测试。
工作区格式检查、上游错误宏检查和三个大版本的 Clippy 均通过。对每个大版本运行
`cargo clippy --locked --workspace --all-targets --no-default-features --features pg_pinecone/pg19 -- -D warnings`
及追加 `,pg_pinecone/pg_test` 特性的检查，将 `pg19` 替换成对应版本。

## 四平台验收

| 镜像 | Rocky Linux | 架构 | PG17.12 | PG18.7 | PG19.0 | RPM 数 |
| --- | --- | --- | --- | --- | --- | ---: |
| `pgsty/el9:build` | 9.9 | x86_64 | 通过 | 通过 | 通过 | 9 |
| `pgsty/el9a:build` | 9.9 | aarch64 | 通过 | 通过 | 通过 | 9 |
| `pgsty/el10:build` | 10.3 | x86_64 | 通过 | 通过 | 通过 | 9 |
| `pgsty/el10a:build` | 10.3 | aarch64 | 通过 | 通过 | 通过 | 9 |

四个平台均用原生架构构建，RPM 压缩使用 `w3.zstdio`。12 组产物逐组通过以下检查。

- 主包包含共享库、control、安装 SQL、六份上游升级脚本、许可证和文档。
  `%check` 与安装后检查均逐一对比上游升级脚本。
  Rust/pgrx 未生成 PGXS bitcode，没有扩展级 llvmjit 子包及 LLVM、Clang 或 core llvmjit 运行依赖。
- `rpm -qpl`、`rpm -qpR`、`rpm -V` 和共享库动态链接检查通过。
  `debuginfo` 含 DWARF，build-id 与主包 ELF 匹配，`debugsource` 含 Rust 源码。
- 每组安装后运行六个上游 SQL 示例、独立 SQL 验收脚本、预加载启动、版本检查、升级路径检查、
  重启后检索和卸载检查。共运行 72 次示例。
- pgrx 生成的安装 SQL 存在声明顺序差异。用上游 `scripts/upgrade/normalize-dump.py` 比较实际
  安装目录，每个大版本的四个平台均一致。跨版本仅 PG19 多出空的 `pg_shdepend` 导出段，
  237 个扩展对象和配置表信息相同。

## 原地升级

在隔离的 `pgsty/el10a:build`、PG18.7 上使用[上游 0.14.0 的 Linux arm64 包](https://github.com/pinecone-io/pg_pinecone/releases/tag/v0.14.0)
作为起点，校验上游 SHA256。采用上游 `scripts/upgrade-drill.sh` 的重启后升级流程，
将构建新版的步骤替换为解包本批 PG18 RPM，使用已安装的 PGDG pgvector 1.0.0。
演练另装 `postgresql18-contrib` 提供 pageinspect，远程接口使用上游的本地模拟服务。

升级工具的 40 项测试通过。实际执行 `ALTER EXTENSION pg_pinecone UPDATE` 后，
237 个扩展对象与全新安装一致，预加载进程在版本不一致时暂停、升级后恢复。
旧索引读取、写入、查询结果、分区、全文检索和重建检查均通过。
其他 PG 和平台仅检查升级脚本及升级路径。

## 产物与证据

共 12 个主包、12 个 debuginfo 和 12 个 debugsource，已按平台拉回本地 `yum/` 并核对 SHA256。
后续与 DEB 同批在本地入库。4 个平台各加入 3 个主包，在隔离的 Linux `dnfupdate`
容器中签名并重建索引。签名前后的不可变包头和载荷摘要一致，未重签已有 RPM。
原始包和调试包保留在构建归档，调试包未进入 YUM 仓库。未同步源码镜像或公开发布。
入库记录及回退清单位于 `~/pgsty/artifacts/pgsql-pinecone-20261216/`。
本地证据目录为 `~/pgsty/artifacts/pg-pinecone-20261216/`，包含 `*.build.log`、`*.qa.log`、
`pine-*-prod/SHA256SUMS`、`recheck17.log`、`recheck18.log`、`final-tests19.log`、
`isolated*.log`、`upgrade/drill.log` 及 `audit.log`。
