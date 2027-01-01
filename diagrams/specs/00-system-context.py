"""System context of the order-to-delivery domain: the customer who orders and the operator who watches the telemetry."""

from generate_diagram import emit

emit(
    "00-system-context",
    1000,
    360,
    title="System Context diagram: the order-to-delivery domain",
    subtitle="the business every example slices; no single example deploys all of it",
    c4=[
        {"id": "customer", "kind": "person", "x": 40, "y": 95, "w": 210, "h": 130,
         "name": "Customer", "desc": "Orders an item online and is told at each step"},
        {"id": "system", "kind": "system", "x": 400, "y": 85, "w": 240, "h": 150,
         "name": "Order-to-delivery",
         "desc": "Records the order, reserves stock, takes the payment, books a carrier and delivers the parcel"},
        {"id": "operator", "kind": "person", "x": 780, "y": 95, "w": 200, "h": 130,
         "name": "Operator", "desc": "Follows each order through traces, metrics and logs"},
    ],
    rels=[
        {"src": "customer", "dst": "system", "label": "Places an order", "tech": "HTTP",
         "sdy": -20, "ddy": -20, "ly": -18},
        {"src": "system", "dst": "customer", "label": "Emails at each step", "tech": "email",
         "sdy": 35, "ddy": 35, "ly": 18},
        {"src": "operator", "dst": "system", "label": "Watches its telemetry", "tech": "Grafana",
         "ly": -18},
    ],
    key={"x": 40, "y": 290, "cols": 3, "colw": 160, "solid": "relationship"},
)
