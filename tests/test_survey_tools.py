"""Exercise the public examples and invalid inputs without touching user files."""
import csv
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILLS = Path(__file__).resolve().parents[1] / "skills"
AUDIT = SKILLS / "mcm-survey-audit"
CLUSTER = SKILLS / "mcm-cluster-profiles"
FIGURES = SKILLS / "mcm-statistical-figures"
HAS_PLOTS = all(importlib.util.find_spec(m) for m in ("numpy", "matplotlib"))
HAS_MODEL = all(importlib.util.find_spec(m) for m in ("numpy", "sklearn"))


class SurveyTools(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)

    def run_tool(self, folder, script, *args, fail=False):
        result = subprocess.run(
            [sys.executable, "-B", folder / "scripts" / script, *args],
            cwd=folder, text=True, capture_output=True, timeout=120,
        )
        if fail:
            self.assertNotEqual(result.returncode, 0)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_branch_and_multiple_selection(self):
        text = self.run_tool(AUDIT, "audit.py", "examples/forms.csv", "examples/rules.json")
        data = json.loads(text)
        self.assertNotIn("s1", text)
        self.assertEqual((data["total"], data["kept"]), (6, 5))
        q = data["questions"]["choice"]
        self.assertEqual((q["eligible"], q["valid"], q["missing"]), (3, 2, 1))
        self.assertEqual((q["unknown"], q["off_route"], q["repeated_selection"]), (1, 1, 1))
        self.assertEqual(q["shares"], {"A": 1, "B": 0.5})

    def test_invalid_and_duplicate(self):
        source = self.work / "forms.csv"
        row = "key,check,route,choice\na,ok,Y,A|X\n"
        source.write_text(row, encoding="utf-8")
        data = json.loads(self.run_tool(AUDIT, "audit.py", source, "examples/rules.json"))
        q = data["questions"]["choice"]
        self.assertEqual(q["invalid"], 1)
        self.assertIsNone(q["shares"]["A"])
        source.write_text(row + "a,ok,Y,A\n", encoding="utf-8")
        self.run_tool(AUDIT, "audit.py", source, "examples/rules.json", fail=True)

    @unittest.skipUnless(HAS_MODEL, "Requires NumPy and scikit-learn")
    def test_clusters_and_optional_render(self):
        path = self.work / "profiles.json"
        args = ["examples/units.csv", "--features", "visits", "delay", "--k", "2", "3"]
        self.run_tool(CLUSTER, "profiles.py", *args, "--select", "2", "--output", path,
                      "--alternate", "delay_adjusted")
        data = json.loads(path.read_text(encoding="utf-8"))
        self.assertEqual([g["n"] for g in data["groups"]], [6, 6])
        self.assertAlmostEqual(data["candidates"][0]["ari_min"], 1)
        self.assertAlmostEqual(data["candidates"][0]["between_specs_ari"], 1 / 45)
        self.assertEqual(data["alternate_features"], ["delay_adjusted"])
        self.assertEqual(data["candidates"][1]["alternate"]["k"], 3)
        self.assertGreater(data["candidates"][0]["silhouette_mean"], 0.8)
        for j in range(2):
            self.assertAlmostEqual(sum(g["n"] * g["z"][j] for g in data["groups"]), 0)
        self.run_tool(CLUSTER, "profiles.py", *args, "--runs", "1", fail=True)
        if HAS_PLOTS:
            folder = self.work / "matrix"
            self.run_tool(FIGURES, "figures.py", "profile", path, folder)
            self.assertIn("SD", (folder / "profile.svg").read_text(encoding="utf-8"))
            with (folder / "summary.csv").open(encoding="utf-8") as stream:
                self.assertEqual(len(list(csv.DictReader(stream))), 4)

    @unittest.skipUnless(HAS_PLOTS, "Requires NumPy and Matplotlib")
    @unittest.skipUnless(HAS_MODEL, "Requires scikit-learn")
    def test_diagnostics(self):
        folder = self.work / "classifier"
        self.run_tool(FIGURES, "figures.py", "classifier", "examples/scores.csv", folder)
        with (folder / "summary.csv").open(encoding="utf-8") as stream:
            rows = list(csv.DictReader(stream))
        self.assertEqual([int(r["n"]) for r in rows], [2] * 5)
        self.assertAlmostEqual(float(rows[2]["fraction"]), 0.5)
        errors = [0.05, 0.08, -0.77, 0.26, 0.45, -0.55, 0.66, -0.22, -0.19, 0.0]
        self.assertAlmostEqual(float(rows[0]["brier"]), sum(e ** 2 for e in errors) / 10)
        source = self.work / "bad.csv"
        source.write_text("id,y,prob\na,0,0.5\nb,1,2\n", encoding="utf-8")
        self.run_tool(FIGURES, "figures.py", "classifier", source, self.work / "bad", fail=True)

    @unittest.skipUnless(HAS_PLOTS, "Requires NumPy and Matplotlib")
    def test_paired(self):
        folder = self.work / "change"
        self.run_tool(FIGURES, "figures.py", "paired", "examples/pairs.csv", folder)
        self.assertGreater((folder / "paired.png").stat().st_size, 1000)
        with (folder / "summary.csv").open(encoding="utf-8") as stream:
            summary = next(csv.DictReader(stream))
        self.assertEqual(float(summary["median_delta"]), -2)
        self.assertEqual(summary["unchanged"], "1")
        self.assertEqual(summary["decrease"], "4")
        source = self.work / "dup.csv"
        source.write_text("id,before,after\nx,1,2\nx,3,4\n", encoding="utf-8")
        self.run_tool(FIGURES, "figures.py", "paired", source, self.work / "bad", fail=True)
