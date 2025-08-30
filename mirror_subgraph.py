import networkx as nx


def cascode_nmos_mirror_subgraph():
    """
    Subgraph template for the cascode NMOS mirror described by:

      M1 N3 N3 0  0  (ref, diode-connected)
      M2 N4 N3 0  0  (mirror)
      M3 N1 N1 N3 N3 (ref cascode, diode-connected; source/bulk at N3)
      M4 N2 N1 N4 N4 (output cascode bottom; source/bulk at N4)

    Nets: N1 (cascode bias), N3 (ref node), N4 (mirror node), N2 (output), 0 (gnd)
    """
    sg = nx.MultiGraph()

    # Devices
    for m in ["M1", "M2", "M3", "M4"]:
        sg.add_node(('device', m), node_type="mosfet", name=m)

    # Nets
    for n in ["N1", "N2", "N3", "N4", "N5"]:
        sg.add_node(('net', n), node_type="net")

    edges = [
        # M1: diode-connected
        (('net', 'N3'), ('device', 'M1'), {'terminal': 'gate'}),
        (('net', 'N3'), ('device', 'M1'), {'terminal': 'drain'}),
        (('net', 'N5'),  ('device', 'M1'), {'terminal': 'source'}),

        # M2: mirror
        (('net', 'N3'), ('device', 'M2'), {'terminal': 'gate'}),
        (('net', 'N4'), ('device', 'M2'), {'terminal': 'drain'}),
        (('net', 'N5'),  ('device', 'M2'), {'terminal': 'source'}),

        # M3: reference cascode, diode-connected
        (('net', 'N1'), ('device', 'M3'), {'terminal': 'gate'}),
        (('net', 'N1'), ('device', 'M3'), {'terminal': 'drain'}),
        (('net', 'N3'), ('device', 'M3'), {'terminal': 'source'}),


        # M4: output cascode bottom
        (('net', 'N1'), ('device', 'M4'), {'terminal': 'gate'}),
        (('net', 'N2'), ('device', 'M4'), {'terminal': 'drain'}),
        (('net', 'N4'), ('device', 'M4'), {'terminal': 'source'}),

    ]

    for u, v, attrs in edges:
        sg.add_edge(u, v, **attrs)

    return sg



def nmos_current_mirror_subgraph():
    """
    Pattern for a basic 1:1 NMOS current mirror matching the given netlist:
      M1 VREF VREF 0 0   (diode-connected reference)
      M2 VOUT VREF 0 0   (mirror)
    Nets used: VREF, VOUT, 0 (VDD may exist for load but isn’t essential to the motif)
    """
    sg = nx.MultiGraph()

    # Devices
    devices = ["M1", "M2"] 
    for m in devices:
        sg.add_node(('device', m), node_type="mosfet", name=m)

    # Nets
    nets = [
        'N1',   # M1 gate=drain; shared gate for M2
        'N2',   # ground (sources)
        'N3',   # M2 drain (output)
    ]

    for n in nets:
        sg.add_node(('net', n), node_type="net")


    # Connections (terminals)
    edges = [
        # M1: diode-connected NMOS
        (('net', 'N1'), ('device', 'M1'), {'terminal': 'gate'}),
        (('net', 'N1'), ('device', 'M1'), {'terminal': 'drain'}),
        (('net', 'N2'),    ('device', 'M1'), {'terminal': 'source'}),

        # M2: mirror NMOS
        (('net', 'N1'), ('device', 'M2'), {'terminal': 'gate'}),
        (('net', 'N3'), ('device', 'M2'), {'terminal': 'drain'}),
        (('net', 'N2'),    ('device', 'M2'), {'terminal': 'source'}),
    ]

    for u, v, attrs in edges:
        sg.add_edge(u, v, **attrs)

    return sg


