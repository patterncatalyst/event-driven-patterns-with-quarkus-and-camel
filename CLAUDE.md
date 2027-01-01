# CLAUDE.md

## Project overview

A chaptered tutorial site on event-driven patterns with Quarkus and Apache Camel on Kafka: event notification, event-carried state transfer, the transactional outbox, log tailing with Debezium, idempotent consumers, exactly-once, event sourcing, CQRS, schema evolution, stream processing, sagas, and tuning publishers and subscribers. Part 6 runs the same patterns on Kubernetes with Strimzi. Jekyll site plus one runnable example per chapter.

It is the in-depth companion to Enterprise Integration Patterns with Camel (EIP Camel, the model for layout, register, chapter spine and example structure) and a sibling of Cloud-Native Design Patterns (CNDP). Overlap with EIP Camel is expected: this book goes deeper on one stack. Quarkus and Camel only; Kafka only; no final project, no system spanning examples. Licences: code Apache-2.0, prose CC BY 4.0.

The product requirements live in Notion (PRD 41261a5f-8a3b-8148-9ffd-f5691ac1251d); the approved iteration plan is `_plans/iteration-plan.md`.

## Publishing rule: nothing identifies the machine or its owner

The repo is public, so no tracked file may name the development machine, its owner or anything that helps locate or attack it later:

- No absolute home-directory path (under /home or /Users), no account name, no hostname. Write `<repo>/...` or `~/...`.
- No laptop model (DMI `product_name` is `"redacted"`), no CPU model or model number. The CPU is a class ("8-core/16-thread laptop CPU"); prose names its properties, never the part.
- No host kernel build number or build date: give `major.minor` and the preempt model.
- No `/etc/machine-id`, DMI serial or UUID, MAC or IP address, `root=UUID=` or BOOT_IMAGE.
- Generated output is scrubbed before it is committed: `host_ids.py scrub <dir>` on a results directory, `host_ids.py filter` on a captured log (run inside the repo, or pass `--repo`, so the repo path becomes `<repo>`).
- `host_ids.py check` runs in CI and fails the build on a hit. Run it before every commit; planners and logs are the usual leak.

## House rules

- **Versions**: exact pins, never prerelease, `latest` or floating tags. Pins are frozen (owner, 2026-11-14): a component is pinned to its latest stable release once, when it is introduced, and existing pins move only for a valid reason (a security fix, an actual incompatibility, or a feature a chapter needs), recorded next to the pin. No routine re-surveys or bumps. Open source only; nothing needing a licence key, subscription or fee. JDK 25 minimum.
- **Images**: every image the book builds starts from UBI 10 (`registry.access.redhat.com/ubi10/openjdk-25`, `-runtime`). Fall back to `ubi9/openjdk-25` (same runtime, never a lower JDK) only on a real incompatibility, recorded next to the pin. Upstream images are used as published (Strimzi, CloudNativePG, LGTM, Debezium Connect, Ollama, LRA coordinator).
- **Idiomatic code**: Hibernate ORM with Panache, Quarkus REST, SmallRye Reactive Messaging, SmallRye Health, Micrometer and OpenTelemetry, Dev Services, Flyway; Camel Java DSL, one route per `RouteBuilder`. Nothing hand-rolled that the framework provides.
- **No vendor platforms in code**: nothing depends on OpenShift, CRC or a cloud. Appendix H is a demo of the same neutral code.
- **Fixed domain**: EIP Camel's order-to-delivery domain (services order, inventory, payment, shipping, notification). Use only the entity, event and topic names in `_plans/domain-model.md`; never invent an entity or an area. Carriers are FASTLINE and AIRCO, never a real carrier. Event payload records live per example, not in domain-model.
- **Evidence**: every claim in prose is backed by the example's tests, a recorded run or a fetched source. Evidence is never written into the prose; `_plans/claims.md` tracks it.
- **Credit sources**: cite every source by author and work in `bibliography.md`. Never copy text, code or examples.
- **Comparison code** is allowed as the exception, tested on the same input; idiomatic code is the lesson.
- **Fix now, do not defer**: defects and follow-ups are fixed in the current iteration and re-measured. Defer only content that belongs to a later part.
- **No host changes**: no sudo, packages, sysctl, firewall or kernel changes on the shared host.
- **No worktrees**: one branch, one PR. Parallel agents own disjoint files and run no writing git; the orchestrator commits.
- **Wording**: a test-altered file is a "deliberately altered copy", never "tampered".

## Stack rules

