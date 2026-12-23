"""Lai ghép theo tài nguyên: hai cha đổi cho nhau cách đi của các demand CÙNG QUA một link.

Đổi cả cụm demand trên một link có ý nghĩa hơn đổi các demand ngẫu nhiên, vì chúng
cùng quyết định link đó cần mấy lightpath.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from eon.part01_objects.chromosome import StrictChromosome

MAX_GROUP = 8


def crossover(ctx, a: StrictChromosome, b: StrictChromosome) -> Tuple[StrictChromosome, StrictChromosome]:
    arcs = ctx.routes.arcs
    demands_on: Dict[int, List[int]] = {}
    for d, (route_a, route_b) in enumerate(zip(a.routing_genes, b.routing_genes)):
        for arc in arcs[d][route_a] | arcs[d][route_b]:
            demands_on.setdefault(arc, []).append(d)
    if not demands_on:
        return a.copy(), b.copy()
    link = ctx.rng.choice(sorted(demands_on))
    group = demands_on[link]
    if len(group) > MAX_GROUP:
        group = ctx.rng.sample(group, MAX_GROUP)
    routes_1, routes_2 = list(a.routing_genes), list(b.routing_genes)
    for d in group:
        routes_1[d], routes_2[d] = routes_2[d], routes_1[d]
    # Mỗi con nhận thêm lightpath của cha kia trên link đó; repair sẽ bỏ phần thừa.
    genes_1 = a.lightpaths + [g for g in b.lightpaths if g.ip_arc == link]
    genes_2 = b.lightpaths + [g for g in a.lightpaths if g.ip_arc == link]
    return StrictChromosome(routes_1, genes_1), StrictChromosome(routes_2, genes_2)
