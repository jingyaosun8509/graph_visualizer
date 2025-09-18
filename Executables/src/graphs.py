from .graph import Graph

def build_graph_1():
    g = Graph()
    g.add_edge('A','B',4); g.add_edge('A','C',2); g.add_edge('B','C',5)
    g.add_edge('B','D',10); g.add_edge('C','D',3); g.add_edge('D','E',1)
    pos = {'A':(-0.6,0.6),'B':(-0.9,-0.1),'C':(-0.1,0.4),'D':(0.5,-0.2),'E':(1.0,-0.7)}
    return g, pos
