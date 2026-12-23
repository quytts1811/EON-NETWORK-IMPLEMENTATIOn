"""Instance: toàn bộ đề bài của MỘT mốc tái tối ưu.

Gồm mạng quang, mạng IP, demand, và trạng thái mạng hiện tại z0 (``baseline``).
Mọi thuật toán (GA, NSGA-II, GNN) đều nhận đúng một object này.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from functools import cached_property
from typing import Any, Dict, FrozenSet, List, Optional, Tuple

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.demand import DemandSpec
from eon.part01_objects.lightpath import Arc, LightpathAllocation, LightpathGene, Signature
from eon.part01_objects.weights import DEFAULT_OBJECTIVE_WEIGHTS, ObjectiveWeights

# "Không giới hạn" số thay đổi, dùng cho mốc 0 (rho là số nguyên nên không dùng inf).
RHO_UNLIMITED = 10 ** 9


@dataclass
class StrictInstance:
    # --- tầng quang
    optical_edges: List[Tuple[int, int, float]]  # sợi quang (u, v, km), u <= v
    slots: int                                   # số khe phổ trên mỗi sợi
    # --- tầng IP
    ip_arcs: List[Arc]                           # link IP vô hướng (u, v), u <= v
    ip_to_optical: Dict[int, int]                # router đặt tại nút quang nào
    optical_paths: List[List[List[int]]]         # [link IP][đường quang] -> dãy nút quang
    widths: List[List[int]]                      # [link IP][đường quang] -> số khe chiếm
    # --- lưu lượng
    demands: List[DemandSpec]
    demand_paths: List[List[List[int]]]          # [demand][đường IP] -> dãy router
    # --- trạng thái hiện tại
    baseline: StrictChromosome                   # z0: cấu hình mạng đang chạy
    rho: int                                     # tối đa bao nhiêu lightpath thêm + gỡ
    previous_routes: Dict[str, Tuple[int, ...]] = field(default_factory=dict)  # id demand -> đường cũ
    # --- thiết bị
    capacity: float = 50.0                       # Gbps dùng được của một lightpath 100G
    capacities: Optional[List[List[float]]] = None  # BVT: Gbps dùng được [link IP][đường quang]
    transceivers: Dict[int, int] = field(default_factory=dict)  # router -> số transceiver
    local_arcs: FrozenSet[int] = frozenset()     # link IP nối hai router cùng trạm
    # --- khác
    objective_weights: ObjectiveWeights = DEFAULT_OBJECTIVE_WEIGHTS
    slot_index: Optional[int] = None             # mốc thứ mấy (0..11)

    # ---- dung lượng và độ rộng của một lightpath --------------------------
    @property
    def has_variable_capacity(self) -> bool:
        """True khi dùng BVT: mỗi lightpath một tốc độ."""
        return self.capacities is not None

    def lp_capacity(self, arc: int, path: int) -> float:
        """Gbps dùng được của một lightpath trên (link IP, đường quang)."""
        return self.capacity if self.capacities is None else self.capacities[arc][path]

    def max_lp_capacity(self, arc: int) -> float:
        """Dung lượng lớn nhất một lightpath trên link IP này có thể đạt."""
        return self.capacity if self.capacities is None else self._best_capacity[arc]

    @cached_property
    def _best_capacity(self) -> List[float]:
        return [max(row) for row in self.capacities]

    def slot_width(self, arc: int, path: int) -> int:
        """Số khe liền nhau một lightpath trên (link IP, đường quang) chiếm."""
        return self.widths[arc][path]

    # ---- tra cứu ----------------------------------------------------------
    def arc_lookup(self) -> Dict[Arc, int]:
        """(u, v) -> chỉ số link IP. Link vô hướng nên (v, u) cho cùng kết quả."""
        lookup = {arc: index for index, arc in enumerate(self.ip_arcs)}
        for (u, v), index in list(lookup.items()):
            lookup.setdefault((v, u), index)
        return lookup

    def optical_edges_for(self, alloc: LightpathGene | LightpathAllocation) -> List[Arc]:
        """Các sợi quang mà lightpath đi qua, viết theo dạng (nhỏ, lớn)."""
        path = self.optical_paths[alloc.ip_arc][alloc.optical_path]
        return [(a, b) if a <= b else (b, a) for a, b in zip(path, path[1:])]

    @cached_property
    def baseline_signatures(self) -> Counter[Signature]:
        """Các lightpath của z0 ở dạng căn cước. Chỉ tính một lần vì mọi lần chấm đều cần."""
        return Counter(
            (g.ip_arc, g.optical_path, int(g.slot_hint))
            for g in self.baseline.lightpaths
            if g.slot_hint is not None
        )

    def chromosome_key(self, chrom: StrictChromosome) -> Tuple[Any, ...]:
        """Khoá nhận diện hai nhiễm sắc thể giống nhau (thứ tự lightpath không quan trọng)."""
        return (
            tuple(chrom.routing_genes),
            tuple(sorted(
                (g.ip_arc, g.optical_path, -1 if g.slot_hint is None else g.slot_hint)
                for g in chrom.lightpaths
            )),
        )
