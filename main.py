from PySpice.Spice.Parser import SpiceParser
import argparse
from rich.traceback import install
from loguru import logger
from collections import defaultdict, Counter
import re
import itertools as it
from dataclasses import dataclass
import networkx as nx
from networkx.algorithms.isomorphism import MultiGraphMatcher
import matplotlib.pyplot as plt
from mirror_subgraph import *
# from subgraphmatcher import SubsetMultiGraphMatcher

install()
logger.add("parser.log")

def plot_graph(G):

    # connection style to draw edges with separation
    connectionstyle = [f"arc3,rad={r}" for r in it.accumulate([0.15] * 4)]
    pos = nx.spring_layout(G)  # positions for all nodes
    edge_labels = nx.get_edge_attributes(G, "terminal") # edge name is terminal 
    
    # draw graph
    nx.draw(
        G, pos, 
        with_labels=True, 
        node_color='lightblue', 
        node_size=1000, 
        font_size=15, 
        font_color='black', 
        edge_color='gray', 
        connectionstyle=connectionstyle
    )
    
    # add edge labels
    nx.draw_networkx_edge_labels(
        G, pos, 
        edge_labels=edge_labels, 
        connectionstyle=connectionstyle
    )
    
    plt.show()




def netlist_to_multigraph(netlist):
    parser = SpiceParser(netlist) #parse the netlist
    circuit = parser.build_circuit() # build the circuit    
    mos_type = ["NMOS_MODEL", "PMOS_MODEL"] # type of MOS Models, hardcode to match the netlist
    
    # pattern to extract device, net, and node                 
    pattern = re.compile("Pin (\w+) of (\w+) on node (\w+)") 
    
    # Build a bipartite connectivity graph: nets ↔ elements via terminals
    # a multi-graph to support multiple edges between devices and node
    cktg = nx.MultiGraph() 
    
    for net_name in circuit.node_names:
        cktg.add_node(("net", net_name), type="net")

    for element in circuit.elements:
        
        for pin in element.pins:
            terminal, device, net = re.findall(pattern, str(pin))[0]
            
            node_type = "mosfet" if getattr(element, "model", None) \
                                            in mos_type else "device"
            cktg.add_node(("device", device), type=node_type)
            cktg.add_edge(("device", device), ("net", net), terminal=terminal)    
    
    return cktg

def remove_bulk(G: nx.MultiGraph) -> nx.MultiGraph:
    H = G.copy()
    bulk_edges = [(u, v, k) for u, v, k, d in G.edges(keys=True, data=True) if d.get("terminal") == "bulk"]
    H.remove_edges_from(bulk_edges)
    return H


def remove_bulk(G: nx.MultiGraph) -> nx.MultiGraph:
    H = G.copy()
    bulk_edges = [(u, v, k) for u, v, k, d in G.edges(keys=True, data=True) if d.get("terminal") == "bulk"]
    H.remove_edges_from(bulk_edges)
    return H

def match_subgraph(graph, subgraph, no_bulk=True):

    if no_bulk:
        graph = remove_bulk(graph)
        subgraph = remove_bulk(subgraph)

    # match node type
    def node_match(n1, n2):
        return n1.get("type") == n2.get("type")
    
    def edge_match(e1, e2):
        c1 = Counter(d.get('terminal') for d in e1.values())
        c2 = Counter(d.get('terminal') for d in e2.values())
        return  c1 == c2
    
    matcher = MultiGraphMatcher(
        graph,
        subgraph,
        node_match=node_match,
        edge_match=edge_match
    )
    
    for match in matcher.subgraph_isomorphisms_iter():
        print(match)

def main():
    ...

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("netlist")
    parser.add_argument("mirror_type")
    args = parser.parse_args()
    graph = netlist_to_multigraph(args.netlist)
    
    match args.mirror_type:
        case "nmos_current_mirror":
            subgraph = nmos_current_mirror_subgraph()
        case "pmos_current_mirror":
            subgraph = pmos_current_mirror_subgraph()
        case "nmos_cascode":
            subgraph = cascode_nmos_mirror_subgraph()
        case _:
            subgraph = None
            print("Please provide type of current mirror")

    if subgraph:
        match_subgraph(graph, subgraph)
            

        