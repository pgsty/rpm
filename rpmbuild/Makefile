#==============================================================#
# File      :   Makefile
# Desc      :   pgsty/rpm make shortcuts
# Ctime     :   2024-07-28
# Mtime     :   2026-07-28
# Path      :   Makefile
# Author    :   Ruohang Feng (rh@vonng.com)
# License   :   Apache-2.0
#==============================================================#
ARCH=$(shell uname -m)
PG_MAJOR ?= 18


###############################################################
#                            Prepare                          #
###############################################################
env: setup
setup:
	command -v pgext
	$(MAKE) repo
	$(MAKE) tool
	$(MAKE) spec
	$(MAKE) rust
	$(MAKE) pgrx
repo:
	pgext env repo
tool:
	pgext env tool
spec:
	pgext env spec
rust:
	pgext env rust
pgrx: pgrx0201
pgrx0161:
	pgext env pgrx -v 0.16.1
pgrx0170:
	pgext env pgrx -v 0.17.0
pgrx0180:
	pgext env pgrx -v 0.18.0
pgrx0181:
	pgext env pgrx -v 0.18.1
pgrx0191:
	pgext env pgrx -v 0.19.1
pgrx0192:
	pgext env pgrx -v 0.19.2
pgrx0193:
	pgext env pgrx -v 0.19.3
pgrx0200:
	$(HOME)/.cargo/bin/rustup toolchain install 1.100.0
	RUSTUP_TOOLCHAIN=1.100.0 pgext env pgrx -v 0.20.0
pgrx0201:
	$(HOME)/.cargo/bin/rustup toolchain install 1.100.0
	RUSTUP_TOOLCHAIN=1.100.0 pgext env pgrx -v 0.20.1

###############################################################
#                            Summary                          #
###############################################################
rust1: timescaledb_toolkit pg_polyline pg_tzf
rust2: pg_summarize pg_tiktoken
rust3: pg_search pg_bestmatch
rust4: pglite_fusion pg_graphql pg_jsonschema wrappers
rust5: pg_parquet pg_render
rust6: plprql pg_smtp_client pg_idkit pgx_ulid
rust7: pg_base58 pg_convert pgdd pg_explain_ui
rust8: pg_session_jwt pg_oidc_validator_rust pg_anon pgsmcrypto pg_enigma
rust9: pg_pinyin pg_eviltransform pgwasm
rust10: pg_command_fw pg_trickle pggraph pgrdf jsonschema
rust11: pg_mentat pgs3
time: timescaledb timescaledb_toolkit pg_timeseries periods temporal_tables emaj pg_task pg_later pg_background pg_when pg_stl cron_utils pg_extra_time pg_bikram_sambat


###############################################################
#                       Category: TIME                        #
###############################################################
timescaledb:
	./build timescaledb 15 16 17 18 19

timescaledb_toolkit:	# rust pgrx 0.20.1, post-install upgrade scripts
	./build timescaledb_toolkit 16 17 18 19

pg_timeseries:
	./build pg_timeseries 15 16 17 18 19

periods:
	./build periods 15 16 17 18 19

temporal_tables:
	./build temporal_tables 15 16 17 18 19

emaj:
	./build emaj 15 16 17 18 19

# table_version (handled by PGDG)
# pg_cron       (handled by PGDG)
pg_task:
	./build pg_task 15 16 17 18 19

pg_later:       # rust pgrx 0.20.1
	./build pg_later 15 16 17 18 19

pg_background:
	./build pg_background 15 16 17 18 19

pg_when:        # rust pgrx 0.20.1
	./build pg_when 15 16 17 18 19

pg_stl:
	./build pg_stl 16 17 18 19

cron_utils:
	./build cron_utils 15 16 17 18 19


###############################################################
#                       Category: GIS                         #
###############################################################

postgis:
	./build postgis 15 16 17 18 $(if $(filter 9 10,$(shell rpm -E '%{?rhel}')),19)

address_standardizer:
	./build address_standardizer 15 16 17 18 19

postgis_tiger_geocoder:
	./build postgis_tiger_geocoder 16 17 18 19

# PGDG-compatible GIS libraries are independent of the PostgreSQL major.
geos314:
	./build geos314 18

geos315:
	./build geos315 18

proj96:
	@echo "proj96: retired with EL8; no active build target"

cgal54:
	@echo "cgal54: retired with EL8; no active build target"

proj98:
	./build proj98 18

proj99:
	./build proj99 18

sfcgal:
	./build sfcgal 18

libgeotiff17:
	./build libgeotiff17 18

libspatialite50:
	./build libspatialite50 18

librttopo:
	./build librttopo 18

ogdi41:
	./build ogdi41 18

gdal38:
	@echo "gdal38: retired with EL8; no active build target"

gdal313:
	./build gdal313 18

# pgroutine
# pointcloud
h3-pg:         # recipe validation; reuse PGDG on active EL platforms
	./build h3-pg 17 18 19
# ogr_fdw

q3c:
	./build q3c 15 16 17 18 19

qdgc:
	./build qdgc 15 16 17 18 19

geoip:
	./build geoip 15 16 17 18 19

pg_polyline:    # rust pgrx 0.20.1
	./build pg_polyline 15 16 17 18 19

pg_eviltransform:	# rust pgrx 0.20.1
	./build pg_eviltransform 15 16 17 18 19

pg_geohash:
	./build pg_geohash 15 16 17 18 19

mobilitydb:
	./build mobilitydb 15 16 17 18 19

pghydro:
	./build pghydro 15 16 17 18 19

pg_tzf:         # rust pgrx 0.20.1
	./build pg_tzf 15 16 17 18 19


###############################################################
#                       Category: RAG                         #
###############################################################
pgvector:  # skip, handled by pgdg
	./build pgvector 15 16 17 18 19

vchord:    # rust pgrx 0.20.1
	./build vchord 15 16 17 18 19

pgvectorscale:  # rust pgrx 0.19.2
	./build pgvectorscale 15 16 17 18

pg_vectorsearch:  # upstream alpha, PostgreSQL 18/19 validated
	./build pg_vectorsearch 18 19

pg_turbovec:	# rust pgrx 0.20.1
	./build pg_turbovec 15 16 17 18 19

pg_pinecone:	# rust pgrx 0.20.1, requires pgvector
	./build pg_pinecone 17 18 19

pg_vectorize:	# rust pgrx 0.20.1; SQL extension 0.23.0
	./build pg_vectorize 15 16 17 18 19

pg_similarity:	# covered by pgdg
	./build pg_similarity 15 16 17 18 19

pg_rrf:			# rust pgrx 0.20.1
	./build pg_rrf 15 16 17 18 19

smlar:          # break for pg18, fixed
	./build smlar 15 16 17 18 19

