"""Cấp khe cho mạng ban đầu y0 (175 lightpath 100G trong dataset chưa có khe phổ)."""

from __future__ import annotations

from typing import List

from eon.part01_objects.lightpath import LOCAL_SLOT, LightpathGene
from eon.part02_spectrum.apply_network import slot_widths
from eon.part03_assignment.occupancy import free_starts, new_occupancy, reserve
from eon.part03_assignment.slot_policies import first_fit


def materialize_y0(topology) -> List[LightpathGene]:
    """Duyệt từng link IP theo thứ tự, mỗi lightpath lấy khối trống đầu tiên."""
    occupancy = new_occupancy()
    widths = slot_widths(topology)
    genes: List[LightpathGene] = []
    for arc in sorted(topology.y0_lightpaths):
        path = topology.y0_optical_path[arc]
        for _ in range(topology.y0_lightpaths[arc]):
            if topology.is_local(arc):
                genes.append(LightpathGene(arc, path, LOCAL_SLOT))
                continue
            edges = topology.optical_edges_of(arc, path)
            free = free_starts(occupancy, edges, topology.spectrum.slots, widths[arc][path])
            if not free:
                raise ValueError(f"Mạng ban đầu không vừa phổ tại {topology.arc_link_id[arc]}")
            slot = first_fit(free)
            reserve(occupancy, edges, slot, widths[arc][path])
            genes.append(LightpathGene(arc, path, slot))
    genes.sort(key=lambda g: (g.ip_arc, g.optical_path, g.slot_hint))
    return genes
