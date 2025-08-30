from networkx.algorithms.isomorphism import MultiGraphMatcher
from PySpice.Spice.Parser import SpiceParser
from itertools import combinations
from collections import Counter
from mirror_subgraph import *
import matplotlib.pyplot as plt
from dataclasses import dataclass
from rich.traceback import install
from loguru import logger
import itertools as it
from pprint import pp
import networkx as nx
import argparse
import re

@dataclass
class MOSFET:
    name: str
    L: float
    W: float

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
    mos_type = ["NMOS", "PMOS"] # type of MOS Models, hardcode to match the netlist
    
    # pattern to extract device, net, and node                 
    pin_pattern = re.compile("Pin (\w+) of (\w+) on node (\w+)") 
    
    # Build a bipartite connectivity graph: nets ↔ elements via terminals
    # a multi-graph to support multiple edges between devices and node
    cktg = nx.MultiGraph() 
    
    for net_name in circuit.node_names:
        cktg.add_node(("net", net_name), node_type="net")

    def set_mag_scale(m, s):
        if type(m) == str:
            m = float(m)
        match s:
            case "m":
                s = 1e-3
            case "u":
                s = 1e-6
            case "n":
                n = 1e-9
            case _:
                msg = f"Incorrect scale {s} provided in MOSFET dimensions"
                logger.exception(msg)
                raise Exception(msg)
        
        try:
            m = int(m)
        except Exception as e:
            logger.exception(e)
        
        return m * s
            
    for element in circuit.elements:
        
        for pin in element.pins:
            terminal, device, net = re.findall(pin_pattern, str(pin))[0]
            if getattr(element, "model", None) in mos_type:
                if (L:=getattr(element, "l", None)) and \
                (W:=getattr(element, "w", None)):
                    try:
                        # For eg. 1u -> magnitude & scale
                        # output [('1', 'u')] 
                        mag_scale_pattern = re.compile("([.\d]+)(\w)") 
                        l_mag, l_scale = re.findall(mag_scale_pattern, L)[0] 
                        w_mag, w_scale = re.findall(mag_scale_pattern, W)[0]
                        L = set_mag_scale(l_mag, l_scale)
                        W = set_mag_scale(w_mag, w_scale)
                    except Exception as e:
                        logger.exception(e)

                attr = dict(node_type="mosfet", L=L, W=W, model=element.model, name=device)
            else:
                attr = dict(node_type="device")
            cktg.add_node(("device", device), **attr)
            cktg.add_edge(("device", device), ("net", net), terminal=terminal)    
    
    return cktg


def remove_bulk(G: nx.MultiGraph) -> nx.MultiGraph:
    H = G.copy()
    bulk_edges = [(u, v, k) for u, v, k, d in G.edges(keys=True, data=True) if d.get("terminal") == "bulk"]
    H.remove_edges_from(bulk_edges)
    return H


def check_len_match(L1, L2, len_mismatch_tol=1e-4):
    """length mismatch for MOSFET"""
    return L1 > 0 and L2 > 0 and \
                (abs(L1 - L2) / min(L1, L2)) < len_mismatch_tol

def match_subgraph(graph, subgraph, no_bulk=True, print_node_match=False):
    if no_bulk:
        graph = remove_bulk(graph)
        subgraph = remove_bulk(subgraph)
    
    # breakpoint() 

    def node_match(n1, n2):
        """match node type""" 
        match = n1.get("node_type") == n2.get("node_type")
        if match:
            print(f'Matched: {n1.get("name")}, {n2.get("name")}')
            # breakpoint()
        return match
        
    def edge_match(e1, e2):
        c1 = Counter(d.get('terminal') for d in e1.values())
        c2 = Counter(d.get('terminal') for d in e2.values())
        print(c1, c2)
        return  c1 == c2
    
    matcher = MultiGraphMatcher(
        graph,
        subgraph,
        node_match=node_match,
        edge_match=edge_match
    )
    
    matched_subckt_nodes = []
    for match in matcher.subgraph_isomorphisms_iter():
        breakpoint()
        if print_node_match:
            print(match)
        G_nodes = list(match.keys())
        G_mos_nodes = []
        for n_label, n_attr in graph.nodes(data=True):
            if n_label in G_nodes and n_attr.get("node_type") == "mosfet":
                
                # store mos data in a dataclass
                mos = MOSFET(
                    name=n_label[1], 
                    L=n_attr.get("L"), 
                    W=n_attr.get("W")
                )

                G_mos_nodes.append(mos) # all the MOS part of the matched subgraph

        # check for length mismatch in each pair
        if all(check_len_match(m1.L, m2.L) for m1, m2 in combinations(G_mos_nodes, 2)):
            matched_subckt_nodes.append(G_mos_nodes)

    return matched_subckt_nodes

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
        case "nmos_cascode_a":
            subgraph = cascode_variant_a_subgraph()
        case "nmos_cascode_lv":
            subgraph = cascode_lv_subgraph()
        case _:
            subgraph = None
            print("Please provide type of current mirror")

    if subgraph:
        matched_subckt_nodes = (match_subgraph(graph, subgraph, print_node_match=True))
        # pp(matched_subckt_nodes)

        