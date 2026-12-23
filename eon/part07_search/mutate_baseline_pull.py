"""Đột biến "baseline_pull": thay một lightpath bằng lightpath cũ trên cùng link.

Kéo lời giải về gần z0 để giảm q+ + q-.
"""

from __future__ import annotations

from eon.part01_objects.chromosome import StrictChromosome


def mutate_baseline_pull(ctx, chrom: StrictChromosome) -> StrictChromosome:
    child = chrom.copy()
    if child.lightpaths:
        i = ctx.rng.randrange(len(child.lightpaths))
        old = [g for g in ctx.instance.baseline.lightpaths if g.ip_arc == child.lightpaths[i].ip_arc]
        if old:
            child.lightpaths[i] = ctx.rng.choice(old)
    return child
