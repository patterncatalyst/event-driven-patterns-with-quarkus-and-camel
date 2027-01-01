---
layout: plan
title: "C4 diagrams plan"
render_with_liquid: false
---

# C4 diagrams plan

Status: APPROVED by the owner 2026-12-31 (all six recommendations below). Building on `release/r24`.

## Where the book stands

- 138 figures, one spec each in `diagrams/specs/`, built by `scripts/build-diagrams.sh` with the vendored `scripts/generate_diagram.py`.
- The vendored generator has the EIP stencil (ported in r19) but not C4 mode. C4 mode exists upstream in lgtm-skills (#111, merged) and is installed in `~/.claude/skills/lgtm-diagram-generator`.
- Notation today: EIP icons for the key message-flow lead figures (r23), plain boxes for everything else.
- One domain across the book: order-to-delivery, five services (order, inventory, payment, shipping, notification), Kafka topics between them, no shared tables. Each example is a slice of one to four of those services.
- The deck reuses six of the figures that would change (`00-compose-stack`, `00-running-example`, `00-telemetry-path`, `28-kraft-roles`, `32-metrics-path`, `34-two-clusters`). CI fails on deck text drift, and `validate.py check_decks` checks figure text.

## The rule for which notation a figure uses

| The figure shows | Notation |
|---|---|
| How a pattern moves messages (router, filter, aggregator, enricher, channel) | EIP, unchanged |
| A mechanism over time (offsets, slots, windows, retries, rebalances, state machines) | Plain boxes and timelines, unchanged |
| Which running things exist and who talks to whom | C4 static: Context, Container, Component |
| A numbered sequence of calls or events across running things | C4 Dynamic |
| Where things run (compose network, namespaces, pods, clusters, hosts) | C4 Deployment |

C4 is never forced onto a teaching figure. About 120 of the 138 figures stay as they are.

## The C4 views, one by one

### 1. System Context (static, level 1)

**Use:** one new figure, `00-system-context`, in chapter 0 before the running example.

- The order-to-delivery system as one box.
- People: the customer who orders, and the operator who watches the telemetry.
- External systems: the carriers FASTLINE and AIRCO (fictional) appear in the domain description ("a carrier is booked"), but no example calls a carrier system; they exist only as the `Carrier` enum. Drawing them as external systems is an owner call (decision 6).
- The model server (Ollama) runs as a compose container in the AI examples, so it belongs in the container view, not the context.
- No new entities or areas; the fixed-domain rule forbids them.
- The book has no system-spanning example (CLAUDE.md). The context and the ch00 trio describe the domain every example slices, not a deployable system, and the captions must say so.

**Why:** a reader sees the system's edge before the five services inside it.

### 2. Container (static, level 2)

**Redraw in place (same filenames, no chapter link changes):**

| Figure | What the container view shows |
|---|---|
| `00-running-example` | The five services, their Postgres databases, and the Kafka topics as queues. The static map of the running example |
| `00-telemetry-path` | The app exporting OTLP to otel-lgtm, which holds Tempo, Prometheus and Loki |
| `32-metrics-path` | Strimzi pods, kube-state-metrics, the collector, Prometheus and Grafana |
| `ai-observability-path` | Batch pods, the runner and the Kueue controller feeding the collector and the LGTM stack |

**Optional, per example:** a small container figure on an example page where three or more containers run and the wiring is the point. The candidates are 08, 09, 14, 18, 22, 23 and 35. This is a later phase, and each one needs the owner's yes.

### 3. Component (static, level 3)

**Use:** in the "How Quarkus and Camel model it" section, where the chapter already explains a service's insides. A component view names the Camel routes, the Quarkus beans and the JAX-RS resource, and shows how they connect to the topics and the database.

Candidates, where the component split is the lesson:

| Chapter | Service | Components |
|---|---|---|
| 08 transactional outbox | order-service | OrderResource, OrderService, the two dual-write routes, the outbox table |
| 11 idempotent consumer and inbox | inventory-service | consumer route, inbox table, the same-transaction write |
| 22 saga | order-service | OrderResource, SagaService, SagaListener, SagaSweeper, the saga and order entities |
| 23 orchestrated sagas | inventory-service | StockCommandsRoute, ReserveStockRoute, ReleaseStockRoute, ReservationService |
| 24 decisions on events | shipping-service | analyse step, rules table, decision route |

Recommendation: start with 3 (08, 22, 23) and add more only where a reader review says the section is hard to follow.

### 4. Code (static, level 4)

**Recommendation: skip.** C4 treats this level as optional and usually generated from the IDE. The chapters already show the code as listings with keyed callouts, which does this job better. The generator has no UML class element either. If one is wanted, the only sensible candidate is the domain-model records (Order, InventoryItem, Payment, Shipment, Notification and the enums) on the domain-model page, drawn as component boxes that list fields.

### 5. Dynamic (supporting)

**Use:**

- **New `00-one-order`** in chapter 0: one order end to end, numbered. OrderPlaced, InventoryReserved, PaymentProcessed, ShipmentScheduled, ShipmentDelivered, with notification-service reading each. Paired with the static container map above, it shows what happens, not only what exists.
- **`00-telemetry-path`** can carry numbered steps if the owner prefers a dynamic view over a container view.

**Not used** for the pattern chapters' message flows. Those stay in EIP notation (owner decision, r23).

### 6. Deployment (supporting)

**Redraw in place:**

| Figure | Deployment nodes |
|---|---|
| `00-compose-stack` | The host, the `edp` Docker network, and the Kafka, Connect, Postgres, Apicurio and otel-lgtm containers |
| `28-kraft-roles` | The `edp-kafka` namespace, controller and broker pods, and the bootstrap Service |
| `34-two-clusters` | Clusters `edp` and `edp-dr`, with the MirrorMaker 2 connectors and the checkpoint topics |
| `ah-crc-layout` | The host, OpenShift Local, and the `edp-operators` and `edp` namespaces |

**Candidate new one:** a minikube deployment view for Appendix B (compose to Kubernetes), if `ab-same-config-two-targets` doesn't already carry it. Check before adding.

### 7. System Landscape (supporting)

**Recommendation: one optional figure, or fold it into the System Context.** A landscape shows several software systems side by side: order-to-delivery, the Kafka platform (Strimzi, Connect, Debezium, Apicurio), the observability platform (LGTM), and the model server. It would suit the opening of the Kubernetes part, where the platform systems come into focus. The owner decides whether that earns its own figure.

## House rules that shape this work

- Every element drawn must exist in an example, the domain model or a manifest; the evidence goes in `_plans/claims.md`, never in the figure.
- Figure text never points at another chapter (`validate.py check_decks`), and labels never carry internal codes or order-id fixtures.
- Topic names are the real `edp.<domain>.<event>` names from `Topics`.
- The work ships as one iteration on `release/r24` with one PR, squash-merged on the owner's OK and tagged `r24.0`.
- A figure that is wrong is fixed in its spec and rebuilt; outputs are never hand-edited.

## Phases

| Phase | Work | Gate |
|---|---|---|
| 0 | Port C4 mode from lgtm-skills into the vendored `scripts/generate_diagram.py` | Every existing spec rebuilds byte-identical |
| 1 | Redraw the 8 figures in place (4 Container, 4 Deployment) | Each element checked against the example's compose or Kubernetes manifests; zero generator warnings; visual review |
| 2 | Chapter 0 trio: `00-system-context` (new), `00-running-example` (Container), `00-one-order` (new, Dynamic) | Prose and alt text in chapter 0 updated to match |
| 3 | Component views for chapters 08, 22 and 23 | Each component maps to a real class or route in the example |
| 4 | Optional: per-example containers, landscape, the Appendix B deployment view | Owner picks |
| 5 | Deck last: re-render the changed figures, rebuild, `deck_text.py --write`, record in `edits/` | CI deck drift check and `validate.py check_decks` pass |

Gates on every phase: `validate.py`, `voice-scan.sh`, `host_ids.py check`, `site-build.sh`. No em or en dashes in figure text. Figure text never points at another chapter. Labels never carry internal codes.

## Decisions for the owner

1. Replace the 8 figures in place, or keep the old ones beside them for a side-by-side review first (as was done for the datamesh deck)?
2. System Landscape: its own figure, or folded into the System Context?
3. Component views: start with 08, 22 and 23, or a different set?
4. Code level: skip, or one domain-model figure?
5. Deck: rebuild in place, or a separate C4 deck for comparison?
6. Carriers: draw FASTLINE and AIRCO as external systems in the context, or leave them out because no example calls them?

## Owner decisions (2026-12-31)

All six recommendations accepted:

1. Replace the 8 figures in place (same filenames); review on a before/after contact sheet.
2. System Landscape folded into the System Context; no separate figure.
3. Component views for chapters 08, 22 and 23.
4. Code level skipped.
5. Deck rebuilt in place.
6. Carriers left out of the System Context (they exist only as the `Carrier` enum).

Phase 0 done: C4 mode ported into `scripts/generate_diagram.py` (shared part kept as is); all 138 specs rebuild byte-identical.
