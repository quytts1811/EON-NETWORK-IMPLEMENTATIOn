"""Request của hypergiant vào mạng từ peering nào?

Luật tham lam: thử peering gần người dùng nhất trước, nhận nếu peering còn dung lượng
VÀ router của nó còn đủ transceiver.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional

from eon.part05_dataset.topology import Peering, StaticTopology
from eon.part06_demands.optical_distance import OpticalDistance

USABLE_GBPS = 50.0  # một lightpath 100G chỉ được dùng tối đa 50%


def accepts(allocated_gbps: float, new_gbps: float, peering: Peering) -> bool:
    total = allocated_gbps + new_gbps
    if total > peering.capacity_gbps + 1e-9:
        return False
    # Chia đôi vì mỗi lightpath cần một transceiver ở mỗi đầu.
    return math.ceil(total / USABLE_GBPS - 1e-9) <= peering.transceivers // 2


class PeeringAllocator:
    """Nhớ mỗi peering đang mang bao nhiêu Gbps."""

    def __init__(self, topology: StaticTopology, distance: OpticalDistance):
        self.topology = topology
        self.distance = distance
        self.allocated: Dict[str, float] = {}

    def nearest_first(self, hypergiant_id: str, dst_ip: int) -> List[Peering]:
        return sorted(
            self.topology.peerings_by_hg.get(hypergiant_id, []),
            key=lambda p: (self.distance.between(dst_ip, p.router), p.cdn_node_id),
        )

    def assign(self, hypergiant_id: str, dst_ip: int, gbps: float) -> Optional[Peering]:
        for peering in self.nearest_first(hypergiant_id, dst_ip):
            load = self.allocated.get(peering.cdn_node_id, 0.0)
            if accepts(load, gbps, peering):
                self.allocated[peering.cdn_node_id] = load + gbps
                return peering
        return None

    def release(self, cdn_node_id: str, gbps: float) -> None:
        remaining = self.allocated.get(cdn_node_id, 0.0) - gbps
        self.allocated[cdn_node_id] = remaining if remaining > 1e-9 else 0.0
