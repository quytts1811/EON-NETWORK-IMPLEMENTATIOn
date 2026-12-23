"""Bước 2: ở link đang nghẽn, đẩy demand nào đi và đẩy sang đường nào?"""

from __future__ import annotations

from typing import List

from eon.part09_nsga2.ejection_chain.state import ChainState


def reroute_cost(ctx, d: int, route: int) -> int:
    """1 nếu đường này khác đường demand đang đi trước mốc, 0 nếu giống hoặc demand mới."""
    previous = ctx.instance.previous_routes.get(ctx.instance.demands[d].id)
    return int(previous is not None and tuple(ctx.instance.demand_paths[d][route]) != tuple(previous))


def pick_demands(ctx, state: ChainState) -> List[int]:
    """Ưu tiên demand NHỎ NHẤT mà vẫn đủ xoá phần thiếu, rồi tới demand mới."""
    deficit = state.loads.get(state.target, 0.0) - state.alloc.get(state.target, 0.0)
    ranked = []
    for d, route in enumerate(state.routes):
        if d in state.moved or state.target not in ctx.routes.arcs[d][route]:
            continue
        demand = ctx.instance.demands[d]
        covers = demand.bandwidth >= deficit - 1e-9
        fresh = demand.id not in ctx.instance.previous_routes
        size = demand.bandwidth if covers else -demand.bandwidth
        ranked.append(((0 if covers else 1, 0 if fresh else 1, size, ctx.rng.random()), d))
    return [d for _, d in sorted(ranked)[: ctx.cfg.ec_demands]]


def pick_routes(ctx, state: ChainState, d: int) -> List[int]:
    """Ưu tiên đường ít gây thêm quá tải nhất. Cấm đường quay lại link đã giải phóng."""
    old, arcs = state.routes[d], ctx.routes.arcs[d]
    gbps = ctx.instance.demands[d].bandwidth
    ranked = []
    for route, links in enumerate(arcs):
        if route == old or links & (state.visited | {state.root}):
            continue
        new_overload = 0.0
        for arc in links:
            if arc not in arcs[old]:
                spare = state.loads.get(arc, 0.0) - state.alloc.get(arc, 0.0)
                after = state.loads.get(arc, 0.0) + gbps - state.alloc.get(arc, 0.0)
                new_overload += max(0.0, after) - max(0.0, spare)
        extra = reroute_cost(ctx, d, route) - reroute_cost(ctx, d, old)
        ranked.append(((new_overload, extra, len(links), ctx.rng.random()), route))
    return [route for _, route in sorted(ranked)[: ctx.cfg.ec_routes]]


def apply_move(ctx, state: ChainState, d: int, route: int) -> ChainState:
    """Trạng thái mới sau khi demand ``d`` chuyển sang ``route``."""
    old = state.routes[d]
    routes = list(state.routes)
    routes[d] = route
    child = ChainState(
        routes=routes,
        loads=ctx.routes.after_move(state.loads, d, old, route),
        alloc=state.alloc,
        touched=state.touched | ctx.routes.arcs[d][route],
        visited=state.visited,
        moved=state.moved | {d},
        target=state.target,
        root=state.root,
        dropped=state.dropped,
        d_q=state.d_q,
        d_r=state.d_r + reroute_cost(ctx, d, route) - reroute_cost(ctx, d, old),
        depth=state.depth + 1,
    )
    over = child.overflow()
    if over:
        # Còn thiếu ở gốc thì xử lý gốc trước, nếu không thì tới link quá tải nặng nhất.
        child.target = state.root if state.root in over else max(over, key=lambda a: (over[a], -a))
        child.visited = child.visited | {child.target}
    return child
