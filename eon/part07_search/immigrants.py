"""Người nhập cư: bản sao bị xáo trộn của một lời giải tốt, giúp thoát chỗ bế tắc."""

from __future__ import annotations

from eon.part01_objects.chromosome import StrictChromosome
from eon.part07_search.config import SearchConfig
from eon.part07_search.mutate_optical import mutate_optical
from eon.part07_search.mutate_reroute import mutate_reroute
from eon.part07_search.novelize import novelize
from eon.part07_search.repair import repair


def shake_size(cfg: SearchConfig, stagnant: int) -> int:
    """Xáo trộn tối đa bao nhiêu demand (2 đến 12, tăng dần theo mức bế tắc)."""
    return max(2, min(12, 2 + stagnant // max(1, cfg.stagnation_window)))


def make_immigrant(ctx, anchor: StrictChromosome, stagnant: int, seen: set) -> StrictChromosome:
    child = mutate_reroute(ctx, anchor, ctx.rng.randint(1, shake_size(ctx.cfg, stagnant)))
    if ctx.rng.random() < 0.5:
        child = mutate_optical(ctx, child)
    return novelize(ctx, repair(ctx, child), seen)
