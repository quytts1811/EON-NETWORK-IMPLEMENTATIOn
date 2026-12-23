"""Nhiễm sắc thể: một lời giải ở dạng mà GA, NSGA-II và GNN cùng dùng."""

from __future__ import annotations

from dataclasses import dataclass
from typing import List

from eon.part01_objects.lightpath import LightpathGene


@dataclass
class StrictChromosome:
    """Gồm hai phần:

    * ``routing_genes[d] = k``: demand ``d`` đi theo đường IP ứng viên thứ ``k``.
    * ``lightpaths``: danh sách lightpath cần có, độ dài thay đổi được.
    """

    routing_genes: List[int]
    lightpaths: List[LightpathGene]

    def copy(self) -> "StrictChromosome":
        return StrictChromosome(list(self.routing_genes), list(self.lightpaths))
