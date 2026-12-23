"""Sổ ghi khe nào trên sợi nào đang bận.

Mỗi sợi được ghi bằng MỘT số nguyên, bit thứ s bằng 1 nghĩa là khe s đang bận:

    khe        7 6 5 4 3 2 1 0
    bận        0 0 0 0 1 1 0 1     ->  0b00001101: khe 0, 2, 3 đang bận

Nhờ vậy các phép hỏi trên cả sợi chỉ là vài phép AND/OR, nhanh hơn dùng tập hợp rất nhiều.

Hai ràng buộc cơ bản của EON nằm ở ``free_starts``:

* liên tục (continuity): khối phải trống trên MỌI sợi của đường quang -> OR các sợi lại;
* liền nhau (contiguity): cả ``width`` khe liên tiếp phải trống       -> OR các bản dịch.
"""

from __future__ import annotations

from collections import defaultdict
from typing import DefaultDict, List

from eon.part01_objects.lightpath import Arc

Occupancy = DefaultDict[Arc, int]


def new_occupancy() -> Occupancy:
    return defaultdict(int)


def block(slot: int, width: int) -> int:
    """Khối ``[slot, slot + width)``. Ví dụ block(2, 3) = 0b11100."""
    return ((1 << width) - 1) << slot


def reserve(occupancy: Occupancy, edges: List[Arc], slot: int, width: int) -> None:
    for edge in edges:
        occupancy[edge] |= block(slot, width)


def free_starts(occupancy: Occupancy, edges: List[Arc], slots: int, width: int) -> int:
    """Số nguyên có bit s = 1 nếu đặt được khối bắt đầu từ khe s."""
    busy = 0
    for edge in edges:
        busy |= occupancy[edge]
    blocked = 0
    for shift in range(width):
        blocked |= busy >> shift  # khe s + shift bận thì không thể bắt đầu ở s
    last_start = slots - width
    return ~blocked & ((1 << (last_start + 1)) - 1)


def lowest(bits: int) -> int:
    """Vị trí bit 1 thấp nhất. Ví dụ lowest(0b1100) = 2."""
    return (bits & -bits).bit_length() - 1
