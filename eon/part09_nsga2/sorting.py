"""Xếp quần thể thành các mặt Pareto: mặt 0 không ai trội, mặt 1 chỉ bị mặt 0 trội, ..."""

from __future__ import annotations

from typing import List

from eon.part09_nsga2.dominance import constrained_dominates
from eon.part09_nsga2.individual import Individual


def non_dominated_sort(population: List[Individual]) -> List[List[Individual]]:
    n = len(population)
    beats: List[List[int]] = [[] for _ in range(n)]  # beats[p] = những ai bị p trội
    beaten_by = [0] * n                              # bao nhiêu người trội p
    for p in range(n):
        for q in range(p + 1, n):
            if constrained_dominates(population[p], population[q]):
                beats[p].append(q)
                beaten_by[q] += 1
            elif constrained_dominates(population[q], population[p]):
                beats[q].append(p)
                beaten_by[p] += 1

    fronts: List[List[Individual]] = []
    current = [p for p in range(n) if beaten_by[p] == 0]
    while current:
        following: List[int] = []
        for p in current:
            population[p].rank = len(fronts)
            for q in beats[p]:
                beaten_by[q] -= 1
                if beaten_by[q] == 0:
                    following.append(q)
        fronts.append([population[p] for p in current])
        current = following
    return fronts
