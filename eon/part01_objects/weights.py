"""Trọng số hàm mục tiêu của GA: alpha*N + gamma*(q+ + q-) + delta*reroute."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ObjectiveWeights:
    """Mặc định chỉ đếm số lightpath, giống bài báo gốc.

    NSGA-II không dùng các trọng số này: nó giữ ba mục tiêu tách riêng.
    """

    alpha: float = 1.0  # N: tổng số lightpath
    gamma: float = 0.0  # q+ + q-: số lightpath thêm và gỡ
    delta: float = 0.0  # số demand bị đổi đường

    @property
    def is_lightpath_only(self) -> bool:
        return self.alpha == 1.0 and self.gamma == 0.0 and self.delta == 0.0


DEFAULT_OBJECTIVE_WEIGHTS = ObjectiveWeights()
