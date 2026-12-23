"""C2 - Dung lượng: tải trên link IP <= tổng dung lượng các lightpath của link đó."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, Iterable, Tuple

from eon.part01_objects.instance import StrictInstance

TOLERANCE = 1e-9


def arc_supply(instance: StrictInstance, lightpaths: Iterable[Tuple[int, int]]) -> Dict[int, float]:
    """Tổng Gbps dùng được trên mỗi link IP, từ các cặp (link IP, đường quang)."""
    supply: Dict[int, float] = defaultdict(float)
    for arc, path in lightpaths:
        supply[arc] += instance.lp_capacity(arc, path)
    return supply


def capacity_violations(loads: Dict[int, float], supply: Dict[int, float]) -> Tuple[int, float]:
    """(số link quá tải, tổng Gbps vượt)."""
    violations, excess = 0, 0.0
    for arc, load in loads.items():
        over = load - supply.get(arc, 0.0)
        if over > TOLERANCE:
            violations += 1
            excess += over
    return violations, excess
