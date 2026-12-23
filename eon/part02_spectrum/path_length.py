"""Độ dài (km) của một đường quang = tổng độ dài các sợi nó đi qua."""

from __future__ import annotations

from typing import Dict, Sequence, Tuple


def fibre_lengths(optical_edges: Sequence[Tuple[int, int, float]]) -> Dict[Tuple[int, int], float]:
    """(u, v) -> km, tra được theo cả hai chiều."""
    length: Dict[Tuple[int, int], float] = {}
    for u, v, km in optical_edges:
        length[(u, v)] = length[(v, u)] = km
    return length


def path_length_km(length: Dict[Tuple[int, int], float], path: Sequence[int]) -> float:
    return sum(length[(a, b)] for a, b in zip(path, path[1:]))
