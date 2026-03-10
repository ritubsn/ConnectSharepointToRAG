"""llmrag_eval

Minimal evaluation utilities for RAG pipelines.

This mirrors the lightweight module layout you showed (eval_rag.py, metrics.py, etc.).
"""

from .metrics import RagMetrics, compute_metrics
from .eval_rag import evaluate_rag_run
