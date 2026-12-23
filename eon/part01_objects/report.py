"""Phiếu chấm điểm một lời giải: vi phạm gì, tốn bao nhiêu.

Validator (part04) điền phiếu này. Mọi trường ``*_violations`` phải bằng 0 thì
lời giải mới khả thi.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Tuple

from eon.part01_objects.weights import DEFAULT_OBJECTIVE_WEIGHTS, ObjectiveWeights


@dataclass
class ConstraintReport:
    feasible: bool
    total_lightpaths: int                 # N
    delay_cost: float                     # tổng Gbps x số chặng
    flow_violations: int = 0
    capacity_violations: int = 0
    capacity_excess: float = 0.0          # Gbps vượt dung lượng
    mapping_violations: int = 0
    spectrum_violations: int = 0
    mbb_spectrum_violations: int = 0      # mbb = make-before-break
    mbb_capacity_violations: int = 0
    reconfiguration_distance: int = 0     # q+ + q-
    reconfiguration_violations: int = 0   # phần vượt ngân sách rho
    added_lightpaths: int = 0             # q+
    removed_lightpaths: int = 0           # q-
    decode_failures: int = 0
    notes: List[str] = field(default_factory=list)
    transceiver_violations: int = 0
    transceiver_excess: int = 0
    local_lightpaths: int = 0
    reroute_count: int = 0                # R, chỉ là mục tiêu, không phải ràng buộc
    weights: ObjectiveWeights = DEFAULT_OBJECTIVE_WEIGHTS

    @property
    def violation_score(self) -> float:
        """Tổng mức vi phạm. Có thêm phần "vượt bao nhiêu" để hai lời giải cùng
        vi phạm một chỗ vẫn phân biệt được cái nào gần khả thi hơn."""
        return (
            self.flow_violations
            + self.capacity_violations
            + self.mapping_violations
            + self.spectrum_violations
            + self.mbb_spectrum_violations
            + self.mbb_capacity_violations
            + self.transceiver_violations
            + self.reconfiguration_violations
            + self.decode_failures
            + self.capacity_excess / 80.0
            + self.transceiver_excess / 10.0
        )

    @property
    def objective_cost(self) -> float:
        w = self.weights
        return (
            w.alpha * self.total_lightpaths
            + w.gamma * self.reconfiguration_distance
            + w.delta * self.reroute_count
        )

    def rank(self) -> Tuple[float, ...]:
        """Khoá so sánh của GA (nhỏ hơn là tốt hơn).

        Lời giải khả thi luôn đứng trước lời giải vi phạm (quy tắc Deb).
        """
        if self.feasible:
            return (0.0, self.objective_cost, float(self.reconfiguration_distance), self.delay_cost)
        return (1.0, self.violation_score, self.objective_cost, float(self.reconfiguration_distance))
