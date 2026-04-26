from __future__ import annotations

from typing import Any


def aggregate_risk(limits: list[Any]) -> str:
    """
    Return the highest severity string from a list of PlanningLimit objects.
    Returns 'NONE' when no limits are present.
    """
    order = {"CRITICAL": 3, "WARNING": 2, "INFO": 1}
    best = "NONE"
    best_rank = 0
    for lim in limits:
        sev = str(lim.severity.value) if hasattr(lim.severity, "value") else str(lim.severity)
        rank = order.get(sev.upper(), 0)
        if rank > best_rank:
            best_rank = rank
            best = sev.upper()
    return best