- Docker Engine and `docker compose` only (never Docker Desktop, never podman outside Appendix H). Fedora/RHEL hosts.
- One stack or cluster at a time. Stop it when idle. `scripts/stack-guard.sh` refuses a second stack.
- **No forwarding of any kind**: no `kubectl port-forward`, `minikube tunnel`, SSH tunnels (`ssh -L/-R/-D`), `socat` relays, IP forwarding (`net.ipv4.ip_forward`), iptables/nft/firewalld rules or NAT. Publish ports instead: compose `ports:`, and on minikube NodePorts published with `minikube start --ports`. Tunnels and forwards disconnect and change the host. `scripts/validate.py` fails the build on any of these in reader-facing content, examples, scripts or workflows.
- Prometheus is on host port 19090 (Cockpit holds 9090). Host ports: Kafka 9092, PostgreSQL 5432, Apicurio 8081 (management and health 19000), Connect 8083, Grafana 3000, OTLP 4317/4318, Tempo 3200, Loki 3100, LRA coordinator 8091, Ollama 11434; a third app service uses 8084.
- Parts 1 to 5 run on compose (`lgtm-docker-stack`): Kafka KRaft, PostgreSQL on the CloudNativePG operand image, Apicurio, Debezium Connect (published `quay.io/debezium/connect` image first; our own UBI 10 image only on a real need), `grafana/otel-lgtm`.
- Part 6 runs on minikube with the docker driver and containerd (`lgtm-minikube-stack`): Strimzi KRaft, CloudNativePG, LGTM.
- OpenShift Local (CRC) appears only in Appendix H, through `lgtm-crc`, running the chapter 08 outbox.
- Kafka 4.3.2 in both run targets (held to what Strimzi supports); KRaft only, no ZooKeeper.

## Structure

```
_docs/            chapters and appendices (Jekyll docs collection)
_parts/           part cards
_plans/           iteration plan, domain mirror, claims, verification log (output: false)
_layouts/ _includes/ assets/   site machinery
diagrams/         specs/<name>.py -> <name>.svg + <name>.excalidraw
examples/_infra/  per-service compose files + aggregate; LGTM
examples/_k8s/    minikube manifests (Part 6)
examples/domain-model/   shared order-to-delivery records (Order, InventoryItem, Payment, Shipment, Notification, enums, Topics), package com.patterncatalyst.shipping
examples/NN-slug/ one Quarkus + Camel project, compose include, Containerfile, verify.sh, README
scripts/          validate.py, voice-scan.sh, idiomatic-scan.sh, host_ids.py, site-build.sh,
                  setup-stack.sh, stack-guard.sh, verify-all.sh
bibliography.md  LICENSE  LICENSE-docs.md
lgtm-presentation/   the deck (r15): text/, edits/, BUILD.md, QR slide
```

## Chapter spine and writing rules

Front matter: title, order, part, description, duration. `part` must match a `_parts` file's `part_name`. Quote values that contain colons.

- Write like EIP Camel, Geewax tone: problem before mechanism, show the code, state the trade-off, stop.
- About 2,000 words is a target, not a floor and not a hard cap (owner 2026-11-18): aim near 2,000, never pad to reach it and never trim substance under it. `validate.py` warns, never fails, when a page runs well past the target. The three framing sections below are tight and count toward that target.
- Every chapter and appendix (except Appendix D, the pattern map and glossary) carries three pedagogical sections (owner 2026-11-18, r18), each a `##` peer heading, exactly once per page even in multi-pattern chapters:
  - `## Learning objectives` then `## Why this matters` near the TOP, in that order (as in EIP Camel), after the intro paragraph and lead figure, before the chapter body. `## Learning objectives` is 3 to 5 outcome bullets (<= 60 words soft cap); never "this chapter", "this section" or "we will". `## Why this matters` is one short prose paragraph (the stakes and operational fallout, <= 90 words soft cap, Geewax register: lead with "When X, ...", no stacked-noun subjects; distinct from `### The problem`, which states the mechanism).
  - `## Common pitfalls` near the END, after `## When not to use it`, before the AI callout and `## References`: 2 to 4 one-sentence mistake-plus-consequence bullets (<= 150 words soft cap) about mistakes applying THIS pattern, distinct from `## When not to use it` (which is about choosing a different pattern).
