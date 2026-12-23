"""Ghép các bước của Ejection Chain thành một phép đột biến."""

from __future__ import annotations

from typing import Dict, List

from eon.part01_objects.chromosome import StrictChromosome
from eon.part07_search.mutate import mutate
from eon.part07_search.mutate_guided import mutate_guided
from eon.part09_nsga2.ejection_chain.pick import pick_chain
from eon.part09_nsga2.ejection_chain.roots import pick_roots, rank_roots
from eon.part09_nsga2.ejection_chain.search import find_chains, start_state
from eon.part09_nsga2.ejection_chain.state import ChainState


def ejection_chain(ctx, chrom: StrictChromosome) -> StrictChromosome:
    loads = ctx.loads(chrom)
    alloc: Dict[int, float] = {}
    for g in chrom.lightpaths:
        alloc[g.ip_arc] = alloc.get(g.ip_arc, 0.0) + ctx.instance.lp_capacity(g.ip_arc, g.optical_path)

    chains: List[ChainState] = []
    budget = ctx.cfg.ec_max_proposals
    for root, drop in pick_roots(ctx, rank_roots(ctx, chrom, loads, alloc)):
        if budget <= 0:
            break
        found, budget = find_chains(ctx, start_state(ctx, chrom, loads, alloc, root, drop), budget)
        chains += found
    if not chains:
        return mutate_guided(ctx, chrom)

    best = pick_chain(ctx, chains)
    lightpaths = list(chrom.lightpaths)
    lightpaths.remove(best.dropped)
    return StrictChromosome(list(best.routes), lightpaths)


def mutate_with_ejection_chain(ctx, chrom: StrictChromosome) -> StrictChromosome:
    """``ejection_rate`` = 0 thì y hệt phép đột biến thường."""
    rate = ctx.cfg.ejection_rate
    if rate > 0 and ctx.rng.random() < rate:
        return ejection_chain(ctx, chrom)
    return mutate(ctx, chrom)
