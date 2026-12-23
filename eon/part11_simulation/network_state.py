"""Mạng trong một cửa sổ 2 giờ: dung lượng cố định, tải thay đổi theo request."""

from __future__ import annotations

from typing import Dict, Optional, Sequence, Tuple

from eon.part05_dataset.requests import Request
from eon.part06_demands.peering import PeeringAllocator

TOLERANCE = 1e-9


class NetworkState:
    def __init__(self, capacity: Dict[int, float], allocator: PeeringAllocator):
        self.capacity = capacity                       # link IP -> Gbps
        self.allocator = allocator
        self.load: Dict[int, float] = {}
        self.active: Dict[str, float] = {}             # mọi request đang sống, kể cả bị chặn
        self.route_of: Dict[str, Tuple[int, ...]] = {}  # chỉ request đang được phục vụ
        self.peering_of: Dict[str, str] = {}

    @property
    def offered(self) -> float:
        """Gbps mà người dùng đang muốn."""
        return sum(self.active.values())

    @property
    def carried(self) -> float:
        """Gbps mà mạng đang thật sự chở."""
        return sum(self.active[r] for r in self.route_of if r in self.active)

    def fits(self, arcs: Sequence[int], gbps: float) -> bool:
        return all(
            self.load.get(a, 0.0) + gbps <= self.capacity.get(a, 0.0) + TOLERANCE for a in arcs
        )

    def install(self, request: Request, arcs: Sequence[int], peering: Optional[str]) -> None:
        for arc in arcs:
            self.load[arc] = self.load.get(arc, 0.0) + request.bandwidth_gbps
        self.route_of[request.request_id] = tuple(arcs)
        if peering is not None:
            self.peering_of[request.request_id] = peering

    def remove(self, request: Request) -> None:
        self.active.pop(request.request_id, None)
        arcs = self.route_of.pop(request.request_id, None)
        if arcs is None:
            return  # request này đã bị chặn từ đầu nên không giữ gì
        for arc in arcs:
            self.load[arc] = max(0.0, self.load.get(arc, 0.0) - request.bandwidth_gbps)
        peering = self.peering_of.pop(request.request_id, None)
        if peering is not None:
            self.allocator.release(peering, request.bandwidth_gbps)