pg_summarize:	# rust pgrx 0.20.1 (forked)
	./build pg_summarize 15 16 17 18 19

pg_tiktoken:	# rust pgrx 0.20.1
	./build pg_tiktoken 15 16 17 18 19

pg_tiktoken_c:
	./build pg_tiktoken_c 15 16 17 18 19

pg4ml:
	./build pg4ml 15 16 17 18 19

pgml:			# rust pgrx 0.12.9 (obsolete)
	./build pgml 15 16 17

pgmnemo:
	./build pgmnemo 17 18 19



###############################################################
#                       Category: FTS                         #
###############################################################
pg_search:      # rust pgrx 0.20.1, OpenBLAS
	./build pg_search 15 16 17 18 19

# Groonga is independent of the PostgreSQL major; build it once per EL/architecture.
groonga:
	./build groonga 18

pgroonga:
	./build pgroonga 15 16 17 18 $(if $(filter 9 10,$(shell rpm -E '%{?rhel}')),19)

pg_bigm:     	# covered by PGDG (deb break on 18)
	./build pg_bigm 15 16 17 18 19

# zhparser and scws deps
scws:
	rm -rf ~/rpmbuild/RPMS/$(ARCH)/scws*.rpm /tmp/pigsty-rpm/RPMS/scws*.rpm
	QA_RPATHS=2 rpmbuild -ba ~/rpmbuild/SPECS/scws.spec
scws-install:
	sudo yum remove -y scws || /bin/true
	sudo rpm -ivh ~/rpmbuild/RPMS/$(ARCH)/scws-1.2.3-1PGSTY.el*.$(ARCH).rpm
zhparser:
	QA_RPATHS=2 ./build zhparser 15 16 17 18 19

pg_cjk_parser:
	./build pg_cjk_parser 15 16 17 18

pg_jieba:
	./build pg_jieba 15 16 17 18 19

pg_bestmatch:		# rust pgrx 0.20.1
	./build pg_bestmatch 15 16 17 18 19

vchord_bm25:		# rust pgrx 0.20.1
	./build vchord_bm25 15 16 17 18 19

pg_tokenizer:		# rust pgrx 0.20.1
	./build pg_tokenizer 15 16 17 18 19

pg_biscuit:
	./build pg_biscuit 16 17 18 19

pg_textsearch:
	./build pg_textsearch 17 18 19

textsearch_intl:
	./build textsearch_intl 15 16 17 18 19

pg_tre:
	./build pg_tre 17 18 19

pg_table_range:          # rust pgrx 0.20.1
	./build pg_table_range 16 17 18 19

codesystem:
	./build codesystem 15 16 17 18 19

encsearch:               # rust pgrx 0.20.1
	./build encsearch 15 16 17 18 19

pg_lease:                # pure SQL, upstream testing release
	./build pg_lease 15 16 17 18 19

pg_icu_parser:
	./build pg_icu_parser 15 16 17 18 19

pg_fts:
	./build pg_fts 17 18 19

lead:           # upstream snapshot, SQL extension tin, rust pgrx 0.20.1
	./build lead 17 18 19

stannum:        # upstream snapshot, rust pgrx 0.20.1
	./build stannum 17 18

acdat:
	./build acdat 15 16 17 18 19

pg_pinyin:			# rust pgrx 0.20.1
	./build pg_pinyin 15 16 17 18 19

pg_kazsearch:		# rust pgrx 0.20.1
	./build pg_kazsearch 16 17 18 19

psql_bm25s:
	./build psql_bm25s 17 18 19

hunspell:
	./build hunspell 15 16 17 18 19

###############################################################
#                       Category: OLAP                        #
###############################################################
citus:
	./build citus 15 16 17 18 $(if $(filter 9 10,$(shell rpm -E %rhel)),19)

hydra:
	./build hydra 15 16 #17 not ready yet

# DuckDB family platform policy:
# - pg_duckdb and pg_mooncake target PostgreSQL 15-19 on EL9/EL10.
# - duckdb_fdw 2.0.2 embeds DuckDB 2.0.0; PG15-18 on EL8/9/10 (EL8: GCC Toolset 15).
# - pg_lake requires EL9+ for system OpenSSL 3.
# - pg_ducklake is EL9+ until its EL8/GCC8 filesystem path is fixed and tested.
#pg_analytics:   # download, obsolete
pg_duckdb:
	./build pg_duckdb 15 16 17 18 19

pg_lake:                 # EL9+ only: bundled DuckDB requires system OpenSSL 3
	./build pg_lake 16 17 18 19

pg_mooncake:		# rust pgrx 0.20.1
	./build pg_mooncake 15 16 17 18 19

storage_engine:
	./build storage_engine 15 16 17 18 19

pg_clickhouse:
	./build pg_clickhouse 15 16 17 18 19

duckdb_fdw:
	./build duckdb_fdw 15 16 17 18 19

pg_parquet:			# rust pgrx 0.20.1
	./build pg_parquet 15 16 17 18 19

pg_ducklake:             # EL9+ only: EL8/GCC8 filesystem support is unverified
	./build pg_ducklake 15 16 17 18 19

# pg_fkpart
pg_kpart:
	./build pg_kpart 15 16 17 18 19

pg_partman:
	./build pg_partman 15 16 17 18 19

pg_orca:
	./build pg_orca 18 19

pg_sorted_heap:
	./build pg_sorted_heap 16 17 18

plproxy:
	./build plproxy 15 16 17 18 19

pg_strom:                    # EL9/EL10 x86_64 PGDG gaps
	./build pg_strom_6 15 16 17 18

###############################################################
#                       Category: FEAT                        #
###############################################################

pg_lion:
	./build pg_lion 16 17 18 19

age:
	./build age 18

onesparse:
	./build onesparse 18 19

pggraph:		# rust pgrx 0.20.1, installs graph extension
	./build pggraph 15 16 17 18 19

pgcontext:		# rust pgrx 0.19.2, clean-install only; PG17/18
	./build pgcontext 17 18

pgzint:			# deferred: active EL repos do not provide Zint 2.14+
	@echo "pgzint is deferred; zint-devel 2.14 or newer is unavailable in active EL repos"

pgrdf:			# rust pgrx 0.20.1
	./build pgrdf 15 16 17 18 19

pgwasm:		# rust pgrx 0.20.1, Wasmtime 44
	./build pgwasm 15 16 17 18 19

pgmq:
	./build pgmq 15 16 17 18 19

pg_statecharts:             # pure SQL, includes the optional dev subpackage
	./build pg_statecharts 16 17 18 19

pg_warren:                  # rust pgrx 0.20.1
	./build pg_warren 15 16 17 18 19

.PHONY: pg_statecharts pg_warren

