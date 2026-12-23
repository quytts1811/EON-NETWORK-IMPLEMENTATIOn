"""C1 - Luồng: mỗi demand đi đúng một đường IP, từ đúng nguồn tới đúng đích.

Tiện thể cộng luôn tải (Gbps) lên từng link IP, vì C2 và C6 đều cần.
"""

from __future__ import annotations

from collections import defaultdict
from typing import Dict, Tuple

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import Arc


def route_loads(
    instance: StrictInstance, arc_index: Dict[Arc, int], chrom: StrictChromosome
) -> Tuple[int, Dict[int, float], float]:
    """Trả về (số vi phạm, tải trên từng link IP, tổng Gbps x số chặng)."""
    loads: Dict[int, float] = defaultdict(float)
    violations, delay = 0, 0.0
    if len(chrom.routing_genes) != len(instance.demands):
        violations += abs(len(chrom.routing_genes) - len(instance.demands)) + 1
    for d, demand in enumerate(instance.demands):
        if d >= len(chrom.routing_genes):
            violations += 1
            continue
        choice = chrom.routing_genes[d]
        candidates = instance.demand_paths[d]
        if not 0 <= choice < len(candidates):
            violations += 1
            continue
        path = candidates[choice]
        if len(path) < 2 or path[0] != demand.source or path[-1] != demand.destination:
            violations += 1
            continue
        delay += demand.bandwidth * (len(path) - 1)
        for hop in zip(path, path[1:]):
            arc = arc_index.get(hop)
            if arc is None:
                violations += 1
            else:
                loads[arc] += demand.bandwidth
    return violations, loads, delay