- Pattern chapters: `## Pattern: <Name>` with `### The problem`, `### The solution` (one bold one-sentence definition), `### How Quarkus and Camel model it` (or `### How Quarkus models it` in a chapter whose example has no Camel, such as chapter 01); then `## Build, run, observe` (short, like EIP Camel: one code block with the commands, then one or two sentences on what runs and what to watch, ending with the pass count, then at most three `Try` bullets of one sentence each naming the switch and the visible effect; short prose, 250 words as a soft cap (`validate.py` warns above it and above three bullets); no test lists, no check numbers, no run statistics or failure rates, which belong in the example's README; a measured result that is the chapter's lesson is stated once in the pattern sections, not here), `## When not to use it`, `## Common pitfalls`, `## References`.
- Exactly one AI callout per pattern chapter, in this form, with no HTML wrapper and no nested quote:
  > **🤖 Explore with your agent**
  > "<runnable prompt naming the example's own types and the chapter's decision rule>"
  > Check: <one line>
- At least one figure per chapter, from a spec. More than one is welcome wherever a figure explains a flow better than text. Every figure: `diagrams/specs/<name>.py` via lgtm-diagram-generator, output `diagrams/<name>.svg` and `.excalidraw`. Never hand-edit outputs.
- No em dashes or en dashes anywhere reader-facing (chapters, READMEs, example pages, figures, deck). Use commas, colons, parentheses or "to".
- No self-reference ("this chapter", "the example shows"), no test names in prose, no line-by-line code narration. State the behaviour.
- Versions appear only on setup surfaces (chapter 00, appendices), except where the version is the feature.
- Each chapter stands alone (owner rule, 2026-11-16): no reference to another chapter, appendix or part of this book anywhere in the prose, back or forward, and no links to other pages in the prose. A page states what it needs in its own words; related pages are linked only under `## References`. Appendix D (pattern map and cross-reference) is exempt; chapter numbers of other books cited as sources are allowed. `validate.py` enforces it. No per-chapter verification footer; run records live in `_plans/verification-log.md`.

## Example contract

- One Quarkus + Camel project per chapter, the smallest service set that makes the pattern visible: a few classes, one or two routes, one topic or table per idea. A reviewer reads the whole example in one sitting.
- `verify.sh` checks the observable effect, not an exit code, and includes a negative witness: a check that fails when the pattern's guard is removed.
- Traces, metrics and logs reach LGTM through OpenTelemetry from chapter 00 on.
- Runs alone from a clean stack, with no other example running.
- Every live run starts fresh (owner rule, 2026-11-11): `verify.sh` first runs `docker compose down -v --remove-orphans`, then `up -d --build --force-recreate --renew-anon-volumes --wait`, and ends with `down -v` unless `KEEP=1`. Containers and volumes are never reused between runs. `scripts/validate.py` enforces it.
- Quarkus tests use Dev Services and run before compose. Dev Services uses `docker.io/library/postgres` at the same 18.x minor as the CloudNativePG operand image used by compose; Kafka Dev Services uses the pinned `apache/kafka` image.
- Topic convention: `edp.<domain>.<event>`, dots and hyphens only (for example `edp.orders.placed`).
- Multi-service examples: aggregator `pom.xml` at `examples/NN-slug/`, one module per service, app ports 8080 and 8082, replicas unpublished.
- Shared domain records come from `examples/domain-model`; no per-example copies. `mvn -B verify` in an example requires `examples/domain-model` installed first (`mvn -B -q install` there).
- The Camel Kafka component reads `camel.component.kafka.brokers`, not the Quarkus `kafka.bootstrap.servers` (Dev Services fills it only in dev and test). In compose set env `CAMEL_COMPONENT_KAFKA_BROKERS=kafka:9094`; SmallRye Reactive Messaging and Kafka Streams apps use `KAFKA_BOOTSTRAP_SERVERS`. Datasource and OpenTelemetry settings use Quarkus env mapping (`QUARKUS_DATASOURCE_JDBC_URL`, `QUARKUS_OTEL_EXPORTER_OTLP_ENDPOINT`), with no custom placeholder indirection.
- Every app service in compose has a healthcheck on `/q/health/ready`, so `up --wait` covers it.
- Containerfiles follow the Quarkus `Dockerfile.jvm` convention: the build stage runs as user 185 with `mvn -B -ntp`; the runtime stage copies the four fast-jar layers (`lib/`, `*.jar`, `app/`, `quarkus/`) with `--chown=185` and uses the image's `run-java` default entrypoint with `JAVA_APP_JAR=/deployments/quarkus-run.jar`.

## Validate before commit

```bash
python3 scripts/validate.py
scripts/voice-scan.sh
scripts/idiomatic-scan.sh
python3 scripts/host_ids.py check
scripts/site-build.sh        # Jekyll in a ruby container
```

