"""Repair cho BVT: chọn lightpath tới khi đủ GBPS (vì mỗi lightpath một tốc độ).

Cùng thứ tự ưu tiên với repair_fixed. Lightpath mới lấy tốc độ NHỎ NHẤT đủ bù phần còn
thiếu, để không tốn phổ cho dung lượng chẳng ai dùng.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LightpathGene
from eon.part07_search.repair_common import gene_key, group_by_link, keep_within_rho


def rates_by_physical_path(instance: StrictInstance, arc: int) -> List[List[int]]:
    """Gom các chỉ số cùng đường quang vật lý, tốc độ tăng dần."""
    groups: Dict[Tuple[int, ...], List[int]] = {}
    for index, path in enumerate(instance.optical_paths[arc]):
        groups.setdefault(tuple(path), []).append(index)
    return [sorted(g, key=lambda i: (instance.lp_capacity(arc, i), i)) for g in groups.values()]


def _new_gene(ctx, arc: int, deficit: float, old_here: List[LightpathGene]) -> LightpathGene:
    groups = rates_by_physical_path(ctx.instance, arc)
    old_groups = [g for g in groups if any(gene.optical_path in g for gene in old_here)]
    if old_groups and ctx.rng.random() < 0.75:
        group = ctx.rng.choice(old_groups)
    else:
        group = ctx.rng.choice(groups)
    enough = (i for i in group if ctx.instance.lp_capacity(arc, i) >= deficit)
    return LightpathGene(arc, next(enough, group[-1]), None)


def repair_bvt(ctx, chrom: StrictChromosome) -> StrictChromosome:
    instance, loads = ctx.instance, ctx.loads(chrom)
    own, old = group_by_link(chrom.lightpaths), group_by_link(instance.baseline.lightpaths)
    result: List[LightpathGene] = []
    for arc in sorted(arc for arc, load in loads.items() if load > 1e-9):
        need, have = loads[arc] - 1e-9, 0.0
        available, old_here = list(own.get(arc, [])), old.get(arc, [])
        selected: List[LightpathGene] = []

        def take(gene: LightpathGene) -> float:
            selected.append(gene)
            return instance.lp_capacity(gene.ip_arc, gene.optical_path)

        for gene in old_here:                                    # 1
            if have >= need:
                break
            match = next((i for i, g in enumerate(available) if gene_key(g) == gene_key(gene)), None)
            if match is not None:
                have += take(available.pop(match))
        while available and have < need:                         # 2
            have += take(available.pop(0))
        used = [gene_key(g) for g in selected]
        for gene in old_here:                                    # 3
            if have >= need:
                break
            if gene_key(gene) in used:
                used.remove(gene_key(gene))
            else:
                have += take(gene)
        while have < need:                                       # 4
            have += take(_new_gene(ctx, arc, need - have, old_here))
        result.extend(selected)
    return StrictChromosome(list(chrom.routing_genes), keep_within_rho(instance, result))
