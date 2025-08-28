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
        sg.add_node(('device', m), type="mosfet")

    # Nets
    for n in ["N1", "N2", "N3", "N4", "N5"]:
        sg.add_node(('net', n), type="net")

    edges = [
        # M1: diode-connected (D=G=N3, S=0, B=0)
        (('net', 'N3'), ('device', 'M1'), {'terminal': 'gate'}),
        (('net', 'N3'), ('device', 'M1'), {'terminal': 'drain'}),
        (('net', 'N5'),  ('device', 'M1'), {'terminal': 'source'}),
        # (('net', 'B1'),  ('device', 'M1'), {'terminal': 'bulk'}),

        # M2: mirror (G=N3, D=N4, S=0, B=0)
        (('net', 'N3'), ('device', 'M2'), {'terminal': 'gate'}),
        (('net', 'N4'), ('device', 'M2'), {'terminal': 'drain'}),
        (('net', 'N5'),  ('device', 'M2'), {'terminal': 'source'}),
        # (('net', 'B2'),  ('device', 'M2'), {'terminal': 'bulk'}),

        # M3: reference cascode, diode-connected (D=G=N1, S=N3, B=N3)
        (('net', 'N1'), ('device', 'M3'), {'terminal': 'gate'}),
        (('net', 'N1'), ('device', 'M3'), {'terminal': 'drain'}),
        (('net', 'N3'), ('device', 'M3'), {'terminal': 'source'}),
        # (('net', 'B3'), ('device', 'M3'), {'terminal': 'bulk'}),

        # M4: output cascode bottom (D=N2, G=N1, S=N4, B=N4)
        (('net', 'N1'), ('device', 'M4'), {'terminal': 'gate'}),
        (('net', 'N2'), ('device', 'M4'), {'terminal': 'drain'}),
        (('net', 'N4'), ('device', 'M4'), {'terminal': 'source'}),
        # (('net', 'B4'), ('device', 'M4'), {'terminal': 'bulk'}),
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
        sg.add_node(('device', m), type="mosfet")

    # Nets
    nets = [
        'N1',   # M1 gate=drain; shared gate for M2
        'N2',   # ground (sources)
        'N3',   # M2 drain (output)
    ]

    for n in nets:
        sg.add_node(('net', n), type="net")


    # Connections (terminals)
    edges = [
        # M1: diode-connected NMOS (D=G=VREF, S=0)
        (('net', 'N1'), ('device', 'M1'), {'terminal': 'gate'}),
        (('net', 'N1'), ('device', 'M1'), {'terminal': 'drain'}),
        (('net', 'N2'),    ('device', 'M1'), {'terminal': 'source'}),
        # (('net', '0'),    ('device', 'M1'), {'terminal': 'bulk'}),

        # M2: mirror NMOS (G=VREF, D=VOUT, S=0)
        (('net', 'N1'), ('device', 'M2'), {'terminal': 'gate'}),
        (('net', 'N3'), ('device', 'M2'), {'terminal': 'drain'}),
        (('net', 'N2'),    ('device', 'M2'), {'terminal': 'source'}),
        # (('net', '0'),    ('device', 'M2'), {'terminal': 'bulk'}),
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
        sg.add_node(('device', m), type="mosfet")

    # Nets
    sg.add_nodes_from([
        ('net', 'VDD'),     # PMOS sources (and bulks in the deck)
        ('net', 'VREF'),    # Diode/tie node (M1 gate=drain) and shared gate
        ('net', 'VOUT'),    # Output drain of M2
        ('net', '0'),       # Ground (present in deck for RLOAD)
    ])

    # Connections (terminals)
    edges = [
        # M1: diode-connected reference PMOS
        (('net', 'VREF'), ('device', 'M1'), {'terminal': 'gate'}),
        (('net', 'VREF'), ('device', 'M1'), {'terminal': 'drain'}),
        (('net', 'VDD'),  ('device', 'M1'), {'terminal': 'source'}),

        # M2: mirror PMOS
        (('net', 'VREF'), ('device', 'M2'), {'terminal': 'gate'}),
        (('net', 'VOUT'), ('device', 'M2'), {'terminal': 'drain'}),
        (('net', 'VDD'),  ('device', 'M2'), {'terminal': 'source'}),
    ]

    for u, v, attrs in edges:
        sg.add_edge(u, v, **attrs)

    return sg
