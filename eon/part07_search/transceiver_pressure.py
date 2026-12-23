"""Ước lượng nhanh: router nào sẽ thiếu transceiver?"""

from __future__ import annotations

from typing import Dict

from eon.part01_objects.instance import StrictInstance


def transceivers_used(instance: StrictInstance, lightpaths_per_arc: Dict[int, int]) -> Dict[int, int]:
    usage: Dict[int, int] = {}
    for arc, count in lightpaths_per_arc.items():
        u, v = instance.ip_arcs[arc]
        usage[u] = usage.get(u, 0) + count
        usage[v] = usage.get(v, 0) + count
    return usage


def transceivers_missing(instance: StrictInstance, usage: Dict[int, int]) -> Dict[int, int]:
    """{router: số transceiver thiếu}, chỉ gồm router bị thiếu."""
    return {
        node: usage.get(node, 0) - limit
        for node, limit in instance.transceivers.items()
        if usage.get(node, 0) > limit
    }
