"""Hộp đồ nghề của một lần tìm kiếm, truyền vào mọi phép lai ghép và đột biến."""

from __future__ import annotations

import random
from typing import Callable, Dict, Optional

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.instance import StrictInstance
from eon.part07_search.config import SearchConfig
from eon.part07_search.evaluator import Evaluator
from eon.part07_search.quick_score import Score, quick_score
from eon.part07_search.route_loads import RouteLoads


class SearchContext:
    def __init__(self, instance: StrictInstance, cfg: SearchConfig, mutate: Callable):
        self.instance = instance
        self.cfg = cfg
        self.rng = random.Random(cfg.seed)
        self.routes = RouteLoads(instance)
        self.evaluator = Evaluator(instance, cfg.evaluation_budget)
        self.mutate = mutate  # mutate(ctx, chrom): GA và NSGA-II có thể khác nhau

    def loads(self, chrom: StrictChromosome) -> Dict[int, float]:
        return self.routes.of(chrom.routing_genes)

    def score(self, chrom: StrictChromosome, loads: Optional[Dict[int, float]] = None) -> Score:
        return quick_score(self.instance, chrom.routing_genes, self.loads(chrom) if loads is None else loads)

    def key(self, chrom: StrictChromosome) -> tuple:
        return self.instance.chromosome_key(chrom)
