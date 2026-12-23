"""Mồi cho quần thể mốc sau: lời giải đã chọn và 4 cá thể tốt nhất của mốc trước."""

from __future__ import annotations

from typing import Tuple

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.instance import StrictInstance
from eon.part10_rolling.outcome import SlotOutcome
from eon.part10_rolling.project_routes import project_routes, routes_by_id

TOP_K = 4


def warm_start_seeds(previous: SlotOutcome, target: StrictInstance) -> Tuple[StrictChromosome, ...]:
    seeds, seen = [], set()
    for chrom in [previous.chromosome, *previous.final_population[:TOP_K]]:
        genes = project_routes(routes_by_id(previous.instance, chrom), target)
        if tuple(genes) not in seen:
            seen.add(tuple(genes))
            seeds.append(StrictChromosome(genes, list(target.baseline.lightpaths)))
    return tuple(seeds)


def demand_churn(previous: StrictInstance, target: StrictInstance) -> float:
    """Tỉ lệ demand đã đến hoặc đi giữa hai mốc."""
    before, after = {d.id for d in previous.demands}, {d.id for d in target.demands}
    return len(before ^ after) / max(1, len(before | after))
