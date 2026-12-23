"""Ejection Chain trên ví dụ A, B, C: 4 lightpath còn 3.   python -m examples.ex09_ejection_chain

    d1 (15 Gbps) đang ở A, chuyển được sang B
    d2 (10 Gbps) đang ở B, chuyển được sang C
"""

import random

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.demand import DemandSpec
from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LightpathGene
from eon.part07_search.context import SearchContext
from eon.part07_search.mutate import mutate
from eon.part09_nsga2.config import Nsga2Config
from eon.part09_nsga2.ejection_chain.mutate import ejection_chain

A, B, C = 0, 1, 2
LINK_NAMES = "ABC"


def abc_instance() -> StrictInstance:
    """Ba link song song giữa router 1 và 5, đi qua ba router trung gian 2, 3, 4."""
    arcs = [(1, 2), (1, 3), (1, 4), (2, 5), (3, 5), (4, 5)]
    via = {A: [1, 2, 5], B: [1, 3, 5], C: [1, 4, 5]}
    fixed = [("a", 75.0, A), ("b", 65.0, B), ("c", 60.0, C)]
    demands = [DemandSpec(name, 1, 5, gbps) for name, gbps, _ in fixed]
    paths = [[via[link]] for _, _, link in fixed]
    demands += [DemandSpec("d1", 1, 5, 15.0), DemandSpec("d2", 1, 5, 10.0)]
    paths += [[via[A], via[B]], [via[B], via[C]]]
    lightpaths = []
    for arc in range(6):
        count = 2 if arc % 3 == A else 1
        lightpaths += [LightpathGene(arc, 0, 4 * i) for i in range(count)]
    return StrictInstance(
        optical_edges=[(u, v, 100.0) for u, v in arcs], slots=40, ip_arcs=arcs,
        ip_to_optical={n: n for n in range(1, 6)}, optical_paths=[[[u, v]] for u, v in arcs],
        widths=[[3]] * 6, demands=demands, demand_paths=paths,
        baseline=StrictChromosome([0] * 5, lightpaths), rho=10, capacity=80.0,
        previous_routes={d.id: tuple(p[0]) for d, p in zip(demands, paths)},
    )


def show(title: str, ctx: SearchContext, chrom: StrictChromosome) -> None:
    loads = ctx.loads(chrom)
    cells = []
    for link in (A, B, C):
        count = sum(g.ip_arc == link for g in chrom.lightpaths)
        cells.append(f"{LINK_NAMES[link]} {loads[link]:.0f}/{80 * count}")
    total = sum(g.ip_arc < 3 for g in chrom.lightpaths)
    print(f"{title:18s} {'   '.join(cells)}   tổng {total} lightpath")


if __name__ == "__main__":
    ctx = SearchContext(abc_instance(), Nsga2Config(), mutate)
    ctx.rng = random.Random(1)
    parent = ctx.instance.baseline
    show("ban đầu", ctx, parent)
    child = ejection_chain(ctx, parent)
    show("sau 1 chuỗi", ctx, child)
    print("d1 đi đường", child.routing_genes[3], "| d2 đi đường", child.routing_genes[4])
