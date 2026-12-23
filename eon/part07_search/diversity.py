"""Quần thể đa dạng tới đâu? 0 = mọi cá thể giống hệt nhau."""

from __future__ import annotations

from collections import Counter
from itertools import combinations
from typing import Sequence

from eon.part01_objects.chromosome import StrictChromosome
from eon.part07_search.repair_common import gene_key


def _route_distance(a: StrictChromosome, b: StrictChromosome) -> float:
    """Tỉ lệ demand đi khác đường."""
    return sum(x != y for x, y in zip(a.routing_genes, b.routing_genes)) / max(len(a.routing_genes), 1)


def _lightpath_distance(a: StrictChromosome, b: StrictChromosome) -> float:
    """Tỉ lệ lightpath không chung."""
    left = Counter(gene_key(g) for g in a.lightpaths)
    right = Counter(gene_key(g) for g in b.lightpaths)
    different = sum((left - right).values()) + sum((right - left).values())
    return different / max(1, sum(left.values()) + sum(right.values()))


def diversity(population: Sequence[StrictChromosome]) -> float:
    pairs = list(combinations(population, 2))
    if not pairs:
        return 0.0
    routing = sum([_route_distance(a, b) for a, b in pairs]) / len(pairs)
    lightpaths = sum([_lightpath_distance(a, b) for a, b in pairs]) / len(pairs)
    return 0.7 * routing + 0.3 * lightpaths
