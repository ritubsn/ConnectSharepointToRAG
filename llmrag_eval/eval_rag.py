from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Iterable, List, Dict, Any, Optional

from .metrics import RagMetrics, compute_metrics


@dataclass
class RagEvalResult:
    metrics: RagMetrics
    rows: List[Dict[str, Any]]


def evaluate_rag_run(
    questions: Iterable[str],
    gold_answers: Iterable[str],
    predict_fn: Callable[[str], str],
) -> RagEvalResult:
    """Evaluate a RAG system.

    Args:
        questions: iterable of questions/prompts
        gold_answers: iterable of reference answers
        predict_fn: function(question)->answer from your RAG UI / API wrapper

    Returns:
        RagEvalResult with per-row outputs and aggregate metrics.
    """
    qs = list(questions)
    gold = list(gold_answers)
    if len(qs) != len(gold):
        raise ValueError(f"Length mismatch: questions={len(qs)} gold_answers={len(gold)}")

    preds: List[str] = []
    rows: List[Dict[str, Any]] = []
    for q, g in zip(qs, gold):
        p = predict_fn(q)
        preds.append(p)
        rows.append({"question": q, "gold": g, "pred": p})

    m = compute_metrics(gold, preds)
    return RagEvalResult(metrics=m, rows=rows)
