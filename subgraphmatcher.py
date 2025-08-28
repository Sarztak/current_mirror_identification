from networkx.algorithms.isomorphism import MultiGraphMatcher
from main import netlist_to_multigraph
from mirror_subgraph import *
from collections import Counter


def node_match(n1, n2):
    return n1.get("type") == n2.get("type")

def edge_match(e1, e2):
    c1 = Counter(d.get('terminal') for d in e1.values())
    c2 = Counter(d.get('terminal') for d in e2.values())
    return  c1 == c2

def remove_bulk(G: nx.MultiGraph) -> nx.MultiGraph:
    H = G.copy()
    bulk_edges = [(u, v, k) for u, v, k, d in G.edges(keys=True, data=True) if d.get("terminal") == "bulk"]
    H.remove_edges_from(bulk_edges)
    return H

if __name__ == "__main__":
    graph = netlist_to_multigraph("nmos_cascode.cir")
    graph_bulk_removed = remove_bulk(graph)
    subgraph = cascode_nmos_mirror_subgraph()
    matcher = MultiGraphMatcher(
        graph_bulk_removed, 
        subgraph,
        node_match=node_match,
        edge_match=edge_match,
    )

    for match in matcher.subgraph_isomorphisms_iter():
        print(match)