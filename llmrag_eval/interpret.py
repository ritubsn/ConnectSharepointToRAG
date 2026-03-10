from __future__ import annotations

from typing import Dict, Any, List


def summarize_failures(rows: List[Dict[str, Any]], max_items: int = 20) -> List[Dict[str, Any]]:
    """Return a compact list of mismatches for quick inspection."""
    out = []
    for r in rows:
        if (r.get("gold") or "").strip() != (r.get("pred") or "").strip():
            out.append(r)
        if len(out) >= max_items:
            break
    return out
