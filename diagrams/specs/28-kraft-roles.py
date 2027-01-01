"""C4 deployment view of the KRaft roles: in namespace edp-kafka one controller pod leads the metadata
quorum, one broker pod observes it and holds the partitions, and the applications in namespace edp
reach only the broker through the bootstrap Service."""

from generate_diagram import emit

emit(
    "28-kraft-roles",
    1260,
    690,
    title="Deployment diagram: the KRaft roles on minikube",
    subtitle="one controller keeps the metadata, one broker keeps the partitions, clients reach only the broker",
    boundaries=[
        {"id": "mk", "x": 20, "y": 70, "w": 1220, "h": 480, "kind": "deployment",
         "name": "minikube profile edp", "tech": "Kubernetes, docker driver, containerd",
         "fill": "#fafafa"},
        {"id": "nskafka", "x": 40, "y": 120, "w": 900, "h": 410, "kind": "deployment",
         "name": "edp-kafka", "tech": "Namespace", "fill": "#f4f7fb"},
        {"id": "ctrlpod", "x": 60, "y": 170, "w": 230, "h": 340, "kind": "deployment",
         "name": "edp-controller-<id>", "tech": "Pod, StrimziPodSet", "fill": "#ffffff"},
        {"id": "brokerpod", "x": 390, "y": 170, "w": 230, "h": 340, "kind": "deployment",
         "name": "edp-broker-<id>", "tech": "Pod, StrimziPodSet", "fill": "#ffffff"},
        {"id": "svc", "x": 690, "y": 305, "w": 230, "h": 60, "kind": "deployment",
         "name": "edp-kafka-bootstrap", "tech": "Service, port 9092", "fill": "#ffffff"},
        {"id": "nsapps", "x": 980, "y": 120, "w": 240, "h": 410, "kind": "deployment",
         "name": "edp", "tech": "Namespace", "fill": "#f4f7fb"},
    ],
    c4=[
        {"id": "ctrl", "kind": "container", "x": 80, "y": 225, "w": 190, "h": 120,
         "name": "Kafka controller", "tech": "Kafka, roles: controller",
         "desc": "Leader and the only voter of the metadata quorum"},
        {"id": "ctrlvol", "kind": "container_db", "x": 80, "y": 385, "w": 190, "h": 105,
         "name": "Data volume", "tech": "PersistentVolumeClaim, 2Gi", "desc": "The metadata log"},
        {"id": "broker", "kind": "container", "x": 410, "y": 225, "w": 190, "h": 120,
         "name": "Kafka broker", "tech": "Kafka, roles: broker",
         "desc": "The only observer of the quorum, serves every client"},
        {"id": "brokervol", "kind": "container_db", "x": 410, "y": 385, "w": 190, "h": 105,
         "name": "Data volume", "tech": "PersistentVolumeClaim, 2Gi",
         "desc": "The partitions and a copy of the metadata log"},
        {"id": "order", "kind": "container", "x": 1000, "y": 180, "w": 200, "h": 100,
         "name": "order-service", "tech": "Quarkus + Camel, Deployment"},
        {"id": "notify", "kind": "container", "x": 1000, "y": 390, "w": 200, "h": 100,
         "name": "notification-service", "tech": "Quarkus + Camel, Deployment"},
    ],
    rels=[
        {"src": "broker", "dst": "ctrl", "label": "Fetches metadata", "tech": "KRaft", "ly": -20},
        {"src": "ctrl", "dst": "ctrlvol", "label": "Appends", "lx": 36},
        {"src": "broker", "dst": "brokervol", "label": "Writes", "lx": 32},
        {"src": "svc", "dst": "brokerpod", "label": "Routes to", "ly": -12},
        {"src": "order", "dst": "svc", "label": "Publishes", "tech": "Kafka", "lx": -36, "ly": -16},
        {"src": "notify", "dst": "svc", "label": "Consumes", "tech": "Kafka", "lx": -36, "ly": 16},
    ],
    key={"x": 30, "y": 570, "cols": 3, "colw": 300},
)
