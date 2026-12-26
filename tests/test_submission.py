"""Synthetic checks for the gate rules and ZIP packaging. No competition data or model needed."""
import contextlib
import importlib.util
import io
import sys
import tempfile
import types
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(relative):
    # pandas is only used when running on real data, so a stub keeps these tests dependency-free
    sys.modules.setdefault("pandas", types.ModuleType("pandas"))
    path = ROOT / relative
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def decide(p85="BASE", p87="BASE", fmargin=1.0, assign="BASE", symbol="BASE", amargin=0.0, smargin=0.0):
    return load("src/final_policy.py").choose(
        "p40a", "BASE",
        {"p85": p85, "p87": p87, "fmargin": fmargin},
        {"assign": assign, "symbol": symbol, "amargin": amargin, "smargin": smargin},
    )


class GateRules(unittest.TestCase):
    def test_no_evidence_keeps_base(self):
        self.assertEqual(decide(), "BASE")
        self.assertEqual(decide(p85="A", p87="B"), "BASE")

    def test_independent_models_agree(self):
        self.assertEqual(decide(p85="A", p87="A"), "A")

    def test_specialists_need_margin_product(self):
        self.assertEqual(decide(assign="C", symbol="C", amargin=0.8, smargin=0.5), "C")
        self.assertEqual(decide(assign="C", symbol="C", amargin=0.7, smargin=0.5), "BASE")

    def test_positive_a_needs_small_forest_margin(self):
        self.assertEqual(decide(p85="C", assign="C", fmargin=0.089), "C")
        self.assertEqual(decide(p85="C", assign="C", fmargin=0.09), "BASE")

    def test_independent_agreement_wins_over_specialists(self):
        self.assertEqual(decide(p85="A", p87="A", assign="C", symbol="C", amargin=1, smargin=1), "A")


class Packaging(unittest.TestCase):
    def test_build_then_verify(self):
        with tempfile.TemporaryDirectory() as folder, contextlib.redirect_stdout(io.StringIO()) as out:
            base, output = Path(folder) / "base.zip", Path(folder) / "out" / "submission.zip"
            with zipfile.ZipFile(base, "w") as archive:
                archive.writestr("script.py", "")
            load("scripts/build_submission.py").build(base, output)
            load("scripts/verify_submission.py").verify(output, None, None)
        self.assertIn("compiled=true", out.getvalue())

    def test_verify_rejects_missing_member(self):
        with tempfile.TemporaryDirectory() as folder:
            broken = Path(folder) / "broken.zip"
            with zipfile.ZipFile(broken, "w") as archive:
                archive.writestr("script.py", "")
            with self.assertRaisesRegex(RuntimeError, "Missing archive members"):
                load("scripts/verify_submission.py").verify(broken, None, None)


if __name__ == "__main__":
    unittest.main()
