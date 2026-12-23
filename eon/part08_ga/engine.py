"""Vòng lặp chính của GA: chấm điểm -> xếp hạng -> sinh thế hệ sau -> lặp lại."""

from __future__ import annotations

from time import perf_counter

from eon.part01_objects.instance import StrictInstance
from eon.part07_search.config import SearchConfig
from eon.part07_search.context import SearchContext
from eon.part07_search.diversity import diversity
from eon.part07_search.initial_population import initial_population
from eon.part07_search.mutate import mutate
from eon.part07_search.result import SolveResult
from eon.part08_ga.next_generation import next_generation


def _score_all(evaluator, population):
    scored = []
    for chrom in population:
        if not evaluator.can_evaluate(chrom):
            break
        scored.append((chrom, evaluator.evaluate(chrom)))
    return sorted(scored, key=lambda item: item[1].rank())


def solve_ga(instance: StrictInstance, cfg: SearchConfig) -> SolveResult:
    started = perf_counter()
    ctx = SearchContext(instance, cfg, mutate)
    evaluator = ctx.evaluator
    evaluator.evaluate(instance.baseline)
    population = initial_population(ctx)
    generation = stagnant = 0

    while generation < cfg.max_generations and evaluator.used < cfg.evaluation_budget:
        rank_before = evaluator.best_report.rank()
        scored = _score_all(evaluator, population)
        if not scored:
            break
        stagnant = 0 if evaluator.best_report.rank() < rank_before else stagnant + 1
        generation += 1
        if generation >= cfg.max_generations or evaluator.used >= cfg.evaluation_budget:
            break
        spread = diversity([chrom for chrom, _ in scored])
        population = next_generation(ctx, scored, stagnant, spread)

    return SolveResult(
        chromosome=evaluator.best_chromosome,
        decoded=evaluator.best_decoded,
        report=evaluator.best_report,
        evaluations=evaluator.used,
        generations=generation,
        runtime_s=perf_counter() - started,
        final_population=[chrom.copy() for chrom in population],
    )
