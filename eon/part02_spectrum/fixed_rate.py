"""Độ rộng phổ của một lightpath 100G cố định.

    số khe = làm_tròn_lên( tốc độ / (bit mỗi symbol x 12,5) ) + 1 khe bảo vệ

Ví dụ 100G đi 800 km: 8QAM (3 bit) -> ceil(100 / 37,5) + 1 = 3 + 1 = 4 khe.
"""

from __future__ import annotations

import math

from eon.part02_spectrum.grid import GUARD_SLOTS, SLOT_GHZ
from eon.part02_spectrum.modulation import MODULATIONS


def eon_slot_width(length_km: float, rate_gbps: float = 100.0) -> int:
    for _, bits, reach in MODULATIONS:
        if length_km <= reach:
            return math.ceil(rate_gbps / (bits * SLOT_GHZ) - 1e-9) + GUARD_SLOTS
    raise ValueError(f"Không có điều chế nào với tới {length_km:.0f} km")
