"""Các núm chỉnh thêm của NSGA-II."""

from __future__ import annotations

from dataclasses import dataclass

from eon.part07_search.config import SearchConfig


@dataclass
class Nsga2Config(SearchConfig):
    selection: str = "ideal"      # "ideal" hoặc "lex", xem decision.py
    archive_size: int = 200
    # --- Ejection Chain (0 = tắt)
    ejection_rate: float = 0.0
    ec_max_depth: int = 4         # chuỗi dài tối đa bao nhiêu bước
    ec_beam_width: int = 5
    ec_demands: int = 5           # số demand xét tại mỗi chỗ nghẽn
    ec_routes: int = 3            # số đường thử cho mỗi demand
    ec_max_proposals: int = 60
    ec_root_pool: int = 8
    ec_max_roots: int = 3