pgmb:
	./build pgmb 15 16 17 18 19

ulak:
	./build ulak 15 16 17 18 19

fsm_core:
	./build fsm_core 15 16 17 18 19

#hll:
rum:
	./build rum 16 17 18 19

pg_ai_query:
	@if [ "$$(rpm -E '%{rhel}')" -ge 9 ]; then \
		./build pg_ai_query 15 16 17 18 19; \
	else \
		echo "pg_ai_query requires EL9 or newer, skipping EL8"; \
	fi

pg_monetdb:		# obsolete: monetdb-devel is unavailable in active EL builder repos
	@echo "pg_monetdb is obsolete; monetdb-devel is unavailable in active EL builder repos"

pg_ilib:		# deferred: draft spec kept in SPECS/obsolete
	@echo "pg_ilib is deferred; draft spec kept in SPECS/obsolete"

pg_igraph:		# deferred: draft spec kept in SPECS/obsolete
	@echo "pg_igraph is deferred; draft spec kept in SPECS/obsolete"

pg_ttl_index:
	./build pg_ttl_index 15 16 17 18 19

pg_graphql:		# rust pgrx 0.20.1
	./build pg_graphql 15 16 17 18 19

pg_jsonschema:	# rust pgrx 0.20.1
	./build pg_jsonschema 15 16 17 18 19

jsonschema:		# rust pgrx 0.20.1, distinct from pg_jsonschema
	./build jsonschema 15 16 17 18 19

pg_mentat:		# rust pgrx 0.20.1
	./build pg_mentat 15 16 17 18 19

jsquery: # PGDG supplies PG15-18
	./build jsquery 19

#pg_hint_plan
index_advisor:
	./build index_advisor 15 16 17 18 19

.PHONY: pg_plan_guard
pg_plan_guard:
	./build pg_plan_guard 19

pg_plan_filter:
	./build pg_plan_filter 15 16 17 18 19

pg_variables:
	./build pg_variables 15 16 17 18 19

imgsmlr:
	./build imgsmlr 15 16 17 18 19

pg_ivm:
	./build pg_ivm 15 16 17 18 19

kyber:
	./build kyber 15 16 17 18 19

pg_incremental:
	./build pg_incremental 16 17 18 19

pg_trickle:		# rust pgrx 0.20.1
	./build pg_trickle 18 19

pg_local_cache:	# shared_preload_libraries
	./build pg_local_cache 15 16 17 18 19

pg_durable:		# rust pgrx 0.20.1, shared_preload_libraries
	./build pg_durable 15 16 17 18 19

pgs3:			# rust pgrx 0.20.1, shared_preload_libraries
	./build pgs3 17 18 19

provsql:
	./build provsql 15 16 17 18 19

# pgq
.PHONY: pgq_node
pgq_node:
	./build pgq_node 15 16 17 18 19

pg_cardano:
	./build pg_cardano 15 16 17 18 19

# rdkit
inchi:
	./build inchi 18

rdkit:
	./build rdkit 15 16 17 18

# omnigres
omnigres:
	./build omnigres 15 16 17 18

###############################################################
#                       Category: LANG                        #
###############################################################
pg_tle:
	./build pg_tle 15 16 17 18 19

plv8:
	./build plv8 15 16 17 18 19

plruby:
	./build plruby 15 16 17 18

pljs:
	./build pljs 15 16 17 18 19

plx:
	./build plx 15 16 17 18 19

plprql: 		# rust pgrx 0.20.1
	./build plprql 15 16 17 18 19

plpgsql_check:
	./build plpgsql_check 15 16 17 18 19

pg_mockable:
	./build pg_mockable 15 16 17 18 19

pgsqlmock:
	./build pgsqlmock 15 16 17 18 19

pllua:
	./build pllua 15 16 17 18 19

plprofiler: # PGDG supplies PG15-18
	./build plprofiler 19

# plsh
# pljava
# plr
# pgtap
# faker
# db2


###############################################################
#                       Category: TYPE                        #
###############################################################
pg_prefix:
	./build pg_prefix 15 16 17 18 19

pg_semver:
	./build pg_semver 15 16 17 18 19

pg_text_semver:
	./build pg_text_semver 15 16 17 18 19

pgunit:
	./build pgunit 15 16 17 18 19
pgpdf: 		# covered by PGDG
	./build pgpdf 15 16 17 18 19

pglite_fusion:	# rust pgrx 0.20.1
	./build pglite_fusion 15 16 17 18 19

md5hash:
	./build md5hash 15 16 17 18 19

asn1oid:
	./build asn1oid 15 16 17 18 19

pg_roaringbitmap:
	./build pg_roaringbitmap 15 16 17 18 19

pgfaceting:
	./build pgfaceting 15 16 17 18 19

pgsphere:
	./build pgsphere 15 16 17 18 19

pg_country:
	./build pg_country 15 16 17 18 19

pg_xenophile:
	./build pg_xenophile 15 16 17 18 19

pg_currency:
	./build pg_currency 15 16 17 18 19

.PHONY: iban
iban:
	./build iban 15 16 17 18

.PHONY: postcode
postcode:
	./build postcode 15 16 17 18 19

pgcollection:
	./build pgcollection 15 16 17 18 19

postbis:
	./build postbis 15 16 17 18 19

numeral:
	./build numeral 15 16 17 18 19

pg_rational:
	./build pg_rational 15 16 17 18 19

pgmp:
	./build pgmp 15 16 17 18 19

pguint:
	./build pguint 15 16 17 18 19

pg_nanotime:
	./build pg_nanotime 17 18 19

pg_uint128:
	./build pg_uint128 15 16 17 18 19

hashtypes:
	./build hashtypes 15 16 17 18 19

pg_uri:
	./build pg_uri 15 16 17 18 19

pg_emailaddr:
	./build pg_emailaddr 15 16 17 18 19

pg_acl:
	./build pg_acl 15 16 17 18 19

pg_duration:
	./build pg_duration 17 18 19

pg_bikram_sambat:
	./build pg_bikram_sambat 15 16 17 18 19

pg_rrule:
	./build pg_rrule 15 16 17 18 19

chkpass:
	./build chkpass 15 16 17 18 19

#debversion:
#timestamp9:


###############################################################
#                       Category: UTIL                        #
###############################################################
pg_opencc:
	./build pg_opencc 15 16 17 18 19

.PHONY: pg_opencc

pg_gzip:
	./build pg_gzip 15 16 17 18 19

pg_bzip:
	./build pg_bzip 15 16 17 18 19

pg_zstd:
	./build pg_zstd 15 16 17 18 19

pg_http:
	./build pg_http 15 16 17 18 19

