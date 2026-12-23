"""Mang đường đi của mốc trước sang mốc sau.

Danh sách demand hai mốc khác nhau (có demand đi, có demand đến) nên phải tra theo id:

* demand cũ, đường cũ vẫn còn trong danh sách  -> giữ nguyên,
* demand cũ, đường cũ không còn (đổi peering)  -> lấy đường giống nhất,
* demand mới                                   -> lấy đường ít chặng nhất.
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.instance import StrictInstance
from eon.part06_demands.build_instance import shortest_route

Routes = Dict[str, Tuple[int, ...]]  # id demand -> dãy router


def routes_by_id(instance: StrictInstance, chrom: StrictChromosome) -> Routes:
    return {
        demand.id: tuple(instance.demand_paths[d][chrom.routing_genes[d]])
        for d, demand in enumerate(instance.demands)
    }


def closest_route(old: Sequence[int], candidates: Sequence[Sequence[int]]) -> int:
    """Nhiều chặng chung nhất, rồi số chặng gần bằng nhất, rồi đứng trước."""
    def hops(path: Sequence[int]) -> set:
        return {frozenset(hop) for hop in zip(path, path[1:])}

    def key(k: int):
        union = hops(old) | hops(candidates[k])
        shared = len(hops(old) & hops(candidates[k])) / len(union) if union else 1.0
        return (-shared, abs(len(candidates[k]) - len(old)), k)

    return min(range(len(candidates)), key=key)


def project_routes(previous: Routes, target: StrictInstance) -> List[int]:
    genes = []
    for d, demand in enumerate(target.demands):
        candidates, old = target.demand_paths[d], previous.get(demand.id)
        if old is None:
            genes.append(shortest_route(candidates))
        elif list(old) in candidates:
            genes.append(candidates.index(list(old)))
        else:
            genes.append(closest_route(old, candidates))
    return genes
