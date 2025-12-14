#analytics/weather_pipeline_graph.py
from graphviz import Digraph


def build_weather_pipeline_graph():
    dot = Digraph(
        "Weather Pipeline",
        filename="weather_pipeline_architecture",
        format="png",
    )

    dot.attr(rankdir="TB", fontsize="12", fontname="Helvetica")

    # ======================
    # NODES
    # ======================

    # Fetch
    dot.node(
        "fetch",
        "Fetch Weather Data\n(OpenWeather API)",
        shape="oval",
        style="filled",
        fillcolor="#8e5cff",
        fontcolor="white",
    )

    # File sensor
    dot.node(
        "sensor",
        "File Sensor\nwaits for raw JSON",
        shape="diamond",
        style="filled",
        fillcolor="#ff7a18",
        fontcolor="white",
    )

    # Transform tasks (parallel)
    dot.node(
        "kigali",
        "Transform Kigali_RW",
        shape="box",
        style="filled",
        fillcolor="#3da5ff",
        fontcolor="white",
    )

    dot.node(
        "nairobi",
        "Transform Nairobi_KE",
        shape="box",
        style="filled",
        fillcolor="#3da5ff",
        fontcolor="white",
    )

    dot.node(
        "kampala",
        "Transform Kampala_UG",
        shape="box",
        style="filled",
        fillcolor="#3da5ff",
        fontcolor="white",
    )

    # Transform detail boxes
    dot.node(
        "json_csv_kigali",
        "Transform Data\n(JSON → CSV)",
        shape="box",
        style="filled,rounded",
        fillcolor="#a7c7e7",
    )

    dot.node(
        "json_csv_nairobi",
        "Transform Data\n(JSON → CSV)",
        shape="box",
        style="filled,rounded",
        fillcolor="#a7c7e7",
    )

    dot.node(
        "json_csv_kampala",
        "Transform Data\n(JSON → CSV)",
        shape="box",
        style="filled,rounded",
        fillcolor="#a7c7e7",
    )

    # Train
    dot.node(
        "train",
        "Train ML Model",
        shape="box",
        style="filled",
        fillcolor="#9acd32",
        fontcolor="black",
    )

    # Load
    dot.node(
        "load",
        "Load to Postgres",
        shape="cylinder",
        style="filled",
        fillcolor="#7f5af0",
        fontcolor="white",
    )

    # ======================
    # EDGES
    # ======================

    dot.edge("fetch", "sensor", arrowhead="vee")

    dot.edge("sensor", "kigali", style="dotted", color="#ff7a18")
    dot.edge("sensor", "nairobi", style="dotted", color="#ff7a18")
    dot.edge("sensor", "kampala", style="dotted", color="#ff7a18")

    dot.edge("kigali", "json_csv_kigali", style="dotted")
    dot.edge("nairobi", "json_csv_nairobi", style="dotted")
    dot.edge("kampala", "json_csv_kampala", style="dotted")

    dot.edge("json_csv_kigali", "train", style="dotted", color="#ff7a18")
    dot.edge("json_csv_nairobi", "train", style="dotted", color="#ff7a18")
    dot.edge("json_csv_kampala", "train", style="dotted", color="#ff7a18")

    dot.edge("train", "load", arrowhead="vee")

    return dot


if __name__ == "__main__":
    graph = build_weather_pipeline_graph()
    graph.render(cleanup=True)
    print("✅ weather_pipeline_architecture.png generated")