CI runs `mvn verify` per changed example; the live `verify.sh` runs locally and is logged in `_plans/verification-log.md`.

## Git flow

- One `release/rNN` branch and one PR per iteration. Squash-merge on the owner's OK. Tag `rNN.x`; the GitHub release is notes only. Delete the branch on merge.
- Conventional Commits with scopes `§N` (chapter), `demo-NN` (example) or `rNN.x` (iteration), for example `docs(§08): outbox chapter`.
- No Co-authored-by trailers.
- Run `python3 scripts/host_ids.py check` before every commit.

## Decisions log

PRD §14, decided:

- Q1 (2026-11-08): Docker Engine + `docker compose`; minikube (docker driver, containerd) for Part 6; CRC only in Appendix E (renumbered Appendix G on 2026-11-10 after the resequencing and deployment appendices were added, and Appendix H on 2026-11-11 when the write-forward cache appendix was added).
- Q2 (2026-11-10): Debezium for CDC; Connect container on compose, `KafkaConnect`/`KafkaConnector` on Strimzi (ch 35); embedded `camel-quarkus-debezium-postgres` as a comparison section in ch 09.
- Q3 (2026-11-10): event store is PostgreSQL on CloudNativePG with Panache: append-only `events` table, unique `(stream_id, version)`, `jsonb` payload. KurrentDB rejected (licence).
- Q4: repo name `event-driven-patterns-with-quarkus-and-camel`.
- Q5: two saga chapters (22 the pattern on Kafka with compensation; 23 Camel Saga EIP and Quarkus Flow); Drools embedded, LangChain4j for analysis only (ch 24).
- Q6: chapters 19 to 21 each show Kafka Streams and the Camel EIP on the same input, with a decision table; ch 20 states the Camel form approximates a window by arrival time.
- Q7: one Red Hat-branded deck via lgtm-presentation, built like CNDP's: `lgtm-presentation/` with `text/`, `edits/`, `BUILD.md`, a "Take it with you" QR slide; built last (r15).
- Q8: Apache-2.0 code, CC BY 4.0 prose.
- Q9: Kafka 4.3.2 everywhere, re-checked against Strimzi.
- Q10: Parts 1 to 5 on compose, Part 6 on minikube; ch 10 shows the REST form on compose, ch 35 the KafkaConnector form on Strimzi (amended 2026-11-15, r12 decision 1).
- Q11: Narayana LRA coordinator container on compose; Camel's in-memory saga service only in tests.
- Q12: Ollama with `qwen3:4b-instruct-2507-q4_K_M` (Apache-2.0; replaced `qwen2.5:3b`, Qwen Research License, in r09), ch 24 only.

2026-11-10 (r01 plan approval):

- Debezium Connect uses the published `quay.io/debezium/connect` image first; our own UBI 10 Connect image only on a real need (fallback `ubi9/openjdk-25`).
- Chapter 01 is Quarkus + Panache + PostgreSQL only: no Camel, no Kafka.
- Java package `com.patterncatalyst.shipping`.
- Java 25 floor.
- More than one figure per chapter wherever a figure explains better than text.

2026-11-10 (r02 plan approval, all 12 recommendations):

- Topic prefix `edp.<domain>.<event>`.
- Event payload records live per example; domain-model holds entities, enums, `Carrier` and `Topics`.
- Per-event topics as in EIP Camel; chapter 04 adds the ordered `edp.shipping.shipments` stream keyed by order id.
- ShipmentInTransit added on `edp.shipping.in-transit`.
- Order CANCELLED only from PLACED or PAID.
- Chapter 04 wrong key is the event type (reorders); the carrier key shows skew, not reordering.
- Text order ids (`O-1001`).
- domain-model version 2.0.0.
- Series domain page (Notion 40561a5f): note only that this book uses EIP Camel's domain; do not rewrite it.
- Hub books.yml left alone this iteration (Bellemare `isbn: null`); our bibliography carries the ISBN.
- Chapter 24 free-text source: a carrier delivery-exception note on `Shipment`, settled at r09.
- Maven stays on 3.9.16 unless quarkusio/quarkus #57216 is fixed on the 3.40 LTS line.
- Chapter 03 adds Claim Check as a second pattern; chapter 04 adds Resequencer as a second pattern.
- Book links (titles, ISBNs, URLs) come from the hub `_data/books.yml`.

2026-11-12 (r06 plan approval, all 15 recommendations):

