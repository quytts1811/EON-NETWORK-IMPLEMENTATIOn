"""Đột biến "grouped": chuyển CÙNG LÚC 2 đến 4 demand ra khỏi một link.

Cần khi không demand nào đủ to để một mình làm link bớt được một lightpath.
"""

from __future__ import annotations

from itertools import combinations
from typing import Dict, Iterator, List, Tuple

from eon.part01_objects.chromosome import StrictChromosome
from eon.part07_search.mutate_reroute import mutate_reroute
from eon.part07_search.quick_score import Score
from eon.part07_search.target_links import target_links

MAX_CANDIDATES = 8
MAX_GROUP = 4


def _movable(ctx, chrom: StrictChromosome, link: int) -> Dict[int, List[int]]:
    """Tối đa 8 demand trên link, kèm các đường khác không đi qua link đó."""
    arcs = ctx.routes.arcs
    on_link = [d for d, route in enumerate(chrom.routing_genes) if link in arcs[d][route]]
    ctx.rng.shuffle(on_link)
    options = {
        d: [r for r in range(len(arcs[d])) if r != chrom.routing_genes[d] and link not in arcs[d][r]]
        for d in on_link[:MAX_CANDIDATES]
    }
    return {d: routes for d, routes in options.items() if routes}


def _groups(ctx, chrom: StrictChromosome) -> Iterator[Tuple[Tuple[int, ...], Dict[int, List[int]]]]:
    for link in target_links(ctx.instance, ctx.loads(chrom)):
        options = _movable(ctx, chrom, link)
        for size in range(2, min(MAX_GROUP, len(options)) + 1):
            for group in combinations(options, size):
                yield group, options


def _best_route(ctx, child: StrictChromosome, d: int, routes: List[int]) -> int:
    def score(route: int) -> Score:
        trial = child.copy()
        trial.routing_genes[d] = route
        return ctx.score(trial)

    return min(routes, key=score)


def mutate_grouped(ctx, chrom: StrictChromosome) -> StrictChromosome:
    current = ctx.score(chrom)
    proposals: List[Tuple[Score, StrictChromosome]] = []
    for group, options in _groups(ctx, chrom):
        child = chrom.copy()
        for d in group:
            child.routing_genes[d] = _best_route(ctx, child, d, options[d])
        proposals.append((ctx.score(child), child))
        if len(proposals) >= ctx.cfg.max_proposals:
            break
    improving = [item for item in proposals if item[0][0] < current[0]]
    if improving:
        return min(improving, key=lambda item: item[0])[1]
    return mutate_reroute(ctx, chrom, max(2, min(4, len(ctx.instance.demands))))
