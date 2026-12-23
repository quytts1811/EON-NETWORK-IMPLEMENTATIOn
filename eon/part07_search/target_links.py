"""Link IP nào đáng "tỉa" trước?

Link dư ra ít Gbps nhất so với bội số dung lượng là link dễ bớt một lightpath nhất.
Ví dụ mỗi lightpath chở 50 Gbps: link tải 53 chỉ cần chuyển đi 3 Gbps là bớt được một
lightpath, còn link tải 95 phải chuyển 45 Gbps.

Link chạm vào router đang thiếu transceiver luôn được xếp trước.
"""

from __future__ import annotations

import math
from collections import Counter
from typing import Dict, List

from eon.part01_objects.instance import StrictInstance
from eon.part07_search.required_lightpaths import required_lightpaths
from eon.part07_search.transceiver_pressure import transceivers_missing, transceivers_used


def excess_gbps(instance: StrictInstance, arc: int, load: float) -> float:
    """Phải chuyển đi bao nhiêu Gbps để link này bớt được một lightpath."""
    capacity = instance.max_lp_capacity(arc)
    return load - max(0, math.ceil(load / capacity) - 1) * capacity


def target_links(instance: StrictInstance, loads: Dict[int, float]) -> List[int]:
    required = required_lightpaths(instance, loads)
    have = Counter(g.ip_arc for g in instance.baseline.lightpaths)
    during_change = {
        arc: max(have.get(arc, 0), required.get(arc, 0)) for arc in set(required) | set(have)
    }
    missing = transceivers_missing(instance, transceivers_used(instance, during_change))

    def order(arc: int):
        u, v = instance.ip_arcs[arc]
        pressure = max(missing.get(u, 0), missing.get(v, 0))
        return (-pressure, excess_gbps(instance, arc, loads[arc]), -loads[arc], arc)

    return sorted(loads, key=order)
