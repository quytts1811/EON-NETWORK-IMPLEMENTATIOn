"""C3 - Ánh xạ: đường quang phải nối đúng hai trạm của link IP, đi trên sợi có thật,
và khối khe phải nằm gọn trong [0, số khe)."""

from __future__ import annotations

from typing import List, Set

from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LOCAL_SLOT, Arc, LightpathAllocation


def physical_fibres(instance: StrictInstance) -> Set[Arc]:
    return {(u, v) if u <= v else (v, u) for u, v, _ in instance.optical_edges}


def mapping_violations(
    instance: StrictInstance, fibres: Set[Arc], allocations: List[LightpathAllocation]
) -> int:
    violations = 0
    for alloc in allocations:
        if not 0 <= alloc.ip_arc < len(instance.ip_arcs):
            violations += 1
            continue
        if not 0 <= alloc.optical_path < len(instance.optical_paths[alloc.ip_arc]):
            violations += 1
            continue
        u, v = instance.ip_arcs[alloc.ip_arc]
        path = instance.optical_paths[alloc.ip_arc][alloc.optical_path]
        if not path or path[0] != instance.ip_to_optical[u] or path[-1] != instance.ip_to_optical[v]:
            violations += 1
            continue
        if alloc.ip_arc in instance.local_arcs:
            violations += int(alloc.slot != LOCAL_SLOT)
        else:
            end = alloc.slot + instance.slot_width(alloc.ip_arc, alloc.optical_path)
            violations += int(alloc.slot < 0 or end > instance.slots)
        violations += sum(1 for edge in instance.optical_edges_for(alloc) if edge not in fibres)
    return violations