pg_net:
	./build pg_net 15 16 17 18 $(if $(filter 9,$(shell rpm -E %rhel)),19)

pg_csv:
	./build pg_csv 15 16 17 18 19

pg_curl:
	./build pg_curl 15 16 17 18 19

pg_retry:
	./build pg_retry 17 18 19

pg_protobuf:
	./build pg_protobuf 15 16 17 18 19

pgproto:
	./build pgproto 15 16 17 18 19

pgjq:
	./build pgjq 15 16 17

pgjwt:
	./build pgjwt 15 16 17 18 19

pg_smtp_client:		# rust pgrx
	./build pg_smtp_client 15 16 17 18 19

pg_html5_email_address:
	./build pg_html5_email_address 15 16 17 18 19

url_encode:
	./build url_encode 15 16 17 18 19

pgsql_tweaks:
	./build pgsql_tweaks 15 16 17 18 19

pg_extra_time:
	./build pg_extra_time 15 16 17 18 19

pgpcre:
	@if [ "$$(rpm -E '%{rhel}')" -lt 10 ]; then \
		./build pgpcre 15 16 17 18; \ 19
	else \
		echo "pgpcre requires legacy PCRE and is not built on EL10"; \
	fi

re2:
	./build re2 16 17 18 19

icu_ext:
	./build icu_ext 15 16 17 18 19

pgqr:
	./build pgqr 15 16 17 18 19

pg_envvar:
	./build pg_envvar 15 16 17 18 19

pg_byteamagic:
	./build pg_byteamagic 15 16 17 18 19

external_file:
	./build external_file 15 16 17 18 19

pg_render:		# rust pgrx 0.20.1
	./build pg_render 15 16 17 18 19

cat_tools:
	./build cat_tools 15 16 17 18 19

pg_readme:
	./build pg_readme 15 16 17 18 19

pg_statviz:
	./build pg_statviz 15 16 17 18 19

pg_relation_sql:
	./build pg_relation_sql 15 16 17 18 19

ddl_historization:
	./build ddl_historization 15 16 17 18 19

data_historization:
	./build data_historization 15 16 17 18 19

pg_schedoc:
	./build pg_schedoc 15 16 17 18 19

pg_isok:
	./build pg_isok 15 16 17 18 19

pg_hashlib:
	./build pg_hashlib 15 16 17 18 19

pg_xxhash:
	./build pg_xxhash 15 16 17 18 19

shacrypt:
	./build shacrypt 15 16 17 18 19

cryptint:
	./build cryptint 15 16 17 18 19

pg_ecdsa:
	./build pg_ecdsa 15 16 17 18 19

pgsparql:
	./build pgsparql 15 16 17 18 19


###############################################################
#                       Category: FUNC                        #
###############################################################
pg_idkit:			# rust pgrx 0.20.1
	./build pg_idkit 15 16 17 18 19

pgx_ulid:			# rust pgrx 0.20.1
	./build pgx_ulid 15 16 17 18 19

pg_uuid_v8:
	./build pg_uuid_v8 15 16 17 18 19

.PHONY: pg_uuidv7
pg_uuidv7:
	./build pg_uuidv7 15 16 17 18 19

permuteseq:
	./build permuteseq 15 16 17 18 19

pg_hashids:
	./build pg_hashids 15 16 17 18 19

sequential_uuids:
	./build sequential_uuids 15 16 17 18 19

pg_typeid:
	./build pg_typeid 15 16 17 18 19

quantile:
	./build quantile 15 16 17 18 19

lower_quantile:
	./build lower_quantile 15 16 17 18 19

count_distinct:
	./build count_distinct 15 16 17 18 19

omnisketch:
	./build omnisketch 15 16 17 18 19

ddsketch:
	./build ddsketch 15 16 17 18 19

hdr_histogram:
	./build hdr_histogram 15 16 17 18 19

pg_improv:		# rust pgrx 0.20.1
	./build pg_improv 15 16 17 18 19

pg_agent_gate:           # rust pgrx 0.20.1
	./build pg_agent_gate 18 19

pg_integrity_checksums:  # SQL extension, unrelated to the pg_checksums utility
	./build pg_integrity_checksums 15 16 17 18 19

oai_fdw:
	./build oai_fdw 15 16 17 18 19

.PHONY: pg_agent_gate pg_integrity_checksums oai_fdw

vasco:
	./build vasco 15 16 17 18 19

pgxicor:
	./build pgxicor 15 16 17 18 19

pg_weighted_statistics:
	./build pg_weighted_statistics 15 16 17 18 19

datasketches:
	./build datasketches 15 16 17 18 19

#tdigest

first_last_agg:
	./build first_last_agg 15 16 17 18 19

argm:
	./build argm 15 16 17 18 19

#extra_window_functions

floatvec:
	./build floatvec 15 16 17 18 19

aggs_for_vecs:
	./build aggs_for_vecs 15 16 17 18 19

aggs_for_arrays:
	./build aggs_for_arrays 15 16 17 18 19

pg_arraymath:
	./build pg_arraymath 15 16 17 18 19

pg_math:
	./build pg_math 15 16 17 18 19

pg_random:
	./build pg_random 15 16 17 18 19

pg_base36:
	./build pg_base36 15 16 17 18 19

pg_base62:
	./build pg_base62 15 16 17 18 19

pg_base58:		# rust pgrx 0.20.1
	./build pg_base58 15 16 17 18 19

pg_financial:
	./build pg_financial 15 16 17 18 19

pg_accumulator:
	./build pg_accumulator 15 16 17 18 19

pg_convert:		# rust pgrx 0.20.1
	./build pg_convert 15 16 17 18 19

parray_gin:
	./build parray_gin 15 16 17 18 19


###############################################################
#                       Category: ADMIN                       #
###############################################################
# pg_repack:
pg_rewrite:
	./build pg_rewrite 15 16 17 18 19
# pg_squeeze:
# pg_dirtyread:
# pg_prioritize:
# pg_checksums: supplied by PGDG (standalone utility)
# pg_readonly:
# pg_permissions:
pgautofailover:
	./build pgautofailover 18
# pg_catcheck:
# safeupdate:
# pgagent:
# pg_prewarm:
# pgpool:

pg_query_rewrite:
	./build pg_query_rewrite 15 16 17 18

pg_column_tetris:
	./build pg_column_tetris 15 16 17 18 19

online_advisor:
	./build online_advisor 15 16 17 18

pgmemento:
	./build pgmemento 15 16 17 18 19

pg_roast:
	./build pg_roast 15 16 17 18 19

pgfincore:
	./build pgfincore 15 16 17 18 19

pg_cooldown:
	./build pg_cooldown 15 16 17 18 19

ddlx:			# fix pgdg 18 missing
	./build pg_ddlx 15 16 17 18 19

