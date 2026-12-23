"""Cắm GNN vào bộ điều khiển ở part10, cùng chỗ với GA và NSGA-II.

GNN đề xuất đường đi -> repair -> đổi đường quang nếu kẹt -> decoder -> validator -> kho Pareto -> chọn một lời giải.
Từ repair trở đi dùng chung code với NSGA-II, nên chỉ khác ở chỗ ai nghĩ ra lời giải.
"""

from __future__ import annotations

from time import perf_counter

import torch

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.instance import StrictInstance
from eon.part07_search.config import SearchConfig
from eon.part07_search.context import SearchContext
from eon.part07_search.mutate import mutate
from eon.part07_search.repair import repair
from eon.part07_search.result import SolveResult
from eon.part09_nsga2.archive import ParetoArchive
from eon.part09_nsga2.decision import choose
from eon.part12_gnn.graph import build_graph
from eon.part12_gnn.model import RoutingGNN
from eon.part12_gnn.place import place_new_lightpaths
from eon.part12_gnn.preferences import weight_grid
from eon.part12_gnn.proposals import propose_routes


def solve_gnn(
    instance: StrictInstance, model: RoutingGNN, budget: int, selection: str, seed: int
) -> SolveResult:
    """``budget`` = số lần chấm thật, cùng nghĩa với ``evaluation_budget`` của GA."""
    started = perf_counter()
    ctx = SearchContext(instance, SearchConfig(seed=seed, evaluation_budget=budget), mutate)
    evaluator, archive = ctx.evaluator, ParetoArchive()
    evaluator.on_new = archive.offer

    def try_routes(routes) -> None:
        fixed = repair(ctx, StrictChromosome(routes, list(instance.baseline.lightpaths)))
        evaluator.evaluate(place_new_lightpaths(instance, fixed))

    try_routes(list(instance.baseline.routing_genes))  # luôn xét cả phương án giữ đường cũ
    generator = torch.Generator().manual_seed(seed)
    proposals = propose_routes(model, build_graph(instance), weight_grid(), generator)
    for _ in range(3 * budget):                         # chặn trên, phòng khi bốc trùng mãi
        if evaluator.used >= budget:
            break
        try_routes(next(proposals))

    if archive.entries:
        best = choose(archive.entries, selection)
        solution = (best.chrom, best.decoded, best.report)
    else:
        solution = (evaluator.best_chromosome, evaluator.best_decoded, evaluator.best_report)
    return SolveResult(
        *solution, evaluations=evaluator.used, runtime_s=perf_counter() - started,
        pareto_front=sorted(e.objectives for e in archive.entries),
    )


def gnn_solver(model: RoutingGNN, budget: int = 64, selection: str = "ideal", seed: int = 42):
    def solver(instance, previous):
        return solve_gnn(instance, model, budget, selection, seed + 1000 * instance.slot_index)

    return solver
