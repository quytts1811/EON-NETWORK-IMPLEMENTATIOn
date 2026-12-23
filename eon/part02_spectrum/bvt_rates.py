"""BVT: transceiver đổi được tốc độ. Trên một đường dài L km thì chạy được tốc độ nào?

Với mỗi tốc độ, lấy điều chế tiết kiệm phổ nhất còn với tới L. Nếu tín hiệu vẫn rộng
hơn 8 khe (100 GHz, giới hạn của transceiver) thì bỏ tốc độ đó.

Ví dụ 400 km -> 100G/200G/300G/400G đều chạy 16QAM, chiếm 3/5/7/9 khe.
"""

from __future__ import annotations

import math
from typing import List, Tuple

from eon.part02_spectrum.grid import GUARD_SLOTS, SLOT_GHZ
from eon.part02_spectrum.modulation import BVT_MODULATIONS

BVT_RATES_GBPS = (100, 200, 300, 400)
BVT_MAX_SIGNAL_SLOTS = 8


def bvt_options(length_km: float) -> List[Tuple[int, str, int]]:
    """Danh sách (tốc độ Gbps, điều chế, số khe kể cả khe bảo vệ)."""
    options: List[Tuple[int, str, int]] = []
    for rate in BVT_RATES_GBPS:
        for name, bits, reach in BVT_MODULATIONS:
            if length_km <= reach:
                signal = math.ceil(rate / (bits * SLOT_GHZ) - 1e-9)
                if signal <= BVT_MAX_SIGNAL_SLOTS:
                    options.append((rate, name, signal + GUARD_SLOTS))
                break
    return options
