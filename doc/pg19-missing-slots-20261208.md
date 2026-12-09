# PG19 的 26 个缺包坐标

2026-12-08 入库前的 `pgext.pkg` 快照里，这五个包共 400 格，364 格有包，26 格为 `MISS`，另有 10 格为 EL8 × PG19 的 `N/A`。矩阵按扩展的 `pg_ver` 和平台规则生成候选坐标，仓库索引中出现对应包名才转为 `AVAIL`。这批缺口全部在 PostgreSQL 19。

| 包 | 待补坐标 | 来源、原因和配方 |
|---|---|---|
| jsquery 1.2 | RPM × 4 | PGDG 在 EL 提供 PG15–18。新增仅构建 PG19 的 RPM，固定上游合入 PG19 适配的 `f43eabd`。与 PGDG DEB 的 1.2 原始源码加 `pg19` 补丁逐文件比对，27 个文件一致。主包附带 GIN bitcode，头文件归入 devel。[上游 PR 61](https://github.com/postgrespro/jsquery/pull/61) |
| plprofiler 4.2.5 | RPM × 4 | PGDG 在 EL 提供 PG15–18。新增 PG19 配方，沿用主包依赖 `-server` 的安装关系，回移上游共享内存哈希 API 适配。主包包含 bitcode，server 子包安装扩展库和 SQL。[上游 PR 28](https://github.com/bigsql/plprofiler/pull/28) |
| pllua 2.0.12 | RPM × 4 | Pigsty RPM 原先止于 PG18，旧 PG19 试编在 `src/jsonb.c` 使用 `pushJsonbValue()` 返回值时报错。本次在 PG19 使用 PGDG DEB 的类型、JSONB、SPI 和触发器适配，覆盖受信任与非受信任的语言及两个 hstore transform。[PGDG 源包](https://apt.postgresql.org/pub/repos/apt/pool/main/p/postgresql-pllua/postgresql-pllua_2.0.12-9.pgdg24.04+1.dsc) |
| pg_failover_slots 1.2.1 | RPM × 4 | 上次因完整 TAP 超时而暂缓。本次采用 PGDG DEB 所用的 PR 68，适配复制槽创建参数、活动进程字段和同名的内部函数。模块通过 `shared_preload_libraries` 加载。[上游 PR 68](https://github.com/EnterpriseDB/pg_failover_slots/pull/68) |
| pg_variables 1.2.5 | DEB × 10 | Pigsty RPM 已有四个平台的 PG19 包。DEB 的 `pgversions` 停在 18，也缺少 RPM 已验证的 record 强制转换补丁。DEB 复用同一补丁，只应用到 PG19 源码副本。此前 DEB 的 `-2PGSTY` 已发布，新修订为 `-3PGSTY`。[RPM 补丁](../rpmbuild/SPECS/patches/pg_variables-1.2.5-pg19.patch) |

四个 RPM 坐标为 EL9、EL10 各自的 x86_64 和 aarch64。十个 DEB 坐标为 bookworm、trixie、jammy、noble、resolute 各自的 amd64 和 arm64。四个 RPM 任务在 APT 侧均已有 PGDG 包。

## 构建和运行验证

以下 builder 使用 PostgreSQL 19.0。RPM 在 Rocky Linux 9.9 aarch64 和 10.3 x86_64 分别产出 15 个二进制包。DEB 在 Ubuntu 24.04.5 arm64 和 Debian 12.15 amd64 各产出主包和 dbgsym。已核对 ELF、调试文件的 build ID 和 DWARF、RPM debugsource、主包 bitcode 和 index、包依赖及安装路径。

- jsquery 通过上游回归。PL/Lua 通过 18 项语言回归与 2 项 hstore 回归。plprofiler 预加载后执行真实 PL/pgSQL 函数，验证了本地行计数及共享调用栈。
- pg_failover_slots 的上游 TAP 覆盖槽同步与删除、物理复制先于逻辑复制、提升备库后继续消费逻辑槽，共 3 个脚本、8 项断言。EL 默认开启 `logging_collector`，会将 walsender 的超时消息转到数据目录，导致 `020_physical_before_logical.pl` 等待的测试日志收不到消息。测试使用 `postgres` 用户、对应 PG 的 `bin` 路径、`postgresql19-contrib`、`perl-Test-Harness` 和 `perl-IPC-Run`。以下 `TEMP_CONFIG` 让 TAP 直接读取 stderr 并缩短临时集群的等待时间。[11 月回归记录](nonrust-spec-review-20261121.md)

  ```conf
  logging_collector = off
  wal_sender_timeout = '5s'
  wal_receiver_status_interval = '1s'
  checkpoint_timeout = '30s'
  pg_failover_slots.worker_nap_time = 1000
  ```

- pg_variables 的 4 项 PG19 上游回归均通过。另在 noble 的 PG18.7 上比较了混合 PG18/19 构建与已发布的 `1.2.5-2PGSTY~noble`。两者在 `pg_variables` 和 `pg_variables_trans` 产生相同的 UNKNOWN/text 与记录描述符错误。本批只安排 PG19 包。

## 全矩阵验收与本地入库

2026-12-08，26 个 PG19 坐标全部通过原生架构安装和运行测试。复用了 10 个试点坐标的二进制文件，校验原始 SHA-256 后重新安装运行，其余 16 个坐标在对应 builder 补建。

| 包 | 包版本与修订 | 验收坐标 | 正式仓文件 |
| --- | --- | ---: | --- |
| jsquery | 1.2-1PGSTY | 4 | 8 RPM，主包和 devel |
| pllua | 2.0.12-1PGSTY | 4 | 8 RPM，主包和 devel |
| plprofiler | 4.2.5-1PGSTY | 4 | 8 RPM，主包和 server |
| pg_failover_slots | 1.2.1-2PGSTY | 4 | 4 RPM |
| pg_variables | 1.2.5-3PGSTY | 10 | 10 DEB |

每个 EL 平台均通过 jsquery 上游回归、PL/Lua 的 18 项语言回归和 2 项 hstore 回归、plprofiler 行计数与共享调用栈检查，以及 pg_failover_slots 的 3 组复制测试、8 项断言。用正式签名包另在四个平台验证了 pllua、plluau 各自与 hstore 的双向转换。pg_variables 在十个平台各通过四项上游回归。

4 个 YUM 架构仓、5 个双架构 APT 仓已签名并更新索引。DNF 和 APT 在全部 14 个平台逐包下载，38 份文件的校验和均与正式仓一致。42 个独立调试包和 16 个 SRPM 已在仓外留档。

本地 PGEXT 从正式索引重扫后，原来的 26 格均为 `AVAIL / pigsty`。五包合计 390 格可用，10 格为 EL8 × PG19 的 `N/A`。两个源表各校准 8 行，新增 jsquery、plprofiler 的源码名与 RPM 构建标记。jsquery、plprofiler、pg_failover_slots 的主供仍为 PGDG，PL/Lua 的 RPM 主供为 Pigsty、DEB 主供为 PGDG，pg_variables 两侧均为 Pigsty。本批完成本地正式入库，公网二进制仓及源码镜像另行发布。

本机构建档保留了[逐坐标测试](../../artifacts/pg19-slot-intake-20261208.Bbi02V/acceptance.tsv)、[逐包签名下载记录](../../artifacts/pg19-slot-intake-20261208.Bbi02V/admission/verified-packages.csv)和[矩阵前后对照](../../artifacts/pg19-slot-intake-20261208.Bbi02V/matrix-changes.json)。
