from graphviz import Digraph
from pyvis.network import Network
from pathlib import Path

# Configuration
OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

CITIES = ["Kigali_RW", "Nairobi_KE", "Kampala_UG"]

# Graphviz (PNG)
def build_graphviz_png():
    dot = Digraph(
        name="WeatherPipeline",
        format="png",
        directory=str(OUTPUT_DIR),
    )

    dot.attr(rankdir="TB", fontname="Helvetica")

    # Core nodes
    dot.node(
        "fetch",
        "Fetch Weather Data\n(OpenWeather API)",
        shape="oval",
        style="filled",
        fillcolor="#8e5cff",
        fontcolor="white",
    )

    dot.node(
        "sensor",
        "File Sensor\nwaits for raw JSON",
        shape="diamond",
        style="filled",
        fillcolor="#ff7a18",
        fontcolor="white",
    )

    # City transforms
    for city in CITIES:
        dot.node(
            city,
            f"Transform {city}",
            shape="box",
            style="filled",
            fillcolor="#3da5ff",
            fontcolor="white",
        )

        dot.node(
            f"csv_{city}",
            "Transform Data\n(JSON → CSV)",
            shape="box",
            style="filled,rounded",
            fillcolor="#a7c7e7",
        )

    # Train & Load
    dot.node(
        "train",
        "Train ML Model",
        shape="box",
        style="filled",
        fillcolor="#9acd32",
    )

    dot.node(
        "load",
        "Load to Postgres",
        shape="cylinder",
        style="filled",
        fillcolor="#7f5af0",
        fontcolor="white",
    )

    # Edges
    dot.edge("fetch", "sensor")

    for city in CITIES:
        dot.edge("sensor", city, style="dotted", color="#ff7a18")
        dot.edge(city, f"csv_{city}")
        dot.edge(f"csv_{city}", "train", style="dotted", color="#ff7a18")

    dot.edge("train", "load")

    dot.render(cleanup=True)

# PyVis (HTML)
def build_pyvis_html():
    net = Network(
        height="750px",
        width="100%",
        bgcolor="#ffffff",
        font_color="#000000",
        directed=True,
    )

    net.add_node("fetch", "Fetch Weather Data\n(OpenWeather API)", color="#8e5cff")
    net.add_node("sensor", "File Sensor\nwaits for raw JSON", color="#ff7a18")

    for city in CITIES:
        net.add_node(city, f"Transform {city}", color="#3da5ff")
        net.add_node(
            f"csv_{city}",
            "Transform Data\n(JSON → CSV)",
            color="#a7c7e7",
        )

    net.add_node("train", "Train ML Model", color="#9acd32")
    net.add_node("load", "Load to Postgres", color="#7f5af0")

    # Edges
    net.add_edge("fetch", "sensor")

    for city in CITIES:
        net.add_edge("sensor", city, dashes=True)
        net.add_edge(city, f"csv_{city}")
        net.add_edge(f"csv_{city}", "train", dashes=True)

    net.add_edge("train", "load")

    net.show(str(OUTPUT_DIR / "weather_pipeline_architecture.html"))


# Main
if __name__ == "__main__":
    build_graphviz_png()
    build_pyvis_html()
    print("✅ Weather pipeline architecture generated (PNG + HTML)")
