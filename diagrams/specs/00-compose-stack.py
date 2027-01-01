"""C4 deployment view of the compose stack: the host, the edp Docker network, the five shared
service containers and the stack-check service, with the published host ports."""

from generate_diagram import emit

emit(
    "00-compose-stack",
    1100,
    770,
    title="Deployment diagram: the compose stack",
    subtitle="six containers on one Docker network, every port published on 127.0.0.1",
    boundaries=[
        {"id": "host", "x": 20, "y": 70, "w": 1060, "h": 570, "kind": "deployment",
         "name": "Host", "tech": "Docker Engine, docker compose", "fill": "#fafafa"},
        {"id": "net", "x": 40, "y": 290, "w": 1020, "h": 330, "kind": "deployment",
         "name": "edp", "tech": "Docker network", "fill": "#f4f7fb"},
    ],
    c4=[
        {"id": "dev", "kind": "person", "x": 70, "y": 125, "w": 210, "h": 120,
         "name": "Developer", "desc": "Runs verify.sh and curl on the host"},
        {"id": "app", "kind": "container", "x": 70, "y": 345, "w": 210, "h": 100,
         "name": "stack-check", "tech": "Quarkus + Camel",
         "desc": "edp-stack-check, host port 8080"},
        {"id": "kafka", "kind": "container", "x": 460, "y": 345, "w": 210, "h": 100,
         "name": "Kafka", "tech": "apache/kafka 4.3.2, KRaft",
         "desc": "edp-kafka, host 9092, network kafka:9094"},
        {"id": "connect", "kind": "container", "x": 845, "y": 340, "w": 195, "h": 110,
         "name": "Kafka Connect", "tech": "Debezium Connect 3.7.1",
         "desc": "edp-connect, host port 8083, PostgreSQL connector and outbox EventRouter"},
        {"id": "lgtm", "kind": "container", "x": 70, "y": 500, "w": 210, "h": 105,
         "name": "Grafana LGTM", "tech": "otel-lgtm 0.41.0",
         "desc": "edp-lgtm, OTLP 4317 and 4318, Grafana 3000, Tempo 3200, Prometheus 19090, Loki 3100"},
        {"id": "apicurio", "kind": "container", "x": 460, "y": 500, "w": 210, "h": 105,
         "name": "Apicurio Registry", "tech": "3.3.4, in memory",
         "desc": "edp-apicurio, host 8081, health 19000"},
        {"id": "pg", "kind": "container_db", "x": 845, "y": 498, "w": 195, "h": 110,
         "name": "PostgreSQL", "tech": "PostgreSQL 18.6",
         "desc": "edp-postgres, host 5432, wal_level logical"},
    ],
    rels=[
        {"src": "dev", "dst": "app", "label": "Posts orders", "tech": "HTTP, localhost:8080", "pos": 0.25, "lx": 62, "sdx": 70, "ddx": 70},
        {"src": "dev", "dst": "net", "label": "Checks every service", "tech": "host ports, docker exec",
         "points": [[280, 185], [565, 185], [565, 290]], "pos": 0.5, "ly": -16},
        {"src": "app", "dst": "kafka", "label": "Publishes edp.orders.placed", "tech": "kafka:9094",
         "sdy": -20, "ddy": -20, "ly": -22, "dashed": True},
        {"src": "kafka", "dst": "app", "label": "Delivers to group stack-check",
         "sdy": 20, "ddy": 20, "ly": 20, "dashed": True},
        {"src": "connect", "dst": "kafka", "label": "Keeps its state in topics", "tech": "kafka:9094",
         "ly": -22},
        {"src": "app", "dst": "lgtm", "label": "Sends traces, metrics, logs", "tech": "OTLP HTTP, lgtm:4318",
         "lx": 88},
    ],
    key={"x": 30, "y": 655, "cols": 3, "colw": 300, "dashed": "asynchronous (Kafka records)"},
)
