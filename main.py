from PySpice.Spice.Parser import SpiceParser
import argparse
from rich.traceback import install
from loguru import logger
from collections import defaultdict
import re
from dataclasses import dataclass
install()
logger.add("parser.log")

@dataclass
class MOSFET:
    name: str
    w: str
    l: str 
    model: str
    drain: str = None
    gate: str = None
    bulk: str = None
    source: str = None
    
    def __post_init__(self):
        self.clean()

    def clean(self):
        pattern = re.compile("\d+")
        self.w = int(re.findall(pattern, self.w)[0])
        self.l = int(re.findall(pattern, self.l)[0])
    


def test_pyspice():
    parser = SpiceParser("nmos_cascode.cir")
    circuit = parser.build_circuit()
    node_names = circuit.node_names
    mos = defaultdict(MOSFET)
    node_conn = defaultdict(list)
    pattern = re.compile("Pin (\w+) of (\w+) on node (\w+)")
    for element in circuit.elements:
        if hasattr(element, "model") and element.model in ["NMOS_MODEL", "PMOS_MODEL"]:
            mos[element.name] = MOSFET(
                name=element.name,
                model=element.model,
                w=element.w,
                l=element.l
            )

        for pin in element.pins:
            terminal, component, node = re.findall(pattern, str(pin))[0]
            element_terminal = f"{component}.{terminal}"
            node_conn[node].append(element_terminal)

            match terminal:
                case "drain":
                    mos[element.name].drain = node
                case "gate":
                    mos[element.name].gate = node
                case "bulk":
                    mos[element.name].bulk = node
                case "source":
                    mos[element.name].source = node
                case _:
                    pass

    
    for m1, param in mos.items():
        if param.drain == param.gate: # diode connected mos
            gate_node = param.gate # get the node connected to gate 
            for node in node_conn[gate_node]: # check for a connected mos
                if mirror_mos:=re.findall("(\w+).gate", node): # check for mirror mos gate
                    m2 = mirror_mos[0]
                    if m2 != m1: # same mos
                        l1 = param.l
                        l2 = mos[m2].l
                        if round(abs(l1 - l2) / min(l1, l2), 2) < 0.001:
                            logger.info(f"Current Mirror: {m1} diode, {m2} mirror") 

    # breakpoint()    
    


            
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
