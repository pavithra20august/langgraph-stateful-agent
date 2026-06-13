"""
Graph Visualization — Generate a visual diagram of the state machine.

Run this to output:
  1. A Mermaid diagram (paste into mermaid.live)
  2. A PNG image (if graphviz is installed)
"""

from dotenv import load_dotenv

load_dotenv()

from graph import build_graph


def print_mermaid():
    graph = build_graph()
    print("📊 Mermaid Diagram (paste into https://mermaid.live)\n")
    print(graph.get_graph().draw_mermaid())


def save_png(path: str = "graph.png"):
    try:
        graph = build_graph()
        png_data = graph.get_graph().draw_mermaid_png()
        with open(path, "wb") as f:
            f.write(png_data)
        print(f"\n🖼️  Graph saved to {path}")
    except Exception as e:
        print(f"\n⚠️  Could not generate PNG: {e}")
        print("   Install graphviz (brew install graphviz) or use the Mermaid output above.")


if __name__ == "__main__":
    print_mermaid()
    save_png()
