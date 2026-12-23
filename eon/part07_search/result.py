"""Thứ mà mọi bộ giải (GA, NSGA-II, GNN) trả về cho bộ điều khiển ở part10."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Tuple

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.decoded_solution import DecodedSolution
from eon.part01_objects.report import ConstraintReport


@dataclass
class SolveResult:
    chromosome: StrictChromosome
    decoded: DecodedSolution
    report: ConstraintReport
    evaluations: int = 0
    generations: int = 0
    runtime_s: float = 0.0
    final_population: List[StrictChromosome] = field(default_factory=list)  # mồi cho mốc sau
    pareto_front: List[Tuple[float, ...]] = field(default_factory=list)     # chỉ NSGA-II và GNN
