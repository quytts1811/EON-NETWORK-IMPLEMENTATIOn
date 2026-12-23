"""Thế hệ sau = tinh hoa + người nhập cư + con (lai ghép, đột biến, repair, leo đồi)."""

from __future__ import annotations

from typing import List

from eon.part01_objects.chromosome import StrictChromosome
from eon.part07_search.adaptive import adaptive_rates, immigrant_count
from eon.part07_search.crossover import crossover
from eon.part07_search.immigrants import make_immigrant
from eon.part07_search.novelize import novelize
from eon.part07_search.repair import repair
from eon.part08_ga.local_search import local_search
from eon.part08_ga.tournament import Scored, tournament


def next_generation(ctx, scored: Scored, stagnant: int, diversity: float) -> List[StrictChromosome]:
    """``scored`` đã xếp từ tốt đến xấu."""
    cfg, size = ctx.cfg, ctx.cfg.population_size
    mutation_rate, immigrant_rate = adaptive_rates(cfg, stagnant, diversity)

    elite = max(1, int(size * cfg.elite_ratio))
    population = [chrom.copy() for chrom, _ in scored[:elite]]
    seen = {ctx.key(chrom) for chrom in population}

    def add(child: StrictChromosome) -> None:
        population.append(child)
        seen.add(ctx.key(child))

    best = ctx.evaluator.best_chromosome
    for _ in range(min(size - elite, immigrant_count(cfg, stagnant, immigrant_rate))):
        add(make_immigrant(ctx, best, stagnant, seen))

    while len(population) < size:
        mother, father = tournament(ctx, scored), tournament(ctx, scored)
        if ctx.rng.random() < cfg.crossover_rate:
            children = crossover(ctx, mother, father)
        else:
            children = (mother.copy(), father.copy())
        for child in children:
            if ctx.rng.random() < mutation_rate:
                child = ctx.mutate(ctx, child)
            child = novelize(ctx, repair(ctx, child), seen)
            add(local_search(ctx, child))
            if len(population) >= size:
                break
    return population
