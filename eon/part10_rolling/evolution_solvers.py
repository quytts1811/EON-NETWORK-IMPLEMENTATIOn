"""Bọc GA và NSGA-II thành ``solver`` cho bộ điều khiển."""

from __future__ import annotations

from dataclasses import replace

from eon.part07_search.config import SearchConfig
from eon.part08_ga.engine import solve_ga
from eon.part09_nsga2.config import Nsga2Config
from eon.part09_nsga2.engine import solve_nsga2
from eon.part10_rolling.warm_start import demand_churn, warm_start_seeds

SEED_STRIDE = 1000  # mỗi mốc một seed khác nhau


def evolution_solver(cfg: SearchConfig):
    engine = solve_nsga2 if isinstance(cfg, Nsga2Config) else solve_ga

    def solver(instance, previous):
        slot_cfg = replace(cfg, seed=cfg.seed + instance.slot_index * SEED_STRIDE)
        if previous is not None:
            slot_cfg.warm_start_seeds = warm_start_seeds(previous, instance)
            slot_cfg.churn_ratio = demand_churn(previous.instance, instance)
        return engine(instance, slot_cfg)

    return solver
