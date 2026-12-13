"""Exercise the study examples and changes to the practice queue offline."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("practice_stats", ROOT / "scripts/practice.py")
stats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stats)


class PracticeTest(unittest.TestCase):
    def test_published_exercises(self):
        for case in ("ode", "water"):
            with self.subTest(case=case):
                subprocess.run([sys.executable, ROOT / "practice" / case / "verify.py"],
                               capture_output=True, check=True, timeout=20)

    def test_repository_records(self):
        report = stats.summarize()
        self.assertTrue(report["stages"])
        self.assertGreaterEqual(report["history"]["total"], 28)
        self.assertEqual(set(report["history"]["stages"]), set(stats.STAGES))
        self.assertEqual(report["visual"]["B02"]["passed"], 1)
        self.assertEqual(report["visual"]["B03"]["passed"], 17)

    def test_unknown_time_retest_resolution_and_denominator(self):
        with tempfile.TemporaryDirectory() as location:
            root = Path(location).resolve()
            runs = root / "practice/runs"
            runs.mkdir(parents=True)
            (root / "practice/events.csv").write_text(
                "date,case,stage,observation,decision,verification,scope\n"
                ",T,model,uncertain,compare,hand calculation,trial\n", encoding="utf-8")
            evidence = root / "practice/figures.csv"
            evidence.write_text("case,figure,pdf_page,full_ssim,foreground_ssim\n"
                                "T,1,3,0.99,0.99\nT,2,4,1,0.98999\n", encoding="utf-8")
            data = json.loads((ROOT / "practice/runs/2026-12-13-b03-stock.json").read_text(encoding="utf-8"))
            data.update(evidence="practice/figures.csv")
            (runs / "2026-12-01-test.json").write_text(json.dumps(data), encoding="utf-8")
            report = stats.summarize(root)
            self.assertEqual(report["history"]["undated"], 1)
            self.assertIsNone(report["stages"]["validation"]["rework_pct"])
            self.assertEqual(report["visual"]["T"]["review"], [2])
            self.assertTrue(report["pending"])
            for n, (minutes, rework) in enumerate([(10, 5), (90, 0)], start=2):
                data.update(minutes=minutes, rework_minutes=rework, cause="units", decision="keep")
                (runs / f"2026-12-0{n}-test.json").write_text(json.dumps(data), encoding="utf-8")
            report = stats.summarize(root)
            self.assertEqual(report["stages"]["validation"]["rework_pct"], 5)
            self.assertEqual(report["rework_by_cause"], {"units": 5})
            self.assertFalse(report["pending"])
            data.update(rework_minutes=91)
            (runs / "2026-12-04-test.json").write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "rework_minutes"):
                stats.summarize(root)
