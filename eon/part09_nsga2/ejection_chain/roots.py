"""Bước 1: chọn link gốc, nơi bớt một lightpath là rẻ nhất.

    T_e = tải của link - dung lượng còn lại sau khi bớt một lightpath

T_e là lượng Gbps bắt buộc phải chuyển đi. Ưu tiên lightpath mới thêm so với z0 (bớt nó
còn giảm được q), rồi T_e nhỏ, nhiều demand chuyển được, nhiều demand mới.
"""

from __future__ import annotations

from collections import Counter
from typing import Dict, List, Tuple

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.lightpath import LightpathGene
from eon.part07_search.repair_common import gene_key, group_by_link


def is_added(ctx, chrom: StrictChromosome, gene: LightpathGene) -> bool:
    """Lightpath này không có trong z0?"""
    key = gene_key(gene)
    old = Counter(gene_key(g) for g in ctx.instance.baseline.lightpaths)
    return Counter(gene_key(g) for g in chrom.lightpaths)[key] > old[key]


def _movable(ctx, chrom: StrictChromosome, arc: int) -> List[int]:
    """Demand trên link này và có ít nhất một đường khác né được nó."""
    return [
        d for d, route in enumerate(chrom.routing_genes)
        if arc in ctx.routes.arcs[d][route]
        and any(arc not in arcs for r, arcs in enumerate(ctx.routes.arcs[d]) if r != route)
    ]


def rank_roots(
    ctx, chrom: StrictChromosome, loads: Dict[int, float], alloc: Dict[int, float]
) -> List[Tuple[int, LightpathGene]]:
    """[(link gốc, lightpath sẽ bớt)], tốt nhất trước."""
    instance = ctx.instance
    old = Counter(gene_key(g) for g in instance.baseline.lightpaths)
    now = Counter(gene_key(g) for g in chrom.lightpaths)

    def capacity(gene: LightpathGene) -> float:
        return instance.lp_capacity(gene.ip_arc, gene.optical_path)

    rows = []
    for arc, genes in group_by_link(chrom.lightpaths).items():
        added = [g for g in genes if now[gene_key(g)] > old[gene_key(g)]]
        drop = min(added or genes, key=lambda g: (capacity(g), g.optical_path))
        t_e = loads.get(arc, 0.0) - (alloc[arc] - capacity(drop))
        if t_e <= 1e-9:
            continue  # lightpath này vốn đang thừa, để repair tự quyết
        movable = _movable(ctx, chrom, arc)
        if movable:
            fresh = sum(instance.demands[d].id not in instance.previous_routes for d in movable)
            order = (0 if added else 1, t_e / capacity(drop), -len(movable), -fresh, arc)
            rows.append((order, arc, drop))
    return [(arc, drop) for _, arc, drop in sorted(rows, key=lambda row: row[0])]


def pick_roots(ctx, ranked: List[Tuple[int, LightpathGene]]) -> List[Tuple[int, LightpathGene]]:
    """Bốc 3 gốc trong 8 gốc đầu bảng; hạng i có trọng số 1/i."""
    pool, chosen = ranked[: ctx.cfg.ec_root_pool], []
    while pool and len(chosen) < ctx.cfg.ec_max_roots:
        weights = [1.0 / (i + 1) for i in range(len(pool))]
        chosen.append(pool.pop(ctx.rng.choices(range(len(pool)), weights=weights)[0]))
    return chosen
