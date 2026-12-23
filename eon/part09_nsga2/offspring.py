"""Sinh con: người nhập cư quanh kho Pareto, rồi lai ghép + đột biến như GA.

Khác GA ở hai chỗ: chọn cha mẹ bằng ``crowded_better`` và leo đồi theo quan hệ trội.
"""

from __future__ import annotations

from typing import List

from eon.part01_objects.chromosome import StrictChromosome
from eon.part07_search.adaptive import adaptive_rates, immigrant_count
from eon.part07_search.crossover import crossover
from eon.part07_search.immigrants import make_immigrant
from eon.part07_search.novelize import novelize
from eon.part07_search.repair import repair
from eon.part09_nsga2.archive import ParetoArchive
from eon.part09_nsga2.crowding import crowded_better
from eon.part09_nsga2.individual import Individual
from eon.part09_nsga2.local_search import pareto_local_search


def binary_tournament(ctx, population: List[Individual]) -> StrictChromosome:
    a, b = ctx.rng.choice(population), ctx.rng.choice(population)
    return (a if crowded_better(a, b) else b).chrom


def make_offspring(
    ctx, population: List[Individual], archive: ParetoArchive, stagnant: int, diversity: float
) -> List[StrictChromosome]:
    cfg, size = ctx.cfg, ctx.cfg.population_size
    mutation_rate, immigrant_rate = adaptive_rates(cfg, stagnant, diversity)
    children: List[StrictChromosome] = []
    seen = {ctx.key(ind.chrom) for ind in population}

    def add(child: StrictChromosome) -> None:
        children.append(child)
        seen.add(ctx.key(child))

    anchors = [e.chrom for e in archive.entries] or [i.chrom for i in population if i.rank == 0]
    for _ in range(min(size, immigrant_count(cfg, stagnant, immigrant_rate))):
        add(make_immigrant(ctx, ctx.rng.choice(anchors), stagnant, seen))

    while len(children) < size:
        mother, father = binary_tournament(ctx, population), binary_tournament(ctx, population)
        if ctx.rng.random() < cfg.crossover_rate:
            pair = crossover(ctx, mother, father)
        else:
            pair = (mother.copy(), father.copy())
        for child in pair:
            if ctx.rng.random() < mutation_rate:
                child = ctx.mutate(ctx, child)
            child = novelize(ctx, repair(ctx, child), seen)
            add(pareto_local_search(ctx, child))
            if len(children) >= size:
                break
    return children
