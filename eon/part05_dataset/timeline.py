"""Trục thời gian.

1 đơn vị = 15 phút. Dataset mô phỏng [0, 222): 126 đơn vị đầu để "làm nóng", 96 đơn vị
còn lại là 24 giờ quan sát, chia thành 12 mốc, mỗi mốc 8 đơn vị = 2 giờ.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

HOURS_PER_UNIT = 0.25


@dataclass(frozen=True)
class Timeline:
    warmup: float = 126.0
    horizon: float = 222.0
    window: float = 8.0

    @property
    def num_slots(self) -> int:
        return int(round((self.horizon - self.warmup) / self.window))

    def reopt_time(self, slot: int) -> float:
        """Thời điểm tái tối ưu của mốc ``slot``."""
        return self.warmup + slot * self.window

    def window_bounds(self, slot: int) -> Tuple[float, float]:
        start = self.reopt_time(slot)
        return start, start + self.window
