"""Mạng thật chỉ chạy MỘT cấu hình: chọn lời giải nào trên mặt Pareto?

* ``lex``   - ít lightpath nhất, hoà thì ít thay đổi hơn, hoà nữa thì ít đổi đường hơn.
* ``ideal`` - gần điểm lý tưởng nhất. Điểm lý tưởng ghép giá trị tốt nhất của từng mục
  tiêu; khoảng cách tính sau khi đưa mỗi mục tiêu về thang 0..1.
"""

from __future__ import annotations

import math
from typing import List, Tuple

from eon.part09_nsga2.archive import ArchiveEntry


def lex_key(entry: ArchiveEntry) -> Tuple[float, ...]:
    return (*entry.objectives, entry.report.delay_cost)


def distance_to_ideal(entry: ArchiveEntry, entries: List[ArchiveEntry]) -> float:
    total = 0.0
    for k, value in enumerate(entry.objectives):
        best = min(e.objectives[k] for e in entries)
        worst = max(e.objectives[k] for e in entries)
        if worst > best:
            total += ((value - best) / (worst - best)) ** 2
    return math.sqrt(total)


def choose(entries: List[ArchiveEntry], selection: str) -> ArchiveEntry:
    if selection == "lex":
        return min(entries, key=lex_key)
    if selection == "ideal":
        return min(entries, key=lambda e: (distance_to_ideal(e, entries), lex_key(e)))
    raise ValueError(f"Không có cách chọn {selection!r}")
