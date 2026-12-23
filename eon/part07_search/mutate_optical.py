"""Đột biến "optical": đổi đường quang (hoặc khe phổ) của một lightpath.

Với BVT, đổi đường quang cũng có thể là đổi tốc độ (xem part02/bvt_paths.py).

Lưu ý: khe ngẫu nhiên ở nhánh thứ hai chỉ có tác dụng "bỏ khe cũ". Decoder luôn tự chọn
khe theo ``least_fragmentation`` cho lightpath mới chứ không theo khe gợi ý.
"""

from __future__ import annotations

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.lightpath import LightpathGene


def mutate_optical(ctx, chrom: StrictChromosome) -> StrictChromosome:
    child = chrom.copy()
    if not child.lightpaths:
        return child
    i = ctx.rng.randrange(len(child.lightpaths))
    gene = child.lightpaths[i]
    options = len(ctx.instance.optical_paths[gene.ip_arc])
    if options > 1 and ctx.rng.random() < 0.65:
        others = [p for p in range(options) if p != gene.optical_path]
        child.lightpaths[i] = LightpathGene(gene.ip_arc, ctx.rng.choice(others), None)
    else:
        slot = ctx.rng.randrange(ctx.instance.slots)
        child.lightpaths[i] = LightpathGene(gene.ip_arc, gene.optical_path, slot)
    return child