- Event store stays plain PostgreSQL with Panache (per Q3); no event-store product. Expected version comes from the loaded aggregate.
- Chapter 14: `Order` is the aggregate, no read table; conflict policy is retry by deciding again (SmallRye `@Retry` around a separate `@Transactional` bean) or `If-Match` reported as 412; only OrderPlaced and OrderCancelled leave, through the chapter 08 outbox; Camel at the edge.
- Chapter 15: `InventoryItem` stock ledger (internal StockReceived, StockReserved); snapshot every N=100 in the command's transaction with a version-guarded upsert; a stale snapshot schema is discarded and rebuilt, never upcast; Camel scheduled snapshotter as the out-of-band comparison; the timing ratio is a check (R=20 on the 100k stream).
- Kleppmann and Riccomini (DDIA 2nd ed.) cited at book level until the owner pastes the TOC; Vernon cited by chapter title only.
- Demo switches (`DEMO_PAUSE_FOR=orderId:Command`, `RETRY_MODE=reappend`, `SNAPSHOT_GUARD`, `INVENTORY_FETCH`) are labelled demo code.

2026-11-12 (r07 plan approval, all 19 recommendations):

- Chapter 16: the read model is projected from the public Kafka topics with SmallRye Reactive Messaging (six channels into one transactional projector); a forward-only guarded upsert (native `ON CONFLICT ... WHERE` with an immutable rank function) handles cross-topic order; lag shown with pausable channels and a Micrometer timer; one Camel route over six topics as the comparison.
- Chapter 17: a fresh example with a minimal event store; the projection tails the store with Quarkus `@Scheduled(concurrentExecution = SKIP)` and an `xid8` + `pg_snapshot_xmin` watermark (order the batch by the table columns, never by a cast alias); one bench at 1k, 10k and 100k orders feeds the table and figure.
- Chapter 18: stored v1 events upcast on read (`JsonNode` chain keyed by `schema_version`), never rewritten; the wire uses Avro with Apicurio through the chapter 08 outbox (`bytea` payload, BinaryDataConverter); global BACKWARD_TRANSITIVE rule refuses a v3 that drops the default (HTTP 400).
- Apicurio serdes overridden to 3.3.4 to match the server; Dev Services image pinned to 3.3.4. PostgreSQL held at 18.6 (owner). Young's versioning book cited by chapter titles only.
- An experiment whose failing set varies between runs is stated with its measured rate, never as deterministic.

2026-11-13 (r08 plan approval, all recommendations):

- Chapters 19 to 21 run both forms side by side in one Quarkus app per example: a Kafka Streams topology (quarkus-kafka-streams, platform kafka-streams, not overridden) and a Camel route, each with its own group and its own output topic (a `-camel` twin in `Topics`, domain-model 2.3.0).
- Chapter 19: GlobalKTable left join from the compacted `edp.shipping.carriers` vs a Camel Content Enricher over shipping-service's lookup, `breakOnFirstError` on. Chapter 20: windowed left join by event time vs a Camel Aggregator by arrival time with PostgresAggregationRepository; the chapter says the Camel form approximates the window. Chapter 21: tumbling windows with grace and `suppress(untilWindowCloses)` vs a Camel Aggregator by size and timeout.
- Event times in verify.sh are relative to now (a 15-minute base 20 hours back), never in the future (the broker refuses timestamps more than an hour ahead) and never a fixed or "yesterday" date (window-store changelogs expire). Recreates wait for liveness, no fixed sleeps.
- Build, run, observe is short (owner): commands, one or two sentences ending with the pass count, at most three one-sentence Try bullets, 250 words as a soft cap; check numbers and run statistics live in the README. validate.py warns on length, fails on check numbers.
- grafana/otel-lgtm promoted to 0.41.0.

2026-11-14 (r09 plan approval and validation):

- Chapters 22 to 24 share one flow: order, then stock, then payment, with a declined payment, a silent payment service and a late answer in every chapter. Chapter 22 is choreography with compensation through three outboxes and one Debezium connector; 23 is the Camel Saga EIP on the Narayana LRA coordinator and the same saga as a Quarkus Flow workflow; 24 is a local model that classifies a note and Drools rules that decide.
- One external Docker volume, `edp-ollama-models`, is the only state that survives `down -v` (owner decision 2); examples mount it read-only and never pull; `scripts/ollama-model.sh pull|check` manages it. The model is pinned by manifest digest.
- Camel LRA settings come from env names that are not `CAMEL_LRA_*` (those abort startup), behind placeholders. Tests use `InMemorySagaService`.
- Drools runs as `drools-ruleunits-engine` plus `drools-wiring-dynamic`; the Quarkus extension is incompatible with Quarkus 3.40 (G0-7).
- Quarkus Flow: replies are filtered by instance id (`extensionByInstanceId("flowinstanceid")`); a listen on the event type alone wakes every waiting instance. A waiting instance does not resume after a recreate (stated as measured).
- The published `ollama/ollama` image is kept although it bundles NVIDIA CUDA libraries (free, not OSI); the examples run on CPU only (owner, 2026-11-14).
- Model analyses are recorded once and replayed; decisions are re-derived from the record with no model call. Only stable-and-correct notes go in verify.sh; the obeyed prompt injection is a stated limit.

