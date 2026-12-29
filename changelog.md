# Changelog

All notable changes to this project will be documented in this file.

### Changelog

2026-12-28 - [FIX] - Harden locust generators for thread/fork safety and strict input guards

Detalhes:

- Replace unprotected itertools.count(1) and global random.* state in AI/skills/documentation/locust/locust.md with thread-/fork-safe per-thread/PID random.Random via threading.local() + secrets.randbits(64), threading.Lock-guarded per-PID LCG for CPF/CNPJ Mod-11, lock-free uclamp using time.time_ns() + uuid4().hex[:8] with exact avail = b - len(core) - 1 length clamping (preventing max_length overflow and leading punctuation), finite decimal and explicit ValueError guards across all 11 generators plus positive-int env parsing in common/config.py, and expanded Step 5 offline ThreadPoolExecutor concurrency verification - pedrovotf - 2026-12-28 - #46 - PENDING
- Synchronize README.md and manifest/skills/skills.yaml with thread-/fork-safe locust generator contracts, ValueError guards, and offline concurrency verification - pedrovotf - 2026-12-28 - #46 - PENDING

2026-12-28 - [NEW] - Add contract-safe Locust payload generators and streamline locust skill

Detalhes:

- Add contract-, validator-, and database-compliant pure-stdlib random payload generators specification (common/generators.py with 11 signatures: Mod-11 CPF/CNPJ, unique length-clamped emails/codes, bounded names, multi-class passwords with special characters, phones, age-bounded birth dates, precision-bounded decimals, enum choices, and runtime FK ID pools via LOCUST_[[ENTITY]]_IDS) to AI/skills/documentation/locust/locust.md and compact the skill definition to 107 lines while preserving all 9 Hard Rules, canonical layout, common/config.py, StandardMassLoadShape, per-endpoint/aggregator skeletons, README guidance, and unified single-command static verification - pedrovotf - 2026-12-28 - #46 - PENDING
- Synchronize AI/Rules.md, AI/agents/documentation-admin.md, AI/skills/documentation/documentation.md, README.md, manifest/agents/agents.yaml, and manifest/skills/skills.yaml with common/generators.py payload generation, offline invariant assertions, and concise locust trigger metadata - pedrovotf - 2026-12-28 - #46 - PENDING

2026-12-28 - [NEW] - Add locust skill to documentation-admin for per-endpoint mass and load testing

Detalhes:

