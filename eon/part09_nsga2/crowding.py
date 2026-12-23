"""Khoảng cách chen chúc: ưu tiên cá thể ở vùng thưa để mặt Pareto trải đều."""

from __future__ import annotations

import math
from typing import List

from eon.part09_nsga2.individual import Individual


def assign_crowding(front: List[Individual]) -> None:
    """Hai đầu mút được vô cực (luôn giữ); ở giữa thì cộng khoảng cách hai hàng xóm."""
    for ind in front:
        ind.crowding = math.inf if len(front) <= 2 else 0.0
    if len(front) <= 2:
        return
    for k in range(len(front[0].objectives)):
        ordered = sorted(front, key=lambda ind: (ind.objectives[k], ind.violation))
        ordered[0].crowding = ordered[-1].crowding = math.inf
        span = ordered[-1].objectives[k] - ordered[0].objectives[k]
        if span <= 0:
            continue
        for left, middle, right in zip(ordered, ordered[1:], ordered[2:]):
            middle.crowding += (right.objectives[k] - left.objectives[k]) / span


def crowded_better(a: Individual, b: Individual) -> bool:
    """Hạng tốt hơn thắng; cùng hạng thì ai ở vùng thưa hơn thắng."""
    if a.rank != b.rank:
        return a.rank < b.rank
    return a.crowding > b.crowding
