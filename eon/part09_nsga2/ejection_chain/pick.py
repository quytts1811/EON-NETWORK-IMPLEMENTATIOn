"""Bước 3: chọn một chuỗi theo ba mục tiêu (dN, dq, dR), ưu tiên vùng thưa."""

from __future__ import annotations

from typing import List

from eon.part09_nsga2.crowding import assign_crowding
from eon.part09_nsga2.dominance import dominates
from eon.part09_nsga2.ejection_chain.state import ChainState
from eon.part09_nsga2.individual import Individual


def _change(state: ChainState):
    return (-1.0, float(state.d_q), float(state.d_r))  # chuỗi hoàn tất luôn bớt đúng 1 lightpath


def pick_chain(ctx, chains: List[ChainState]) -> ChainState:
    unique = {}
    for state in chains:
        unique.setdefault((tuple(state.routes), state.root), state)
    states = list(unique.values())
    front = [s for s in states if not any(dominates(_change(o), _change(s)) for o in states)]
    if len(front) == 1:
        return front[0]
    members = [Individual(None, None, _change(s), 0.0) for s in front]
    assign_crowding(members)
    a, b = ctx.rng.randrange(len(front)), ctx.rng.randrange(len(front))
    return front[a if members[a].crowding >= members[b].crowding else b]
