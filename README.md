# Software-Configured Breadboard | LTspice netlist parser

**Niketh Nallamolu** · Electrical Engineering · Rensselaer Polytechnic Institute · Fall 2026

An LTspice netlist tells you which pins share a connection. Where should those pins go on a programmable breadboard? I built a Python parser that extracts the electrical connections and saves them as JSON so a placement algorithm can work from the same data.

![Voltage divider schematic and the six terminals grouped by Vin, Vout and ground](docs/divider.svg)

[View the input](examples/01_voltage_divider.cir) · [Inspect the JSON](docs/divider.json) · [Read the parser](scb_parser.py) · [Review the checks](tests/test_parser.py)

## From LTspice to the bench

In the MercerX lab workflow, the resistors go into a physical breadboard. Software controls switches that connect their pins through shared jumper rails. My parser handles the first question in that process — which terminals belong together?

| LTspice simulation | SCB crosspoint interface |
| --- | --- |
| [![LTspice schematic and simulated sine waves](docs/images/ltspice.png)](docs/images/ltspice.png) | [![SCB column selectors, breadboard and jumper list before routing](docs/images/crosspoint.png)](docs/images/crosspoint.png) |
| Two equal resistors halve the 0–4 V input. | The board needs a reachable rail for each group of pins. |

**[Walk through the experiment →](docs/walkthrough.md)** See the original screenshots, generated JSON and ALICE oscilloscope setup.

## Try it

Run from the repository root with Python 3.10 or newer. The demo uses only the standard library and runs offline.

```sh
python scb_parser.py
python scb_parser.py examples/06_rlc_lowpass.cir
python -m unittest discover -s tests -v
```

![Actual Python output showing Vout connecting R1 terminal 2 and R2 terminal 1](docs/images/parser.svg)

The first command runs the divider above. Each run writes a `*_parsed.json` file beside the input. In the [loaded divider](examples/02_loaded_divider.cir), a 2 kΩ resistor adds a third terminal to the same output node. The parser now reports this connection.

```text
Vout: R1 terminal 2, R2 terminal 1, R3 terminal 1
```

That extra terminal matters. The ideal peak output drops from 2.0 V to 1.6 V because R2 and R3 are in parallel. A future router must connect all three terminals even though the node count stays at three.

## What I verified

All **six example circuits** parsed without warnings. The tests compare each terminal against its expected node, including the reversed resistor and capacitor positions in the two RC filters.

| [Circuit inputs](examples) | Components | Nodes | What changes |
| --- | ---: | ---: | --- |
| Equal divider | 3 | 3 | Two resistors share Vout |
| Loaded divider | 4 | 3 | A parallel load adds two connections |
| RC low-pass and high-pass | 3 each | 3 each | The component connected to ground changes |
| RL low-pass | 3 | 3 | A series inductor feeds a grounded resistor |
| Series RLC | 4 | 4 | Nmid joins the resistor and inductor |

The second test group reproduces **eight targeted checks** for shared nodes, disconnected nodes, unsupported ICs, duplicate names, incomplete lines, continuations, subcircuit definitions and the 16-node demo limit. Disconnected nodes are counted without a fault warning. The two test groups run 14 subcases in total.

## From connectivity to physical wiring

I studied the **64 × 16 crosspoint matrix** and **16 programmable jumper rails** in the [Cross Point Project](https://github.com/damercer/Cross-Point-Project). My contribution here is the offline parser, circuit examples and connectivity checks. Doug Mercer’s project provides the hardware and software context.

The parser preserves terminal order and value or model text for two-terminal R, C, L, V, I and D records. It displays node `0` as GND and retains `0` in JSON. Use consistent node capitalization and comment title lines with `*`. The parser skips simulation directives and does no analog simulation.

**Hardware boundary.** The demo assigns JP1–JP16 in first-seen order and suppresses the proposal above 16 nodes. These labels are placeholders. Never send them to hardware. A physical plan still needs column placement, reachability checks for every terminal, ground and bridge rules, and verification against a manually wired reference before ALICE or RP2040 export.
