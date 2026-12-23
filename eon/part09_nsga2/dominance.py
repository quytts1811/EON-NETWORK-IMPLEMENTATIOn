"""Quan hệ trội.

a trội b khi a không kém b ở mục tiêu nào và hơn b ở ít nhất một mục tiêu.
Ví dụ (190, 15, 20) trội (193, 15, 22), nhưng không so được với (188, 30, 20).
"""

from __future__ import annotations

from typing import Sequence

from eon.part09_nsga2.individual import Individual


def dominates(a: Sequence[float], b: Sequence[float]) -> bool:
    return all(x <= y for x, y in zip(a, b)) and any(x < y for x, y in zip(a, b))


def constrained_dominates(a: Individual, b: Individual) -> bool:
    """Luật Deb: khả thi thắng vi phạm; cùng vi phạm thì vi phạm ít hơn thắng."""
    if a.violation == 0.0 and b.violation == 0.0:
        return dominates(a.objectives, b.objectives)
    return a.violation < b.violation
