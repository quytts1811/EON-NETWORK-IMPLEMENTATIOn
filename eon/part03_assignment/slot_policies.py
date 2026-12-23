"""Có nhiều khối trống thì chọn khối nào?

* ``first_fit``: khối có chỉ số nhỏ nhất. Dùng để cấp khe cho mạng ban đầu.
* ``least_fragmentation``: khối nằm sát các khối đang bận nhất, để không để lại các mảnh
  phổ vụn mà lightpath rộng không chui vừa. Decoder dùng luật này.
"""

from __future__ import annotations

from typing import List

from eon.part01_objects.lightpath import Arc
from eon.part03_assignment.occupancy import Occupancy, lowest


def first_fit(free: int) -> int:
    return lowest(free)


def least_fragmentation(free: int, occupancy: Occupancy, edges: List[Arc], width: int) -> int:
    """Đếm số hàng xóm đang bận của từng khối (mỗi sợi có hàng xóm trái và phải)."""
    # touching[k] = các khe đầu có ít nhất k hàng xóm bận
    touching = [free] + [0] * (2 * len(edges))
    for edge in edges:
        left = occupancy[edge] << 1        # bit s = 1 nếu khe s - 1 bận
        right = occupancy[edge] >> width   # bit s = 1 nếu khe s + width bận
        for neighbour in (left, right):
            for k in range(len(touching) - 1, 0, -1):
                touching[k] |= touching[k - 1] & neighbour
    most = next(starts for starts in reversed(touching) if starts)
    return lowest(most)