2026-11-14 (owner, verification scope):

- Version pins are frozen; see House rules. No iteration re-surveys or bumps existing pins without a valid reason.
- Each iteration runs only its new chapters live: the runtime windows, then one final run after the last repair. Earlier chapters get `mvn -B verify` when the shared domain model moves (our own artifact, needed for a fresh-clone build), not a live re-run.
- One full serial live run of every chapter happens once, after the last chapter is written.

2026-11-14 (r10 plan approval and validation):

- Debezium Connect traces through the OpenTelemetry Java agent 2.33.1 (Apache-2.0), merged with `examples/_infra/compose-connect-tracing.yaml`. Only the agent's OpenTelemetry API bridge is enabled (`OTEL_INSTRUMENTATION_COMMON_DEFAULT_ENABLED=false`); its own Kafka and JDBC instrumentation replaced the outbox trace with a new root. `CONNECT_ENABLE_OTEL=false` with an empty `CONNECT_KAFKA_OPTS` is the off switch.
- Connect's `db-log-write` and `debezium-read` are INTERNAL spans, so Tempo's service graph draws no connect edge; checks read span metrics for Connect instead.
- Chapter 26 may have several Prometheus checks (decision 14); 25 and 27 keep one. Grafana dashboards and alert rules are provisioned from files in the example, mounted into otel-lgtm; no `_infra` change. The kafka_metrics receiver is a second collector config through `OTELCOL_EXTRA_ARGS`.
- Outbox backlog is the replication slot's lag in bytes; a heartbeat table written by `heartbeat.action.query` and dropped by a Filter transform keeps the slot confirming after writes the connector does not capture.
- Chapter 27 is a trimmed standalone copy of 22 (decision 9). The sweeper starts its own root span with a link to the stored `traceparent` only when it cancels; Quarkus scheduler tracing stays off.
- 15-run timing witnesses may run a copy of verify.sh truncated after the witnessed check, after the first full runs (orchestrator, to save time).

2026-11-15 (r11 plan approval, G0):

- Part 6 runs on one minikube profile `edp` (docker driver, containerd, Kubernetes v1.37.2, 6 CPU, 10g). Tools come from PATH (minikube v1.39.0, kubectl v1.37.2); `examples/_k8s/tools.sh` checks their versions and downloads nothing. CloudNativePG 1.30 lists Kubernetes 1.37 as tested but not supported; the pin stays because nothing fails, and chapter 28 says so.
- Part 6 examples are manifest overlays over `examples/_k8s` and have no pom. They deploy earlier chapters' Quarkus projects unchanged (no Java, pom or properties diff) as `localhost/edp/<NN>-<service>:local` images, loaded with `minikube image load` and `imagePullPolicy: Never`. No Helm and no Quarkus Kubernetes extension; every apply is `kubectl apply --server-side`.
- Fresh state on Part 6 = delete and recreate the namespaces `edp`, `edp-kafka` and `edp-lgtm` per `verify.sh` run (KafkaTopics first, finalizers never stripped). The profile is recreated per live session and for the final run, and deleted when idle.
- Services are reached only through NodePorts published on 127.0.0.1 with `minikube start --ports`, or `kubectl exec`. `scripts/stack-guard.sh --minikube edp` refuses while a compose stack, another profile or CRC is running.
- LGTM on minikube is the same `grafana/otel-lgtm` image as one Deployment, not the Helm LGTM charts. `edp-lgtm` stays outside Pod Security `restricted`.
- Strimzi runs with `STRIMZI_POD_SECURITY_PROVIDER_CLASS=restricted` where namespaces enforce `restricted`; the default provider's Kafka pods are refused there.

2026-11-15 (r12 plan approval, G0, window):

