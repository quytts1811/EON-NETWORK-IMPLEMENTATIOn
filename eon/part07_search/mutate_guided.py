"""Đột biến "guided": chuyển MỘT demand ra khỏi link dễ bớt lightpath nhất.

Thử tối đa 12 phương án bằng điểm nhanh, lấy phương án tốt nhất nếu nó thật sự bớt được
lightpath. Không phương án nào bớt được thì đổi ngẫu nhiên một demand.
"""

from __future__ import annotations

from typing import Iterator, List, Tuple

from eon.part01_objects.chromosome import StrictChromosome
from eon.part07_search.mutate_reroute import mutate_reroute
from eon.part07_search.quick_score import Score
from eon.part07_search.target_links import target_links


def _moves(ctx, chrom: StrictChromosome) -> Iterator[Tuple[int, int]]:
    """Lần lượt sinh (demand, đường mới) đưa demand ra khỏi link mục tiêu."""
    arcs = ctx.routes.arcs
    order = list(range(len(ctx.instance.demands)))
    ctx.rng.shuffle(order)
    for link in target_links(ctx.instance, ctx.loads(chrom)):
        for d in order:
            old = chrom.routing_genes[d]
            if link not in arcs[d][old]:
                continue
            routes = list(range(len(ctx.instance.demand_paths[d])))
            ctx.rng.shuffle(routes)
            for route in routes:
                if route != old and link not in arcs[d][route]:
                    yield d, route


def mutate_guided(ctx, chrom: StrictChromosome) -> StrictChromosome:
    current = ctx.score(chrom)
    proposals: List[Tuple[Score, StrictChromosome]] = []
    for d, route in _moves(ctx, chrom):
        child = chrom.copy()
        child.routing_genes[d] = route
        proposals.append((ctx.score(child), child))
        if len(proposals) >= ctx.cfg.max_proposals:
            break
    improving = [item for item in proposals if item[0][0] < current[0]]
    if improving:
        return min(improving, key=lambda item: item[0])[1]
    return mutate_reroute(ctx, chrom, 1)
