# pg_duckdb 1.2.3 配方

1.2.1 的历史构建与补丁审查见 [构建记录](../../doc/pg_duckdb.md)。

- 上游 pg_duckdb：`b4ef0b46f024fddbf537d744bff7ebc73a497047`（v1.2.3）。
- DuckDB gitlink：`8d78114e90a53823803660bf821f6073ac87da8c`（v2.0.1）。
- httpfs：`f71cfdb4bff85b9e15b1f3b842d9aa395aff0167`，仍由 CMake 固定取源。
- 主归档：`pg_duckdb-1.2.3.tar.gz`，根目录 `pg_duckdb-1.2.3`。
- SHA256：`e95c891d737716f0e631fbfc73f45b8232ea15fbbd95d8a54667904d3bd3a77f`。
- EL9 另需 `curl-8.23.0.tar.gz`，仅用于私有 PIC 静态构建。
- 当前目标 PG15–19 / EL9+；PG14、EL8 已退出。
- LLVM 默认开启，主包包含 bitcode/index；核心和桥接层均保留完整 DWARF。

构建时以目标 PostgreSQL 的 PGXS `Makefile.global` 中的 `LLVM_BINPATH` 为准。
本批 Rocky Linux 9.9 和 10.3 的 x86_64、aarch64 构建环境中，PG15–19 均指定
`/usr/lib64/llvm22/bin`，实际使用 Clang 和 LLVM 22.1.8。
若旧版 PGDG 开发包指定 `/usr/lib64/llvm21/bin`，可从
[Rocky 10.2 归档](https://dl.rockylinux.org/vault/rocky/10.2/) 获取匹配的 EL10 工具链。

上游随包提供 `pg_duckdb--1.2.2--1.2.3.sql`。它将 `duckdb.json` 改名为
`duckdb.any_json`，避免 PG19 断言版 pg_dump 遇到同名类型转换时失败。
脚本还创建外部服务器 `duckdb`，并向 `PUBLIC` 授予该服务器的 `USAGE` 权限。

2026-12-14 在以上四个平台完成 PG15–19 构建，20 个主包及对应的 debuginfo、
debugsource 均通过检查。逐组合验证了预加载、DuckDB 强制执行、CSV 外部表和
PostgreSQL JIT。Rocky Linux 9.9 aarch64 的 PG19 从 1.2.2 升级后，发行版和
开启断言的 pg_dump / pg_restore 均成功备份和恢复。保留 pg_mooncake 0.3.4，
重启后等复制槽活跃，原有镜像可以继续读取并同步新写入。

1.2.2 修复了普通数据库角色通过 httpfs 读取 HTTPS 文件时加载系统 CA 证书的问题。
在 Rocky Linux 9.9 aarch64 的 PG18 上，实测普通角色通过签名的 httpfs
读取了启用证书校验的 HTTPS CSV。另以 pg_mooncake 0.3.4 建立镜像，
将已有的 pg_duckdb 1.2.1 升至 1.2.2 后，重启、读取旧数据和复制新写入均通过。

源码只放权威目录 `~/pgsty/repo/ext/src`，先在 builder 运行
`pig build get pg_duckdb`；缺失时只复制具体归档。
本机 `rpmbuild/SOURCES` 不存放源码。

只保留两份最小打包补丁：`source-archive` 处理归档与安装顺序，
`private-curl` 处理系统 curl API 不足；旧 httpfs C++ move 修复已上游化。
当前 PG19 兼容代码来自上游。任何支持声明均以构建记录里的实际证据为准。
