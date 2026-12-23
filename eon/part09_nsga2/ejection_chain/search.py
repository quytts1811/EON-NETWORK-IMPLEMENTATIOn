"""Tìm các chuỗi hoàn tất từ một gốc, bằng beam search (mỗi tầng giữ 5 chuỗi tốt nhất)."""

from __future__ import annotations

from typing import Dict, List

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.lightpath import LightpathGene
from eon.part09_nsga2.ejection_chain.moves import apply_move, pick_demands, pick_routes
from eon.part09_nsga2.ejection_chain.roots import is_added
from eon.part09_nsga2.ejection_chain.state import ChainState


def start_state(
    ctx, chrom: StrictChromosome, loads: Dict[int, float], alloc: Dict[int, float],
    root: int, drop: LightpathGene,
) -> ChainState:
    remaining = dict(alloc)
    remaining[root] -= ctx.instance.lp_capacity(drop.ip_arc, drop.optical_path)
    only_root = frozenset({root})
    return ChainState(
        routes=list(chrom.routing_genes), loads=loads, alloc=remaining,
        touched=only_root, visited=only_root, moved=frozenset(),
        target=root, root=root, dropped=drop,
        d_q=-1 if is_added(ctx, chrom, drop) else 1, d_r=0,
    )


def find_chains(ctx, start: ChainState, budget: int) -> tuple[List[ChainState], int]:
    """(các chuỗi hoàn tất, ngân sách proposal còn lại)."""
    finished: List[ChainState] = []
    beam = [start]
    for _ in range(ctx.cfg.ec_max_depth):
        expanded: List[ChainState] = []
        for state in beam:
            for d in pick_demands(ctx, state):
                for route in pick_routes(ctx, state, d):
                    if budget <= 0:
                        break
                    budget -= 1
                    child = apply_move(ctx, state, d, route)
                    (expanded if child.overflow() else finished).append(child)
        if not expanded:
            break
        beam = sorted(expanded, key=ChainState.badness)[: ctx.cfg.ec_beam_width]
    return finished, budget