pglinter:
	./build pglinter 15 16 17 18 19

pgdd:			# rust pgrx 0.20.1
	./build pgdd 15 16 17 18 19

pg_strict:		# rust pgrx 0.20.1
	./build pg_strict 15 16 17 18 19

preprepare:
	./build preprepare 15 16 17 18 19

pg_lock_tree:
	./build pg_lock_tree 15 16 17 18 19

pg_permissions:
	./build pg_permissions 15 16 17 18 19

pg_upless:
	./build pg_upless 15 16 17 18 19

pgcozy:
	./build pgcozy 15 16 17 18 19

pg_try_cast:
	./build pg_try_cast 16 17 18 19

pg_synonym:
	./build pg_synonym 15 16 17 18 19

pg_kv:			# rust pgrx 0.20.1, shared-memory cache
	./build pg_kv 15 16 17 18 19

pg_orphaned:
	./build pg_orphaned 15 16 17 18 19

pg_crash:
	./build pg_crash 15 16 17 18 19

pg_cheat_funcs:
	./build pg_cheat_funcs 15 16 17 18

pg_fio:
	./build pg_fio 15 16 17 18 19

pg_qos:
	./build pg_qos 15 16 17 18 19

pgtt:
	./build pgtt 15 16 17 18 19

pg_pathcheck:	# preload-only diagnostics module for PG17/18
	./build pg_pathcheck 17 18

pg_disorder:	# test-only session preload module
	./build pg_disorder 15 16 17 18 19

pg_savior:		# breaks on pg18 (fixed)
	./build pg_savior 15 16 17 18 19

pg_policy:
	./build pg_policy 15 16 17 18 19

pg_drop_events:
	./build pg_drop_events 15 16 17 18 19

table_log:
	./build table_log 15 16 17 18 19

###############################################################
#                       Category: STAT                         #
###############################################################
pg_regresql:
	./build pg_regresql 15 16 17 18 19

pg_profile:
	./build pg_profile 15 16 17 18 19
#pg_show_plans
#pg_stat_kcache
#pg_stat_monitor      	# break on pg18
#pg_qualstats
#pg_track_settings
pg_wait_sampling:
	./build pg_wait_sampling 15 16 17 18 19
pg_flight_recorder:
	./build pg_flight_recorder 15 16 17 18 19

pgmonitor:
	./build pgmonitor 15 16 17 18 19

pg_tracing:
	./build pg_tracing 15 16 17 18

pg_stat_ch:
	./build pg_stat_ch 16 17 18 19

pg_stat_backtrace:
	./build pg_stat_backtrace 15 16 17 18 19

pg_stat_monitor:
	./build pg_stat_monitor 18 19 # fix the missing pgdg 19

pg_store_plans:
	./build pg_store_plans 15 16 17 18

pg_track_optimizer:
	./build pg_track_optimizer 17 18

pg_datasentinel:
	./build pg_datasentinel 15 16 17 18
#bgw_replstatus
#powa

pgsentinel:
	./build pgsentinel 15 16 17 18 19

pg_ash:
	./build pg_ash 15 16 17 18 19

system_stats:
	./build system_stats 15 16 17 18 19

fbsql:
	./build fbsql 16 17 18 19

pg_meta:
	./build pg_meta 15 16 17 18 19

pgnodemx:
	./build pgnodemx 15 16 17 18 19

pg_sqlog:
	./build pg_sqlog 15 16 17 18 19

pgmeminfo:
	./build pgmeminfo 15 16 17 18 19

toastinfo:
	./build toastinfo 15 16 17 18 19

pg_explain_ui:		# rust pgrx 0.20.1
	./build pg_explain_ui 15 16 17 18 19

pg_describe:
	./build pg_describe 17 18 19

pg_relusage:
	./build pg_relusage 15 16 17 18 19

pg_stat_tcpinfo:
	./build pg_stat_tcpinfo 15 16 17 18 19

pagevis:
	./build pagevis 15 16 17 18 19


###############################################################
#                       Category: SEC                         #
###############################################################
#passwordcheck_cracklib

#pg_tde
#pgauditlogtofile
#pg_auth_mon
#pg_jobmon
#logerrors
#set_user

pgaudit:        # Normalize PG15 package name; reuse PGDG for PG16-19
	./build pgaudit 15

credcheck:      # recipe validation; reuse PGDG on active EL platforms
	./build credcheck 15 16 17 18 19

aiven_extras:
	./build aiven_extras 15 16 17 18

supautils:
	./build supautils 15 16 17 18 19

pgsodium-libsodium:
	./build pgsodium-libsodium 18

pgsodium:
	./build pgsodium 15 16 17 18 19

column_encrypt:
	./build column_encrypt 15 16 17 18 19

pg_vault:
	./build pg_vault 15 16 17 18 19

pg_vault_tde:	# shared_preload_libraries, PostgreSQL 17+, EL9/EL10 only
	./build pg_vault_tde 17 18

pg_session_jwt:		# rust pgrx 0.20.1
	./build pg_session_jwt 15 16 17 18 19

pg_oidc_validator_rust:	# rust pgrx 0.20.1, PostgreSQL OAuth validator
	./build pg_oidc_validator_rust 18 19

pg_oidc_validator:	# C++23, PostgreSQL 18 OAuth validator
	./build pg_oidc_validator 18

pg_anon:			# rust pgrx 0.20.1
	./build pg_anon 15 16 17 18 19

pgsmcrypto:			# rust pgrx 0.20.1
	./build pgsmcrypto 15 16 17 18 19

pg_enigma:			# rust pgrx 0.20.1
	./build pg_enigma 15 16 17 18 19

pg_auditor:
	./build pg_auditor 15 16 17 18 19

pgcryptokey:
	./build pgcryptokey 15 16 17 18 19

login_hook:
	./build login_hook 15 16 17 18 19

pg_snakeoil:
	./build pg_snakeoil 15 16 17 18 19

pgextwlist:
	./build pgextwlist 15 16 17 18 19

pg_command_fw:		# rust pgrx 0.20.1
	./build pg_command_fw 15 16 17 18 19

block_copy_command:	# rust pgrx 0.20.1
	./build block_copy_command 15 16 17 18 19

sslutils:
	./build sslutils 15 16 17 18 19

pg_noset:
	./build pg_noset 15 16 17 18 19

###############################################################
#                       Category: FDW                         #
###############################################################
multicorn:
	./build multicorn 19
.PHONY: multicorn

#odbc_fdw
jdbc_fdw:
	./build jdbc_fdw 15 16 17 18 19
pgspider_ext:
	./build pgspider_ext 15 16 17 18 19
