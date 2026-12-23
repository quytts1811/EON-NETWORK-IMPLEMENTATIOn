"""Chọn cha mẹ: bốc 3 cá thể, lấy cá thể tốt nhất."""

from __future__ import annotations

from typing import List, Tuple

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.report import ConstraintReport

Scored = List[Tuple[StrictChromosome, ConstraintReport]]


def tournament(ctx, scored: Scored) -> StrictChromosome:
    pool = ctx.rng.sample(scored, min(ctx.cfg.tournament_size, len(scored)))
    return min(pool, key=lambda item: item[1].rank())[0]
