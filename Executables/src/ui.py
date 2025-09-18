# src/ui.py
import math, os, datetime, traceback
import tkinter as tk
from tkinter import ttk, messagebox
from typing import Dict, Tuple, Any, List

from .graph import Graph
from .algorithms import (
    dijkstra_heap, dijkstra_linked_list,
    prim_heap, prim_linked_list
)
from .graphs import build_graph_1  
from .animation import animate_dijkstra, animate_prim  

# ===== UI THEME =====
THEME_BG        = "#f4f6ff"   # window background
THEME_PANEL_BG  = "#ece8ff"   # left panel background (light purple)
THEME_GROUP_BG  = "#ffffff"   # group frame background (light pink)
THEME_GROUP_BD  = "#e8daf3"   # group frame border

BTN_BG          = "#e4eaff"   # button background (light blue)
BTN_FG          = "#2b2d42"
BTN_ACTIVE_BG   = "#d8dcff"
ENTRY_BG        = "#ffffff"
TEXT_FG         = "#2b2d42"

# ===== GRAPH COLORS =====
NODE_DEFAULT    = "lightblue"
NODE_VISITED    = "lightgreen"
EDGE_DEFAULT    = "gray"
EDGE_HIGHLIGHT  = "red"
NODE_RADIUS     = 18

def circle_positions(nodes: List[Any]) -> Dict[Any, Tuple[float, float]]:
    n = max(1, len(nodes))
    R = 200
    cx, cy = 360, 330
    pos: Dict[Any, Tuple[float, float]] = {}
    for i, node in enumerate(sorted(nodes, key=lambda x: str(x))):
        ang = 2 * math.pi * i / n
        pos[node] = (cx + R * math.cos(ang), cy + R * math.sin(ang))
    return pos

class GraphView:
    def __init__(self, canvas: tk.Canvas):
        self.canvas = canvas

    def draw(self, graph: Graph, tree_edges: List[Tuple[Any, Any]] = None, visited: set = None):
        self.canvas.delete("all")
        tree_edges = tree_edges or []
        visited = visited or set()
        nodes = graph.get_nodes()
        pos = circle_positions(nodes)

        # Edges
        drawn = set()
        for u in nodes:
            for v, w in graph.get_neighbors(u):
                a, b = sorted([str(u), str(v)])
                if (a, b) in drawn:
                    continue
                drawn.add((a, b))
                x1, y1 = pos[u]; x2, y2 = pos[v]
                is_tree = (u, v) in tree_edges or (v, u) in tree_edges
                color = EDGE_HIGHLIGHT if is_tree else EDGE_DEFAULT
                width = 3 if is_tree else 1.8
                self.canvas.create_line(x1, y1, x2, y2, fill=color, width=width)
                mx, my = (x1 + x2) / 2, (y1 + y2) / 2
                self.canvas.create_text(mx, my, text=str(w), fill=TEXT_FG,
                                        font=("Segoe UI", 10), justify="center")

        # Nodes
        for node in nodes:
            x, y = pos[node]
            fill = NODE_VISITED if node in visited else NODE_DEFAULT
            self.canvas.create_oval(x - NODE_RADIUS, y - NODE_RADIUS,
                                    x + NODE_RADIUS, y + NODE_RADIUS,
                                    fill=fill, outline="#222", width=1.5)
            self.canvas.create_text(x, y, text=str(node),
                                    font=("Segoe UI", 11, "bold"),
                                    fill=TEXT_FG)

class GraphUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Graph Playground — Dijkstra & Prim")
        self.geometry("1160x760")
        self.configure(bg=THEME_BG)

        # model
        self.graph = Graph()
        self.last_algo = None
        self.last_start = None

        # build UI
        self._build_layout()
        self._apply_theme()
        self._redraw()

    # ---------- Layout ----------
    def _build_layout(self):
        root = tk.Frame(self, bg=THEME_BG)
        root.pack(fill="both", expand=True)

        # left panel (controls)
        self.left = tk.Frame(root, bg=THEME_PANEL_BG, bd=0, highlightthickness=0)
        self.left.pack(side="left", fill="y", padx=(0, 10), pady=10)

        # right (canvas)
        right = tk.Frame(root, bg=THEME_BG, bd=0, highlightthickness=0)
        right.pack(side="right", fill="both", expand=True, padx=(0, 10), pady=10)

        # canvas
        self.canvas = tk.Canvas(right, bg="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.view = GraphView(self.canvas)

        # left sections
        self._section_add_remove(self.left)
        self._section_options(self.left)
        self._section_algorithms(self.left)
        self._section_export(self.left)     
        self._section_status(self.left)

    def _section_frame(self, parent, title: str):
        outer = tk.Frame(parent, bg=THEME_PANEL_BG)
        outer.pack(fill="x", pady=(0, 10))
        tk.Label(outer, text=title, bg=THEME_PANEL_BG, fg=TEXT_FG,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=8, pady=(6, 4))
        inner = tk.Frame(outer, bg=THEME_GROUP_BG, highlightbackground=THEME_GROUP_BD,
                         highlightthickness=1)
        inner.pack(fill="x", padx=8, pady=(0, 6))
        return inner

    def _btn(self, parent, text, cmd):
        b = tk.Button(parent, text=text, command=cmd,
                      bg=BTN_BG, activebackground=BTN_ACTIVE_BG,
                      fg=BTN_FG, relief="flat", padx=10, pady=6,
                      font=("Segoe UI", 10))
        b.pack(side="left")
        return b

    def _labeled_entry(self, parent, label, width=10):
        row = tk.Frame(parent, bg=THEME_GROUP_BG)
        row.pack(fill="x", pady=4, padx=8)
        tk.Label(row, text=label, bg=THEME_GROUP_BG, fg=TEXT_FG,
                 font=("Segoe UI", 10)).pack(side="left")
        e = tk.Entry(row, width=width, bg=ENTRY_BG, relief="solid", bd=1)
        e.pack(side="left", padx=8)
        return e

    def _section_add_remove(self, parent):
        box = self._section_frame(parent, "Add / Remove Edge")
        self.eU = self._labeled_entry(box, "U")
        self.eV = self._labeled_entry(box, "V")
        self.eW = self._labeled_entry(box, "Weight")
        row = tk.Frame(box, bg=THEME_GROUP_BG); row.pack(fill="x", padx=8, pady=(6, 8))
        self._btn(row, "Add Edge", self.on_add)
        tk.Frame(row, width=8, bg=THEME_GROUP_BG).pack(side="left")
        self._btn(row, "Remove Edge", self.on_remove)
        tk.Frame(row, width=8, bg=THEME_GROUP_BG).pack(side="left")
        self._btn(row, "Clear Graph", self.on_clear)

    def _section_options(self, parent):
        box = self._section_frame(parent, "Options")
        row = tk.Frame(box, bg=THEME_GROUP_BG); row.pack(fill="x", padx=8, pady=6)
        self._btn(row, "Load Sample (Graph 1)", self.load_sample)

    def _section_algorithms(self, parent):
        box = self._section_frame(parent, "Algorithms")
        self.eStart = self._labeled_entry(box, "Enter the label of the vertex you want the algorithm to start from:")
        # Dijkstra
        tk.Label(box, text="Dijkstra (Shortest Paths)", bg=THEME_GROUP_BG, fg=TEXT_FG,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=8, pady=(4, 2))
        row1 = tk.Frame(box, bg=THEME_GROUP_BG); row1.pack(fill="x", padx=8, pady=2)
        self._btn(row1, "Run Dijkstra — Heap", lambda: self.run_algo("dijkstra-heap"))
        tk.Frame(row1, width=8, bg=THEME_GROUP_BG).pack(side="left")
        self._btn(row1, "Run Dijkstra — List", lambda: self.run_algo("dijkstra-list"))

        # Prim
        tk.Label(box, text="Prim (Minimum Spanning Tree)", bg=THEME_GROUP_BG, fg=TEXT_FG,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=8, pady=(8, 2))
        row2 = tk.Frame(box, bg=THEME_GROUP_BG); row2.pack(fill="x", padx=8, pady=2)
        self._btn(row2, "Run Prim — Heap", lambda: self.run_algo("prim-heap"))
        tk.Frame(row2, width=8, bg=THEME_GROUP_BG).pack(side="left")
        self._btn(row2, "Run Prim — List", lambda: self.run_algo("prim-list"))

    def _section_export(self, parent):
        box = self._section_frame(parent, "Export Animations")
        row = tk.Frame(box, bg=THEME_GROUP_BG); row.pack(fill="x", padx=8, pady=4)

        tk.Label(row, text="Algorithm:", bg=THEME_GROUP_BG, fg=TEXT_FG).pack(side="left")
        self.cmb_algo = ttk.Combobox(row, width=14, state="readonly",
                                     values=["Dijkstra", "Prim"])
        self.cmb_algo.current(0)
        self.cmb_algo.pack(side="left", padx=6)

        tk.Label(row, text="Fringe:", bg=THEME_GROUP_BG, fg=TEXT_FG).pack(side="left", padx=(12,0))
        self.cmb_fringe = ttk.Combobox(row, width=10, state="readonly",
                                       values=["Heap", "List"])
        self.cmb_fringe.current(0)
        self.cmb_fringe.pack(side="left", padx=6)

        tk.Frame(box, bg=THEME_GROUP_BG, height=4).pack(fill="x")
        row2 = tk.Frame(box, bg=THEME_GROUP_BG); row2.pack(fill="x", padx=8, pady=(0,8))
        self._btn(row2, "Export GIF", self.on_export)

    def _section_status(self, parent):
        box = self._section_frame(parent, "Status")
        self.txt = tk.Text(box, height=12, wrap="word",
                           bg="#ffffff", fg=TEXT_FG, relief="flat")
        self.txt.pack(fill="both", expand=True, padx=8, pady=8)

    def _apply_theme(self):
        self.update_idletasks()
        self.configure(bg=THEME_BG)

    # ---------- Actions ----------
    def load_sample(self):
        self.graph, _ = build_graph_1()
        self._log("Loaded sample Graph 1.")
        self._redraw()

    def on_add(self):
        u = self.eU.get().strip()
        v = self.eV.get().strip()
        w = self.eW.get().strip()
        if not u or not v or not w:
            messagebox.showwarning("Input", "Enter U, V, and Weight.")
            return
        try:
            wv = float(w)
        except ValueError:
            messagebox.showwarning("Input", "Weight must be numeric.")
            return
        self.graph.add_edge(u, v, wv)
        self._log(f"Added edge {u} — {v} (w={wv})")
        self._redraw()

    def on_remove(self):
        u = self.eU.get().strip()
        v = self.eV.get().strip()
        if not u or not v:
            messagebox.showwarning("Input", "Enter U and V to remove.")
            return
        changed = False
        if u in self.graph.adj:
            before = len(self.graph.adj[u])
            self.graph.adj[u] = [(x, w) for (x, w) in self.graph.adj[u] if x != v]
            changed |= len(self.graph.adj[u]) != before
        if v in self.graph.adj:
            before = len(self.graph.adj[v])
            self.graph.adj[v] = [(x, w) for (x, w) in self.graph.adj[v] if x != u]
            changed |= len(self.graph.adj[v]) != before
        if changed:
            self._log(f"Removed edge {u} — {v}")
            self._redraw()
        else:
            messagebox.showinfo("Remove", "Edge not found.")

    def on_clear(self):
        self.graph = Graph()
        self._log("Cleared graph.")
        self._redraw()

    def run_algo(self, kind: str):
        self.last_algo = kind
        s = self.eStart.get().strip()
        nodes = self.graph.get_nodes()
        if not nodes:
            messagebox.showwarning("Graph", "Graph is empty.")
            return
        if not s:
            s = nodes[0]
            self.eStart.delete(0, "end"); self.eStart.insert(0, str(s))
        if s not in self.graph.adj:
            messagebox.showwarning("Start", f"Start node '{s}' not found.")
            return

        if kind == "dijkstra-heap":
            dist, prev = dijkstra_heap(self.graph, s)
            tree = [(p, v) for v, p in prev.items() if p is not None]
            visited = {k for k, d in dist.items() if d < float("inf")}
            self._redraw(tree, visited)
            self._log(f"Dijkstra (Heap) from {s}\n  dist={dist}\n")

        elif kind == "dijkstra-list":
            dist, prev = dijkstra_linked_list(self.graph, s)
            tree = [(p, v) for v, p in prev.items() if p is not None]
            visited = {k for k, d in dist.items() if d < float("inf")}
            self._redraw(tree, visited)
            self._log(f"Dijkstra (List) from {s}\n  dist={dist}\n")

        elif kind == "prim-heap":
            mst, total = prim_heap(self.graph, s)
            tree = [(u, v) for (u, v, w) in mst]
            visited = set()
            for u, v, _ in mst:
                visited.add(u); visited.add(v)
            self._redraw(tree, visited)
            self._log(f"Prim (Heap) from {s}\n  edges={mst}\n  total={total}\n")

        else:  # prim-list
            mst, total = prim_linked_list(self.graph, s)
            tree = [(u, v) for (u, v, w) in mst]
            visited = set()
            for u, v, _ in mst:
                visited.add(u); visited.add(v)
            self._redraw(tree, visited)
            self._log(f"Prim (List) from {s}\n  edges={mst}\n  total={total}\n")

        self.last_start = s

    def on_export(self):
        """Export a GIF of the current graph using the animation module."""
        try:
            nodes = self.graph.get_nodes()
            if not nodes:
                messagebox.showwarning("Export", "Graph is empty.")
                return

            algo = self.cmb_algo.get() or "Dijkstra"
            fringe = self.cmb_fringe.get() or "Heap"
            use_heap = (fringe.lower() == "heap")

            # pick start node
            s = self.eStart.get().strip()
            if not s:
                s = nodes[0]  # default to first
            if s not in self.graph.adj:
                messagebox.showwarning("Export", f"Start node '{s}' not found.")
                return

            # build positions compatible with animation.py
            positions = circle_positions(nodes)

            # out dir with timestamp
            stamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            base = os.path.join("outputs", "animations", "ui_export", stamp)
            os.makedirs(base, exist_ok=True)
            out_dir = os.path.join(base, f"{algo.lower()}_{fringe.lower()}")

            if algo == "Dijkstra":
                gif_path = animate_dijkstra(self.graph, s, positions, out_dir, use_heap=use_heap)
            else:
                gif_path = animate_prim(self.graph, s, positions, out_dir, use_heap=use_heap)

            self._log(f"Exported GIF: {gif_path}")
            messagebox.showinfo("Export GIF", f"Saved:\n{gif_path}")
        except Exception as ex:
            self._log("Export failed:\n" + traceback.format_exc())
            messagebox.showerror("Export GIF", f"Export failed:\n{ex}")

    # ---------- Utilities ----------
    def _redraw(self, tree_edges: List[Tuple[Any, Any]] = None, visited: set = None):
        self.view.draw(self.graph, tree_edges or [], visited or set())

    def _log(self, msg: str):
        self.txt.insert("end", msg + "\n")
        self.txt.see("end")

def run():
    app = GraphUI()
    app.mainloop()
