import os, math, random
from typing import Any, Dict, List, Tuple, Set
import imageio
import matplotlib.pyplot as plt
from .graph import Graph

def ensure_dir(path: str): os.makedirs(path, exist_ok=True)

def circle_positions(graph: Graph, seed: int = 42) -> Dict[Any, Tuple[float, float]]:
    random.seed(seed); nodes = sorted(graph.get_nodes(), key=lambda x: str(x))
    n = len(nodes); R = 1.0; pos = {}
    for i, node in enumerate(nodes):
        ang = 2*math.pi*i/max(n,1); pos[node]=(R*math.cos(ang), R*math.sin(ang))
    return pos

def draw_graph_frame(graph: Graph, pos, visited: Set[Any], hi_edges: List[Tuple[Any, Any]],
                     show_w: bool, title: str, out_path: str):
    plt.figure(figsize=(6,6))
    seen=set()
    for u in graph.adj:
        for v,w in graph.get_neighbors(u):
            a,b=sorted([str(u),str(v)])
            if (a,b) in seen: continue
            seen.add((a,b))
            x=[pos[u][0],pos[v][0]]; y=[pos[u][1],pos[v][1]]
            hl=(u,v) in hi_edges or (v,u) in hi_edges
            plt.plot(x,y,linewidth=3.0 if hl else 1.5,color='red' if hl else 'gray',zorder=1)
            if show_w:
                mx,my=(x[0]+x[1])/2,(y[0]+y[1])/2
                plt.text(mx,my,f"{w}",fontsize=9,ha='center',va='center',zorder=3,
                         bbox=dict(boxstyle="round,pad=0.2",fc="white",ec="none",alpha=0.6))
    for node,(px,py) in pos.items():
        fc='lightgreen' if node in visited else 'lightblue'
        plt.scatter([px],[py],s=300,facecolor=fc,edgecolor='black',zorder=2)
        plt.text(px,py,str(node),fontsize=11,ha='center',va='center',zorder=3)
    plt.title(title); plt.axis('off'); plt.tight_layout(); plt.savefig(out_path,dpi=120); plt.close()

def animate_prim(graph: Graph, start, positions, out_dir: str, use_heap: bool=True):
    ensure_dir(out_dir); frames=[]; visited={start}; hi=[]; step=0
    p=os.path.join(out_dir,f"frame_{step:03d}.png")
    draw_graph_frame(graph,positions,visited,hi,True,f"Prim ({'heap' if use_heap else 'list'}) - Step {step}",p); frames.append(p)

    if use_heap:
        import heapq; heap=[]
        for v,w in graph.get_neighbors(start): heapq.heappush(heap,(w,start,v))
        while heap:
            w,u,v=heapq.heappop(heap)
            if v in visited: continue
            visited.add(v); hi.append((u,v)); step+=1
            p=os.path.join(out_dir,f"frame_{step:03d}.png")
            draw_graph_frame(graph,positions,visited,hi,True,f"Prim (heap) - Step {step}",p); frames.append(p)
            for x,wx in graph.get_neighbors(v):
                if x not in visited: heapq.heappush(heap,(wx,v,x))
    else:
        fringe=[(w,start,v) for v,w in graph.get_neighbors(start)]
        while fringe:
            w,u,v=min(fringe,key=lambda t:t[0]); fringe.remove((w,u,v))
            if v in visited: continue
            visited.add(v); hi.append((u,v)); step+=1
            p=os.path.join(out_dir,f"frame_{step:03d}.png")
            draw_graph_frame(graph,positions,visited,hi,True,f"Prim (list) - Step {step}",p); frames.append(p)
            for x,wx in graph.get_neighbors(v):
                if x not in visited: fringe.append((wx,v,x))

    gif=os.path.join(out_dir,f"prim_{'heap' if use_heap else 'list'}.gif")
    imgs=[imageio.imread(p) for p in frames]; imageio.mimsave(gif,imgs,duration=0.9); return gif

def animate_dijkstra(graph: Graph, start, positions, out_dir: str, use_heap: bool=True):
    ensure_dir(out_dir); frames=[]
    nodes=graph.get_nodes(); dist={n:float('inf') for n in nodes}; prev={n:None for n in nodes}
    visited:set=set(); dist[start]=0.0
    def spt_edges(): return [(u,v) for v,u in prev.items() if u is not None]

    step=0; p=os.path.join(out_dir,f"frame_{step:03d}.png")
    draw_graph_frame(graph,positions,visited,spt_edges(),True,f"Dijkstra ({'heap' if use_heap else 'list'}) - Step {step}",p); frames.append(p)

    if use_heap:
        import heapq; heap=[(0.0,start)]
        while heap:
            d,u=heapq.heappop(heap)
            if u in visited: continue
            visited.add(u); step+=1
            p=os.path.join(out_dir,f"frame_{step:03d}.png")
            draw_graph_frame(graph,positions,visited,spt_edges(),True,f"Dijkstra (heap) - Step {step}",p); frames.append(p)
            for v,w in graph.get_neighbors(u):
                if v in visited: continue
                alt=d+w
                if alt<dist[v]: dist[v]=alt; prev[v]=u; heapq.heappush(heap,(alt,v))
    else:
        fringe=[(0.0,start)]
        while fringe:
            d,u=min(fringe,key=lambda x:x[0]); fringe.remove((d,u))
            if u in visited: continue
            visited.add(u); step+=1
            p=os.path.join(out_dir,f"frame_{step:03d}.png")
            draw_graph_frame(graph,positions,visited,spt_edges(),True,f"Dijkstra (list) - Step {step}",p); frames.append(p)
            for v,w in graph.get_neighbors(u):
                if v in visited: continue
                alt=dist[u]+w
                if alt<dist[v]: dist[v]=alt; prev[v]=u; fringe.append((alt,v))

    gif=os.path.join(out_dir,f"dijkstra_{'heap' if use_heap else 'list'}.gif")
    imgs=[imageio.imread(p) for p in frames]; imageio.mimsave(gif,imgs,duration=0.9); return gif
