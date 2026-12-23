"""Chạy lại 2 giờ lưu lượng thật trên cấu hình vừa chọn."""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, Sequence

from eon.part05_dataset.requests import DEPARTURE, RequestStream
from eon.part05_dataset.topology import StaticTopology
from eon.part06_demands.slot_demands import SlotDemands
from eon.part11_simulation.admission import admit
from eon.part11_simulation.network_state import NetworkState


@dataclass
class WindowTally:
    offered: float = 0.0   # tích phân Gbps x thời gian của lưu lượng người dùng muốn
    carried: float = 0.0   # tích phân của lưu lượng thật sự chở được
    arrivals: int = 0
    blocked: Counter = field(default_factory=Counter)  # lý do -> số request

    @property
    def blocking(self) -> float:
        """Tỉ lệ lưu lượng bị chặn (theo khối lượng, không phải theo số request)."""
        return (self.offered - self.carried) / self.offered if self.offered else 0.0


def install_routes(
    topology: StaticTopology, demands: SlotDemands, routing_genes: Sequence[int],
    capacity: Dict[int, float],
) -> tuple[NetworkState, int]:
    """Đầu cửa sổ: đặt các demand theo đường thuật toán đã chọn. Trả về cả số bị rớt."""
    state, dropped = NetworkState(capacity, demands.allocator), 0
    for request in demands.offered:
        state.active[request.request_id] = request.bandwidth_gbps
    for d, request in enumerate(demands.requests):
        arcs = topology.arcs_for_path(demands.paths[d][routing_genes[d]])
        if state.fits(arcs, request.bandwidth_gbps):
            state.install(request, arcs, demands.peering_of.get(request.request_id))
        else:
            dropped += 1  # chỉ xảy ra ở mốc "held"
    return state, dropped


def replay(
    topology: StaticTopology, state: NetworkState, stream: RequestStream, start: float, end: float
) -> WindowTally:
    tally, now = WindowTally(), start
    offered, carried = state.offered, state.carried
    for event in stream.events_in(start, end):
        tally.offered += offered * (event.time - now)
        tally.carried += carried * (event.time - now)
        now = event.time
        if event.kind == DEPARTURE:
            state.remove(event.request)
        else:
            tally.arrivals += 1
            reason = admit(topology, state, event.request)
            if reason is not None:
                tally.blocked[reason] += 1
        offered, carried = state.offered, state.carried
    tally.offered += offered * (end - now)
    tally.carried += carried * (end - now)
    return tally
