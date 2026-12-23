"""Topology: phần của mạng không đổi trong suốt 12 mốc."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, FrozenSet, List, Optional, Sequence, Tuple

from eon.part01_objects.lightpath import Arc
from eon.part02_spectrum.bvt_paths import BvtTables
from eon.part02_spectrum.grid import SpectrumConfig


@dataclass(frozen=True)
class Peering:
    """Nơi một hypergiant (HG) nối vào mạng."""

    cdn_node_id: str
    hypergiant_id: str
    router: int
    capacity_gbps: float
    transceivers: int


@dataclass
class StaticTopology:
    optical_nodes: List[int]
    optical_edges: List[Tuple[int, int, float]]
    ip_to_optical: Dict[int, int]
    transceivers: Dict[int, int]                 # router -> số transceiver
    ip_arcs: List[Arc]                           # 70 link IP vô hướng
    arc_index: Dict[Arc, int]
    arc_link_id: Dict[int, str]                  # chỉ số -> "ip_link_k" trong dataset
    local_arcs: FrozenSet[int]                   # link nối hai router cùng trạm
    optical_paths: List[List[List[int]]]         # [link IP][đường quang]
    candidate_ip_paths: Dict[Tuple[str, int, int], List[List[int]]]  # (phạm vi, nguồn, đích)
    peerings_by_hg: Dict[str, List[Peering]]
    y0_lightpaths: Dict[int, int]                # link IP -> số lightpath ban đầu
    y0_optical_path: Dict[int, int] = field(default_factory=dict)
    spectrum: Optional[SpectrumConfig] = None    # gắn bởi part02/apply_network.py
    bvt: Optional[BvtTables] = None              # chỉ có khi dùng BVT

    def arcs_for_path(self, path: Sequence[int]) -> List[int]:
        """Dãy router -> dãy chỉ số link IP."""
        return [self.arc_index[(u, v) if u <= v else (v, u)] for u, v in zip(path, path[1:])]

    def is_local(self, arc: int) -> bool:
        return arc in self.local_arcs

    def optical_edges_of(self, arc: int, path_index: int) -> List[Arc]:
        path = self.optical_paths[arc][path_index]
        return [(a, b) if a <= b else (b, a) for a, b in zip(path, path[1:])]