- Add AI/skills/documentation/locust/locust.md defining the autonomous, creation-only Locust mass/load test generator under [[SERVICE_FOLDER]]/locust/ (e.g., Projeto.Exemplo/locust/ or src/locust/ alongside main.py) mirroring Postman's nested single-segment folders ([[route_segments]]/[[action_name]]/locustfile.py, zero '/' or HTTP-verb folders, zero root locust/__init__.py to preserve PEP 420 PyPI locust imports) and enforcing StandardMassLoadShape (10 initial calls ramping +250 every 5 seconds up to 5,000 over 2.5 minutes / 150 seconds) with static python3 -m py_compile verification, zero live HTTP execution, and zero .env reads - pedrovotf - 2026-12-28 - #46 - PENDING
- Register hub symlink .agents/skills/locust/SKILL.md pointing to ../../../AI/skills/documentation/locust/locust.md - pedrovotf - 2026-12-28 - #46 - PENDING
- Integrate locust across AI/skills/documentation/documentation.md, AI/agents/documentation-admin.md, AI/agents/nievo-orchestrator.md, AI/agents/*-admin.md handoffs, AI/skills/git/pull-request.md, AI/Rules.md, AI/skills/setup/templates/directive.template.md (plus all 8 generated multi-AI directive files), manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 55 to 56) - pedrovotf - 2026-12-28 - #46 - PENDING

2026-12-28 - [SEC] - Enforce restricted host-directory pre-creation alerts (chmod 700 and non-root chown) for local persistent volumes across DevOps skills

Detalhes:

- Require explicit pre-creation alerts (mkdir -p, chmod 700, and container non-root chown) across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, setup-devops, docker, all six mandatory [[PROJECT_ROOT]]/volumes/[[APPLICATION]] database skills (postgres, arcade-db, redis, mysql, mongo, clickhouse), and stateful/PKI/linter DevOps skills (rustfs, openbao, kafka, apache-iceberg, prometheus, grafana, grafana-loki, open-telemetry, cert-manager, letsencrypt, mega-linter), replacing Kubernetes hostPath DirectoryOrCreate with pre-created 0700 Directory mounts and adding volumes/ ignore coverage in setup-devops. - pedrovotf - 2026-12-28 - #43 - PENDING
- Synchronize manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md with mandatory restricted host-volume pre-creation rules. - pedrovotf - 2026-12-28 - #43 - PENDING

2026-12-28 - [SEC] - Enforce NetworkPolicy and Ingress edge-block validation for administrative and debug endpoints across observability and edge DevOps skills

Detalhes:

- Mandate pre-flight and verification audits across prometheus, grafana-loki, open-telemetry, grafana, and related edge/infrastructure skills (nginx, kong-api-gateway, kubernetes, openbao, apache-iceberg, rustfs, arcade-db, clickhouse, kafka) so administrative, lifecycle, destructive, internal-metrics, and debug endpoints/ports (zpages, pprof, admin-api, /-/reload, /-/quit, /flush, /loki/api/v1/delete, /*ring*, /config, /metrics, /v1/sys/*) are actively blocked in L3/L4 NetworkPolicies and L7 Ingress/edge-proxy rules without enabling unsafe ingress-nginx snippet annotations. - pedrovotf - 2026-12-28 - #43 - PENDING
- Synchronize AI/agents/devops-admin.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md with mandatory edge-exposure validation rules. - pedrovotf - 2026-12-28 - #43 - PENDING

2026-12-27 - [REFACTOR] - Reduce devops-admin prompt duplication while preserving canonical skill rules

Detalhes:

- Shorten the devops-admin profile and manifest routing summary; keep global safety gates in the agent and delegate service-specific rules to the applicable canonical skills. - pedrovotf - 2026-12-27 - #43 - PENDING
- Load only relevant skills and required dependencies; synchronize the README agent summary. - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add mysql skill for managing MySQL inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/mysql.md defining the interactive MySQL relational database server, persistent storage (always rooted at [[PROJECT_ROOT]]/volumes/[[APPLICATION]]), InnoDB Cluster/Group Replication HA, GTID replication, backup, and ecosystem wiring manager preferring declarative Single-Instance Persistent MySQL Mode (pinned mysql:[[MYSQL_TAG]], :ro /etc/mysql/conf.d/zz-nievo.cnf, caching_sha2_password + least-privilege app user, datadir=/var/lib/mysql/data, replicas: 1, and mandatory persistent volume backed by [[PROJECT_ROOT]]/volumes/[[APPLICATION]]) while always questioning the user to confirm the operating, topology, HA, backup, and orchestration mode (Single-Instance Persistent recommended vs. High-Availability InnoDB Cluster / Group Replication with odd >= 3 members and optional MySQL Router :6446/:6447 under [[PROJECT_ROOT]]/volumes/[[APPLICATION]]/[[INSTANCE_ID]] vs. Asynchronous GTID Primary/Replica vs. Kubernetes Oracle MySQL Operator mysql.oracle.com/v2 or Percona PerconaXtraDBCluster pxc.percona.com/v1 CRDs vs. mysqld_exporter :9104, scheduled mysqldump backup & consumer wiring) inside Kubernetes clusters (1-resource-per-file Namespace/ServiceAccount with automountServiceAccountToken=false and zero K8s secrets RBAC/PersistentVolume rooted at [[PROJECT_ROOT]]/volumes/[[APPLICATION]] with Retain/PersistentVolumeClaim/ConfigMap/Secret placeholder/StatefulSet-or-Deployment/Services headless & ClusterIP :3306/CronJob backup concurrencyPolicy Forbid/NetworkPolicy, non-root UID/GID 999:999, MYSQL_PWD-backed mysqladmin ping probes, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/mysql.yaml + docker/mysql/{my.cnf,init/*.sql} + docker/volume.yaml bound to [[PROJECT_ROOT]]/volumes/[[APPLICATION]], MYSQL_PWD-backed mysqladmin ping healthcheck, read_only/tmpfs on /tmp and /var/run/mysqld, zero docker.sock, zero port collision including :3306, and collision-checked integration with compose.yaml, network.yaml, kong.yaml, grafana.yaml, openbao.yaml, postgres.yaml, redis.yaml, rustfs.yaml, open-telemetry.yaml, prometheus.yaml, cert-manager/letsencrypt, and envs.example), with placeholder-only secrets (caching_sha2_password, zero root/password/admin weak defaults) and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/mysql/SKILL.md pointing to ../../../AI/skills/devops/mysql.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate mysql across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 52 to 53) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add mongo skill for managing MongoDB inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/mongo.md defining the interactive MongoDB document database server, persistent storage (always rooted at [[PROJECT_ROOT]]/volumes/[[APPLICATION]]), Replica Set / Sharded Cluster HA, SCRAM-SHA-256 authentication, backup, and ecosystem wiring manager preferring declarative Single-Instance Persistent MongoDB Mode (pinned mongo:[[MONGO_TAG]], :ro /etc/mongod.conf, security.authorization enabled + SCRAM-SHA-256, storage.dbPath=/data/db/data, replicas: 1, and mandatory persistent volume backed by [[PROJECT_ROOT]]/volumes/[[APPLICATION]]) while always questioning the user to confirm the operating, topology, HA, backup, and orchestration mode (Single-Instance Persistent recommended vs. High-Availability Replica Set with odd >= 3 voting members, keyFile/x509 internal auth and per-member paths under [[PROJECT_ROOT]]/volumes/[[APPLICATION]]/[[INSTANCE_ID]] vs. Sharded Cluster with mongos :27017, config servers :27019 and shards :27018 vs. Kubernetes MongoDB Community Operator mongodbcommunity.mongodb.com/v1 MongoDBCommunity CRD vs. mongodb_exporter :9216, scheduled mongodump backup & consumer wiring) inside Kubernetes clusters (1-resource-per-file Namespace/ServiceAccount with automountServiceAccountToken=false and zero K8s secrets RBAC/PersistentVolume rooted at [[PROJECT_ROOT]]/volumes/[[APPLICATION]] with Retain/PersistentVolumeClaim/ConfigMap/Secret placeholder/StatefulSet-or-Deployment/Services headless & ClusterIP :27017/CronJob backup concurrencyPolicy Forbid/NetworkPolicy, non-root UID/GID 999:999, authenticated mongosh ping probes, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/mongo.yaml + docker/mongo/{mongod.conf,init/*.js} + docker/volume.yaml bound to [[PROJECT_ROOT]]/volumes/[[APPLICATION]], mongosh ping healthcheck, read_only/tmpfs on /tmp and /var/log/mongodb, zero docker.sock, zero port collision including :27017 vs. arcade-db MongoDB plugin, and collision-checked integration with compose.yaml, network.yaml, kong.yaml, grafana.yaml, openbao.yaml, postgres.yaml, redis.yaml, rustfs.yaml, open-telemetry.yaml, prometheus.yaml, cert-manager/letsencrypt, and envs.example), with placeholder-only secrets (SCRAM-SHA-256, zero root/admin/password/empty defaults, never --noauth) and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/mongo/SKILL.md pointing to ../../../AI/skills/devops/mongo.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate mongo across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 53 to 54) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add clickhouse skill for managing ClickHouse inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/clickhouse.md defining the interactive ClickHouse columnar OLAP database server, persistent storage (always rooted at [[PROJECT_ROOT]]/volumes/[[APPLICATION]]), ReplicatedMergeTree / ClickHouse Keeper HA, backup, and ecosystem wiring manager preferring declarative Single-Instance Persistent ClickHouse Mode (pinned clickhouse/clickhouse-server:[[CLICKHOUSE_TAG]], :ro config.d/ + users.d/ with default user locked, password_sha256_hex + least-privilege app user, path=/var/lib/clickhouse/data, replicas: 1, and mandatory persistent volume backed by [[PROJECT_ROOT]]/volumes/[[APPLICATION]]) while always questioning the user to confirm the operating, topology, HA, backup, and orchestration mode (Single-Instance Persistent recommended vs. High-Availability ReplicatedMergeTree with odd >= 3 ClickHouse nodes and odd >= 3 ClickHouse Keeper nodes under [[PROJECT_ROOT]]/volumes/[[APPLICATION]]/[[INSTANCE_ID]] vs. Kubernetes Altinity ClickHouse Operator clickhouse.altinity.com/v1 ClickHouseInstallation / clickhouse-keeper.altinity.com/v1 ClickHouseKeeperInstallation CRDs vs. built-in Prometheus :9363 + clickhouse-exporter, scheduled clickhouse-backup or BACKUP backup & consumer wiring) inside Kubernetes clusters (1-resource-per-file Namespace/ServiceAccount with automountServiceAccountToken=false and zero K8s secrets RBAC/PersistentVolume rooted at [[PROJECT_ROOT]]/volumes/[[APPLICATION]] with Retain/PersistentVolumeClaim/ConfigMap/Secret placeholder/StatefulSet-or-Deployment/Services headless & ClusterIP :8123/:9000/CronJob backup concurrencyPolicy Forbid/NetworkPolicy, non-root UID/GID 101:101, /ping HTTP or tcpSocket :9000 probes, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/clickhouse.yaml + docker/clickhouse/{config.xml,users.xml,config.d/*,users.d/*} + docker/volume.yaml bound to [[PROJECT_ROOT]]/volumes/[[APPLICATION]], HTTP /ping healthcheck, read_only/tmpfs on /tmp, /var/log/clickhouse-server and /var/run/clickhouse-server, zero docker.sock, zero port collision including :8123, :9000 vs. RustFS S3 :9000/MinIO, :9009, :9181, :9234 and :9363, and collision-checked integration with compose.yaml, network.yaml, kong.yaml, grafana.yaml, openbao.yaml, postgres.yaml, redis.yaml, rustfs.yaml, open-telemetry.yaml, prometheus.yaml, cert-manager/letsencrypt, and envs.example), with placeholder-only secrets (locked default user + password_sha256_hex, zero default/clickhouse/password weak defaults) and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/clickhouse/SKILL.md pointing to ../../../AI/skills/devops/clickhouse.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate clickhouse across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 54 to 55) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add redis skill for managing Redis inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/redis.md defining the interactive Redis in-memory data store, cache, message broker/streams, persistent storage (always rooted at [[PROJECT_ROOT]]/volumes/[[APPLICATION]]), Sentinel failover / Redis Cluster HA sharding, ACL security, backup, and ecosystem wiring manager preferring declarative Single-Instance Persistent Redis Mode (pinned redis:[[REDIS_TAG]], -alpine, or redis/redis-stack-server:[[REDIS_STACK_TAG]], flavor-matched non-root UID/GID 999:999/999:1000/10001:10001, :ro /usr/local/etc/redis/redis.conf + users.acl, hybrid AOF + RDB at dir /data/redis, and mandatory persistent volume backed by [[PROJECT_ROOT]]/volumes/[[APPLICATION]]) while always questioning the user to confirm the operating, topology, durability, HA/sharding, and orchestration mode (Single-Instance Persistent recommended vs. High-Availability Primary/Replica + Redis Sentinel :26379 odd >= 3-quorum failover under [[PROJECT_ROOT]]/volumes/[[APPLICATION]]/[[INSTANCE_ID]] vs. Distributed Sharded Redis Cluster >= 6 nodes under [[PROJECT_ROOT]]/volumes/[[APPLICATION]]/[[INSTANCE_ID]] vs. Kubernetes OT-Container-Kit Redis Operator CRDs redis.redis.opstreelabs.in/v1beta2, redis_exporter :9121, scheduled backup & consumer wiring) inside Kubernetes clusters (1-resource-per-file Namespace/ServiceAccount with automountServiceAccountToken=false and zero K8s secrets RBAC/PersistentVolume rooted at [[PROJECT_ROOT]]/volumes/[[APPLICATION]] with Retain/PersistentVolumeClaim/ConfigMap/Secret placeholder/StatefulSet-or-Deployment/Services headless & ClusterIP :6379/Sentinel :26379/CronJob backup concurrencyPolicy Forbid/NetworkPolicy/optional PDB or OT-Container-Kit CRDs, REDISCLI_AUTH-backed redis-cli ping probes, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/redis.yaml + docker/redis/{redis.conf,users.acl.example,sentinel.conf} + docker/volume.yaml bound to [[PROJECT_ROOT]]/volumes/[[APPLICATION]], REDISCLI_AUTH-backed redis-cli ping healthcheck, read_only/tmpfs on /tmp and /run, zero docker.sock, zero port collision including :6379 vs. arcade-db Redis plugin, and collision-checked integration with compose.yaml, network.yaml, kong.yaml, grafana.yaml, openbao.yaml, postgres.yaml, arcade-db.yaml, rustfs.yaml, open-telemetry.yaml, prometheus.yaml, cert-manager/letsencrypt, and envs.example), with placeholder-only secrets (zero nopass or weak redis/password/changeme defaults) and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/redis/SKILL.md pointing to ../../../AI/skills/devops/redis.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate redis across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 51 to 52) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add arcade-db skill for managing ArcadeDB inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/arcade-db.md defining the interactive ArcadeDB multi-model database server (Graph, Document, Key-Value, Search, Time-Series, Vector), persistent storage (always rooted at [[PROJECT_ROOT]]/volumes/[[APPLICATION]]), Raft HA cluster, multi-protocol compatibility plugins, backup, and ecosystem wiring manager preferring declarative Single-Instance Persistent Multi-Model ArcadeDB Mode (pinned arcadedata/arcadedb:[[ARCADEDB_TAG]] or arcadedata/arcadedb-headless:[[ARCADEDB_TAG]], non-root 1000:1000, :ro seed configs, /api/v1/ready probes, and mandatory persistent volume backed by [[PROJECT_ROOT]]/volumes/[[APPLICATION]] with isolated databases/config/backups subpaths) while always questioning the user to confirm the operating, topology, protocol-plugin, HA, and orchestration mode (Single-Instance Persistent recommended vs. High-Availability Distributed Raft Cluster with odd >= 3-node quorum under [[PROJECT_ROOT]]/volumes/[[APPLICATION]]/[[INSTANCE_ID]] vs. Multi-Protocol Compatibility Plugins Bolt :7687 / Postgres :5432 / Gremlin :8182 / Redis :6379 / MongoDB :27017 / gRPC :50051 vs. /prometheus metrics, scheduled backup & consumer wiring) inside Kubernetes clusters (1-resource-per-file Namespace/ServiceAccount with automountServiceAccountToken=false and zero K8s secrets RBAC/PersistentVolume rooted at [[PROJECT_ROOT]]/volumes/[[APPLICATION]] with Retain/PersistentVolumeClaim/ConfigMap/Secret placeholder/StatefulSet-or-Deployment/Services headless & ClusterIP :2480 and :2424/CronJob backup concurrencyPolicy Forbid/optional Ingress TLS :2480/NetworkPolicy/optional PDB, non-root UID/GID 1000, /api/v1/ready probes, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/arcade-db.yaml + docker/arcade-db/{server-groups.json,backup.json,gremlin-server.yaml} + docker/volume.yaml bound to [[PROJECT_ROOT]]/volumes/[[APPLICATION]], /api/v1/ready healthcheck, read_only/tmpfs on /tmp and /home/arcadedb/log, zero docker.sock, zero port collision including :5432 vs. postgres and :8182 vs. apache-iceberg, and collision-checked integration with compose.yaml, network.yaml, postgres.yaml, apache-iceberg.yaml, rustfs.yaml, openbao.yaml, open-telemetry.yaml, prometheus.yaml, grafana-loki.yaml, grafana.yaml, ingress.yaml/nginx.yaml/kong.yaml, cert-manager/letsencrypt, and envs.example), with placeholder-only secrets (zero playwithdata/root/admin weak defaults) and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/arcade-db/SKILL.md pointing to ../../../AI/skills/devops/arcade-db.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate arcade-db across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 50 to 51) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add postgres skill for managing PostgreSQL inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/postgres.md defining the interactive PostgreSQL database server, persistent storage (always rooted at [[PROJECT_ROOT]]/volumes/[[APPLICATION]]), replication/HA, connection pooling, backup, and ecosystem wiring manager preferring declarative Single-Instance Persistent PostgreSQL Mode (pinned postgres:[[POSTGRES_TAG]], :ro /etc/postgresql/postgresql.conf + /etc/postgresql/pg_hba.conf with scram-sha-256 & --data-checksums, PGDATA=/var/lib/postgresql/data/pgdata, and mandatory persistent volume backed by [[PROJECT_ROOT]]/volumes/[[APPLICATION]]) while always questioning the user to confirm the operating, topology, HA, pooling, and orchestration mode (Single-Instance Persistent recommended vs. High-Availability Primary/Standby Streaming Replication in per-replica subpaths vs. Kubernetes CloudNativePG postgresql.cnpg.io/v1 Cluster/Pooler/ScheduledBackup CRDs vs. PgBouncer :6432, postgres-exporter :9187, backup CronJob/service & consumer database wiring) inside Kubernetes clusters (1-resource-per-file Namespace/ServiceAccount with automountServiceAccountToken=false and zero K8s secrets RBAC/PersistentVolume rooted at [[PROJECT_ROOT]]/volumes/[[APPLICATION]] with Retain/PersistentVolumeClaim/ConfigMap/Secret placeholder/StatefulSet-or-Deployment/Services headless & ClusterIP :5432/PgBouncer :6432/CronJob backup concurrencyPolicy Forbid/NetworkPolicy or CloudNativePG CRDs, flavor-matched non-root UID/GID 999/70/26, pg_isready probes, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/postgres.yaml + docker/postgres/{postgresql.conf,pg_hba.conf,init/*.sql,pgbouncer.ini} + docker/volume.yaml bound to [[PROJECT_ROOT]]/volumes/[[APPLICATION]], pg_isready healthcheck, read_only/tmpfs on /tmp and /var/run/postgresql, sized shm_size, zero docker.sock, zero port collision, and collision-checked integration with compose.yaml, network.yaml, kong.yaml, grafana.yaml, openbao.yaml, apache-iceberg.yaml, rustfs.yaml, open-telemetry.yaml, prometheus.yaml, cert-manager/letsencrypt, and envs.example), with placeholder-only secrets (zero trust/md5 or weak postgres/password defaults) and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/postgres/SKILL.md pointing to ../../../AI/skills/devops/postgres.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate postgres across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 49 to 50) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add apache-iceberg skill for managing Apache Iceberg inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/apache-iceberg.md defining the interactive Apache Iceberg lakehouse REST catalog, metadata persistence, warehouse storage, and table-maintenance manager preferring declarative Official Apache Iceberg REST Catalog Mode (pinned apache/iceberg-rest-fixture:[[ICEBERG_TAG]] on :8181, persistent SQLite JDBC at /var/lib/iceberg [replicas: 1] or PostgreSQL JDBC — never silent :memory: by default — and S3-compatible/rustfs warehouse s3://[[ICEBERG_WAREHOUSE_BUCKET]]/ via S3FileIO) while always questioning the user to confirm the operating, catalog-engine, metadata-backend, warehouse, and orchestration mode (declarative Official Iceberg REST Catalog recommended vs. Enterprise / HA Multi-Replica REST Catalog & Governance with Apache Polaris / Lakekeeper / Project Nessie over PostgreSQL vs. Scheduled Table Maintenance CronJob and Kubernetes Spark/Flink Operator CRDs vs. query/streaming engine & lakehouse integration wiring) inside Kubernetes clusters (1-resource-per-file Namespace/ServiceAccount with automountServiceAccountToken=false and zero K8s secrets RBAC/ConfigMap/Secret placeholder/StatefulSet-or-Deployment/ClusterIP :8181 separated from internal-only :8182 management/optional bootstrap Job/optional maintenance CronJob with concurrencyPolicy Forbid/NetworkPolicy/Ingress or Spark/Flink CRDs, flavor-matched non-root UID/GID 1000/10000/65532, /v1/config or /q/health or native lakekeeper healthcheck probes, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/apache-iceberg.yaml + docker/apache-iceberg/{catalog.properties,pyiceberg.yaml,spark-defaults.conf,trino-iceberg.properties}, read_only/tmpfs /tmp, flavor-accurate healthcheck including distroless Lakekeeper binary check, zero docker.sock, zero port collision including Nessie :9000 vs. RustFS, and collision-checked integration with compose.yaml, rustfs.yaml, kafka.yaml, openbao.yaml, open-telemetry.yaml, prometheus.yaml, grafana-loki.yaml, grafana.yaml, cert-manager/letsencrypt, ingress.yaml/nginx.yaml/kong.yaml, volume.yaml, network.yaml, and envs.example), with placeholder-only secrets (zero admin/password/rustfsadmin defaults) and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/apache-iceberg/SKILL.md pointing to ../../../AI/skills/devops/apache-iceberg.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate apache-iceberg across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 48 to 49) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add kafka skill for managing Apache Kafka inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/kafka.md defining the interactive Apache Kafka event streaming, KRaft broker/controller cluster, topic/ACL, and ecosystem manager preferring declarative ZooKeeper-free KRaft Single-Node Combined Mode (process.roles=broker,controller, pinned apache/kafka:[[KAFKA_TAG]] or apache/kafka-native:[[KAFKA_TAG]], :ro /mnt/shared/config/server.properties, persistent /var/lib/kafka/data, deterministic CLUSTER_ID, and separated INTERNAL/EXTERNAL/CONTROLLER listeners) while always questioning the user to confirm the operating, topology, consensus/storage, security, and orchestration mode (declarative KRaft Single-Node Combined recommended vs. Distributed Multi-Node HA KRaft Cluster with odd 3-voter quorum and min.insync.replicas=2 vs. Kubernetes Strimzi kafka.strimzi.io/v1beta2 KafkaNodePool/Kafka/KafkaTopic/KafkaUser Operator CRDs vs. client/observability/companion ecosystem wiring) inside Kubernetes clusters (1-resource-per-file Namespace/ServiceAccount with automountServiceAccountToken=false and zero K8s RBAC/ConfigMap/Secret placeholder/StatefulSet-or-Deployment/headless & ClusterIP Service without exposing :9093/optional topic-bootstrap Job/NetworkPolicy/TLS-passthrough Ingress or Strimzi CRDs, non-root UID/GID 1000, :ro /mnt/shared/config avoiding :ro /opt/kafka/config, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/kafka.yaml + docker/kafka/{server.properties,jmx-prometheus.yml,topics-bootstrap.sh}, built-in kafka-broker-api-versions.sh healthcheck, read_only/tmpfs on /tmp, /opt/kafka/config, and /opt/kafka/logs, zero docker.sock, zero port collision including Alertmanager :9093, and collision-checked integration with compose.yaml, openbao.yaml, open-telemetry.yaml, prometheus.yaml, grafana-loki.yaml, grafana.yaml, cert-manager/letsencrypt, ingress.yaml/nginx.yaml/kong.yaml, volume.yaml, network.yaml, and envs.example), with placeholder-only secrets, ACL/SASL_SSL/mTLS defaults, and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/kafka/SKILL.md pointing to ../../../AI/skills/devops/kafka.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate kafka across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 47 to 48) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add rustfs skill for managing RustFS inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/rustfs.md defining the interactive RustFS S3-compatible object storage, erasure-coding cluster, and bucket/policy manager preferring declarative Single-Node / Single-Pool Persistent Object Storage (SNSD/SNMD with pinned rustfs/rustfs:[[RUSTFS_TAG]], /data or striped /data/rustfs{0...3}, declarative env/policy ConfigMaps + placeholder Secret) while always questioning the user to confirm the operating, topology, storage, and orchestration mode (declarative Single-Node / Single-Pool recommended vs. Distributed Multi-Node Erasure-Coding MNMD >=4-node parity cluster vs. Kubernetes rustfs.com/v1alpha1 Tenant Operator CRDs vs. S3 consumer/backend integration wiring) inside Kubernetes clusters (1-resource-per-file Namespace/ServiceAccount with automountServiceAccountToken=false and zero K8s RBAC/ConfigMap/Secret placeholder/StatefulSet-or-Deployment/headless & ClusterIP Service separating :9000 S3 API from internal-only :9001 Console/optional bootstrap Job/NetworkPolicy/Ingress on :9000 only or Tenant CRD, non-root UID/GID 10001, /health probes, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/rustfs.yaml + optional docker/rustfs/policies/*.json, built-in curl /health healthcheck, read_only/tmpfs on /tmp and /logs, zero rustfsadmin defaults, zero docker.sock, and collision-checked integration with compose.yaml, openbao.yaml, open-telemetry.yaml, prometheus.yaml, grafana-loki.yaml, grafana.yaml, cert-manager/letsencrypt, ingress.yaml/nginx.yaml/kong.yaml, volume.yaml, network.yaml, and envs.example), with placeholder-only secrets, private-by-default buckets, and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/rustfs/SKILL.md pointing to ../../../AI/skills/devops/rustfs.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate rustfs across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 46 to 47) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add openbao skill for managing OpenBao inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/openbao.md defining the interactive OpenBao secrets, encryption, PKI, and access manager preferring declarative file-configured Integrated Raft storage with static/transit auto-unseal (:ro /openbao/config/config.hcl + :ro /openbao/policies/*.hcl + storage "raft" at /openbao/data + seal "static" placeholder key + optional OpenBao v2.1+ declarative initialize bootstrap & stdout HMAC audit) while always questioning the user to confirm the operating, storage, unseal/initialization, and secret-delivery mode (declarative Integrated Raft + auto-unseal recommended vs. PostgreSQL storage backend vs. Kubernetes External Secrets Operator / Secrets Store CSI / OpenBao Agent integration vs. Docker-only loopback ephemeral dev server) inside Kubernetes clusters (1-resource-per-file Namespace/ServiceAccount/system:auth-delegator ClusterRoleBinding without K8s secrets RBAC/ConfigMap/Secret placeholder/StatefulSet with replicas 1 or 3 odd/headless & ClusterIP Service without exposing :8201/NetworkPolicy/Ingress or ESO/CSI/Agent manifests, non-root UID 100 / GID 1000, zero IPC_LOCK & zero disable_mlock, sealed-safe probes on /v1/sys/health, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/openbao.yaml + docker/openbao/{config.hcl,policies/*.hcl,agent/*}, native bao status healthcheck, read_only/tmpfs, zero docker.sock, zero :8201 exposure, and collision-checked integration with compose.yaml, cert-manager/letsencrypt, prometheus.yaml, grafana-loki.yaml, grafana.yaml, ingress.yaml/nginx.yaml/kong.yaml, volume.yaml, network.yaml, and envs.example), with placeholder-only secrets and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/openbao/SKILL.md pointing to ../../../AI/skills/devops/openbao.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate openbao across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 45 to 46) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add mega-linter skill for managing MegaLinter inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/mega-linter.md defining the interactive MegaLinter polyglot code, IaC, and security linter/scanner manager preferring declarative read-only audit mode (APPLY_FIXES=none, :ro .mega-linter.yml + :ro /workspace + pinned stack flavor oxsecurity/megalinter*:[[MEGALINTER_TAG]] + isolated SARIF/JSON/text reports with FILEIO_REPORTER=false) while always questioning the user to confirm the operating, execution, flavor, and fix mode (read-only audit recommended vs. scheduled Kubernetes CronJob vs. Tekton Task/Argo WorkflowTemplate CRDs vs. controlled Docker-only local auto-fix) inside Kubernetes clusters (1-resource-per-file Namespace/ServiceAccount with automountServiceAccountToken=false and zero RBAC/ConfigMap/Secret placeholder/PVC/Job-or-CronJob/NetworkPolicy deny-all egress or Tekton/Argo CRDs, non-root UID/GID 1000, backoffLimit=0, zero Service/Ingress, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/mega-linter.yaml with profiles: [lint] and restart: no + docker/mega-linter/{.mega-linter.yml,configs/*}, network_mode none default, read_only/tmpfs, healthcheck disabled, zero host ports, zero docker.sock, and collision-checked integration with compose.yaml, volume.yaml, network.yaml, and envs.example), with mandatory .env*/mcp_secrets.env/docker/envs.local FILTER_REGEX_EXCLUDE, placeholder-only secrets, and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/mega-linter/SKILL.md pointing to ../../../AI/skills/devops/mega-linter.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate mega-linter across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 44 to 45) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add grafana-loki skill for managing Grafana Loki inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/grafana-loki.md defining the interactive Grafana Loki log aggregation, TSDB storage, ruler, and OTLP/log ingestion manager preferring declarative file-configured Single-Binary Monolithic TSDB (-target=all, :ro /etc/loki/loki-config.yaml + /etc/loki/rules/* + local filesystem TSDB v13) while always questioning the user to confirm the operating, deployment, storage, and ingestion mode (Single-Binary Monolithic local TSDB recommended for single-replica vs. Simple Scalable read/write/backend + object storage vs. Kubernetes Loki Operator CRDs loki.grafana.com/v1) inside Kubernetes clusters (1-resource-per-file ConfigMap/Secret/ServiceAccount/Alloy RBAC without secrets access/PVC/StatefulSet-or-Deployment/Service/NetworkPolicy/Ingress or LokiStack/RulerConfig/AlertingRule/RecordingRule CRDs, non-root UID/GID 10001, allow_structured_metadata and compactor retention, admin/delete/debug endpoints locked down & auth_enabled tenancy guard, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/grafana-loki.yaml + docker/grafana-loki/{loki-config.yaml,rules/*,config.alloy}, -config.expand-env=true for ${VAR} placeholders, loki -verify-config healthcheck without curl/wget, read_only/tmpfs, zero docker.sock, and collision-checked integration with compose.yaml, open-telemetry.yaml, prometheus.yaml, grafana.yaml, ingress.yaml/nginx.yaml/kong.yaml, volume.yaml, network.yaml, cert-manager/letsencrypt, and envs.example), with placeholder-only secrets and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/grafana-loki/SKILL.md pointing to ../../../AI/skills/devops/grafana-loki.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate grafana-loki across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 43 to 44) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add open-telemetry skill for managing OpenTelemetry inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/open-telemetry.md defining the interactive OpenTelemetry Collector (traces, metrics, logs) and instrumentation manager preferring declarative file-configured OTel Collector Gateway (:ro otel-collector-config.yaml receiving OTLP gRPC :4317 and HTTP :4318) while always questioning the user to confirm the operating, deployment, and instrumentation mode (declarative Collector Gateway recommended vs. Agent + Gateway DaemonSet/persistent file_storage queue vs. Kubernetes OpenTelemetry Operator CRDs opentelemetry.io/v1beta1 and v1alpha1 Instrumentation) inside Kubernetes clusters (1-resource-per-file ConfigMap/Secret/ServiceAccount/RBAC without secrets access/PVC/Deployment-or-DaemonSet/Service/NetworkPolicy/Ingress or OpenTelemetryCollector/Instrumentation CRDs, non-root UID/GID 10001, memory_limiter first + GOMEMLIMIT + batch, zpages/pprof disabled, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/open-telemetry.yaml + docker/open-telemetry/otel-collector-config.yaml, distroless-safe healthchecks without curl/wget, read_only/tmpfs, zero docker.sock, and collision-checked integration with compose.yaml, prometheus.yaml, grafana.yaml, ingress.yaml/nginx.yaml/kong.yaml, volume.yaml, network.yaml, cert-manager/letsencrypt, and envs.example), with placeholder-only ${env:...} secrets and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/open-telemetry/SKILL.md pointing to ../../../AI/skills/devops/open-telemetry.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate open-telemetry across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 42 to 43) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add prometheus skill for managing Prometheus inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/prometheus.md defining the interactive Prometheus metrics scraping, service discovery, recording/alerting rules, and optional Alertmanager manager preferring declarative file-configured local TSDB (:ro /etc/prometheus/prometheus.yml + rules/*.yml + targets/*.yml file_sd_configs) while always questioning the user to confirm the operating, discovery, and storage mode (declarative file-configured local TSDB recommended for single-replica vs. Kubernetes Prometheus Operator CRDs monitoring.coreos.com/v1 vs. HA / remote_write to long-term TSDB) inside Kubernetes clusters (1-resource-per-file ConfigMap/Secret/ServiceAccount/RBAC/PVC/StatefulSet-or-Deployment/Service/NetworkPolicy/Ingress or Prometheus Operator CRDs, non-root UID/GID 65534, admin API disabled & lifecycle reload locked down, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/prometheus.yaml + docker/prometheus/{prometheus.yml,rules/*.yml,targets/*.yml,web-config.yml,alertmanager.yml}, BusyBox wget healthcheck, read_only/tmpfs, zero docker.sock, and collision-checked integration with compose.yaml, grafana.yaml, ingress.yaml/nginx.yaml/kong.yaml, volume.yaml, network.yaml, cert-manager/letsencrypt, and envs.example), with placeholder-only *_file secrets and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/prometheus/SKILL.md pointing to ../../../AI/skills/devops/prometheus.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate prometheus across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 41 to 42) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add grafana skill for managing Grafana inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/grafana.md defining the interactive Grafana observability, datasources, dashboards, and Unified Alerting manager preferring declarative file-based provisioning (/etc/grafana/provisioning/ + /etc/grafana/dashboards mounted :ro) while always questioning the user to confirm the operating/persistence mode (declarative file-provisioned SQLite recommended for single-replica vs. PostgreSQL backend for HA vs. Kubernetes Grafana Operator CRDs) inside Kubernetes clusters (1-resource-per-file ConfigMap/Secret/ServiceAccount/PVC/Deployment/Service/NetworkPolicy/Ingress or Grafana Operator CRDs, non-root UID/GID 472, anonymous access & sign-up disabled, dedicated namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/grafana.yaml + docker/grafana/grafana.ini, provisioning/{datasources,dashboards,alerting}, and dashboards/*.json, read_only/tmpfs, zero docker.sock, and collision-checked integration with compose.yaml, ingress.yaml/nginx.yaml/kong.yaml, volume.yaml, network.yaml, cert-manager/letsencrypt, and envs.example), with placeholder-only secrets and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/grafana/SKILL.md pointing to ../../../AI/skills/devops/grafana.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate grafana across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 40 to 41) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add kong-api-gateway skill for managing Kong API Gateway inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/kong-api-gateway.md defining the interactive Kong API Gateway manager preferring file-based DB-less declarative mode (KONG_DATABASE=off + kong.yml via KONG_DECLARATIVE_CONFIG) while always questioning the user to confirm the operating mode (DB-less file recommended vs. KIC CRDs vs. Postgres-backed) inside Kubernetes clusters (1-resource-per-file ConfigMap/Deployment/Service/Secret/Job/NetworkPolicy/KongPlugin/KongClusterPlugin/KongConsumer/Ingress, Admin API disabled or loopback-locked, kong namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/kong.yaml + declarative docker/kong/kong.yml with {vault://env/...} placeholder secrets or optional Postgres + one-shot migrations, KONG_HEADERS off, read_only/tmpfs, zero docker.sock, and collision-checked integration with compose.yaml, ingress.yaml/nginx.yaml, volume.yaml, network.yaml, cert-manager/letsencrypt, and envs.example), with placeholder-only secrets and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/kong-api-gateway/SKILL.md pointing to ../../../AI/skills/devops/kong-api-gateway.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate kong-api-gateway across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 39 to 40) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add nginx skill for managing Nginx inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/nginx.md defining the interactive Nginx reverse proxy, load balancer, static/SPA server, and Ingress controller manager inside Kubernetes clusters (pinned ingress-nginx controller bootstrap or existing-controller ConfigMap/Ingress tuning with allow-snippet-annotations disabled by default, non-root nginx-unprivileged workload Deployment/Service/ConfigMap/ServiceAccount/NetworkPolicy, ingress-nginx namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/nginx.yaml + hardened docker/nginx/nginx.conf and conf.d or envsubst templates protected by NGINX_ENVSUBST_FILTER, read-only rootfs/mounts, zero docker.sock, and collision-checked integration with compose.yaml, ingress.yaml, volume.yaml, network.yaml, cert-manager/letsencrypt, and envs.example), with placeholder-only secrets and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/nginx/SKILL.md pointing to ../../../AI/skills/devops/nginx.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate nginx across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 38 to 39) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add cert-manager skill for managing cert-manager inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/cert-manager.md defining the interactive cert-manager lifecycle and PKI/TLS/mTLS manager inside Kubernetes clusters (pinned controller bootstrap or existing-controller mode, SelfSigned -> Root CA -> CA/Vault/Venafi/custom Issuer & ClusterIssuer, Certificate or Ingress shim without competing ownership, cert-manager namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/cert-manager.yaml with step-ca private CA/ACME + step-cli auto-renewer or lightweight openssl/cfssl local CA & SAN rotator without docker.sock, paired with docker/volume.yaml, docker/ingress.yaml, docker/compose.yaml, and docker/envs.example), with collision checks, placeholder-only secrets, and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/cert-manager/SKILL.md pointing to ../../../AI/skills/devops/cert-manager.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate cert-manager across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 37 to 38) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-27 - [NEW] - Add letsencrypt skill for managing Let's Encrypt ACME TLS inside Kubernetes and outside in Docker

Detalhes:

- Add AI/skills/devops/letsencrypt.md defining the interactive Let's Encrypt ACME TLS manager inside Kubernetes clusters (cert-manager Issuer/ClusterIssuer for Staging and Production defaulting to Staging-first against rate limits, Certificate or Ingress ingress-shim without competing ownership, HTTP-01 and mandatory DNS-01 for wildcards, cert-manager namespace preservation, and kubernetes/kustomization.yaml) and outside clusters in Docker (modular docker/letsencrypt.yaml with pinned Certbot webroot/standalone/DNS-01 12h auto-renewal companion or native Traefik/Caddy ACME without docker.sock, paired with docker/volume.yaml, docker/ingress.yaml, docker/compose.yaml, and docker/envs.example), with collision checks, placeholder-only secrets, and zero .env reads - pedrovotf - 2026-12-27 - #43 - PENDING
- Register hub symlink .agents/skills/letsencrypt/SKILL.md pointing to ../../../AI/skills/devops/letsencrypt.md - pedrovotf - 2026-12-27 - #43 - PENDING
- Integrate letsencrypt across AI/agents/devops-admin.md, AI/agents/nievo-orchestrator.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md (updating canonical skill count from 36 to 37) - pedrovotf - 2026-12-27 - #43 - PENDING

2026-12-26 - [BUILD] - Generalize language scope in Gemini PR review workflow prompt

Detalhes:

- Update .github/workflows/gemini-pr-review.yml to remove the fixed language list from the exception handling and query optimization review bullet, keeping the workflow prompt language-agnostic and synchronized with the setup-devops skill template - pedrovotf - 2026-12-26 - #42 - PENDING

2026-12-26 - [REFACTOR] - Compact devops-admin skills to reduce token footprint while preserving all rules and safety gates

Detalhes:

- Refactor AI/skills/devops/{setup-devops,ci-cd,docker,kubernetes,terraform,git-submodules}.md into concise high-density contracts (preserving literal templates in setup-devops.md, all interactive confirmation and collision gates, placeholder-only secrets, local-only zero-cloud Terraform rules, non-mutating verification commands, and zero .env reads) to cut DevOps skill line count and token cost by ~73%+ - pedrovotf - 2026-12-26 - #42 - PENDING
- Document the 6 canonical DevOps skills table in README.md - pedrovotf - 2026-12-26 - #42 - PENDING

2026-12-26 - [NEW] - Add devops-admin agent and integrate it with nievo-orchestrator and manifests

Detalhes:

- Add AI/agents/devops-admin.md orchestrating all 6 DevOps skills (setup-devops, ci-cd, docker, kubernetes, terraform, git-submodules) with read-only pre-flight inspection, interactive confirmation and collision checks, placeholder-only secrets, local-only zero-cloud Terraform, non-mutating validation, and zero .env reads - pedrovotf - 2026-12-26 - #42 - PENDING
- Register hub symlink .agents/agents/devops-admin.md pointing to ../../AI/agents/devops-admin.md - pedrovotf - 2026-12-26 - #42 - PENDING
- Configure AI/agents/nievo-orchestrator.md to delegate to devops-admin (description, interactive gate bridge, Stage 1 exit gate, and canonical Stage 1 / 4+: DevOps row) - pedrovotf - 2026-12-26 - #42 - PENDING
- Update manifest/agents/agents.yaml (add devops-admin entry and include it in nievo-orchestrator delegates_to), sync Out-of-Scope Handoffs across dotnet-admin.md, javascript-front-admin.md, documentation-admin.md, and git-admin.md, and update README.md agent count from 5 to 6 (confirming all 6 DevOps skills in manifest/skills/skills.yaml already target devops-admin) - pedrovotf - 2026-12-26 - #42 - PENDING

2026-12-26 - [NEW] - Add git-submodules skill for interactive Git submodule lifecycle management

Detalhes:

- Add AI/skills/devops/git-submodules.md defining the interactive Git submodule lifecycle manager covering read-only pre-flight inspection, dirty-tree protection, safe sync/init/fast-forward updates on tracked branches (preserving Nievo-AI on develop), interactive new submodule creation with collision checks, credential-free .gitmodules, and zero .env reads - pedrovotf - 2026-12-26 - #42 - PENDING
- Register hub symlink .agents/skills/git-submodules/SKILL.md pointing to ../../../AI/skills/devops/git-submodules.md - pedrovotf - 2026-12-26 - #42 - PENDING
- Register git-submodules in manifest/skills/skills.yaml (target_agent: devops-admin) and update canonical skill count in README.md from 35 to 36 - pedrovotf - 2026-12-26 - #42 - PENDING

2026-12-26 - [NEW] - Add local-only terraform skill for modular Terraform and Terragrunt scaffolding

Detalhes:

- Add AI/skills/devops/terraform.md defining the interactive local-only (zero cloud) Terraform and Terragrunt scaffolding layout under terraform/ using local state backend and local kubeconfig/context, with one dedicated file per concern in terraform/modules/ (versions, providers, variables, locals, data_sources, secrets, main, outputs), modular local sub-module terraform/modules/kubernetes/ (namespace, configmap, secret, service_account, deployment, job, service, ingress), root terraform/terragrunt.hcl, and per-environment terraform/environment/[[ENV]]/terragrunt.hcl (dev, stg, prd), with sensitive/placeholder-only secrets, collision checks, and zero .env reads - pedrovotf - 2026-12-26 - #42 - PENDING
- Register hub symlink .agents/skills/terraform/SKILL.md pointing to ../../../AI/skills/devops/terraform.md - pedrovotf - 2026-12-26 - #42 - PENDING
- Register terraform in manifest/skills/skills.yaml (target_agent: devops-admin) and update canonical skill count in README.md from 34 to 35 - pedrovotf - 2026-12-26 - #42 - PENDING

2026-12-26 - [NEW] - Add docker skill for modular Docker file scaffolding

Detalhes:

- Add AI/skills/devops/docker.md defining the interactive Docker scaffolding layout under docker/ with one dedicated file per concern (Dockerfile, compose.yaml, ingress.yaml, volume.yaml, network.yaml, envs.example), placeholder-only environment templates, non-root security defaults, collision checks, and zero .env reads - pedrovotf - 2026-12-26 - #42 - PENDING
- Register hub symlink .agents/skills/docker/SKILL.md pointing to ../../../AI/skills/devops/docker.md - pedrovotf - 2026-12-26 - #42 - PENDING
- Register docker in manifest/skills/skills.yaml (target_agent: devops-admin) and update canonical skill count in README.md from 33 to 34 - pedrovotf - 2026-12-26 - #42 - PENDING

2026-12-26 - [NEW] - Add kubernetes skill for modular Kubernetes manifest scaffolding

Detalhes:

- Add AI/skills/devops/kubernetes.md defining the interactive Kubernetes manifest generator under kubernetes/ with one dedicated YAML file per resource (namespace, configmap, secret, serviceaccount, role, rolebinding, storage, pod, deployment, service, ingress, networkpolicy) plus kustomization.yaml entrypoint, placeholder-only secrets, least-privilege defaults, and zero .env reads - pedrovotf - 2026-12-26 - #42 - PENDING
- Register hub symlink .agents/skills/kubernetes/SKILL.md pointing to ../../../AI/skills/devops/kubernetes.md - pedrovotf - 2026-12-26 - #42 - PENDING
- Register kubernetes in manifest/skills/skills.yaml (target_agent: devops-admin) and update canonical skill count in README.md from 32 to 33 - pedrovotf - 2026-12-26 - #42 - PENDING

2026-12-25 - [NEW] - Add ci-cd skill for interactive GitHub Actions test workflow creation

Detalhes:

- Add AI/skills/devops/ci-cd.md defining the ask-first GitHub Actions test workflow generator with entity/stack context collection (Docker, .NET, Python, Node/JS, custom), pre-creation existence validation in .github/workflows/, least-privilege permissions, concurrency cancellation, and zero .env reads - pedrovotf - 2026-12-25 - #42 - PENDING
- Register hub symlink .agents/skills/ci-cd/SKILL.md pointing to ../../../AI/skills/devops/ci-cd.md - pedrovotf - 2026-12-25 - #42 - PENDING
- Register ci-cd in manifest/skills/skills.yaml (target_agent: devops-admin) and update canonical skill count in README.md from 31 to 32 - pedrovotf - 2026-12-25 - #42 - PENDING

2026-12-25 - [NEW] - Add setup-devops skill for standardized DevOps project root scaffolding

Detalhes:

- Add AI/skills/devops/setup-devops.md defining the interactive DevOps root bootstrap layout (DockerFile, .dockerignore, .gitignore, .gitmodules, makefile with GITHUB_SA/PYTHONPATH/PREFIX_PROJECT_NAME/find.functions/help using TAB indentation, changelog.md, docker-bake.hcl, docs/, and README.MD) with [[PLACEHOLDER]] tokens and zero .env reads - pedrovotf - 2026-12-25 - #42 - PENDING
- Register hub symlink .agents/skills/setup-devops/SKILL.md pointing to ../../../AI/skills/devops/setup-devops.md - pedrovotf - 2026-12-25 - #42 - PENDING
- Register setup-devops in manifest/skills/skills.yaml (target_agent: devops-admin) and update canonical skill count in README.md from 30 to 31 - pedrovotf - 2026-12-25 - #42 - PENDING
- Extend setup-devops to create .github/workflows/gemini-pr-review.yml and .github/pull_request_template.md only if they do not exist, embedding the exact repository base file examples inline - pedrovotf - 2026-12-25 - #42 - PENDING

2026-12-21 - [FIX] - Enforce GlobalExceptionMiddleware placement before CORS and Authentication in dotnet-gen-startup

Detalhes:

- Explicitly mandate in AI/skills/programming/dotnet/dotnet-gen-startup.md (Hard Rule 3 and Configure C# snippet) that `app.[[UseGlobalExceptionMiddleware]]();` must be registered first in `Startup.Configure`, immediately before `app.UseCors()` and `app.UseAuthentication()`/`app.UseAuthorization()`, so authentication and authorization errors are reliably captured - pedrovotf - 2026-12-21 - #36 - PENDING

2026-12-21 - [NEW] - Add dotnet-gen-startup skill for standardized .NET Web API Program.cs and Startup.cs configuration

Detalhes:

- Add AI/skills/programming/dotnet/dotnet-gen-startup.md defining the standardized .NET Web API bootstrap pattern for Program.cs and Startup.cs using [[PLACEHOLDER]] tokens (DotNetEnv loading, FluentValidation CascadeMode.Stop, CORS, standardized ModelState/JWT/GlobalException pipeline order, Swagger with XML docs and Bearer JWT auth, and structured single-lifetime DI registration) - pedrovotf - 2026-12-21 - #36 - PENDING
- Register hub symlink .agents/skills/dotnet-gen-startup/SKILL.md pointing to ../../../AI/skills/programming/dotnet/dotnet-gen-startup.md - pedrovotf - 2026-12-21 - #36 - PENDING
- Integrate dotnet-gen-startup across AI/agents/dotnet-admin.md, manifest/skills/skills.yaml, manifest/agents/agents.yaml, and README.md (updating canonical skill count from 29 to 30) - pedrovotf - 2026-12-21 - #36 - PENDING

2026-12-21 - [FIX] - Refactor Redis context pattern in dotnet-gen-context to use Keyed Singleton IConnectionMultiplexer

Detalhes:

- Refactor Redis pattern in AI/skills/programming/dotnet/dotnet-gen-context.md (.NET 8+, StackExchange.Redis) to register one Keyed Singleton IConnectionMultiplexer per physical Redis instance via RedisContextBase.CreateMultiplexer(...) and inject it via [FromKeyedServices(InstanceKey)] across all logical database contexts sharing that instance, eliminating CA2214 and synchronous network I/O in constructors, preventing socket exhaustion, delegating Dispose() to DI, and enabling xUnit/NSubstitute mocking - pedrovotf - 2026-12-21 - #35 - PENDING
- Synchronize the .NET 8+ keyed singleton IConnectionMultiplexer Redis instance pattern across AI/agents/dotnet-admin.md, manifest/skills/skills.yaml, manifest/agents/agents.yaml, and README.md - pedrovotf - 2026-12-21 - #35 - PENDING

2026-12-21 - [NEW] - Add dotnet-gen-context skill for per-project multi-DBMS context inheritance

Detalhes:

- Add AI/skills/programming/dotnet/dotnet-gen-context.md defining per-.csproj database context ownership with two-tier DBMS inheritance (abstract mother context per DBMS such as Postgres, Redis, and ClickHouse under Data/Context/Base/[[Dbms]]ContextBase.cs with DotNetEnv.Env-backed tuning values and default fallbacks + concrete instance/database contexts at [[PROJECT_NAME]].Application/Data/Context/Instances/[[dbms]]/[[instance_name]]/[[database_name]].cs), DI lifetimes, and env-example.txt sync - pedrovotf - 2026-12-21 - #35 - PENDING
- Register hub symlink .agents/skills/dotnet-gen-context/SKILL.md pointing to ../../../AI/skills/programming/dotnet/dotnet-gen-context.md - pedrovotf - 2026-12-21 - #35 - PENDING
- Integrate dotnet-gen-context across AI/skills/programming/dotnet/dotnet-gen-entity.md, AI/agents/dotnet-admin.md, manifest/skills/skills.yaml, manifest/agents/agents.yaml, and README.md (updating canonical skill count from 28 to 29) - pedrovotf - 2026-12-21 - #35 - PENDING

2026-12-21 - [FIX] - Decouple .NET services from Controller/ControllerBase inheritance

Detalhes:

- Remove Controller inheritance from Service stubs in AI/skills/programming/dotnet/dotnet-gen-controller.md (public class [[Context]]Service : I[[Context]]Service), explicitly forbid Controller/ControllerBase inheritance in Services, and standardize Web API Controllers on ControllerBase - pedrovotf - 2026-12-21 - #34 - PENDING
- Update AI/skills/programming/dotnet/dotnet-gen-service.md to enforce decoupled Services without Controller/ControllerBase inheritance and replace ControllerBase helper calls (Ok, BadRequest, StatusCode) with concrete ObjectResult instances (OkObjectResult, BadRequestObjectResult, ObjectResult with StatusCode) - pedrovotf - 2026-12-21 - #34 - PENDING
- Synchronize decoupled .NET Service and ControllerBase invariants across AI/agents/dotnet-admin.md, manifest/skills/skills.yaml, manifest/agents/agents.yaml, and README.md - pedrovotf - 2026-12-21 - #34 - PENDING

2026-12-21 - [FIX] - Fix broken references and reduce session startup cost in base AI workstyle files

Detalhes:

- Replace the non-existent and misspelled AI/Desing/ folder with an optional project-owned Design/ folder at the consumer project root (AI/ is shared through the submodule symlink) across AI/Rules.md, AI/Default.md, all 8 multi-AI directive files, AI/agents/javascript-front-admin.md, AI/agents/nievo-orchestrator.md, the 6 javascript-gen-next-mui-material-* skills, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md - pedrovotf - 2026-12-21 - #37 - PENDING
- Rewrite AI/Start-here.md to load only AI/Default.md, AI/Rules.md, and the manifest/ routing files on every session, reading README.md, changelog.md, and makefile on demand (fixes the "musk" typo and the reference to a makefile that does not exist in Nievo-AI) - pedrovotf - 2026-12-21 - #37 - PENDING
- Remove the non-existent AI/skills/nosql reference from AI/Rules.md - pedrovotf - 2026-12-21 - #37 - PENDING
- Update AI/Default.md and the checklist of all 8 multi-AI directive files and README.md templates so the AI executes clear requests directly and asks for context or opinion vs. implementation only when the request is ambiguous, and document the lean session start and Design/ folder in README.md - pedrovotf - 2026-12-21 - #37 - PENDING
- Add a single canonical directive template (AI/skills/setup/templates/directive.template.md), a zero-dependency Python generator/verifier (AI/skills/setup/scripts/generate_directives.py with auto self/consumer mode detection, --check drift validation, and <!-- CUSTOM_PROJECT_RULES --> preservation), and synchronized setup/README documentation to eliminate manual drift across all 8 multi-AI directive files - pedrovotf - 2026-12-21 - #37 - PENDING

2026-12-20 - [REFACTOR] - Restructure project for multi-AI compatibility (Anthropic Claude, OpenAI, DeepSeek) and standardize template placeholders

Detalhes:

- Promote canonical agents, skills, and gitignore from AI/GEMINI/ to AI/ (AI/agents/, AI/skills/, AI/.gitignore), remove AI/GEMINI/, update all 33 symlinks in .agents/ and relative links, and migrate all AI/GEMINI/ references across AI/Rules.md, AI/agents/*.md, AI/skills/**/*.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, GEMINI.md, and README.md - pedrovotf - 2026-12-20 - #31 - PENDING
- Standardize template replacement placeholders from <NAME_OF_SOMETHING> to [[NAME_OF_SOMETHING]] across 38 files (skill YAML frontmatters, Markdown templates, AI/skills/setup/templates/mcp_config.example.json, mcp_secrets_example.txt, manifest/*.yaml, and README.md) to ensure Anthropic Claude and multi-AI compatibility while preserving real C# generics, JSX/MUI syntax, Mermaid/UML connectors, and Postman runtime variables - pedrovotf - 2026-12-20 - #31 - PENDING
- Add 7 multi-AI directive files derived from GEMINI.md (CLAUDE.md, AGENTS.md, DEEPSEEK.md, .github/copilot-instructions.md, .cursor/rules/nievo-rules.mdc, .windsurf/rules/nievo-rules.md, .clinerules/nievo-rules.md) and 15 relative hub-and-spoke symlinks pointing to .agents/ across .gemini/, .claude/, .codex/, .opencode/, .roo/, .cline/, .github/, .cursor/, and .windsurf/ - pedrovotf - 2026-12-20 - #31 - PENDING
- Update AI/skills/setup/setup.md, manifests, and README.md to enforce mandatory setup of all 8 multi-AI directive files, all 15 hub-and-spoke virtual links (Linux/macOS and Windows), and gitignored local MCP links (.mcp.json, .cursor/mcp.json), and document Antigravity tools whitelist behavior in Claude Code - pedrovotf - 2026-12-20 - #31 - PENDING

2026-12-20 - [FIX] - Fix US English spelling, templatize hardcoded names, and remove FluentAssertions in .NET skills and agent

Detalhes:

- Review and fix US English spelling across all .NET skills and agent (ResponseApiSucess -> <ApiSuccessResponse>, SGBD -> DBMS, cancelledStatusId -> canceledStatusId, Decimal -> decimal, UUID SQL mapping) in AI/GEMINI/skills/programming/dotnet/dotnet-gen-entity.md, dotnet-gen-controller.md, dotnet-gen-service.md, dotnet-gen-test.md, AI/GEMINI/agents/dotnet-admin.md, and README.md - pedrovotf - 2026-12-20 - #30 - PENDING
- Replace JsonWebToken/JsonWebTokenService with service-owned <AuthService> and convert hardcoded database, response, enum, and test names (_OriginDatabase, _ReplicaDatabase, ResponsePaginationBase<T>, ResponseApiError, ApiMessageItem, EnumErrosApi, AccountsServiceTestBase, UsersServiceTestBase, DbContextMockFactory) into project-discovered template placeholders with a mandatory interactive user prompt gate when absent across all four .NET skills, AI/GEMINI/agents/dotnet-admin.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and AI/GEMINI/skills/documentation/postman/postman.md - pedrovotf - 2026-12-20 - #30 - PENDING
- Remove FluentAssertions completely from AI/GEMINI/skills/programming/dotnet/dotnet-gen-test.md, AI/GEMINI/agents/dotnet-admin.md, manifest/agents/agents.yaml, manifest/skills/skills.yaml, and README.md, enforcing native xUnit Assert.* assertions alongside NSubstitute and Bogus - pedrovotf - 2026-12-20 - #30 - PENDING

2026-12-15 - [REFACTOR] - Optimize custom agents token footprint and orchestration efficiency

Detalhes:

- Compact all 5 custom agent files under AI/GEMINI/agents/ (nievo-orchestrator.md, dotnet-admin.md, javascript-front-admin.md, documentation-admin.md, and git-admin.md) to the concise Frontmatter -> Hard Rules -> Protocol -> Minimal Reference standard, removing duplicated Mermaid flowcharts, routing matrices, and checklists while preserving 100% of mandatory rules, human/safety gates, and .env* prohibitions (reducing total footprint from 1,354 to 327 lines / -75.8%, 120,500 to 37,039 bytes / -69.3%, ~30,125 to ~9,260 bytes/4 estimated tokens) - pedrovotf - 2026-12-15 - #27 - PENDING
- Update AI/GEMINI/agents/nievo-orchestrator.md with manifest-only YAML routing (avoiding reading full AI/GEMINI/agents/*.md files during triage), stage-based model selection policy (flash for deterministic/mechanical steps vs inherit/pro for complex reasoning), trivial documentation fast-path, and consolidated pre-approved branch confirmation forwarding - pedrovotf - 2026-12-15 - #27 - PENDING
- Align pre-approved branch confirmation handling and manifest/documentation references across AI/GEMINI/agents/git-admin.md, AI/GEMINI/skills/git/branch.md, manifest/agents/agents.yaml, and README.md (Sections 7 and 9) while preserving the mandatory human approval gate for direct invocations or unapproved branches - pedrovotf - 2026-12-15 - #27 - PENDING

2026-12-15 - [FIX] - Enforce parameterized Dapper SQL for JOINs and complex AND/OR queries in .NET skills and agent

Detalhes:

- Update AI/GEMINI/skills/programming/dotnet/dotnet-gen-entity.md (frontmatter, Hard Rule #3, and Model code examples) to restrict EF Core ORM strictly to simple single-table &&-only operations (including simple IN via ids.Contains) and mandate parameterized Dapper SQL (DynamicParameters) for JOINs, COUNT(*) OVER(), and complex SELECT/UPDATE/DELETE operations with OR, grouped AND/OR predicates, subqueries/CTEs, or complex ExecuteUpdateAsync/ExecuteDeleteAsync (_ReplicaDatabase for reads, _OriginDatabase ExecuteAsync for complex writes/deletes, = ANY(@ids) on PostgreSQL / IN @ids on SQL Server/MySQL) - pedrovotf - 2026-12-15 - #22 - PENDING
- Synchronize EF Core ORM vs parameterized Dapper SQL rules across AI/GEMINI/skills/programming/dotnet/dotnet-gen-service.md, AI/GEMINI/agents/dotnet-admin.md, manifest/skills/skills.yaml, manifest/agents/agents.yaml, and README.md - pedrovotf - 2026-12-15 - #22 - PENDING

2026-12-15 - [FIX] - Enforce simple and flat FluentValidation request validators in .NET skills and agent

Detalhes:

- Update AI/GEMINI/skills/programming/dotnet/dotnet-gen-service.md with Hard Rule #5 requiring flat, simple built-in FluentValidation rules chained directly on RuleFor(x => x.<PropOrGetter>) and forbidding nested When(..., () => { ... }) blocks, whole-object RuleFor(x => x) predicates, and custom .Must(...) lambdas (moving cross-field checks to the Service), and update the validator code example - pedrovotf - 2026-12-15 - #20 - PENDING
- Update AI/GEMINI/skills/programming/dotnet/dotnet-gen-test.md Hard Rule #2 to enforce 1 simple, direct [Fact] per built-in FluentValidation rule without over-engineered helpers or redundant permutations - pedrovotf - 2026-12-15 - #20 - PENDING
- Synchronize flat FluentValidation request validator standards across AI/GEMINI/agents/dotnet-admin.md, manifest/skills/skills.yaml, manifest/agents/agents.yaml, and README.md - pedrovotf - 2026-12-15 - #20 - PENDING

2026-12-15 - [REFACTOR] - Reduce token footprint across all 29 AI skills while preserving core fundamentals

Detalhes:

- Refactor all 29 skill files under AI/GEMINI/skills/ (setup, postman, documentation, mermaid, dbdiagram, git, sql/alembic, programming/dotnet, and programming/javascript/react) to eliminate intra-file rule repetition, redundant Mermaid workflow duplicates, and duplicated code/template boilerplate while preserving 100% of mandatory rules, MCP mappings, schemas, safety guards, and .env prohibitions (reducing total footprint from ~97,800 to ~27,570 estimated tokens) - pedrovotf - 2026-12-15 - #21 - PENDING
- Trim verbose postman trigger metadata in manifest/skills/skills.yaml and document skill authoring conciseness standards in README.md - pedrovotf - 2026-12-15 - #21 - PENDING

2026-12-14 - [FIX] - Enforce mandatory non-empty Postman request URLs, schema-aware payloads, and read-only post-upsert URL audit

Detalhes:

- Fix AI/GEMINI/skills/documentation/postman/postman.md to require explicit non-empty URLs on 100% of Postman requests (success, error_*, stress_*), replace incomplete JSON examples with valid Collection v2.1.0 request.url schemas (raw + host/port/path/query/variable), document Collection v2.1.0 vs. flat granular API top-level url payload schemas, and enforce a pre-upsert URL completeness gate plus read-only post-upsert audit (getCollection/getCollectionRequest) with self-repair - pedrovotf - 2026-12-14 - #19 - PENDING
- Synchronize mandatory Postman request URL and read-only post-upsert verification rules across AI/GEMINI/agents/documentation-admin.md, AI/GEMINI/skills/documentation/documentation.md, AI/Rules.md, manifest/skills/skills.yaml, and README.md - pedrovotf - 2026-12-14 - #19 - PENDING

2026-12-14 - [FIX] - Enforce true nested single-segment Postman folder chains, case-insensitive deduplication, and semantic action_name folders

Detalhes:

- Fix AI/GEMINI/skills/documentation/postman/postman.md to enforce nested single-segment folder chains (<module> -> <route segments> -> <action_name>), forbid slashes inside folder names and HTTP-verb folders, deduplicate sibling folders case-insensitively (ignoring trailing slashes), and group sibling methods under the same resource folder with semantic action_name subfolders (success + testes) - pedrovotf - 2026-12-14 - #19 - PENDING
- Synchronize nested Postman folder chain rules in AI/GEMINI/agents/documentation-admin.md, AI/GEMINI/skills/documentation/documentation.md, AI/Rules.md, manifest/skills/skills.yaml, and README.md - pedrovotf - 2026-12-14 - #19 - PENDING

2026-12-13 - [CHG] - Remove unnecessary user review gates from postman skill and prefer atomic Collection v2.1.0 upserts

Detalhes:

- Update AI/GEMINI/skills/documentation/postman/postman.md to execute endpoint and /testes/ creation fully autonomously without user confirmation/review gates and prefer a single atomic non-destructive createCollection/putCollection upsert (with continuous granular fallback) - pedrovotf - 2026-12-13 - #19 - PENDING
- Synchronize autonomous non-interactive Postman MCP sync rules in AI/GEMINI/agents/documentation-admin.md and README.md - pedrovotf - 2026-12-13 - #19 - PENDING

2026-11-30 - [NEW] - Add YAML routing manifests for agents and skills and integrate anti-misuse guides across all agents

Detalhes:

- Add generic YAML manifests manifest/agents/agents.yaml (5 canonical agents) and manifest/skills/skills.yaml (28 canonical skills) with id, trigger, out_of_scope, target_agent/allowed_skills, and path metadata to prevent misrouting - pedrovotf - 2026-11-30 - #17 - PENDING
- Integrate manifest-driven anti-misuse routing guides and manifest references into AI/GEMINI/agents/nievo-orchestrator.md, dotnet-admin.md, javascript-front-admin.md, documentation-admin.md, and git-admin.md - pedrovotf - 2026-11-30 - #17 - PENDING
- Document the manifest/agents and manifest/skills routing manifests in README.md Section 9 - pedrovotf - 2026-11-30 - #17 - PENDING

2026-11-30 - [NEW] - Add github-card skill for interactive GitHub board card creation and integrate into git-admin

Detalhes:

- Add canonical github-card skill in AI/GEMINI/skills/git/github-card.md to ask permission and create a GitHub Issue card on the passed Project/Board via Official GitHub MCP (github-official) and gh CLI fallback when no card is provided - pedrovotf - 2026-11-30 - #15 - PENDING
- Register relative symbolic link .agents/skills/github-card/SKILL.md -> ../../../AI/GEMINI/skills/git/github-card.md - pedrovotf - 2026-11-30 - #15 - PENDING
- Integrate github-card into AI/GEMINI/agents/git-admin.md, AI/GEMINI/agents/nievo-orchestrator.md, and README.md - pedrovotf - 2026-11-30 - #15 - PENDING

2026-11-30 - [NEW] - Add javascript-front-admin custom agent for frontend stack discovery and Next.js + MUI orchestration

Detalhes:

- Add canonical custom agent AI/GEMINI/agents/javascript-front-admin.md with dynamic javascript-gen-* stack discovery, friendly user stack selection, full orchestration of javascript-gen-next-mui-material-* (setup, theme, text, templates, component, page, test), sandbox execution policy, and strict .env/Git boundaries - pedrovotf - 2026-11-30 - #15 - PENDING
- Register relative symbolic link .agents/agents/javascript-front-admin.md -> ../../AI/GEMINI/agents/javascript-front-admin.md - pedrovotf - 2026-11-30 - #15 - PENDING
- Integrate javascript-front-admin into AI/GEMINI/agents/nievo-orchestrator.md and README.md (verification example, Custom Agents table, permission profiles, and Section 8 note) - pedrovotf - 2026-11-30 - #15 - PENDING

2026-11-30 - [NEW] - Add Next.js + MUI Material frontend skill suite under javascript/react

Detalhes:

- Add seven canonical Next.js + MUI Material frontend skills in AI/GEMINI/skills/programming/javascript/react/ (javascript-gen-next-mui-material-setup, javascript-gen-next-mui-material-theme, javascript-gen-next-mui-material-text, javascript-gen-next-mui-material-templates, javascript-gen-next-mui-material-component, javascript-gen-next-mui-material-page, and javascript-gen-next-mui-material-test) - pedrovotf - 2026-11-30 - #15 - PENDING
- Register relative symbolic links in .agents/skills/javascript-gen-next-mui-material-*/SKILL.md pointing to ../../../AI/GEMINI/skills/programming/javascript/react/ - pedrovotf - 2026-11-30 - #15 - PENDING
- Document the javascript-gen-next-mui-material-* frontend skill suite and future javascript-front-admin stack discovery convention in README.md - pedrovotf - 2026-11-30 - #15 - PENDING

2026-11-27 - [CHG] - Enforce mandatory develop branch tracking for Nievo-AI submodule in setup skill and README

Detalhes:

- Update README.md Section 1 (Submodule Integration), Section 5 (Verification), Section 6 (Automated Full Onboarding and Quick Troubleshooting) to require adding and keeping the Nievo-AI submodule on branch develop (branch = develop in .gitmodules and local checkout on develop) - pedrovotf - 2026-11-27 - N/A - PENDING
- Update AI/GEMINI/skills/setup/setup.md across frontmatter, overview, Mermaid diagram, pre-flight inspection (Linux/Windows), confirmation gate, Phase 5.1 submodule initialization/enforcement, Phase 6 verification, troubleshooting, safety rule #8, and verification checklist to enforce branch develop on Nievo-AI without discarding local changes - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-27 - [SEC] - Enforce LOCAL-only Postman environment reads and universal .env prohibition across all skills and agents

Detalhes:

- Restrict AI/GEMINI/skills/documentation/postman/postman.md and AI/GEMINI/agents/documentation-admin.md strictly to reading/updating only the Postman LOCAL environment (never inspecting or mutating DEV, QA, STAGING, PROD, or any non-LOCAL Postman environment) - pedrovotf - 2026-11-27 - N/A - PENDING
- Enforce explicit prohibition against reading standard project .env files (.env, .env.local, .env.development, .env.staging, .env.production, .env.*, mcp_secrets.env) across all 25 skill and agent files, AI/Rules.md, GEMINI.md, and README.md - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-27 - [CHG] - Add LOCAL environment and reusable variable standards to postman skill

Detalhes:

- Update AI/GEMINI/skills/documentation/postman/postman.md to auto-create and non-destructively merge a workspace LOCAL Postman environment (via getEnvironments, getEnvironment, createEnvironment, putEnvironment/updateEnvironment) for reusable variables (host_<module>, host_port_<module>, bearer_token_<module>, default_page, default_page_size) while keeping endpoint-specific values literal - pedrovotf - 2026-11-27 - N/A - PENDING
- Synchronize LOCAL environment and reusable variable rules across AI/GEMINI/agents/documentation-admin.md, AI/Rules.md, and README.md - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-27 - [NEW] - Add postman skill for MCP endpoint collection sync and integrate into documentation workflow

Detalhes:

- Add canonical postman skill in AI/GEMINI/skills/documentation/postman/postman.md with creation-only Postman MCP workflow (auto-creating project workspace, language-agnostic ./<Module>/<endpoint-path> hierarchy, localhost + cURL success requests with non-idempotency notes, and /testes/ ENUM-driven error_<enum_name>_<status> and stress_<scenario>_<status> items without executing requests) - pedrovotf - 2026-11-27 - N/A - PENDING
- Register relative symbolic link .agents/skills/postman/SKILL.md -> ../../../AI/GEMINI/skills/documentation/postman/postman.md - pedrovotf - 2026-11-27 - N/A - PENDING
- Integrate postman into documentation-orchestrator (AI/GEMINI/skills/documentation/documentation.md), documentation-admin (AI/GEMINI/agents/documentation-admin.md), nievo-orchestrator, git-pull-request, AI/Rules.md, GEMINI.md, and README.md - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-27 - [CHG] - Configure git skills and git-admin for Official GitHub MCP compatibility

Detalhes:

- Update git-branch, git-commit, git-push-request, and git-pull-request skills in AI/GEMINI/skills/git/ with Official GitHub MCP (github-official via nievo_ai Docker MCP Gateway) capability mappings, strict local-vs-MCP safety boundaries, and gh CLI / manual fallbacks - pedrovotf - 2026-11-27 - N/A - PENDING
- Align AI/GEMINI/agents/git-admin.md with canonical Official GitHub MCP tool names, nievo_ai Docker MCP Gateway references, and corrected .agents/skills/ symlink paths - pedrovotf - 2026-11-27 - N/A - PENDING
- Document Git skills Official GitHub MCP compatibility matrix in README.md - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-27 - [CHG] - Refactor setup skill for Linux/Windows project-scoped MCP mold, Docker MCP Gateway catalog + servers + secrets, and stitch

Detalhes:

- Add canonical project-scoped MCP templates in AI/GEMINI/skills/setup/templates/ (mcp_secrets_example.txt, plugin.json, and mcp_config.example.json) using --catalog + --servers + project-local --secrets and postman.postman-api-key to avoid docker-mcp v0.44.3+ --profile vs --secrets mutual exclusion - pedrovotf - 2026-11-27 - N/A - PENDING
- Update AI/GEMINI/skills/setup/setup.md to run MCP mold creation first (preparing .gitignore before copying mcp_secrets_example.txt to mcp_secrets.env, scaffolding .agents/plugins/nievo/, and configuring docker-mcp CLI with --catalog, --servers, and project-local --secrets on Linux and Windows strictly at project scope) - pedrovotf - 2026-11-27 - N/A - PENDING
- Update README.md with Linux and Windows project-scoped MCP setup (--catalog + --servers + --secrets), .gitignore protection, mcp_secrets_example.txt to mcp_secrets.env flow, .agents/plugins/nievo/ config, troubleshooting, and ln -sfn directory symlink fix - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-27 - [NEW] - Add setup skill for full NIEVO onboarding and plugin-scoped MCP configuration

Detalhes:

- Add setup skill in AI/GEMINI/skills/setup/setup.md for interactive submodule, GEMINI.md, relative symbolic links, and project/plugin-scoped nievo_ai MCP configuration (.agents/plugins/<name>/plugin.json and mcp_config.json) with bundled GitHub MCP - pedrovotf - 2026-11-27 - N/A - PENDING
- Register relative symbolic link .agents/skills/setup/SKILL.md -> ../../../AI/GEMINI/skills/setup/setup.md - pedrovotf - 2026-11-27 - N/A - PENDING
- Update README.md to document the setup skill, bundled GitHub MCP inside nievo_ai, and .agents/plugins/nievo-ai/ configuration - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-27 - [CHG] - Configure explicit tools, customization inheritance, and MCP permissions across custom agents

Detalhes:

- Configure delegation-only tools (invoke_subagent, manage_subagents, define_subagent, read_file, send_message, ask_question, update_steps, manage_task, schedule, search_web) plus inheritCustomizations and inheritMcp in AI/GEMINI/agents/nievo-orchestrator.md - pedrovotf - 2026-11-27 - N/A - PENDING
- Configure file editing (write_file, edit_file), sandboxed terminal execution (run_command with commandExecutionPolicy: sandbox), inheritCustomizations, and inheritMcp in dotnet-admin.md, documentation-admin.md, and git-admin.md - pedrovotf - 2026-11-27 - N/A - PENDING
- Document custom agent tool and MCP permission profiles in README.md - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-27 - [NEW] - Add nievo-orchestrator custom agent for multi-agent workflow orchestration

Detalhes:

- Add nievo-orchestrator master agent definition in AI/GEMINI/agents/nievo-orchestrator.md coordinating dotnet-admin, documentation-admin, git-admin, and extensible future domain agents with interactive gate mediation - pedrovotf - 2026-11-27 - N/A - PENDING
- Register relative symbolic link .agents/agents/nievo-orchestrator.md -> ../../AI/GEMINI/agents/nievo-orchestrator.md - pedrovotf - 2026-11-27 - N/A - PENDING
- Update README.md with nievo-orchestrator agent entry and verification example - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-27 - [NEW] - Add dotnet-admin custom agent for .NET backend and Python Alembic orchestration

Detalhes:

- Add dotnet-admin agent definition in AI/GEMINI/agents/dotnet-admin.md orchestrating dotnet-gen-controller, dotnet-gen-entity, dotnet-gen-service, dotnet-gen-test, python-alembic-gen-entity, python-alembic-gen-index, python-alembic-gen-insert, and python-alembic-gen-keys skills - pedrovotf - 2026-11-27 - N/A - PENDING
- Register relative symbolic link .agents/agents/dotnet-admin.md -> ../../AI/GEMINI/agents/dotnet-admin.md - pedrovotf - 2026-11-27 - N/A - PENDING
- Update README.md with dotnet-admin agent entry and verification example - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-27 - [NEW] - Add Python Alembic skills for data inserts, indexes, and PK/FK keys

Detalhes:

- Add python-alembic-gen-insert skill for interactive Alembic seed/data insert migrations with audit column defaults and FK-aware downgrade cleanup - pedrovotf - 2026-11-27 - N/A - PENDING
- Add python-alembic-gen-index skill for interactive Alembic standard, unique, composite, partial, and concurrent index migrations with schema-qualified drops - pedrovotf - 2026-11-27 - N/A - PENDING
- Add python-alembic-gen-keys skill for interactive Alembic primary key and foreign key constraint migrations using idempotent pg_constraint guards - pedrovotf - 2026-11-27 - N/A - PENDING
- Register relative symbolic links for python-alembic-gen-insert, python-alembic-gen-index, and python-alembic-gen-keys under .agents/skills/ - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-27 - [NEW] - Add documentation-admin custom agent for diff-driven documentation and diagram orchestration

Detalhes:

- Add documentation-admin agent definition in AI/GEMINI/agents/documentation-admin.md orchestrating documentation-orchestrator, dbdiagram-database-diagram, mermaid-class-diagram, mermaid-sequence-diagram, mermaid-use-case-diagram, and mermaid-decision-flow skills - pedrovotf - 2026-11-27 - N/A - PENDING
- Register relative symbolic link .agents/agents/documentation-admin.md -> ../../AI/GEMINI/agents/documentation-admin.md - pedrovotf - 2026-11-27 - N/A - PENDING
- Update README.md with documentation-admin agent entry and verification example - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-27 - [NEW] - Add git-admin custom agent for Git workflow and GitHub board orchestration

Detalhes:

- Add git-admin agent definition in AI/GEMINI/agents/git-admin.md integrating official GitHub MCP (Docker MCP Gateway), GitHub CLI (gh), and the git-branch, git-commit, git-push-request, and git-pull-request skills - pedrovotf - 2026-11-27 - N/A - PENDING
- Register relative symbolic link .agents/agents/git-admin.md -> ../../AI/GEMINI/agents/git-admin.md - pedrovotf - 2026-11-27 - N/A - PENDING
- Update README.md with custom agents symbolic link setup, mandatory registration addendum, verification commands, and git-admin overview - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-27 - [DOC] - Add MCP Docker repository reference to README

Detalhes:

- Document MCP server Docker image repository (docker.io/pedrovotf/nievo_ai:latest) with pull, run, and client configuration instructions in README.md - pedrovotf - 2026-11-27 - N/A - PENDING

2026-11-25 - [NEW] - Add Python Alembic and .NET backend generation skills

Detalhes:

- Add python-alembic-gen-entity skill for interactive Alembic DDL generation with mandatory audit columns - pedrovotf - 2026-11-25 - #8 - PENDING
- Add dotnet-gen-controller, dotnet-gen-service, dotnet-gen-entity, and dotnet-gen-test skills aligned with backend standards (including default active = true query filtering in dotnet-gen-entity and mandatory Response contract creation/adherence across dotnet-gen-controller and dotnet-gen-service) - pedrovotf - 2026-11-25 - #8 - PENDING
- Register relative symbolic links for all five new skills under .agents/skills/ - pedrovotf - 2026-11-25 - #8 - PENDING

2026-11-25 - [CHG] - Update git-branch skill to restrict scope to branch creation with interactive naming confirmation

Detalhes:

- Restrict git-branch skill strictly to branch creation, forbidding git add, git commit, and git push operations - pedrovotf - 2026-11-25 - #6 - PENDING
- Add interactive workflow to inspect local edits before asking for purpose, card, and board, and require user confirmation of the proposed branch name - pedrovotf - 2026-11-25 - #6 - PENDING

2026-11-01 - [DOC] - Add symbolic link configuration and new skill registration guide to README

Detalhes:

- Document instructions for setting up symbolic links for AI directory and individual agent skills across platforms - pedrovotf - 2026-11-01 - N/A - PENDING
- Add mandatory addendum explaining the requirement to create a new symbolic link whenever a new skill is added - pedrovotf - 2026-11-01 - N/A - PENDING
2026-11-01 - [NEW] - Add git-push-request skill for automated sync, changelog conflict resolution, and PR briefing

Detalhes:

- Add git-push-request skill with pre-push sync, automated changelog conflict resolution, diff inspection, and PR template generation - pedrovotf - 2026-11-01 - N/A - PENDING

2026-10-31 - [DOC] - Add submodule integration and configuration guide to README

Detalhes:

- Document instructions for adding repository as submodule, configuring AI directives, and setting up link files - pedrovotf - 2026-10-31 - N/A - PENDING

2026-10-31 - [OTHER] - Initial repository structure and base AI configuration

Detalhes:

- Setup initial repository structure, AI rules, and base agent skills - pedrovotf - 2026-10-31 - N/A - PENDING
