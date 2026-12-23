"""Repair: sau khi đổi đường đi, sửa danh sách lightpath cho đủ dung lượng và trong rho."""

from __future__ import annotations

from eon.part01_objects.chromosome import StrictChromosome
from eon.part07_search.repair_bvt import repair_bvt
from eon.part07_search.repair_fixed import repair_fixed


def repair(ctx, chrom: StrictChromosome) -> StrictChromosome:
    return repair_bvt(ctx, chrom) if ctx.instance.has_variable_capacity else repair_fixed(ctx, chrom)