def pmos_current_mirror_subgraph():
    """Pattern for a basic 1:1 PMOS current mirror (M1 diode-connected, M2 mirrors).
       Nets from the given deck: VDD, VREF, VOUT, 0.
    """
    sg = nx.MultiGraph()

    # Devices
    for m in ["M1", "M2"]:
        sg.add_node(('device', m), node_type="mosfet", name=m)

    # Nets
    nets = [
        'N1',   # M1 gate=drain; shared gate for M2
        'N2',   # VDD (sources)
        'N3',   # M2 drain (output)
    ]

    for n in nets:
        sg.add_node(('net', n), node_type="net")
        
   # Connections (terminals)
    edges = [
        # M1: diode-connected NMOS
        (('net', 'N1'), ('device', 'M1'), {'terminal': 'gate'}),
        (('net', 'N1'), ('device', 'M1'), {'terminal': 'drain'}),
        (('net', 'N2'),    ('device', 'M1'), {'terminal': 'source'}),

        # M2: mirror NMOS
        (('net', 'N1'), ('device', 'M2'), {'terminal': 'gate'}),
        (('net', 'N3'), ('device', 'M2'), {'terminal': 'drain'}),
        (('net', 'N2'),    ('device', 'M2'), {'terminal': 'source'}),
    ]

    for u, v, attrs in edges:
        sg.add_edge(u, v, **attrs)

    return sg


# Helper
def _add(sg, net, dev, term):
    sg.add_edge(('net', net), ('device', dev), terminal=term)


def cascode_variant_a_subgraph():
    """
      M1: D=G=N1, S=N6
      M2: G=N1, D=N4, S=N6
      M3: G=N3, D=N2, S=N4
      M4: D=G=N3, S=N5
      M5: G=N3, D=N5, S=N6
      Nets: N1,N2,N3,N4,N5,N6
    """
    sg = nx.MultiGraph()
    for m in ['M1','M2','M3','M4','M5']:
        sg.add_node(('device', m), node_type='mosfet')
    for n in ['N1','N2','N3','N4','N5','N6']:
        sg.add_node(('net', n), node_type='net')

    # M1
    _add(sg,'N1','M1','gate'); _add(sg,'N1','M1','drain'); _add(sg,'N6','M1','source')
    # M2
    _add(sg,'N1','M2','gate'); _add(sg,'N4','M2','drain'); _add(sg,'N6','M2','source')
    # M3 (left cascode)
    _add(sg,'N3','M3','gate'); _add(sg,'N2','M3','drain'); _add(sg,'N4','M3','source')
    # M4 (right cascode bias, diode)
    _add(sg,'N3','M4','gate'); _add(sg,'N3','M4','drain'); _add(sg,'N5','M4','source')
    # M5 (right cascode)
    _add(sg,'N3','M5','gate'); _add(sg,'N5','M5','drain'); _add(sg,'N6','M5','source')
    return sg

# 2) Variant-B cascode mirror
def cascode_variant_b_subgraph():
    """
      M1: D=G=N1, S=N5
      M2: G=N1, D=N4, S=N5
      M3 : G=N3, D=N2, S=N4 (diode on right-top with loop to N3)
      M4: D=G=N3, S=N5
      Nets: N1,N2,N3,N4,N5
    """
    sg = nx.MultiGraph()
    for m in ['M1','M2','M3','M4']:
        sg.add_node(('device', m), node_type='mosfet')
    for n in ['N1','N2','N3','N4','N5']:
        sg.add_node(('net', n), node_type='net')

    _add(sg,'N1','M1','gate'); _add(sg,'N1','M1','drain'); _add(sg,'N5','M1','source')
    _add(sg,'N1','M2','gate'); _add(sg,'N4','M2','drain'); _add(sg,'N5','M2','source')
    _add(sg,'N3','M3','gate'); _add(sg,'N2','M3','drain'); _add(sg,'N4','M3','source')
    _add(sg,'N3','M4','gate'); _add(sg,'N3','M4','drain'); _add(sg,'N5','M4','source')
    return sg

# 3) Triple-output cascode mirror
def cascode_triple_output_subgraph():
    """
      Left  : M1 ref (G=N1, D=N4, S=N7) with cascode M4 (G=N3, G=N1, S=N4)
      Middle: M2 (G=N1, D=N5, S=N7) with cascode M3 (G=N3, D=N2, S=N5)
      Right : M6 (G=N3, D=N6, S=N7) with cascode M5 (D=G=N3, S=N6)
      Nets: N1,N2,N3,N4,N5,N6,N7
    """
    sg = nx.MultiGraph()
    for m in ['M1','M2','M3','M4','M5','M6']:
        sg.add_node(('device', m), node_type='mosfet')
    for n in ['N1','N2','N3','N4','N5','N6','N7']:
        sg.add_node(('net', n), node_type='net')

    # Left branch
    _add(sg,'N1','M1','gate'); _add(sg,'N4','M1','drain'); _add(sg,'N7','M1','source')
    _add(sg,'N3','M4','gate'); _add(sg,'N1','M4','drain'); _add(sg,'N4','M4','source')

    # Middle branch
    _add(sg,'N1','M2','gate'); _add(sg,'N5','M2','drain'); _add(sg,'N7','M2','source')
    _add(sg,'N3','M3','gate'); _add(sg,'N2','M3','drain'); _add(sg,'N5','M3','source')

    # Right branch
    _add(sg,'N3','M6','gate'); _add(sg,'N6','M6','drain'); _add(sg,'N7','M6','source')
    _add(sg,'N3','M5','gate'); _add(sg,'N3','M5','drain'); _add(sg,'N6','M5','source')
    return sg

