"""Lời giải sau khi decoder đã cấp phổ (part03)."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.lightpath import LightpathAllocation


@dataclass
class DecodedSolution:
    chromosome: StrictChromosome
    allocations: List[LightpathAllocation]
    decode_failures: int = 0  # số lightpath không tìm được khối khe trống
    decode_notes: List[str] = field(default_factory=list)
