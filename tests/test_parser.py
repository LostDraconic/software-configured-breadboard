"""Regression tests for the Fall 2026 circuits and parser checks."""
import unittest
from pathlib import Path

from scb_parser import parse_netlist

HERE = Path(__file__).resolve().parent


class ConnectivityTests(unittest.TestCase):
    def test_circuits(self):
        # Ordered pairs use the original SPICE terminal order.
        expected = {
            "01_voltage_divider": "R1:Vin:Vout R2:Vout:0",
            "02_loaded_divider": "R1:Vin:Vout R2:Vout:0 R3:Vout:0",
            "03_rc_lowpass": "R1:Vin:Vout C1:Vout:0",
            "04_rc_highpass": "C1:Vin:Vout R1:Vout:0",
            "05_rl_lowpass": "L1:Vin:Vout R1:Vout:0",
            "06_rlc_lowpass": "R1:Vin:Nmid L1:Nmid:Vout C1:Vout:0",
        }
        for name, pairs in expected.items():
            with self.subTest(circuit=name):
                path = HERE.parent / "examples" / (name + ".cir")
                result = parse_netlist(path.read_text())
                self.assertEqual(result["warnings"], [])
                nodes = {}
                for pair in ("V1:Vin:0 " + pairs).split():
                    part, first, second = pair.split(":")
                    for index, net in enumerate((first, second), 1):
                        nodes.setdefault(net, []).append(
                            {"component": part, "terminal": index}
                        )
                self.assertEqual(result["connections_by_node"], nodes)
                self.assertEqual(result["nodes"], list(nodes))
                self.assertEqual(len(result["components"]), 1 + len(pairs.split()))

    def test_behavior(self):
        # Component count, node count, expected warning text, demo mapping present.
        cases = {
            "shared_node": (2, 3, "", True),
            "disconnected_node": (2, 4, "", True),
            "unsupported_ic": (2, 3, "unsupported element", True),
            "duplicate_name": (1, 2, "duplicate", True),
            "incomplete_line": (0, 0, "incomplete", False),
            "continuation_line": (1, 2, "continuation", True),
            "subcircuit_definition": (1, 2, ".SUBCKT", True),
            "node_capacity": (16, 17, "up to 16", False),
        }
        for name, (parts, nets, warning, mapped) in cases.items():
            with self.subTest(case=name):
                path = HERE / "cases" / (name + ".cir")
                result = parse_netlist(path.read_text())
                self.assertEqual(len(result["components"]), parts)
                self.assertEqual(len(result["nodes"]), nets)
                self.assertEqual(len(result["warnings"]), int(bool(warning)))
                if warning:
                    self.assertIn(warning, result["warnings"][0])
                self.assertEqual(bool(result["proposed_jp_mapping"]), mapped)
