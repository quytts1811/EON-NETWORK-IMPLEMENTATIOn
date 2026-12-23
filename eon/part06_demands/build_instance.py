"""Ghép topology + demand + mạng ban đầu thành ``StrictInstance``."""

from __future__ import annotations

from typing import List, Sequence

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LightpathGene
from eon.part02_spectrum.apply_network import slot_widths
from eon.part05_dataset.topology import StaticTopology
from eon.part06_demands.peering import USABLE_GBPS
from eon.part06_demands.slot_demands import SlotDemands

MAX_UTILIZATION = 0.5  # chỉ được dùng tối đa 50% tốc độ của lightpath


def shortest_route(paths: Sequence[Sequence[int]]) -> int:
    """Đường ít chặng nhất; bằng nhau thì lấy đường đứng trước."""
    return min(range(len(paths)), key=lambda k: (len(paths[k]), k))


def build_instance(
    topology: StaticTopology, demands: SlotDemands, lightpaths: Sequence[LightpathGene], slot_index: int
) -> StrictInstance:
    """``rho`` để 0; bộ điều khiển ở part10 sẽ điền giá trị thật."""
    capacities = None
    if topology.bvt is not None:
        capacities = [[rate * MAX_UTILIZATION for rate in row] for row in topology.bvt.rates]
    routes: List[int] = [shortest_route(paths) for paths in demands.paths]
    return StrictInstance(
        optical_edges=topology.optical_edges,
        slots=topology.spectrum.slots,
        ip_arcs=topology.ip_arcs,
        ip_to_optical=topology.ip_to_optical,
        optical_paths=topology.optical_paths,
        widths=slot_widths(topology),
        demands=list(demands.specs),
        demand_paths=demands.paths,
        baseline=StrictChromosome(routes, list(lightpaths)),
        rho=0,
        capacity=USABLE_GBPS,
        capacities=capacities,
        transceivers=topology.transceivers,
        local_arcs=topology.local_arcs,
        slot_index=slot_index,
    )
