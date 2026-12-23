"""Chấm điểm thật: decoder + validator, có nhớ kết quả và có ngân sách.

Cùng một lời giải chỉ chấm một lần. Mỗi lần chấm thật trừ 1 vào ngân sách 3000.
"""

from __future__ import annotations

from typing import Callable, Dict, Optional

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.decoded_solution import DecodedSolution
from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.report import ConstraintReport
from eon.part03_assignment.decoder import SpectrumDecoder
from eon.part04_constraints.validator import StrictValidator


class Evaluator:
    def __init__(self, instance: StrictInstance, budget: int):
        self.instance = instance
        self.budget = budget
        self.used = 0
        self.decoder = SpectrumDecoder(instance)
        self.validator = StrictValidator(instance)
        self.cache: Dict[tuple, ConstraintReport] = {}
        # Lời giải tốt nhất theo thứ tự của GA (report.rank).
        self.best_chromosome: Optional[StrictChromosome] = None
        self.best_decoded: Optional[DecodedSolution] = None
        self.best_report: Optional[ConstraintReport] = None
        # NSGA-II gắn hàm nhận mọi lời giải mới vào đây (để nạp kho Pareto).
        self.on_new: Optional[Callable] = None

    def seen(self, chrom: StrictChromosome) -> bool:
        return self.instance.chromosome_key(chrom) in self.cache

    def can_evaluate(self, chrom: StrictChromosome) -> bool:
        return self.used < self.budget or self.seen(chrom)

    def evaluate(self, chrom: StrictChromosome) -> ConstraintReport:
        key = self.instance.chromosome_key(chrom)
        if key in self.cache:
            return self.cache[key]
        if self.used >= self.budget:
            raise RuntimeError("Đã hết ngân sách đánh giá")
        decoded = self.decoder.decode(chrom)
        report = self.validator.evaluate(decoded)
        self.used += 1
        self.cache[key] = report
        if self.best_report is None or report.rank() < self.best_report.rank():
            self.best_chromosome, self.best_decoded, self.best_report = chrom.copy(), decoded, report
        if self.on_new is not None:
            self.on_new(chrom, decoded, report)
        return report