#mysql_fdw
#oracle_fdw
#tds_fdw
#db2_fdw
#pgbouncer_fdw
#mongo_fdw
hdfs_fdw:
	./build hdfs_fdw 19
.PHONY: hdfs_fdw

wrappers:			# rust pgrx 0.20.1
	./build wrappers 15 16 17 18 19

sqlite_fdw:
	./build sqlite_fdw 15 16 17 18 19

etcd_fdw:			# rust pgrx 0.20.1
	./build etcd_fdw 15 16 17 18 19

rdf_fdw:
	./build rdf_fdw 15 16 17 18 19

nominatim_fdw:
	./build nominatim_fdw 15 16 17 18 19

redis_fdw:
	./build redis_fdw 15 16 17 18 19

pg_redis_pubsub:
	./build pg_redis_pubsub 15 16 17 18 19

kafka_fdw:
	./build kafka_fdw 15 16 17 18 19

firebird_fdw:
	./build firebird_fdw 15 16 17 18 19

aws_s3:
	./build aws_s3 15 16 17 18 19

###############################################################
#                       Category: SIM                         #
###############################################################
.PHONY: orafce
orafce:
	./build orafce 15 16 17 18 19
#pgtt
#pg_statement_rollback
pg_dbms_metadata: # recipe validation; reuse PGDG on active EL platforms
	./build pg_dbms_metadata 15 18 19
#pg_dbms_lock
#pg_dbms_job
##babelfishpg
pgmemcache:    # recipe validation; reuse PGDG on active EL platforms
	./build pgmemcache 15 19

dbt2:          # recipe validation; reuse PGDG on active EL platforms
	./build dbt2 17 18 19

documentdb:
	bash bin/documentdb.sh documentdb-1.2-0.tar.gz intelrdfpmath-applied-2.0u3-1.tar.gz
	./build documentdb 16 17 18 19

documentdb15:  # explicit PG15 extension-only build
	bash bin/documentdb.sh documentdb-1.2-0.tar.gz intelrdfpmath-applied-2.0u3-1.tar.gz
	./build documentdb 15

pg_projection:
	./build pg_projection 15 16 17 18 19

session_variable:
	./build session_variable 15 16 17 18 19

db2fce:
	./build db2fce 15 16 17 18 19

spat:
	./build spat 17

###############################################################
#                       Category: ETL                         #
###############################################################
#pglogical
pgl_ddl_deploy:
	./build pgl_ddl_deploy 15 16 17 18 19
#wal2json
wal2mongo:
	./build wal2mongo 15 16 17 18 19
#decoderbufs
#repmgr
pg_fact_loader:
	./build pg_fact_loader 15 16 17 18 19
.PHONY: pg_fact_loader

pglogical_ticker:
	./build pglogical_ticker 15 16 17 19 # PG18 remains outside the existing target set

logical_ddl:
	./build logical_ddl 15 16 17 18 19

pg_failover_slots:
	./build pg_failover_slots 15 16 17 18 19

db_migrator:
	./build db_migrator 15 16 17 18 19

libpgfeutils:	# require perl(FindBin)
	./build libpgfeutils15 15
	./build libpgfeutils16 16
	./build libpgfeutils17 17
	./build libpgfeutils18 18

libpgfeutils-install:
	sudo rpm -ivh ~/rpmbuild/RPMS/$(ARCH)/libpgfeutils*$(ARCH).rpm

pgactive:
	./build pgactive 15 16 17 18 19

pgclone:
	./build pgclone 15 16 17 18 19

pgcopydb:
	./build pgcopydb 15 16 17 18 19

pgmqtt:			# rust pgrx 0.20.1; SQL extension 0.4.1
	./build pgmqtt 15 16 17 18 19

decoder_raw:
	./build decoder_raw 15 16 17 18 19

mimeo:
	./build mimeo 15 16 17 18 19

pg_bulkload:
	./build pg_bulkload 15 16 17 18

postgresbson:
	./build postgresbson 15 16 17 18 19

###############################################################
#                          Misc                               #
###############################################################
haproxy:
	rpmbuild -ba SPECS/haproxy.spec

libduckdb:
	rpmbuild -ba SPECS/libduckdb.spec

redis:
	rpmbuild -ba SPECS/redis.spec

valkey:
	rpmbuild -ba SPECS/valkey.spec

# Standalone Neon suite.  The generic build helper is invoked for one dummy
# PG major so it stages declared patches and runs the non-version-looping spec
# exactly once; the resulting RPM itself contains upstream PG14-17 runtimes.
neon:
	./build neon 17

pdu:
	./build pdu 15 16 17 18

pgdog:			# standalone, stage the versioned patch once
	./build pgdog 18
pgdog-install:
	sudo yum remove -y pgdog || /bin/true
	sudo rpm -Uvh --replacepkgs ~/rpmbuild/RPMS/$(ARCH)/pgdog-[0-9]*.$(ARCH).rpm

neon:
	rpmbuild -ba SPECS/neon.spec

pg_adhoc:
	# Both builds have the same package name. Ship the PG19 build once.
	./build pg_adhoc 19
pg_filedump: pg_adhoc

###############################################################
#                       Kernels                               #
###############################################################
openhalodb-19:
	./build openhalodb-19 19
openhalo openhalodb aux_mysql openhalo-19 openhalo19: openhalodb-19
.PHONY: openhalo openhalodb aux_mysql openhalo-19 openhalo19 openhalodb-19

ivorysql: ivorysql-19

ivorysql-15 ivorysql-16 ivorysql-17 ivorysql-18 ivorysql-19:
	QA_RPATHS=3 ./build ivorysql $(patsubst ivorysql-%,%,$@)

# The PG18 vectorscale and PG19 anon builds use different cargo-pgrx releases.
ivorysql-18-contrib: IVORY_HOME = $(IVORYSQL_HOME_18)
ivorysql-19-contrib: IVORY_HOME = $(IVORYSQL_HOME_19)
ivorysql-contrib:
	$(MAKE) ivorysql-18-contrib
	$(MAKE) ivorysql-19-contrib

ivorysql-18-contrib ivorysql-19-contrib:
	$(if $(IVORY_HOME),env RUSTUP_HOME="$${RUSTUP_HOME:-$$HOME/.rustup}" HOME="$(IVORY_HOME)" \
		CARGO_HOME="$(IVORY_HOME)/.cargo" PATH="$(IVORY_HOME)/.cargo/bin:$$PATH") \
		QA_RPATHS=3 ./build ivorysql-contrib $(patsubst ivorysql-%-contrib,%,$@)

ivorysql-all: ivorysql-15 ivorysql-16 ivorysql-17 ivorysql-18 ivorysql-19 ivorysql-contrib

pgtde: pgtde-18
babelfish: babelfish-17
orioledb: orioledb-18
orioledb-all: orioledb-18 orioledb-17 orioledb-16

