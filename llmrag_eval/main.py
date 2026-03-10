from __future__ import annotations

import argparse
import json
from pathlib import Path

from .load_rag_output import load_jsonl
from .metrics import compute_metrics
from .interpret import summarize_failures


def main():
    p = argparse.ArgumentParser(description="Evaluate a JSONL RAG output file.")
    p.add_argument("--jsonl", required=True, help="Path to JSONL with keys: question,gold,pred")
    p.add_argument("--show-failures", action="store_true", help="Print first mismatches")
    args = p.parse_args()

    rows = load_jsonl(args.jsonl)
    gold = [r.get("gold", "") for r in rows]
    pred = [r.get("pred", "") for r in rows]
    m = compute_metrics(gold, pred)

    print(json.dumps({"n": m.n, "accuracy": m.accuracy, "exact_match": m.exact_match}, indent=2))

    if args.show_failures:
        fails = summarize_failures(rows, max_items=20)
        print("\nFailures (first 20):")
        for f in fails:
            print("-", f.get("question"))
