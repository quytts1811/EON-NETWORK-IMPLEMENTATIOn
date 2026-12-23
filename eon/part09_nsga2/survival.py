"""Sinh tồn (mu + lambda): gộp cha mẹ với con, lấy lần lượt từng mặt Pareto cho đủ quân số.

Mặt cuối cùng không vừa hết thì giữ những cá thể ở vùng thưa nhất.
"""

from __future__ import annotations

from typing import List

from eon.part09_nsga2.crowding import assign_crowding
from eon.part09_nsga2.individual import Individual
from eon.part09_nsga2.sorting import non_dominated_sort


def drop_duplicates(ctx, merged: List[Individual]) -> List[Individual]:
    unique = {}
    for ind in merged:
        unique.setdefault(ctx.key(ind.chrom), ind)
    return list(unique.values())


def survive(ctx, merged: List[Individual]) -> List[Individual]:
    size = ctx.cfg.population_size
    survivors: List[Individual] = []
    for front in non_dominated_sort(drop_duplicates(ctx, merged)):
        assign_crowding(front)
        room = size - len(survivors)
        if len(front) > room:
            survivors += sorted(front, key=lambda ind: ind.crowding, reverse=True)[:room]
            break
        survivors += front
    return survivors
