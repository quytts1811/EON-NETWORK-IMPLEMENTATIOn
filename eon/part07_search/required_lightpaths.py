"""Mỗi link IP cần ít nhất bao nhiêu lightpath để chở hết tải?

    số lightpath = làm_tròn_lên( tải / dung lượng một lightpath )

Với BVT, dùng dung lượng lớn nhất mà link đó đạt được (nên đây là cận dưới).
"""

from __future__ import annotations

import math
from typing import Dict

from eon.part01_objects.instance import StrictInstance


def required_lightpaths(instance: StrictInstance, loads: Dict[int, float]) -> Dict[int, int]:
    return {
        # Trừ 1e-9 để tải 50.00000000001 không bị đòi 2 lightpath.
        arc: max(0, math.ceil((load - 1e-9) / instance.max_lp_capacity(arc)))
        for arc, load in loads.items()
        if load > 1e-9
    }