- Chapter 10 stays frozen; its Strimzi half (connector offsets by resource) is chapter 35's `## Connector offsets in the resource`.
- The Connect image is built by `KafkaConnect.spec.build` and pushed to an in-cluster registry (`registry:3.1.2`, emptyDir, fixed ClusterIP 10.96.100.50:5000); `cluster.sh` passes `--insecure-registry=10.96.100.50:5000` (a CIDR does not work). Nothing is pushed to an external registry. The image base is Strimzi's `quay.io/strimzi/kafka:1.3.1-kafka-4.3.2`, an exception to UBI-first because `KafkaConnect` needs Strimzi's image layout.
- Metrics come from the Strimzi Metrics Reporter (port name `tcp-prometheus`, 9404), scraped by the otel-lgtm collector; kube-state-metrics v2.20.0 with our own config for CR status; dashboards are our own, not Strimzi's examples.
- MirrorMaker 2 runs two Kafka clusters (`edp`, `edp-dr`) on one profile with `IdentityReplicationPolicy`; failover changes only the bootstrap address.
- Teardown deletes KafkaConnectors and KafkaRebalances, then KafkaConnect and MM2 (waiting for their pods), before the r11 order; Connect holding replication slots otherwise hangs the CNPG pod.
- Versions may appear in chapter 28's `## Setting up the cluster` section (validate.py allows it), besides chapter 00 and the appendices.

2026-11-16 (r13 plan approval, G0, windows):

- r13 ships Appendices A to G; Appendix H (CRC) is iteration r13b, started only after r13 merges and the owner starts CRC. Appendix files are `_docs/a[a-h]-<slug>.md` with `marker` and `label`; examples `examples/a[a-h]-<slug>/`.
- Appendix C runs Kafka Streams interactive queries, Apache Flink SQL and RisingWave on the same input. Flink is held at 2.2.1 because the Kafka SQL connector has no release for 2.3 (connector 5.0.0-2.2, sha512-checked). ksqlDB (Confluent Community License) and Materialize (BSL) are rejected on licence.
- Appendix G uses `docker.io/library/redis:8.10.3-alpine` under its AGPLv3 option. Any example with `quarkus-redis-client` sets `quarkus.redis.devservices.image-name` to that pin, because Quarkus 3.x Dev Services defaults to `redis:7` (7.4, not OSI open source); `validate.py` enforces it.
- Appendix E uses Camel's Resequencer: stream mode only with a global gap-free sequence; held records are in memory and lost on restart.
- Appendices B and F run on the Part 6 substrate; F deploys the notification and order services unchanged. Blue-green copies committed offsets with `kafka-consumer-groups.sh --reset-offsets --from-file`; nothing is missed, the re-read is bounded, not zero. An HTTP rollout loses a fraction of a percent of requests as connection resets, stated as measured; no graceful-shutdown demo.
- Each chapter stands alone (owner rule, 2026-11-16): see Chapter spine and writing rules.

2026-11-16 (r13b, Appendix H on OpenShift Local):

- The orchestrator starts CRC itself (`crc setup`, `crc start`; owner, 2026-11-16) and never changes `crc config`. CRC 2.64.0 / OpenShift 4.22.14 held. After the runs: full teardown, `crc stop`, `crc delete -f`; the bundle stays cached.
- Kafka on CRC is the Strimzi community operator 1.3.1 (community-operators, channel `strimzi-1.x`), Kafka 4.3.2 as Part 6. AMQ Streams is not installed: it is "provided through a software subscription" (no-fees rule), ships Kafka 4.2 only and is untested on OpenShift 4.22. CloudNativePG 1.30.1 comes from certified-operators (EDB-published upstream build). Both pinned by `startingCSV`, Manual approval, only the named InstallPlan approved.
- No Helm, no S2I, no LGTM on CRC. `buildah build` of chapter 08's unchanged Containerfile, `skopeo copy --preserve-digests --dest-cert-dir --dest-registry-token` into the internal registry (CA from configmap `default-ingress-cert`, never `router-certs-default`); Deployment by digest; `QUARKUS_OTEL_SDK_DISABLED=true`. Never `--tls-verify=false`, `curl -k`, `oc proxy` (validate.py enforces in `examples/ah-*`).
- install.sh refuses when Strimzi or CloudNativePG CRDs already exist; teardown.sh refuses when another install owns them, deletes the 8 OLM ClusterRoles only by exact name and owner label, and guards the cluster-wide `oc adm prune images` by its dry-run candidate list.

2026-11-17 (r14, retro):

