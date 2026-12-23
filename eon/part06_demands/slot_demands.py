"""Request đang sống tại mốc tái tối ưu -> danh sách demand có đủ nguồn, đích, đường đi."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Sequence

from eon.part01_objects.demand import DemandSpec
from eon.part05_dataset.requests import Request
from eon.part05_dataset.topology import Peering, StaticTopology
from eon.part06_demands.optical_distance import OpticalDistance
from eon.part06_demands.peering import PeeringAllocator


@dataclass
class SlotDemands:
    offered: List[Request]                       # mọi request đang sống, kể cả bị loại
    allocator: PeeringAllocator
    requests: List[Request] = field(default_factory=list)       # request thành demand
    specs: List[DemandSpec] = field(default_factory=list)
    paths: List[List[List[int]]] = field(default_factory=list)  # đường IP ứng viên
    peering_of: Dict[str, str] = field(default_factory=dict)    # id request -> peering
    no_peering: List[Request] = field(default_factory=list)
    no_path: List[Request] = field(default_factory=list)


def _assign_all(allocator: PeeringAllocator, requests: Sequence[Request]) -> Dict[str, Peering]:
    """Từng hypergiant một, request to xếp trước vì khó tìm chỗ hơn."""
    order = sorted(requests, key=lambda r: (r.hypergiant_id, -r.bandwidth_gbps, r.request_id))
    chosen = {}
    for r in order:
        peering = allocator.assign(r.hypergiant_id, r.dst_ip, r.bandwidth_gbps)
        if peering is not None:
            chosen[r.request_id] = peering
    return chosen


def build_slot_demands(
    topology: StaticTopology, distance: OpticalDistance, active: Sequence[Request]
) -> SlotDemands:
    allocator = PeeringAllocator(topology, distance)
    chosen = _assign_all(allocator, [r for r in active if r.is_hypergiant])
    result = SlotDemands(offered=list(active), allocator=allocator)
    for r in active:
        if r.is_hypergiant and r.request_id not in chosen:
            result.no_peering.append(r)
            continue
        source = chosen[r.request_id].router if r.is_hypergiant else r.src_ip
        candidates = topology.candidate_ip_paths.get((r.scope, source, r.dst_ip))
        if not candidates:
            result.no_path.append(r)
            if r.is_hypergiant:
                allocator.release(chosen[r.request_id].cdn_node_id, r.bandwidth_gbps)
            continue
        if r.is_hypergiant:
            result.peering_of[r.request_id] = chosen[r.request_id].cdn_node_id
        result.requests.append(r)
        result.specs.append(DemandSpec(r.request_id, source, r.dst_ip, r.bandwidth_gbps))
        result.paths.append([list(path) for path in candidates])
    return result
