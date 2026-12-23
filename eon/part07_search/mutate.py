"""Bốc thăm một trong năm phép đột biến."""

from __future__ import annotations

from eon.part01_objects.chromosome import StrictChromosome
from eon.part07_search.mutate_baseline_pull import mutate_baseline_pull
from eon.part07_search.mutate_grouped import mutate_grouped
from eon.part07_search.mutate_guided import mutate_guided
from eon.part07_search.mutate_optical import mutate_optical
from eon.part07_search.mutate_reroute import mutate_reroute

OPERATORS = [mutate_guided, mutate_grouped, mutate_reroute, mutate_optical, mutate_baseline_pull]
WEIGHTS = [50, 25, 15, 5, 5]  # phần trăm


def mutate(ctx, chrom: StrictChromosome) -> StrictChromosome:
    operator = ctx.rng.choices(OPERATORS, weights=WEIGHTS)[0]
    return operator(ctx, chrom)
