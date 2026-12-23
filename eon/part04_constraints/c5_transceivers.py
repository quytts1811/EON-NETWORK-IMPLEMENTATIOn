"""C5 - Transceiver: mỗi lightpath cắm một transceiver ở mỗi đầu, router có số lượng hữu hạn."""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, Iterable, Tuple

from eon.part01_objects.instance import StrictInstance


def transceiver_usage(instance: StrictInstance, arcs: Iterable[int]) -> Dict[int, int]:
    """Số transceiver mỗi router đang dùng, với danh sách link IP của từng lightpath."""
    usage: Dict[int, int] = defaultdict(int)
    for arc in arcs:
        if 0 <= arc < len(instance.ip_arcs):
            u, v = instance.ip_arcs[arc]
            usage[u] += 1
            usage[v] += 1
    return usage


def transceiver_violations(instance: StrictInstance, arcs: Iterable[int]) -> Tuple[int, int]:
    """(số router vượt, tổng số transceiver thiếu)."""
    if not instance.transceivers:
        return 0, 0
    violations, excess = 0, 0
    for node, used in transceiver_usage(instance, arcs).items():
        limit = instance.transceivers.get(node)
        if limit is not None and used > limit:
            violations += 1
            excess += used - limit
    return violations, excess