# 4) Wide-body cascode mirror
def cascode_wide_body_subgraph():
    """
      M1: G=N5, D=N3, S=N6 (left reference)
      M2: G=N5, D=N4, S=N6 (right mirror)
      M3: D=G=N1, S=N3 (left cascode diode)
      M4: G=N1, D=N2, S=N4 (right cascode; top gate bias N2)
      Nets: N1,N2,N3,N4,N5,N6
    """
    sg = nx.MultiGraph()
    for m in ['M1','M2','M3','M4']:
        sg.add_node(('device', m), node_type='mosfet')
    for n in ['N1','N2','N3','N4','N5','N6']:
        sg.add_node(('net', n), node_type='net')

    _add(sg,'N5','M1','gate'); _add(sg,'N3','M1','drain'); _add(sg,'N6','M1','source')
    _add(sg,'N1','M3','gate'); _add(sg,'N1','M3','drain'); _add(sg,'N3','M3','source')
    _add(sg,'N5','M2','gate'); _add(sg,'N4','M2','drain'); _add(sg,'N6','M2','source')
    _add(sg,'N1','M4','gate'); _add(sg,'N2','M4','drain'); _add(sg,'N4','M4','source')
    return sg

# 5) Wilson-type NMOS mirror
def wilson_nmos_mirror_subgraph():
    """
      M1: D=G=N1, S=N5
      M2: G=N1, D=N4, S=N5
      M3: D=N3 (tied to N1 via bar), G=N2, S=N5   <-- feedback device
      Nets: N1,N2,N3,N4,N5
    """
    sg = nx.MultiGraph()
    for m in ['M1','M2','M3']:
        sg.add_node(('device', m), node_type='mosfet')
    for n in ['N1','N2','N3','N4','N5']:
        sg.add_node(('net', n), node_type='net')

    _add(sg,'N1','M1','gate'); _add(sg,'N1','M1','drain'); _add(sg,'N5','M1','source')
    _add(sg,'N3','M2','gate'); _add(sg,'N4','M2','drain'); _add(sg,'N5','M2','source')
    _add(sg,'N2','M3','gate'); _add(sg,'N3','M3','drain'); _add(sg,'N1','M3','source')
    return sg

def cascode_lv_subgraph():
    """
    Subgraph template for the cascode NMOS mirror (from schematic):

      M1: D=G=N3, S=N5
      M2: G=N3, D=N4, S=N5
      M3: D=N1, G=N1, S=N3   (cascode left)
      M4: D=N2, G=N1, S=N4   (cascode right)

    Nets: N1 (bias), N2 (output), N3 (ref), N4 (mirror node), N5 (common source)
    """
    sg = nx.MultiGraph()

    # Devices
    for m in ["M1", "M2", "M3", "M4"]:
        sg.add_node(("device", m), node_type="mosfet", name=m)

    # Nets
    for n in ["N1", "N2", "N3", "N4", "N5"]:
        sg.add_node(("net", n), node_type="net")

    _add(sg, 'N3', 'M1', 'drain')
    _add(sg, 'N1', 'M1', 'gate')
    _add(sg, 'N5', 'M1', 'source')

    # M2: mirror branch
    _add(sg, 'N4', 'M2', 'drain')
    _add(sg, 'N1', 'M2', 'gate')
    _add(sg, 'N5', 'M2', 'source')

    # M3: cascode above M1
    _add(sg, 'N1', 'M3', 'drain')
    _add(sg, 'N1', 'M3', 'gate')
    _add(sg, 'N3', 'M3', 'source')

    # M4: cascode above M2
    _add(sg, 'N2', 'M4', 'drain')
    _add(sg, 'N1', 'M4', 'gate')
    _add(sg, 'N4', 'M4', 'source')

    return sg