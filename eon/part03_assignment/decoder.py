"""Decoder: nhiễm sắc thể -> cấu hình có khe phổ cụ thể.

Điểm mấu chốt là make-before-break (dựng cái mới xong mới gỡ cái cũ): phổ của TOÀN BỘ
mạng cũ z0 vẫn bị coi là bận trong lúc tìm chỗ cho lightpath mới, kể cả của những
lightpath sắp bị gỡ.
"""

from __future__ import annotations

from collections import Counter
from typing import List

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.decoded_solution import DecodedSolution
from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LightpathAllocation, LightpathGene
from eon.part03_assignment.assign_lightpath import assign_lightpath
from eon.part03_assignment.occupancy import new_occupancy, reserve


class SpectrumDecoder:
    def __init__(self, instance: StrictInstance):
        self.instance = instance

    def _reserve(self, occupancy, alloc: LightpathAllocation) -> None:
        width = self.instance.slot_width(alloc.ip_arc, alloc.optical_path)
        reserve(occupancy, self.instance.optical_edges_for(alloc), alloc.slot, width)

    def decode(self, chrom: StrictChromosome) -> DecodedSolution:
        baseline = self.instance.baseline_signatures

        # Bước 1: khoá phổ của mọi lightpath cũ.
        occupancy = new_occupancy()
        for arc, path, slot in baseline.elements():
            self._reserve(occupancy, LightpathAllocation(arc, path, slot))

        # Bước 2: gen trùng khít một lightpath cũ thì giữ nguyên, không tốn q.
        reusable = Counter(baseline)
        allocations: List[LightpathAllocation] = []
        new_genes: List[LightpathGene] = []
        for gene in chrom.lightpaths:
            key = (gene.ip_arc, gene.optical_path, gene.slot_hint)
            if gene.slot_hint is not None and reusable[key] > 0:
                reusable[key] -= 1
                allocations.append(LightpathAllocation(*key))
            else:
                new_genes.append(gene)

        # Bước 3: các gen còn lại là lightpath mới, lần lượt tìm khối trống.
        failures, notes = 0, []
        for gene in new_genes:
            placed = assign_lightpath(self.instance, gene, occupancy)
            if placed is None:
                failures += 1
                notes.append(f"hết khe cho link IP {gene.ip_arc}, đường quang {gene.optical_path}")
            else:
                allocations.append(placed)
                self._reserve(occupancy, placed)
        return DecodedSolution(chrom, allocations, failures, notes)
