"""Leo đồi: thử 3 lân cận của con, giữ cái nào tốt hơn."""

from __future__ import annotations

from eon.part01_objects.chromosome import StrictChromosome
from eon.part07_search.mutate_optical import mutate_optical
from eon.part07_search.mutate_reroute import mutate_reroute
from eon.part07_search.repair import repair


def local_search(ctx, chrom: StrictChromosome) -> StrictChromosome:
    evaluator = ctx.evaluator
    if not evaluator.can_evaluate(chrom):
        return chrom
    best, best_report = chrom, evaluator.evaluate(chrom)
    for trial in range(ctx.cfg.local_search_trials):
        candidate = mutate_reroute(ctx, best, 1 + trial // 2)
        if trial % 2:
            candidate = mutate_optical(ctx, candidate)
        candidate = repair(ctx, candidate)
        if not evaluator.can_evaluate(candidate):
            break
        report = evaluator.evaluate(candidate)
        if report.rank() < best_report.rank():
            best, best_report = candidate, report
    return best
