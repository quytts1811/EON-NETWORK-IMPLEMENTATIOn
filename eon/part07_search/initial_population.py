"""Quần thể ban đầu, lấy từ bốn nguồn theo thứ tự:

  1. mạng hiện tại z0 (đã repair cho demand mới),
  2. lời giải tốt của mốc trước (warm start, part10),
  3. 5 con "guided" và 4 con "grouped" tốt nhất trong 40 lần thử,
  4. z0 bị xáo trộn ngẫu nhiên, cho đủ quân số.
"""

from __future__ import annotations

from typing import Dict, List

from eon.part01_objects.chromosome import StrictChromosome
from eon.part07_search.mutate_grouped import mutate_grouped
from eon.part07_search.mutate_guided import mutate_guided
from eon.part07_search.mutate_optical import mutate_optical
from eon.part07_search.mutate_reroute import mutate_reroute
from eon.part07_search.novelize import novelize
from eon.part07_search.repair import repair

GUIDED_QUOTA = 5
GROUPED_QUOTA = 4


class _Population:
    def __init__(self, ctx):
        self.ctx, self.members, self.seen = ctx, [], set()

    def add(self, chrom: StrictChromosome) -> bool:
        if self.ctx.key(chrom) in self.seen:
            return False
        self.members.append(chrom)
        self.seen.add(self.ctx.key(chrom))
        return True


def _add_warm_start(ctx, population: _Population) -> None:
    for seed in ctx.cfg.warm_start_seeds[: ctx.cfg.population_size - 1]:
        population.add(repair(ctx, seed))


def _add_guided(ctx, population: _Population, baseline: StrictChromosome) -> None:
    evaluator, budget = ctx.evaluator, ctx.cfg.guided_seed_budget
    pools: Dict = {mutate_guided: [], mutate_grouped: []}
    start, turn = evaluator.used, 0
    while evaluator.used - start < budget and evaluator.used < evaluator.budget:
        operator = (mutate_guided, mutate_grouped)[turn % 2]
        candidate = repair(ctx, operator(ctx, baseline))
        turn += 1
        if evaluator.seen(candidate):
            if turn > 4 * budget:
                break
            continue
        pools[operator].append((evaluator.evaluate(candidate).rank(), candidate))
    for operator, quota in ((mutate_guided, GUIDED_QUOTA), (mutate_grouped, GROUPED_QUOTA)):
        added = 0
        for _, candidate in sorted(pools[operator], key=lambda item: item[0]):
            added += population.add(candidate)
            if added >= quota:
                break


def _random_neighbour(ctx, seen: set) -> StrictChromosome:
    """Đa số chỉ đổi 1-4 demand để còn gần z0, thiểu số đổi tới 12 demand."""
    rng, count = ctx.rng, len(ctx.instance.demands)
    if rng.random() < 0.75:
        changes = rng.randint(1, max(1, min(4, count)))
    else:
        changes = rng.randint(2, max(2, min(12, count)))
    child = mutate_reroute(ctx, ctx.instance.baseline, changes)
    if rng.random() < 0.35:
        child = mutate_optical(ctx, child)
    return novelize(ctx, repair(ctx, child), seen)


def initial_population(ctx) -> List[StrictChromosome]:
    population = _Population(ctx)
    baseline = repair(ctx, ctx.instance.baseline)
    population.add(baseline)
    _add_warm_start(ctx, population)
    _add_guided(ctx, population, baseline)
    while len(population.members) < ctx.cfg.population_size:
        child = _random_neighbour(ctx, population.seen)
        population.members.append(child)  # vẫn nhận dù trùng, sau 8 lần thử đổi khác
        population.seen.add(ctx.key(child))
    return population.members
