"""Nhận hay chặn một request mới đến giữa hai mốc?

Thử lần lượt các đường IP ứng viên, đường nào mọi link còn đủ chỗ thì nhận ngay.
Không đường nào đủ chỗ thì chặn. KHÔNG được mở thêm lightpath.
"""

from __future__ import annotations

from typing import Optional

from eon.part05_dataset.requests import Request
from eon.part05_dataset.topology import StaticTopology
from eon.part11_simulation.network_state import NetworkState


def admit(topology: StaticTopology, state: NetworkState, request: Request) -> Optional[str]:
    """Trả về ``None`` nếu nhận, hoặc lý do bị chặn."""
    gbps = request.bandwidth_gbps
    state.active[request.request_id] = gbps
    source, peering = request.src_ip, None
    if request.is_hypergiant:
        chosen = state.allocator.assign(request.hypergiant_id, request.dst_ip, gbps)
        if chosen is None:
            return "peering"
        source, peering = chosen.router, chosen.cdn_node_id

    candidates = topology.candidate_ip_paths.get((request.scope, source, request.dst_ip), [])
    for path in candidates:
        arcs = topology.arcs_for_path(path)
        if state.fits(arcs, gbps):
            state.install(request, arcs, peering)
            return None
    if peering is not None:
        state.allocator.release(peering, gbps)
    return "capacity" if candidates else "no_path"
