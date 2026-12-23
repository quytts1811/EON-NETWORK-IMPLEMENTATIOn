"""Leo đồi Pareto: chỉ nhận lân cận nếu nó TRỘI lời giải hiện tại."""

from __future__ import annotations

from eon.part01_objects.chromosome import StrictChromosome
from eon.part07_search.mutate_optical import mutate_optical
from eon.part07_search.mutate_reroute import mutate_reroute
from eon.part07_search.repair import repair
from eon.part09_nsga2.dominance import constrained_dominates
from eon.part09_nsga2.individual import make_individual


def pareto_local_search(ctx, chrom: StrictChromosome) -> StrictChromosome:
    evaluator = ctx.evaluator
    if not evaluator.can_evaluate(chrom):
        return chrom
    best = make_individual(chrom, evaluator.evaluate(chrom))
    for trial in range(ctx.cfg.local_search_trials):
        candidate = mutate_reroute(ctx, best.chrom, 1 + trial // 2)
        if trial % 2:
            candidate = mutate_optical(ctx, candidate)
        candidate = repair(ctx, candidate)
        if not evaluator.can_evaluate(candidate):
            break
        challenger = make_individual(candidate, evaluator.evaluate(candidate))
        if constrained_dominates(challenger, best):
            best = challenger
    return best.chrom
