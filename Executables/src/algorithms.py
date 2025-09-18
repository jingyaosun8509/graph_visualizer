from typing import Any, Dict, List, Tuple, Set
import heapq
from .graph import Graph
from time import perf_counter

# timed wrappers: return (*original_result, seconds)
def dijkstra_heap_timed(graph: Graph, start):
    t0 = perf_counter()
    dist, prev = dijkstra_heap(graph, start)
    t1 = perf_counter()
    return dist, prev, t1 - t0

def dijkstra_linked_list_timed(graph: Graph, start):
    t0 = perf_counter()
    dist, prev = dijkstra_linked_list(graph, start)
    t1 = perf_counter()
    return dist, prev, t1 - t0

def prim_heap_timed(graph: Graph, start):
    t0 = perf_counter()
    mst, total = prim_heap(graph, start)
    t1 = perf_counter()
    return mst, total, t1 - t0

def prim_linked_list_timed(graph: Graph, start):
    t0 = perf_counter()
    mst, total = prim_linked_list(graph, start)
    t1 = perf_counter()
    return mst, total, t1 - t0


# run a callable several times and average
def avg_runtime(fn, *args, repeats: int = 3, **kwargs) -> float:
    """Return average runtime (seconds) over 'repeats' runs for fn(*args, **kwargs)."""
    total = 0.0
    for _ in range(repeats):
        t0 = perf_counter()
        fn(*args, **kwargs)
        t1 = perf_counter()
        total += (t1 - t0)
    return total / repeats


# ---- Dijkstra ----
def dijkstra_heap(graph: Graph, start):
    dist = {n: float('inf') for n in graph.adj}; dist[start] = 0.0
    prev = {n: None for n in graph.adj}; visited: Set[Any] = set()
    heap: List[Tuple[float, Any]] = [(0.0, start)]
    while heap:
        d, u = heapq.heappop(heap)
        if u in visited: continue
        visited.add(u)
        for v, w in graph.get_neighbors(u):
            if v in visited: continue
            alt = d + w
            if alt < dist[v]:
                dist[v] = alt; prev[v] = u
                heapq.heappush(heap, (alt, v))
    return dist, prev

def dijkstra_linked_list(graph: Graph, start):
    dist = {n: float('inf') for n in graph.adj}; dist[start] = 0.0
    prev = {n: None for n in graph.adj}; visited: Set[Any] = set()
    fringe: List[Tuple[float, Any]] = [(0.0, start)]
    while fringe:
        d, u = min(fringe, key=lambda x: x[0]); fringe.remove((d, u))
        if u in visited: continue
        visited.add(u)
        for v, w in graph.get_neighbors(u):
            if v in visited: continue
            alt = dist[u] + w
            if alt < dist[v]:
                dist[v] = alt; prev[v] = u
                fringe.append((alt, v))
    return dist, prev

# ---- Prim ----
def prim_heap(graph: Graph, start):
    visited: Set[Any] = {start}; mst: List[Tuple[Any, Any, float]] = []; total = 0.0
    heap: List[Tuple[float, Any, Any]] = []
    for v, w in graph.get_neighbors(start): heapq.heappush(heap, (w, start, v))
    while heap:
        w, u, v = heapq.heappop(heap)
        if v in visited: continue
        visited.add(v); mst.append((u, v, w)); total += w
        for x, wx in graph.get_neighbors(v):
            if x not in visited: heapq.heappush(heap, (wx, v, x))
    return mst, total

def prim_linked_list(graph: Graph, start):
    visited: Set[Any] = {start}; mst: List[Tuple[Any, Any, float]] = []; total = 0.0
    fringe: List[Tuple[float, Any, Any]] = [(w, start, v) for v, w in graph.get_neighbors(start)]
    while fringe:
        w, u, v = min(fringe, key=lambda t: t[0]); fringe.remove((w, u, v))
        if v in visited: continue
        visited.add(v); mst.append((u, v, w)); total += w
        for x, wx in graph.get_neighbors(v):
            if x not in visited: fringe.append((wx, v, x))
    return mst, total
