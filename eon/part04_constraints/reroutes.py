"""R - số demand cũ bị đổi đường IP. Đây là MỤC TIÊU cần giảm, không phải ràng buộc."""

from __future__ import annotations

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.instance import StrictInstance


def count_reroutes(instance: StrictInstance, chrom: StrictChromosome) -> int:
    count = 0
    for d, demand in enumerate(instance.demands):
        old = instance.previous_routes.get(demand.id)
        if old is None or d >= len(chrom.routing_genes):
            continue  # demand mới thì không tính là đổi đường
        candidates = instance.demand_paths[d]
        choice = chrom.routing_genes[d]
        if 0 <= choice < len(candidates) and tuple(candidates[choice]) != tuple(old):
            count += 1
    return count
