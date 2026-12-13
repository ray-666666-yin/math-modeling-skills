"""Read closed-ended survey responses. Never print respondent identifiers."""
import argparse
import csv
import json
from pathlib import Path


def summarize(rows, field, rule):
    route = rule.get("when")
    if route is not None and not set(route["in"]) <= set(route["values"]):
        raise ValueError("Unknown routing option")
    counts = dict.fromkeys(rule["values"], 0)
    if not counts or "" in counts or len(counts) != len(rule["values"]):
        raise ValueError("Options must be distinct non-empty strings")
    stats = dict(eligible=0, skipped=0, unknown=0, off_route=0, missing=0,
                 invalid=0, valid=0, repeated_selection=0)
    for row in rows:
        answer = row[field]
        if route is not None:
            gate = row[route["field"]]
            if not gate or gate not in route["values"]:
                stats["unknown"] += 1
                continue
            if gate not in route["in"]:
                stats["skipped"] += 1
                stats["off_route"] += bool(answer)
                continue
        stats["eligible"] += 1
        if not answer:
            stats["missing"] += 1
            continue
        parts = answer.split(rule["separator"]) if "separator" in rule else [answer]
        choices = {part.strip() for part in parts}
        if not choices <= counts.keys():
            stats["invalid"] += 1
            continue
        stats["valid"] += 1
        stats["repeated_selection"] += len(parts) != len(choices)
        for option in choices:
            counts[option] += 1
    n = stats["valid"]
    return {**stats, "counts": counts, "shares": {k: v / n if n else None for k, v in counts.items()}}


def audit(source, spec):
    reader = csv.DictReader(source)
    names = reader.fieldnames or []
    filters = spec.get("filters", [])
    questions = spec["questions"]
    required = {spec["id"], *questions, *(f["field"] for f in filters)}
    required.update(q["when"]["field"] for q in questions.values() if "when" in q)
    if len(set(names)) != len(names) or not required.issubset(names):
        raise ValueError("Missing or duplicate columns")
    rows = []
    seen = set()
    for row in reader:
        if None in row or None in row.values():
            raise ValueError("Ragged CSV")
        row = {k: v.strip() for k, v in row.items()}
        key = row[spec["id"]]
        if not key or key in seen:
            raise ValueError("Missing or duplicate ID")
        seen.add(key)
        rows.append(row)
    flow = []
    for step in filters:
        before = len(rows)
        rows = [r for r in rows if r[step["field"]] == step["equals"]]
        flow.append(dict(field=step["field"], removed=before - len(rows), kept=len(rows)))
    return dict(total=len(seen), flow=flow, kept=len(rows),
                questions={k: summarize(rows, k, rule) for k, rule in questions.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    parser.add_argument("rules", type=Path)
    args = parser.parse_args()
    with args.csv.open(encoding="utf-8-sig", newline="") as source:
        print(json.dumps(audit(source, json.loads(args.rules.read_text(encoding="utf-8-sig"))), indent=2))
