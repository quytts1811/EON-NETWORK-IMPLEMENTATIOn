"""Ngân sách thay đổi của mỗi mốc: rho = 15% số lightpath đang có, làm tròn lên."""

from __future__ import annotations

import math

from eon.part01_objects.instance import RHO_UNLIMITED

RHO_RATIO = 0.15


def rho_for(slot_index: int, previous_lightpaths: int, ratio: float = RHO_RATIO) -> int:
    """Mốc 0 không giới hạn: mạng ban đầu y0 nhỏ hơn nhiều so với tải lúc quan sát."""
    if slot_index == 0:
        return RHO_UNLIMITED
    return max(1, math.ceil(ratio * previous_lightpaths))