# In a disposable builder, use <product>-bundle to build and install the SDK
# before compiling external components. Plain product targets build only the kernel.
# Example: make -s kernel-inputs TARGETS="pgtde-19-bundle mimus-19-pgtde"
.PHONY: kernel-inputs
kernel-inputs:
	@python3 SPECS/kernels/list-inputs.py $(TARGETS)

private_kernels := pgtde-18 pgtde-19 orioledb-16 orioledb-17 orioledb-18 babelfish-17 babelfish-18 babelfish-19
.PHONY: $(private_kernels) $(private_kernels:%=%-install-sdk) $(private_kernels:%=%-core) $(private_kernels:%=%-extensions) $(private_kernels:%=%-bundle) \
        pgtde-18-tde pgtde-19-tde pgtde-18-contrib pgtde-19-contrib
$(private_kernels): %: %-core
$(private_kernels:%=%-core):
	QA_RPATHS=3 ./build $(word 1,$(subst -, ,$@)) $(word 2,$(subst -, ,$@))

pgtde-18-tde pgtde-19-tde pgtde-18-contrib pgtde-19-contrib:
	QA_RPATHS=3 ./build pgtde-$(word 3,$(subst -, ,$@)) $(word 2,$(subst -, ,$@))
pgtde-18-extensions: pgtde-18-tde pgtde-18-contrib
pgtde-19-extensions: pgtde-19-tde pgtde-19-contrib
orioledb-16-extensions orioledb-17-extensions orioledb-18-extensions:
	QA_RPATHS=3 ./build orioledb-engine $(word 2,$(subst -, ,$@))
babelfish-17-extensions babelfish-18-extensions babelfish-19-extensions:
	QA_RPATHS=3 ./build babelfish-extensions $(word 2,$(subst -, ,$@))

$(private_kernels:%=%-install-sdk): %-install-sdk:
	bash SPECS/kernels/install-sdk.sh $*
$(private_kernels:%=%-bundle): %-bundle: %-core
	$(MAKE) $*-install-sdk
	$(MAKE) $*-extensions

agensgraph:
	QA_RPATHS=3 rpmbuild -ba SPECS/agensgraph.spec

zlog:
	rpmbuild -ba SPECS/zlog.spec

polarstore:
	rpmbuild -ba SPECS/polarstore.spec

polardb:
	QA_RPATHS=3 ./build polardb 17

pgedge: pgedge-18
pgedge-18:
	QA_RPATHS=3 ./build pgedge 18
pgedge-19:
	QA_RPATHS=3 ./build pgedge 19
pgedge-17:
	QA_RPATHS=3 ./build pgedge 17
pgedge-16:
	QA_RPATHS=3 ./build pgedge 16
pgedge-15:
	QA_RPATHS=3 ./build pgedge 15

antlr4:
	rpmbuild -ba SPECS/antlr4-runtime413.spec

###############################################################
#                      Cloudberry Build                        #
###############################################################
cloudberry:
	QA_RPATHS=11 ./build cloudberry 18

cloudberry-backup:
	QA_RPATHS=11 rpmbuild -ba SPECS/cloudberry-backup.spec

cloudberry-pxf:
	QA_RPATHS=11 ./build cloudberry-pxf 18


###############################################################
#                     RPM & SRPM                              #
###############################################################
ls-rpm:
	ls -alh  ~/rpmbuild/RPMS/$(ARCH)/
ls-srpm:
	ls -alh  ~/rpmbuild/SRPMS/
