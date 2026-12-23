"""Hai việc mà cả hai kiểu repair đều cần."""

from __future__ import annotations

from collections import Counter
from typing import Dict, List, Optional, Sequence, Tuple

from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LightpathGene


def gene_key(gene: LightpathGene) -> Tuple[int, int, Optional[int]]:
    return gene.ip_arc, gene.optical_path, gene.slot_hint


def group_by_link(genes: Sequence[LightpathGene]) -> Dict[int, List[LightpathGene]]:
    groups: Dict[int, List[LightpathGene]] = {}
    for gene in genes:
        groups.setdefault(gene.ip_arc, []).append(gene)
    return groups


def keep_within_rho(instance: StrictInstance, genes: List[LightpathGene]) -> List[LightpathGene]:
    """Nếu q+ + q- vượt rho thì trả lại bớt lightpath cũ vừa bị gỡ.

    Giữ thừa một lightpath cũ luôn hợp lệ (dung lượng chỉ cần >=), chỉ tốn thêm N.
    """
    old = Counter(gene_key(g) for g in instance.baseline.lightpaths)
    new = Counter(gene_key(g) for g in genes)
    added, removed = new - old, old - new
    distance = sum(added.values()) + sum(removed.values())
    if distance > instance.rho:
        lookup = {gene_key(g): g for g in instance.baseline.lightpaths}
        for key in removed.elements():
            genes.append(lookup[key])
            distance -= 1
            if distance <= instance.rho:
                break
    return genes
