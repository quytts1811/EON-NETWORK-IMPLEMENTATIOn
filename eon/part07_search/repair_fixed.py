"""Repair cho EON 100G cố định: chọn đúng SỐ LƯỢNG lightpath mỗi link cần.

Thứ tự ưu tiên trên từng link:
  1. gen của con trùng khít lightpath cũ,
  2. gen còn lại của con,
  3. lightpath cũ mà con đã bỏ,
  4. tạo lightpath mới (75% dùng lại đường quang của lightpath cũ).
"""

from __future__ import annotations

from typing import List

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.lightpath import LightpathGene
from eon.part07_search.repair_common import gene_key, group_by_link, keep_within_rho
from eon.part07_search.required_lightpaths import required_lightpaths


def repair_fixed(ctx, chrom: StrictChromosome) -> StrictChromosome:
    instance, rng = ctx.instance, ctx.rng
    required = required_lightpaths(instance, ctx.loads(chrom))
    own, old = group_by_link(chrom.lightpaths), group_by_link(instance.baseline.lightpaths)
    result: List[LightpathGene] = []
    for arc in sorted(required):
        need, available, old_here = required[arc], list(own.get(arc, [])), old.get(arc, [])
        selected: List[LightpathGene] = []
        for gene in old_here:                                    # 1
            if len(selected) >= need:
                break
            match = next((i for i, g in enumerate(available) if gene_key(g) == gene_key(gene)), None)
            if match is not None:
                selected.append(available.pop(match))
        while available and len(selected) < need:                # 2
            selected.append(available.pop(0))
        used = [gene_key(g) for g in selected]
        for gene in old_here:                                    # 3
            if len(selected) >= need:
                break
            if gene_key(gene) in used:
                used.remove(gene_key(gene))
            else:
                selected.append(gene)
        while len(selected) < need:                              # 4
            old_paths = [g.optical_path for g in old_here]
            choices = range(len(instance.optical_paths[arc]))
            path = rng.choice(old_paths) if old_paths and rng.random() < 0.75 else rng.choice(choices)
            selected.append(LightpathGene(arc, path, None))
        result.extend(selected)
    return StrictChromosome(list(chrom.routing_genes), keep_within_rho(instance, result))
