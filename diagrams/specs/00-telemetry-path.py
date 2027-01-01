"""Where each signal from the stack-check service lands inside the otel-lgtm container, and how to reach it."""

from generate_diagram import emit

emit(
    "00-telemetry-path",
    1220,
    660,
    title="Container diagram: where the telemetry lands",
    subtitle="three signals, one OTLP endpoint; Grafana reads all three",
    boundaries=[
        {"x": 440, "y": 200, "w": 770, "h": 370, "kind": "group", "name": "otel-lgtm, one Docker container"},
    ],
    c4=[
        {"id": "app", "kind": "container", "x": 30, "y": 330, "w": 190, "h": 120,
         "name": "stack-check", "tech": "Quarkus, Camel",
         "desc": "OpenTelemetry SDK, service.name = stack-check"},
        {"id": "collector", "kind": "container", "x": 465, "y": 330, "w": 180, "h": 120,
         "name": "OpenTelemetry Collector", "tech": "OTLP receiver",
         "desc": "Listens on 4318"},
        {"id": "tempo", "kind": "container_db", "x": 760, "y": 240, "w": 180, "h": 85,
         "name": "Tempo", "tech": "trace store"},
        {"id": "prometheus", "kind": "container_db", "x": 760, "y": 347, "w": 180, "h": 85,
         "name": "Prometheus", "tech": "metric store"},
        {"id": "loki", "kind": "container_db", "x": 760, "y": 455, "w": 180, "h": 85,
         "name": "Loki", "tech": "log store"},
        {"id": "grafana", "kind": "container", "x": 1025, "y": 340, "w": 170, "h": 100,
         "name": "Grafana", "tech": "dashboards", "desc": "Port 3000, no login"},
        {"id": "operator", "kind": "person", "x": 1010, "y": 70, "w": 200, "h": 110,
         "name": "Operator", "desc": "Follows a request by its signals"},
    ],
    rels=[
        {"src": "app", "dst": "collector", "label": "Exports traces, metrics, logs",
         "tech": "OTLP, http/protobuf, lgtm:4318", "ly": -18},
        {"src": "collector", "dst": "tempo", "label": "Writes traces", "ly": -28},
        {"src": "collector", "dst": "prometheus", "label": "Writes metrics", "ly": -12},
        {"src": "collector", "dst": "loki", "label": "Writes logs", "ly": -26},
        {"src": "grafana", "dst": "tempo", "label": "Queries", "ly": -22},
        {"src": "grafana", "dst": "prometheus", "label": "Queries", "ly": -12},
        {"src": "grafana", "dst": "loki", "label": "Queries", "ly": -22},
        {"src": "operator", "dst": "grafana", "label": "Explores traces, metrics, logs",
         "tech": "HTTP, localhost:3000", "pos": 0.25, "lx": -96},
    ],
    key={"x": 30, "y": 590, "cols": 4, "colw": 200, "solid": "relationship"},
)
