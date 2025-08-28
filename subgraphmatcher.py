from networkx.algorithms.isomorphism import MultiGraphMatcher
from main import netlist_to_multigraph
from mirror_subgraph import *
from collections import Counter

class SubsetMultiGraphMatcher(MultiGraphMatcher):
    def semantic_feasibility(self, G_node, H_node):
        """Override to allow H to have subset of G's edges"""
        # For each neighbor in template H
        for H_neighbor in self.G2[H_node]:
            # Find corresponding neighbor in main graph G
            if H_neighbor in self.core_2:
                G_neighbor = self.core_2[H_neighbor]
                
                # Get all edges between nodes in both graphs
                H_edges = self.G2[H_node][H_neighbor]  # Dict of {key: edge_data}
                G_edges = self.G1[G_node][G_neighbor]  # Dict of {key: edge_data}
                
                # Template edges must be subset of main graph edges
                for h_key, h_edge_data in H_edges.items():
                    found_match = False
                    for g_key, g_edge_data in G_edges.items():
                        if self.edge_match is None or self.edge_match(g_edge_data, h_edge_data):
                            found_match = True
                            break
                    
                    if not found_match:
                        return False
        
        return True

class BulkIgnoringMultiGraphMatcher(MultiGraphMatcher):
    def _degree_filter(self, G_node, H_node):
        """Override degree checking to ignore bulk terminals"""
        
        # Count non-bulk edges for G_node
        G_degree = 0
        for neighbor in self.G1[G_node]:
            for edge_data in self.G1[G_node][neighbor].values():
                if edge_data.get('terminal') != 'bulk':
                    G_degree += 1
        
        # Count all edges for H_node (template has no bulk)
        H_degree = sum(len(edges) for edges in self.G2[H_node].values())
        
        # Template degree must be <= filtered main graph degree
        return H_degree <= G_degree
    
    def feasibility(self, G_node, H_node):
        """Override feasibility to use filtered degree check"""
        if not self._degree_filter(G_node, H_node):
            return False
        return super().feasibility(G_node, H_node)

def node_match(n1, n2):
    print(n1, n2)
    breakpoint()
    return n1.get("type") == n2.get("type")

def edge_match(e1, e2):
    c1 = Counter(d.get('terminal') for d in e1.values())
    c2 = Counter(d.get('terminal') for d in e2.values())

    # Remove the bulk since it is not important in topology matching
    c1.pop("bulk", None) 
    c2.pop("bulk", None)
    
    # print(c1, c2)
    # breakpoint()
    return  c1 == c2


if __name__ == "__main__":
    graph = netlist_to_multigraph("nmos_current_mirror.cir")
    subgraph = nmos_current_mirror_subgraph()
    breakpoint()
    matcher = SubsetMultiGraphMatcher(
        graph, 
        subgraph,
        node_match=node_match,
        edge_match=edge_match,
    )

    for match in matcher.subgraph_isomorphisms_iter():
        print(match)