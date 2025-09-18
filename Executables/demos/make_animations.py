import os
from pathlib import Path
from src.graphs import build_graph_1
from src.animation import animate_dijkstra, animate_prim

def main():
    base_out = Path("outputs") / "animations" / "graph1"
    base_out.mkdir(parents=True, exist_ok=True)

    g, pos = build_graph_1()
    print("Generating Graph 1 animations...")

    print(" - Dijkstra (heap):", animate_dijkstra(g, 'A', pos, str(base_out / "dijkstra_heap"), use_heap=True))
    print(" - Dijkstra (list):", animate_dijkstra(g, 'A', pos, str(base_out / "dijkstra_list"), use_heap=False))
    print(" - Prim (heap):    ", animate_prim(g, 'A', pos, str(base_out / "prim_heap"), use_heap=True))
    print(" - Prim (list):    ", animate_prim(g, 'A', pos, str(base_out / "prim_list"), use_heap=False))

if __name__ == "__main__":
    main()
