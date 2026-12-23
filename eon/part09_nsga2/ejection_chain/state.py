"""Trạng thái dở dang của một chuỗi."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, FrozenSet, List

from eon.part01_objects.lightpath import LightpathGene


@dataclass
class ChainState:
    routes: List[int]            # đường đi của mọi demand sau các bước đã làm
    loads: Dict[int, float]      # tải từng link
    alloc: Dict[int, float]      # dung lượng đang cấp cho từng link
    touched: FrozenSet[int]      # link mà chuỗi đã chạm vào
    visited: FrozenSet[int]      # link đã từng là mục tiêu (cấm đẩy ngược về, tránh vòng lặp)
    moved: FrozenSet[int]        # demand đã chuyển
    target: int                  # link đang cần giảm tải
    root: int                    # link được bớt lightpath
    dropped: LightpathGene       # lightpath bị bớt
    d_q: int                     # q+ + q- thay đổi bao nhiêu
    d_r: int                     # số demand đổi đường thay đổi bao nhiêu
    depth: int = 0

    def overflow(self) -> Dict[int, float]:
        """{link quá tải: Gbps vượt}. Rỗng nghĩa là chuỗi đã hoàn tất."""
        out = {}
        for arc in self.touched:
            over = self.loads.get(arc, 0.0) - self.alloc.get(arc, 0.0)
            if over > 1e-9:
                out[arc] = over
        return out

    def badness(self):
        """Xếp hạng các chuỗi dở dang trong beam: càng ít quá tải càng tốt."""
        over = self.overflow()
        return (sum(over.values()), len(over), self.d_r, self.depth)
