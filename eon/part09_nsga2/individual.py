"""Cá thể của NSGA-II: lời giải kèm ba mục tiêu, mức vi phạm, hạng và độ thưa."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.report import ConstraintReport

Objectives = Tuple[float, float, float]


def objectives_of(report: ConstraintReport) -> Objectives:
    """(N, q+ + q-, số demand đổi đường). Cả ba đều càng nhỏ càng tốt."""
    return (
        float(report.total_lightpaths),
        float(report.reconfiguration_distance),
        float(report.reroute_count),
    )


@dataclass
class Individual:
    chrom: StrictChromosome
    report: ConstraintReport
    objectives: Objectives
    violation: float        # 0 = khả thi
    rank: int = 0           # mặt Pareto thứ mấy (0 là tốt nhất)
    crowding: float = 0.0   # càng lớn thì vùng quanh nó càng thưa


def make_individual(chrom: StrictChromosome, report: ConstraintReport) -> Individual:
    violation = 0.0 if report.feasible else max(1e-9, float(report.violation_score))
    return Individual(chrom, report, objectives_of(report), violation)
