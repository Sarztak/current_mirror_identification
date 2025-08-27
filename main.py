from PySpice.Spice.Parser import SpiceParser
import argparse
from rich.traceback import install
from loguru import logger
from collections import defaultdict
import re
import itertools as it
from dataclasses import dataclass
import networkx as nx
import matplotlib.pyplot as plt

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

def test_pyspice():
    parser = SpiceParser("nmos_current_mirror.cir") #parse the netlist
    circuit = parser.build_circuit() # build the circuit
    
    # pattern to extract device, net, and node                 
    pattern = re.compile("Pin (\w+) of (\w+) on node (\w+)") 
    
    # Build a bipartite connectivity graph: nets ↔ elements via terminals
    # a multi-graph to support multiple edges between devices and node
    cktg = nx.MultiGraph() 
    
    for net_name in circuit.node_names:
        cktg.add_node(("net", net_name))

    for element in circuit.elements:
        for pin in element.pins:
            terminal, device, net = re.findall(pattern, str(pin))[0]
            cktg.add_node(("device", device))
            cktg.add_edge(("device", device), ("net", net), terminal=terminal)
    
    # for m1, param in mos.items():
    #     if param.drain == param.gate: # diode connected mos
    #         gate_node = param.gate # get the node connected to gate 
    #         for node in node_conn[gate_node]: # check for a connected mos
    #             if mirror_mos:=re.findall("(\w+).gate", node): # check for mirror mos gate
    #                 m2 = mirror_mos[0]
    #                 if m2 != m1:
    #                     l1 = param.l
    #                     l2 = mos[m2].l
    #                     if round(abs(l1 - l2) / min(l1, l2), 2) < 0.001:
    #                         logger.info(f"Current Mirror: {m1} diode, {m2} mirror") 

    breakpoint()    
    


            
def main():
    ...

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("lib")
    args = parser.parse_args()
    match args.lib:
        case "pyspice":
            test_pyspice()
        case _:
            print("Provide among [pyspice]")
