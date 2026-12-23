"""Lưới an toàn: mốc nào GNN không ra được lời giải hợp lệ thì gọi NSGA-II cho riêng mốc đó.

Một mốc hỏng kéo theo các mốc sau: mạng đứng yên trong khi lưu lượng đổi, mà mỗi mốc chỉ
được sửa rho lightpath, nên càng về sau càng khó đuổi kịp.
"""

from __future__ import annotations

from typing import Callable, Optional

from eon.part10_rolling.controller import Solver


def with_fallback(fast: Solver, careful: Solver, on_rescue: Optional[Callable[[int], None]] = None) -> Solver:
    """``on_rescue(mốc)`` được gọi mỗi khi phải nhờ ``careful``."""

    def solver(instance, previous):
        result = fast(instance, previous)
        if result.report.feasible:
            return result
        if on_rescue is not None:
            on_rescue(instance.slot_index)
        rescue = careful(instance, previous)
        rescue.runtime_s += result.runtime_s
        return rescue

    return solver
