"""Con bị trùng với lời giải đã có thì đột biến tiếp, tối đa 8 lần."""

from __future__ import annotations

from eon.part01_objects.chromosome import StrictChromosome
from eon.part07_search.repair import repair


def novelize(ctx, chrom: StrictChromosome, seen: set) -> StrictChromosome:
    for _ in range(ctx.cfg.duplicate_retries):
        if ctx.key(chrom) not in seen:
            break
        chrom = repair(ctx, ctx.mutate(ctx, chrom))
    return chrom
