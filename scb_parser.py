"""SCB project, prototype 1: basic SPICE netlist -> logical connectivity.

This is a teaching / research prototype. JP labels are EXAMPLES ONLY:
there is no board placement, reachability check, or hardware control.

Run:
    python scb_parser.py
    python scb_parser.py examples/06_rlc_lowpass.cir
    python scb_parser.py path/to/your_netlist.cir
"""

import argparse
import json
from pathlib import Path

# These are simple, two-terminal SPICE devices. Other device types are skipped.
SUPPORTED = {
    "R": "resistor",
    "C": "capacitor",
    "L": "inductor",
    "V": "voltage_source",
    "I": "current_source",
    "D": "diode",
}
MAX_DEMO_JPS = 16


def show_node(node):
    """SPICE uses the exact node name '0' for circuit ground."""
    return "GND" if node == "0" else node


def parse_netlist(text):
    """Return simple components, their nodes, connections, and warnings."""
    components = []
    connections = {}  # e.g. {'N2': [{'component':'R1','terminal':2}, ...]}
    warnings = []
    seen = set()
    in_subcircuit = False

    for line_num, original in enumerate(text.splitlines(), start=1):
        line = original.split(";", 1)[0].strip()
        if not line or line.startswith(("*", "#")):
            continue

        words = line.split()
        keyword = words[0].upper()

        # Ignore definition blocks rather than confusing their internal wires
        # with the top-level circuit's wires.
        if keyword == ".SUBCKT":
            in_subcircuit = True
            warnings.append(f"Line {line_num}: .SUBCKT definition skipped")
            continue
        if keyword == ".ENDS":
            in_subcircuit = False
            continue
        if in_subcircuit:
            continue

        # LTspice simulation commands such as .op, .tran, and .end.
        if line.startswith("."):
            continue
        if line.startswith("+"):
            warnings.append(f"Line {line_num}: continuation line not supported")
            continue

        name = words[0]
        part_type = name[0].upper()
        if part_type not in SUPPORTED:
            warnings.append(
                f"Line {line_num}: unsupported element {name!r} skipped "
                "(e.g. ICs, transistors and SCB XX annotations need a later parser)"
            )
            continue
        if len(words) < 4:
            warnings.append(f"Line {line_num}: incomplete element {name!r} skipped")
            continue
        if name.upper() in seen:
            warnings.append(f"Line {line_num}: duplicate element name {name!r} skipped")
            continue
        seen.add(name.upper())

        n1, n2 = words[1], words[2]
        component = {
            "name": name,
            "type": SUPPORTED[part_type],
            "node1": n1,
            "node2": n2,
            "value_or_model": " ".join(words[3:]),
        }
        components.append(component)

        # Every component creates an endpoint at each of its two nodes.
        for terminal, node in ((1, n1), (2, n2)):
            connections.setdefault(node, []).append(
                {"component": name, "terminal": terminal}
            )

    nodes = list(connections)  # first-encounter order (makes demo reproducible)
    if len(nodes) > MAX_DEMO_JPS:
        mapping = {}
        warnings.append(
            f"Found {len(nodes)} nodes; demo mapper handles up to "
            f"{MAX_DEMO_JPS}. No JP proposal generated."
        )
    else:
        mapping = {node: f"JP{i}" for i, node in enumerate(nodes, 1)}

    return {
        "components": components,
        "nodes": nodes,
        "connections_by_node": connections,
        "proposed_jp_mapping": mapping,
        "warnings": warnings,
        "important_note": (
            "JP labels are unvalidated placeholders, NOT switch commands. "
            "Real SCB routing must check board columns, jumper reachability, "
            "cross-board links, and ground/power rails."
        ),
    }


def print_summary(result):
    print("COMPONENTS")
    for part in result["components"]:
        print(
            f"  {part['name']}: {show_node(part['node1'])} -> "
            f"{show_node(part['node2'])}  [{part['value_or_model']}]"
        )
    if not result["components"]:
        print("  (none parsed)")

    print("\nUNIQUE NODES")
    for node in result["nodes"]:
        print(f"  {show_node(node)}")

    print("\nCONNECTIONS AT EACH NODE")
    for node, endpoints in result["connections_by_node"].items():
        linked = ", ".join(
            f"{p['component']} terminal {p['terminal']}" for p in endpoints
        )
        print(f"  {show_node(node)}: {linked}")

    print("\nSUGGESTED JP MAPPING (DEMO ONLY - NOT HARDWARE-VALIDATED)")
    for node, jp in result["proposed_jp_mapping"].items():
        print(f"  {show_node(node):<5} -> {jp}")
    if not result["proposed_jp_mapping"]:
        print("  (none)")

    if result["warnings"]:
        print("\nWARNINGS")
        for msg in result["warnings"]:
            print(f"  - {msg}")
    print("\nWARNING: Do not send suggested JP mappings to hardware.")


def main():
    folder = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="SPICE connectivity parser for SCB research")
    parser.add_argument(
        "netlist", nargs="?", type=Path, default=folder / "examples" / "01_voltage_divider.cir",
        help="a simple .cir or text netlist (defaults to included 01_voltage_divider.cir)",
    )
    args = parser.parse_args()

    try:
        contents = args.netlist.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as exc:
        parser.error(f"cannot read {args.netlist}: {exc}")

    result = parse_netlist(contents)
    print(f"Input file: {args.netlist.name}\n")
    print_summary(result)
    target = args.netlist.with_name(args.netlist.stem + "_parsed.json")
    target.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"\nSaved structured output: {target}")


if __name__ == "__main__":
    main()
