"""Kho Pareto: giữ mọi lời giải khả thi chưa bị trội mà tìm kiếm từng gặp."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.decoded_solution import DecodedSolution
from eon.part01_objects.report import ConstraintReport
from eon.part09_nsga2.crowding import assign_crowding
from eon.part09_nsga2.dominance import dominates
from eon.part09_nsga2.individual import Objectives, make_individual, objectives_of


@dataclass
class ArchiveEntry:
    chrom: StrictChromosome
    decoded: DecodedSolution
    report: ConstraintReport
    objectives: Objectives


class ParetoArchive:
    def __init__(self, max_size: int = 200):
        self.max_size = max_size
        self.entries: List[ArchiveEntry] = []
        self.changed = False

    def offer(self, chrom: StrictChromosome, decoded: DecodedSolution, report: ConstraintReport) -> None:
        """Được gọi với MỌI lời giải mới chấm xong."""
        if not report.feasible:
            return
        new = objectives_of(report)
        if any(e.objectives == new or dominates(e.objectives, new) for e in self.entries):
            return
        self.entries = [e for e in self.entries if not dominates(new, e.objectives)]
        self.entries.append(ArchiveEntry(chrom.copy(), decoded, report, new))
        self.changed = True
        if len(self.entries) > self.max_size:
            self._drop_most_crowded()

    def _drop_most_crowded(self) -> None:
        members = [make_individual(e.chrom, e.report) for e in self.entries]
        assign_crowding(members)
        order = sorted(range(len(members)), key=lambda i: members[i].crowding, reverse=True)
        keep = set(order[: self.max_size])
        self.entries = [e for i, e in enumerate(self.entries) if i in keep]
