"""Đột biến "reroute": đổi ngẫu nhiên đường đi của vài demand."""

from __future__ import annotations

from eon.part01_objects.chromosome import StrictChromosome


def mutate_reroute(ctx, chrom: StrictChromosome, count: int = 1) -> StrictChromosome:
    child = chrom.copy()
    paths = ctx.instance.demand_paths
    eligible = [d for d in range(len(paths)) if len(paths[d]) > 1]
    if not eligible:
        return child
    for d in ctx.rng.sample(eligible, min(count, len(eligible))):
        old = child.routing_genes[d]
        child.routing_genes[d] = ctx.rng.choice([k for k in range(len(paths[d])) if k != old])
    return child