- `scripts/verify-all.sh` runs the book: groups `compose` (00 to 27), `k8s` (28 to 35), `k8s-appendix` (B k8s, F), `appendix` (A, B compose, C, E, G, B compare), `--from`, `--mvn`; one scrubbed log per example and `results.tsv`. Appendix H runs on its own.
- Compose published ports bind to 127.0.0.1. `stack-guard.sh` exits 2 when Docker is unreachable outside `--crc`.
- A check asserts only what the mechanism guarantees: a request the client saw fail can already have been accepted (the order-service publishes before answering), so Appendix F retries every failed request and asserts 201 or 409 and exactly one event per order.
- Example comments and check descriptions name examples ("example 02"), never chapters.

2026-11-17 (r15, the deck):

- The deck is generated: `lgtm-presentation/deck.js` plus `sections/NN-*.js` on pptxgenjs 4.0.1 (exact, lockfile committed). Code slides are read from `examples/` by line range with the first line asserted (common indentation stripped, at most 22 lines, 120 columns, 11 pt). Figures are the book's SVGs rendered to PNG by `render-png.sh`; a wrong figure is fixed in its spec. To change a slide: edit its section, `node deck.js`, `python3 scripts/deck_text.py --write`, and record it in `edits/`.
- `text/` is the reviewable copy; CI rebuilds the deck and fails on drift (`deck_text.py --check --pptx`). `validate.py check_decks` enforces the stand-alone rule on slide text and notes (no chapter, appendix, part or example pointers, no positional or indirect pointers, no self-reference, the site only on the last slide), notes floors, no dashes, identifier case, `PatternCatalyst` metadata and host_ids rules over the pptx XML. Figure SVG text may not point at another chapter (`ad-*` exempt).
- QR codes (segno 1.6.6) are decoded by zxing-cpp 3.1.1 to the exact site and hub URLs at render time.
- r25: `render-png.sh` records each figure SVG's SHA-256 in `lgtm-presentation/png/sources.sha256`; CI runs `render-png.sh --check-sources`, so a spec changed without a deck re-render fails the build. The byte-level `--check` stays local because rendering depends on installed fonts.

2026-11-18 (r16, Appendix I batch processing with Kueue):

- Appendix I (`ai-*`) follows H; files match `a[a-i]` and cross-reference letters `[A-I]` in `validate.py`. `_docs/ai-*` has no word cap (owner: "as long as necessary").
- Kueue v0.20.6 (manifest sha256 and controller image digest pinned in `versions.env`) appears only in Appendix I; its `verify.sh` installs it on a fresh profile (`kueue_fresh`) and removes it (`kueue_teardown`, which deletes the namespace before the APIService). No other example depends on it.
- The runner creates every worker Job suspended with `kueue.x-k8s.io/queue-name`; Kueue unsuspends on admission. Database credentials reach Jobs only via `secretKeyRef` to `edp-pg-app`, never as plain env values.
- Kueue metrics are scraped over HTTPS :8443 with the service-account token and `insecure_skip_verify` (owner decision); no cert-manager.
- Step state lives in CloudNativePG (`run`, `step`, `step_job`, `run_partition`, `partition_result`, `carrier_total`); replay reruns only failed indexes, guarded by the recorded result.

2026-11-18 (r18, pedagogical sections and word-cap policy):

- Every chapter and appendix except `ad-` gains three `##` sections: `## Learning objectives` then `## Why this matters` near the top (objectives first, as in EIP Camel; order corrected from the initial why-first rollout), `## Common pitfalls` near the end (after `## When not to use it`, before the AI callout and `## References`). Exactly one of each per page, even in multi-pattern chapters. `validate.py check_pedagogy` enforces presence, count and ordering; placement is lenient to admit the varied layouts (chapters whose first heading is `## The problem`, appendices whose callout is not last, chapter 00 which has no `## When not to use it` or callout).
- Word count: about 2,000 is a target, with no hard cap and no floor (owner). `validate.py`'s former 2,500 hard cap is now a soft warning; per-section soft caps are Why <= 90, Objectives <= 60, Common pitfalls <= 150 words. Appendix I stays exempt from the chapter-level word warning.
- Voice: `## Why this matters` paragraphs use the Geewax register (lead with a "When X, ..." clause; no stacked-noun subjects).

## Skills

lgtm-relay (Opus plans, owner reviews, Sonnet builds, Opus validates), lgtm-tutorial, lgtm-jekyll, lgtm-quarkus, lgtm-camel, lgtm-docker-stack, lgtm-minikube-stack, lgtm-crc, lgtm-professional-voice, lgtm-idiomatic-review, lgtm-diagram-generator, lgtm-presentation, lgtm-host-scrub, lgtm-github.
