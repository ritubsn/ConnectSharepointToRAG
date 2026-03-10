from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional


@dataclass
class RagMetrics:
    """Simple container for common RAG evaluation metrics."""
    n: int
    accuracy: float
    exact_match: float


def _normalize(text: str) -> str:
    return " ".join((text or "").strip().lower().split())


def compute_metrics(
    y_true: Iterable[str],
    y_pred: Iterable[str],
) -> RagMetrics:
    """Compute basic text match metrics.

    - accuracy: normalized string equality
    - exact_match: raw string equality
    """
    true_list = list(y_true)
    pred_list = list(y_pred)
    if len(true_list) != len(pred_list):
        raise ValueError(f"Length mismatch: y_true={len(true_list)} y_pred={len(pred_list)}")

    n = len(true_list)
    if n == 0:
        return RagMetrics(n=0, accuracy=0.0, exact_match=0.0)

    exact = 0
    norm = 0
    for t, p in zip(true_list, pred_list):
        if (t or "") == (p or ""):
            exact += 1
        if _normalize(t) == _normalize(p):
            norm += 1

    return RagMetrics(
        n=n,
        accuracy=norm / n,
        exact_match=exact / n,
    )
