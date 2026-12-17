[← Project overview](../README.md)

# Following Vout from LTspice to the breadboard

**Niketh Nallamolu · RPI · Fall 2026**

I started with two 1 kΩ resistors because the output is easy to predict. If the circuit is wired correctly and the load is negligible, the voltage across the lower resistor should be half the input. That gives me a simple way to check each stage of the workflow.

## 1. Establish a reference in LTspice

![LTspice schematic below the simulated Vin and Vout waveforms](images/ltspice.png)

The green trace is the 1 kHz input, centered at 2 V with a 2 V peak amplitude. The blue trace follows it in phase, reaching 2 V when the input reaches 4 V. These are simulation results.

The [exported circuit](../examples/01_voltage_divider.cir) describes that same connection in three lines.

```spice
V1 Vin 0 SINE(2 2 1k)
R1 Vin Vout 1k
R2 Vout 0 1k
```

## 2. Group the terminals in Python

Read the resistor lines from left to right. Vout is the second terminal on R1 and the first terminal on R2. The parser builds a lookup table so a later placement step can retrieve both endpoints in one operation.

![Rendered console output from running the repository's voltage divider example](images/parser.svg)

The console output above comes from a run of the current parser. The [full JSON](divider.json) keeps the original SPICE ground label `0` even though the terminal displays `GND`.

### Earlier prototype in VS Code

![Original VS Code view of the two-resistor parser JSON](images/json.png)

This earlier input used N1 and N2 and contained only the two resistors. N2 plays the same role as Vout. The current example also includes the source, so the parser can account for its two terminals.

## 3. Determine whether a rail can reach both pins

![Cross Point Interface with the column menus on the left and the 16 jumper slots on the right](images/crosspoint.png)

The screenshot shows the interface before connections were assigned. The left panel selects physical positions and jumpers. The right panel lists the connections on each rail.

The MercerX setup guide explains why the jumper choices depend on the selected position. For example, the interface shows that TL1 has direct access to JP1–JP8, while TR2 has direct access to JP9–JP16. If R1 and R2 meet at Vout but those terminals sit at TL1 and TR2, their direct rail sets have no overlap. A router would need to move a component or verify a bridge between rails.

That is why the parser's first-seen JP labels cannot drive the board. A valid plan needs both the electrical graph and a verified map of the physical switches.

## 4. Compare against the ALICE oscilloscope

![ALICE oscilloscope during software setup with flat traces](images/alice.png)

This is my initial ALICE setup screen. The flat traces show the instrument state before a divider measurement. The waveform comparison below is the planned bench check.

| Signal | What to check |
| --- | --- |
| AWG1 and channel A | Confirm the input spans 0–4 V at 1 kHz. |
| Channel B at Vout | Look for an in-phase signal with half the input swing. |
| Channel C at the reference | Check that the reference stays near 0 V. |

A useful follow-up is the [loaded divider](../examples/02_loaded_divider.cir). Adding a 2 kΩ load in parallel with R2 reduces the lower resistance to about 667 Ω. The ideal output peak becomes 1.6 V. The parser should still find three nodes, with a third terminal on Vout.

---

Screenshots from my Fall 2026 SCB research report, pages 1, 3 and 6. Workflow based on the MercerX lab's LTspice, SCB usage and divider guides. See Doug Mercer's [Cross Point Project](https://github.com/damercer/Cross-Point-Project) for the board software and example schematics.
