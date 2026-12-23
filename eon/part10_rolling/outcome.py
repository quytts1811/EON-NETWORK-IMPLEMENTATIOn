"""Kết quả của một mốc sau khi bộ điều khiển đã quyết."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.decoded_solution import DecodedSolution
from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.report import ConstraintReport
from eon.part04_constraints.c2_capacity import arc_supply

SOLVED = "solved"
HELD = "held"  # không tìm được cấu hình khả thi nên giữ nguyên mạng cũ


@dataclass
class SlotOutcome:
    slot_index: int
    status: str
    instance: StrictInstance
    chromosome: StrictChromosome
    decoded: DecodedSolution
    report: ConstraintReport
    evaluations: int = 0
    runtime_s: float = 0.0
    final_population: List[StrictChromosome] = field(default_factory=list)
    pareto_front: List[Tuple[float, ...]] = field(default_factory=list)

    @property
    def link_capacity(self) -> Dict[int, float]:
        """Gbps dùng được trên mỗi link IP trong 2 giờ tới."""
        return arc_supply(self.instance, ((a.ip_arc, a.optical_path) for a in self.decoded.allocations))