rm-rpm:
	rm -rf  ~/rpmbuild/RPMS/*
rm-srpm:
	rm -rf  ~/rpmbuild/SRPMS/*

###############################################################
#                      .PHONY Targets                         #
###############################################################
# All targets declared as .PHONY to ensure make always runs them
# even if a file with the same name exists

.PHONY: hdr_histogram pg_improv pg_kv pg_try_cast pg_synonym env setup repo tool spec rust pgrx pgrx0161 pgrx0170 pgrx0180 pgrx0181 \
	pgrx0191 pgrx0192 pgrx0193 pgrx0200 pgrx0201 rust1 rust2 rust3 rust4 rust5 rust6 rust7 rust8 rust9 rust10 rust11 time haproxy redis valkey timescaledb \
	timescaledb_toolkit pg_timeseries periods temporal_tables emaj pg_task pg_later pg_background address_standardizer postgis_tiger_geocoder \
	pg_when pg_stl cron_utils q3c qdgc geoip pg_polyline pg_eviltransform pg_geohash pghydro pg_tzf pgvector \
	vchord pgvectorscale pg_vectorsearch pg_pinecone pg_vectorize pg_similarity pg_rrf smlar pg_summarize pg_tiktoken pg_tiktoken_c pg4ml \
	pgml pgmnemo pg_search groonga pgroonga pg_bigm scws scws-install zhparser pg_cjk_parser pg_jieba pg_bestmatch vchord_bm25 \
	pg_tokenizer pg_biscuit pg_textsearch pg_fts textsearch_intl pg_icu_parser acdat pg_pinyin pg_kazsearch psql_bm25s hunspell \
	citus hydra pg_duckdb \
	pg_lake pg_mooncake storage_engine pg_clickhouse pg_parquet pg_ducklake pg_kpart pg_partman pg_orca \
	pg_sorted_heap age onesparse pggraph pgcontext pgzint pgrdf pgwasm pgmq pgmb ulak fsm_core rum pg_ai_query \
	pg_monetdb pg_ilib pg_igraph pg_ttl_index pg_graphql pg_jsonschema jsonschema pg_mentat pg_turbovec jsquery index_advisor \
	pg_plan_filter pg_variables imgsmlr pg_ivm kyber pg_incremental pg_trickle pg_local_cache pg_durable pgs3 provsql fbsql \
	pg_cardano inchi rdkit pg_tle plv8 plruby pljs plx plprql plpgsql_check pg_mockable pgsqlmock pllua plprofiler \
	pg_prefix pg_semver pg_text_semver pgunit pgpdf pglite_fusion md5hash asn1oid \
	pg_roaringbitmap pgfaceting pgsphere pg_country pg_xenophile pg_currency pgcollection \
	numeral pg_rational pgmp pguint pg_uint128 hashtypes pg_uri pg_emailaddr pg_acl pg_duration \
	pg_bikram_sambat pg_rrule chkpass pg_gzip pg_bzip pg_zstd pg_http pg_net pg_csv pg_curl \
	pg_retry pg_protobuf pgproto pgjq pgjwt pg_smtp_client pg_html5_email_address url_encode \
	pgsql_tweaks pg_extra_time pgpcre re2 icu_ext pgqr pg_envvar pg_byteamagic external_file \
	pg_render cat_tools pg_readme pg_relation_sql ddl_historization data_historization pg_schedoc pg_isok pg_hashlib pg_xxhash \
	shacrypt cryptint pg_ecdsa pgsparql pg_idkit pgx_ulid pg_uuid_v8 permuteseq pg_hashids \
	sequential_uuids pg_typeid quantile lower_quantile count_distinct omnisketch ddsketch vasco \
	pgxicor pg_weighted_statistics datasketches first_last_agg argm floatvec aggs_for_vecs \
	aggs_for_arrays pg_arraymath pg_math pg_random pg_base36 pg_base62 pg_base58 pg_financial \
	pg_accumulator pg_convert parray_gin pg_rewrite pg_query_rewrite pg_column_tetris online_advisor pgmemento pg_roast pgfincore pg_cooldown ddlx pglinter \
	pgdd preprepare pg_lock_tree pg_upless pgcozy pg_orphaned pg_crash pg_cheat_funcs pg_fio pg_qos \
	pg_pathcheck pg_disorder pg_savior pg_policy pg_drop_events table_log pg_regresql pg_wait_sampling pg_flight_recorder pgmonitor pg_tracing pg_stat_ch pg_stat_backtrace \
	pg_stat_monitor pg_store_plans pg_track_optimizer pg_datasentinel pgsentinel pg_ash \
	system_stats pg_meta pgnodemx pg_sqlog pgmeminfo toastinfo pg_explain_ui pg_describe pg_relusage pg_stat_tcpinfo \
	pagevis aiven_extras supautils pgsodium-libsodium pgsodium column_encrypt pg_vault pg_vault_tde pg_session_jwt pg_oidc_validator_rust pg_oidc_validator pg_anon \
	pgsmcrypto pg_enigma pg_auditor pgcryptokey login_hook pg_snakeoil pgextwlist pg_command_fw \
	block_copy_command sslutils pg_noset pgspider_ext wrappers sqlite_fdw etcd_fdw rdf_fdw nominatim_fdw redis_fdw \
	pg_redis_pubsub kafka_fdw firebird_fdw aws_s3 documentdb pg_projection session_variable \
	db2fce spat pgl_ddl_deploy wal2mongo pglogical_ticker logical_ddl pg_failover_slots db_migrator libpgfeutils \
	libpgfeutils-install pgactive pgclone pgmqtt decoder_raw mimeo pg_bulkload postgresbson neon pdu \
	pgdog pgdog-install pg_adhoc pg_filedump ivorysql ivorysql-15 ivorysql-16 ivorysql-17 ivorysql-18 ivorysql-19 ivorysql-contrib ivorysql-18-contrib ivorysql-19-contrib ivorysql-all agensgraph zlog polarstore polardb \
	pgtde pgtde-18 pgtde-19 pgedge pgedge-15 pgedge-16 pgedge-17 pgedge-18 pgedge-19 antlr4 babelfish babelfish-17 babelfish-18 babelfish-19 orioledb \
	orioledb-16 orioledb-17 orioledb-18 orioledb-all cloudberry cloudberry-backup cloudberry-pxf \
	ls-rpm ls-srpm rm-rpm rm-srpm

# Extensions added from the September 2026 discovery batch.

pg_circuit:
	./build pg_circuit 16 17 18

macavity:
	./build macavity 16 17 18 19

pg_living_assertions:
	./build pg_living_assertions 15 16 17 18 19

.PHONY: pg_promise_guard
pg_promise_guard:
	./build pg_promise_guard 15 16 17 18 19

pg_grammar_guard:
	./build pg_grammar_guard 15 16 17 18 19

jev:
	./build jev 15 16 17 18 19

kafgres:
	./build kafgres 15 16 17 18 19

# New extension batch: shared pinned sources, PG15-19 where supported.

.PHONY: vgram pg_money edtf_postgres libx509pq \
        pg_statvfs pg_json_diff pgtelemetry pgexporter_ext \
        plphp istore is_jsonb_valid pg_rusage \
        pg_lexo addressing_dictionary pg_statkit colnames

vgram:
	./build vgram 15 16 17 18 19

pg_money:
	./build pg_money 15 16 17 18 19

edtf_postgres:
	./build edtf_postgres 15 16 17 18 19

libx509pq:
	./build libx509pq 15 16 17 18 19

pg_statvfs:
	./build pg_statvfs 15 16 17 18 19

pg_json_diff:
	./build pg_json_diff 15 16 17 18 19

pgtelemetry:
	./build pgtelemetry 15 16 17 18 19

pgexporter_ext:
	./build pgexporter_ext 15 16 17 18 19

plphp:
	./build plphp 15 16 17 18 19

istore:
	./build istore 15 16 17 18 19

is_jsonb_valid:
	./build is_jsonb_valid 15 16 17 18 19

pg_rusage:
	./build pg_rusage 15 16 17 18 19

pg_lexo:
	./build pg_lexo 16 17 18 19

addressing_dictionary:
	./build addressing_dictionary 15 16 17 18 19

pg_statkit:
	./build pg_statkit 15 16 17 18 19

colnames:
	./build colnames 15 16 17 18 19

.PHONY: pg_nanotime pg_tre

# Mimus has its own SDK and ABI. Build/install mimus-19 and its devel RPM first.
mimus_components := mimus-19-pgtde mimus-19-mysql mimus-19-babelfish mimus-19-spock \
	mimus-19-documentdb mimus-19-postgis mimus-19-anon mimus-19-vchord \
	mimus-19-vector mimus-19-wal2json mimus-19-cron mimus-19-lolor \
	mimus-19-snowflake mimus-19-pgaudit mimus-19-pg-stat-monitor mimus-19-set-user \
	mimus-19-credcheck
.PHONY: mimus-19 mimus-19-core mimus-19-install-sdk mimus-19-bundle mimus-19-extensions $(mimus_components)
mimus-19-core: mimus-19
mimus-19-install-sdk:
	bash SPECS/kernels/install-sdk.sh mimus-19

mimus-19-bundle: mimus-19-core
	$(MAKE) mimus-19-install-sdk
	$(MAKE) mimus-19-extensions

mimus-19-extensions: $(mimus_components)

mimus-19:
	python3 SPECS/mimus/stage.py --rpm kernel SOURCES "$(MIMUS_INPUT)" ../src
	QA_RPATHS=3 ./build mimus 19

$(mimus_components): mimus_component = $(@:mimus-19-%=%)
$(mimus_components):
	python3 SPECS/mimus/stage.py --rpm $(mimus_component) SOURCES "$(MIMUS_INPUT)" ../src SPECS/patches
	QA_RPATHS=3 ./build mimus-$(mimus_component) 19
