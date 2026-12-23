"""Càng bế tắc thì càng đột biến mạnh và nhận nhiều "người nhập cư" hơn.

``stagnant`` là số thế hệ liên tiếp không có tiến bộ. ``churn`` là tỉ lệ demand đã
thay đổi so với mốc trước: mạng thay đổi nhiều thì cũng cần khám phá nhiều hơn.
"""

from __future__ import annotations

from typing import Tuple

from eon.part07_search.config import SearchConfig


def adaptive_rates(cfg: SearchConfig, stagnant: int, diversity: float) -> Tuple[float, float]:
    """(xác suất đột biến, tỉ lệ nhập cư)."""
    mutation, immigrants = cfg.mutation_rate, cfg.immigrant_fraction
    if diversity < 0.45:
        mutation, immigrants = max(mutation, 0.35), max(immigrants, 0.10)
    if stagnant >= cfg.stagnation_window:
        mutation, immigrants = max(mutation, 0.45), max(immigrants, 0.15)
    if stagnant >= 3 * cfg.stagnation_window:
        mutation, immigrants = max(mutation, 0.70), max(immigrants, 0.25)
    if stagnant >= 6 * cfg.stagnation_window:
        mutation, immigrants = max(mutation, 0.90), cfg.max_immigrant_fraction
    churn = cfg.churn_ratio or 0.0
    mutation = max(mutation, cfg.mutation_rate * (1.0 + cfg.churn_mutation_gain * churn))
    immigrants = max(immigrants, cfg.immigrant_fraction * (1.0 + cfg.churn_immigrant_gain * churn))
    return min(0.95, mutation), min(cfg.max_immigrant_fraction, immigrants)


def immigrant_count(cfg: SearchConfig, stagnant: int, fraction: float) -> int:
    """Số cá thể mới tinh đưa vào thế hệ sau."""
    if stagnant < cfg.stagnation_window:
        return int(cfg.population_size * cfg.churn_immigrant_floor * (cfg.churn_ratio or 0.0))
    count = max(1, int(cfg.population_size * fraction))
    if stagnant % cfg.restart_interval == 0:
        count = max(count, cfg.population_size // 2)  # khởi động lại nửa quần thể
    return count
