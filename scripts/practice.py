"""Read the public practice log and visual QA data. No network or writes."""
from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from collections import Counter
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
STAGES = "selection model experiment figure writing handoff validation delivery".split()
FIELDS = set("case stage question baseline change check result decision evidence next minutes rework_minutes cause".split())


def read_record(path: Path, root: Path) -> dict:
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}-[A-Za-z0-9][A-Za-z0-9_-]*\.json", path.name):
        raise ValueError("expected YYYY-MM-DD-case-name.json")
    date.fromisoformat(path.name[:10])
    row = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(row, dict) or set(row) != FIELDS:
        raise ValueError("fields must match practice/template.json")
    for field in FIELDS - {"minutes", "rework_minutes"}:
        if not isinstance(row[field], str) or (field != "cause" and not row[field].strip()):
            raise ValueError(f"missing text in {field}")
    if row["stage"] not in STAGES or row["decision"] not in ("keep", "drop", "retest"):
        raise ValueError("unknown stage or decision")
    minutes, rework = row["minutes"], row["rework_minutes"]
    if minutes is not None or rework is not None:
        if not all(type(v) in (int, float) and math.isfinite(v) for v in (minutes, rework)):
            raise ValueError("supply both time fields as numbers, or both as null")
        if not 0 <= rework <= minutes or minutes == 0:
            raise ValueError("require minutes > 0 and 0 <= rework_minutes <= minutes")
        if rework and not row["cause"].strip():
            raise ValueError("explain the rework in cause")
    source = row["evidence"]
    url = urlsplit(source)
    if url.scheme or url.netloc:
        if url.scheme != "https" or not url.hostname or url.username or url.password:
            raise ValueError("use a public HTTPS link without credentials")
    else:
        target = (root / source).resolve()
        if Path(source).is_absolute() or root not in target.parents or not target.is_file():
            raise ValueError("evidence must point to a file in this repository")
    return row


def visual_qa(path: Path) -> dict:
    cases = {}
    seen = set()
    with path.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            case, fig = row["case"], int(row["figure"])
            scores = [float(row[k]) for k in ("full_ssim", "foreground_ssim")]
            if not case or min(fig, int(row["pdf_page"])) < 1 or (case, fig) in seen:
                raise ValueError("duplicate or invalid figure reference")
            if not all(-1 <= value <= 1 for value in scores):
                raise ValueError("invalid SSIM")
            seen.add((case, fig))
            info = cases.setdefault(case, {"total": 0, "passed": 0, "review": []})
            info["total"] += 1
            if min(scores) >= 0.99:
                info["passed"] += 1
            else:
                info["review"].append(fig)
    if not cases:
        raise ValueError("no figure scores")
    return cases


def history_counts(path: Path) -> dict:
    """Count documented decisions, never infer duration from gaps between dates."""
    stages = Counter()
    undated = 0
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, row in enumerate(csv.DictReader(f), start=2):
            required = ("case", "observation", "decision", "verification", "scope")
            if (row["stage"] not in STAGES or None in row
                    or any(not (row[k] or "").strip() for k in required)):
                raise ValueError(f"events.csv line {line}: invalid stage or missing evidence")
            if row["date"]:
                date.fromisoformat(row["date"])
            else:
                undated += 1
            stages[row["stage"]] += 1
    return dict(total=sum(stages.values()), undated=undated, stages=dict(stages))


def summarize(root: Path = ROOT) -> dict:
    folder = root / "practice"
    by_stage = {}
    causes = Counter()
    latest = {}
    for path in sorted((folder / "runs").glob("*.json")):
        try:
            row = read_record(path, root)
        except (ValueError, OSError) as exc:
            raise ValueError(f"{path.name}: {exc}") from exc
        latest[row["case"], row["question"]] = (path.name, row)
        stats = by_stage.setdefault(row["stage"], dict(count=0, timed=0, minutes=0, rework=0))
        stats["count"] += 1
        if row["minutes"] is not None:
            stats["timed"] += 1
            stats["minutes"] += row["minutes"]
            stats["rework"] += row["rework_minutes"]
            if row["rework_minutes"]:
                causes[row["cause"].strip()] += row["rework_minutes"]
    for stats in by_stage.values():
        stats["rework_pct"] = round(100 * stats["rework"] / stats["minutes"], 2) if stats["timed"] else None
        if not stats["timed"]:
            stats.update(minutes=None, rework=None)
    pending = {name: row["next"] for name, row in latest.values() if row["decision"] == "retest"}
    return {"history": history_counts(folder / "events.csv"),
            "visual": visual_qa(folder / "figures.csv"), "stages": by_stage,
            "rework_by_cause": dict(causes.most_common()), "pending": pending}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    try:
        report = summarize()
    except (ValueError, OSError, KeyError, TypeError, csv.Error) as exc:
        sys.exit(f"Practice data error: {exc}")
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return
    history = report["history"]
    print(f"历史节点 {history['total']} 条，其中日期未知 {history['undated']} 条")
    print("  " + "  ".join(f"{k} {n}" for k, n in history["stages"].items()))
    figures = report["visual"]
    total = sum(d["total"] for d in figures.values())
    hits = sum(d["passed"] for d in figures.values())
    print(f"视觉 QA，整图和前景 SSIM 均达到 0.99：{hits}/{total} ({hits/total:.1%})")
    for case, d in figures.items():
        print(f"  {case}  {d['passed']}/{d['total']}  待查图号 {d['review']}")
    for stage, d in report["stages"].items():
        time = f"{d['minutes']} 分钟，返工 {d['rework']} 分钟 ({d['rework_pct']}%)" if d["timed"] else "用时未知"
        print(f"{stage}  计时 {d['timed']}/{d['count']}  {time}")
    for cause, minutes in report["rework_by_cause"].items():
        print(f"返工 {cause}：{minutes} 分钟")
    for name, task in report["pending"].items():
        print(f"待复核 {name}  {task}")


if __name__ == "__main__":
    main()
