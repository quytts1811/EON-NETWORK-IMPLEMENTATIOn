"""Đổi đường quang hoặc tốc độ cho những lightpath mới không tìm được khe.

Repair chọn đường quang bằng bốc thăm. GA và NSGA-II thử hàng nghìn lần nên bốc trượt cũng
không sao. GNN chỉ thử vài chục lần, nên phải biết: đường này hết khe thì thử đường khác.
"""

from __future__ import annotations

from collections import Counter
from typing import List, Optional

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LightpathGene
from eon.part03_assignment.assign_lightpath import assign_lightpath
from eon.part03_assignment.occupancy import Occupancy, new_occupancy, reserve
from eon.part07_search.repair_common import gene_key


def _try(instance: StrictInstance, gene: LightpathGene, occupancy: Occupancy) -> bool:
    placed = assign_lightpath(instance, gene, occupancy)
    if placed is not None:
        width = instance.slot_width(placed.ip_arc, placed.optical_path)
        reserve(occupancy, instance.optical_edges_for(placed), placed.slot, width)
    return placed is not None


def _first_that_fits(instance: StrictInstance, gene: LightpathGene, occupancy) -> Optional[LightpathGene]:
    """Thử đúng gen đó, rồi các kiểu khác có dung lượng ít nhất bằng nó."""
    need = instance.lp_capacity(gene.ip_arc, gene.optical_path)
    options = range(len(instance.optical_paths[gene.ip_arc]))
    others = [i for i in options if instance.lp_capacity(gene.ip_arc, i) >= need and i != gene.optical_path]
    others.sort(key=lambda i: instance.slot_width(gene.ip_arc, i) * len(instance.optical_paths[gene.ip_arc][i]))
    for path in [gene.optical_path, *others]:
        candidate = LightpathGene(gene.ip_arc, path, gene.slot_hint if path == gene.optical_path else None)
        if _try(instance, candidate, occupancy):
            return candidate
    return None


def place_new_lightpaths(instance: StrictInstance, chrom: StrictChromosome) -> StrictChromosome:
    """Duyệt lightpath mới theo đúng thứ tự của decoder, gen nào kẹt thì thay."""
    occupancy = new_occupancy()
    for gene in instance.baseline.lightpaths:
        width = instance.slot_width(gene.ip_arc, gene.optical_path)
        reserve(occupancy, instance.optical_edges_for(gene), gene.slot_hint, width)
    reusable = Counter(gene_key(g) for g in instance.baseline.lightpaths)
    genes: List[LightpathGene] = []
    for gene in chrom.lightpaths:
        if reusable[gene_key(gene)] > 0:
            reusable[gene_key(gene)] -= 1
            genes.append(gene)
        else:
            genes.append(_first_that_fits(instance, gene, occupancy) or gene)
    return StrictChromosome(chrom.routing_genes, genes)
