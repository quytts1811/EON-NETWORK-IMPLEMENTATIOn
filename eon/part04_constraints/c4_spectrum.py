"""C4 - Phổ: hai lightpath đi chung một sợi không được dùng chung khe nào."""

from __future__ import annotations

from typing import Iterable

from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LOCAL_SLOT, LightpathAllocation
from eon.part03_assignment.occupancy import block, new_occupancy


def spectrum_violations(instance: StrictInstance, allocations: Iterable[LightpathAllocation]) -> int:
    used = new_occupancy()
    violations = 0
    for alloc in allocations:
        if alloc.slot == LOCAL_SLOT:
            continue
        mine = block(alloc.slot, instance.slot_width(alloc.ip_arc, alloc.optical_path))
        for edge in instance.optical_edges_for(alloc):
            violations += int(used[edge] & mine != 0)
            used[edge] |= mine
    return violations
