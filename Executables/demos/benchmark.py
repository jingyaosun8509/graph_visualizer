# demos/benchmark.py
from pathlib import Path
import csv
import random

from src.graph import Graph
from src.graphs import build_graph_1
from src.algorithms import (
    dijkstra_heap_timed, dijkstra_linked_list_timed,
    prim_heap_timed, prim_linked_list_timed,
    avg_runtime,
)

def build_random_graph(n: int, p: float = 0.08, wmin: int = 1, wmax: int = 10) -> Graph:
    g = Graph()
    nodes = [str(i) for i in range(n)]
    for i in range(1, n):
        j = random.randrange(0, i)
        w = random.randint(wmin, wmax)
        g.add_edge(nodes[i], nodes[j], w)
    for i in range(n):
        for j in range(i + 1, n):
            if random.random() < p:
                w = random.randint(wmin, wmax)
                g.add_edge(nodes[i], nodes[j], w)
    return g

def build_single_node() -> Graph:
    g = Graph()
    g.add_node("0")
    return g

def build_line_graph(n: int, w: int = 1) -> Graph:
    g = Graph()
    for i in range(n - 1):
        g.add_edge(str(i), str(i + 1), w)
    return g

def build_star_graph(n: int, center: str = "0", w: int = 1) -> Graph:
    g = Graph()
    for i in range(1, n):
        g.add_edge(center, str(i), w)
    return g

def build_complete_graph(n: int, w: int = 1) -> Graph:
    g = Graph()
    for i in range(n):
        for j in range(i + 1, n):
            g.add_edge(str(i), str(j), w)
    return g

def run_once_on_graph(name: str, g: Graph, start):
    _, _, t_dij_heap = dijkstra_heap_timed(g, start)
    _, _, t_dij_list = dijkstra_linked_list_timed(g, start)
    _, _, t_prim_heap = prim_heap_timed(g, start)
    _, _, t_prim_list = prim_linked_list_timed(g, start)
    return {
        "graph": name,
        "nodes": len(g.get_nodes()),
        "edges": sum(len(g.get_neighbors(u)) for u in g.get_nodes()) // 2,
        "start": start,
        "dijkstra_heap_s": t_dij_heap,
        "dijkstra_list_s": t_dij_list,
        "prim_heap_s": t_prim_heap,
        "prim_list_s": t_prim_list,
    }

def main():
    random.seed(42)
    outdir = Path("outputs") / "benchmarks"
    outdir.mkdir(parents=True, exist_ok=True)
    csv_path = outdir / "timings.csv"

    rows = []

    g1, _ = build_graph_1()
    rows.append(run_once_on_graph("Graph1", g1, start="A"))

    for (n, p) in [(30, 0.06), (100, 0.04), (200, 0.03)]:
        g = build_random_graph(n=n, p=p)
        rows.append(run_once_on_graph(f"RG(n={n},p={p})", g, start="0"))

    rows.append(run_once_on_graph("Single(n=1)", build_single_node(), start="0"))
    rows.append(run_once_on_graph("Line(n=5)", build_line_graph(5), start="0"))
    rows.append(run_once_on_graph("Star(n=10)", build_star_graph(10), start="0"))
    rows.append(run_once_on_graph("Complete(n=20)", build_complete_graph(20), start="0"))

    print("\n=== Timing comparison (seconds) ===")
    for r in rows:
        print(
            f"{r['graph']:>18s} | V={r['nodes']:>4d} E={r['edges']:>5d} | "
            f"Dij-heap: {r['dijkstra_heap_s']:.6f}  Dij-list: {r['dijkstra_list_s']:.6f} | "
            f"Prim-heap: {r['prim_heap_s']:.6f}  Prim-list: {r['prim_list_s']:.6f}"
        )

    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(
            f,
            fieldnames=[
                "graph", "nodes", "edges", "start",
                "dijkstra_heap_s", "dijkstra_list_s",
                "prim_heap_s", "prim_list_s",
            ],
        )
        w.writeheader()
        for r in rows:
            w.writerow(r)

    print("\nSaved CSV:", csv_path)

if __name__ == "__main__":
    main()
