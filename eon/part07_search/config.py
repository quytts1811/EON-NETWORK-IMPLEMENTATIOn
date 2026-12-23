"""Các núm chỉnh của tìm kiếm tiến hoá."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, Tuple

from eon.part01_objects.chromosome import StrictChromosome


@dataclass
class SearchConfig:
    seed: int = 42
    # --- khi nào dừng
    population_size: int = 20
    evaluation_budget: int = 3000       # số lần chạy decoder + validator thật
    max_generations: int = 600
    # --- sinh con
    crossover_rate: float = 0.85
    mutation_rate: float = 0.22
    max_proposals: int = 12             # guided/grouped xét tối đa bao nhiêu phương án
    local_search_trials: int = 3
    duplicate_retries: int = 8          # đột biến thêm bao nhiêu lần nếu con bị trùng
    # --- riêng GA
    elite_ratio: float = 0.10
    tournament_size: int = 3
    # --- giữ đa dạng
    immigrant_fraction: float = 0.05
    max_immigrant_fraction: float = 0.35
    stagnation_window: int = 20
    restart_interval: int = 100
    # --- khởi tạo
    guided_seed_budget: int = 40
    warm_start_seeds: Tuple[StrictChromosome, ...] = field(default=(), repr=False)
    # --- phản ứng với việc demand thay đổi giữa hai mốc (0 = không đổi, 1 = đổi hết)
    churn_ratio: Optional[float] = None
    churn_mutation_gain: float = 0.6
    churn_immigrant_gain: float = 0.5
    churn_immigrant_floor: float = 0.10
