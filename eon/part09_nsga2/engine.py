"""Vòng lặp chính của NSGA-II: sinh con -> chấm -> gộp -> xếp mặt Pareto -> sinh tồn."""

from __future__ import annotations

from time import perf_counter
from typing import List

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.instance import StrictInstance
from eon.part07_search.context import SearchContext
from eon.part07_search.diversity import diversity
from eon.part07_search.initial_population import initial_population
from eon.part07_search.result import SolveResult
from eon.part09_nsga2.archive import ParetoArchive
from eon.part09_nsga2.config import Nsga2Config
from eon.part09_nsga2.crowding import assign_crowding
from eon.part09_nsga2.decision import choose
from eon.part09_nsga2.ejection_chain.mutate import mutate_with_ejection_chain
from eon.part09_nsga2.individual import Individual, make_individual
from eon.part09_nsga2.offspring import make_offspring
from eon.part09_nsga2.sorting import non_dominated_sort
from eon.part09_nsga2.survival import survive


def _score_all(evaluator, chroms: List[StrictChromosome]) -> List[Individual]:
    scored = []
    for chrom in chroms:
        if not evaluator.can_evaluate(chrom):
            break
        scored.append(make_individual(chrom, evaluator.evaluate(chrom)))
    return scored


def solve_nsga2(instance: StrictInstance, cfg: Nsga2Config) -> SolveResult:
    started = perf_counter()
    ctx = SearchContext(instance, cfg, mutate_with_ejection_chain)
    evaluator, archive = ctx.evaluator, ParetoArchive(cfg.archive_size)
    evaluator.on_new = archive.offer
    evaluator.evaluate(instance.baseline)
    population = _score_all(evaluator, initial_population(ctx))
    for front in non_dominated_sort(population):
        assign_crowding(front)

    generation = stagnant = 0
    while generation < cfg.max_generations and evaluator.used < cfg.evaluation_budget:
        archive.changed = False
        spread = diversity([ind.chrom for ind in population])
        children = make_offspring(ctx, population, archive, stagnant, spread)
        offspring = _score_all(evaluator, children)
        if not offspring:
            break
        population = survive(ctx, population + offspring)
        stagnant = 0 if archive.changed else stagnant + 1
        generation += 1

    if archive.entries:
        chosen = choose(archive.entries, cfg.selection)
        solution = (chosen.chrom, chosen.decoded, chosen.report)
    else:  # không có lời giải khả thi nào: trả về cái vi phạm ít nhất
        solution = (evaluator.best_chromosome, evaluator.best_decoded, evaluator.best_report)
    best_first = sorted(population, key=lambda ind: (ind.rank, -ind.crowding))
    return SolveResult(
        *solution,
        evaluations=evaluator.used,
        generations=generation,
        runtime_s=perf_counter() - started,
        final_population=[ind.chrom.copy() for ind in best_first],
        pareto_front=sorted(e.objectives for e in archive.entries),
    )
