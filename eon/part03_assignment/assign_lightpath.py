"""Tìm khối khe cho MỘT lightpath mới."""

from __future__ import annotations

from typing import Optional

from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LOCAL_SLOT, LightpathAllocation, LightpathGene
from eon.part03_assignment.occupancy import Occupancy, free_starts
from eon.part03_assignment.slot_policies import least_fragmentation


def assign_lightpath(
    instance: StrictInstance, gene: LightpathGene, occupancy: Occupancy
) -> Optional[LightpathAllocation]:
    """Trả về chỗ đặt, hoặc ``None`` nếu không còn khối trống."""
    arc, path = gene.ip_arc, gene.optical_path
    if arc in instance.local_arcs:
        return LightpathAllocation(arc, path, LOCAL_SLOT)
    edges = instance.optical_edges_for(gene)
    width = instance.slot_width(arc, path)
    free = free_starts(occupancy, edges, instance.slots, width)
    if not free:
        return None
    return LightpathAllocation(arc, path, least_fragmentation(free, occupancy, edges, width))
