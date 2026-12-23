"""Tải của từng link IP, tính nhanh từ ``routing_genes``."""

from __future__ import annotations

from typing import Dict, List, Sequence, Set, Tuple

from eon.part01_objects.instance import StrictInstance


class RouteLoads:
    def __init__(self, instance: StrictInstance):
        self.instance = instance
        lookup = instance.arc_lookup()
        # arcs[d][k] = tập link IP mà demand d đi qua nếu chọn đường k
        self.arcs: List[List[Set[int]]] = [
            [{lookup[hop] for hop in zip(path, path[1:]) if hop in lookup} for path in paths]
            for paths in instance.demand_paths
        ]
        self._cache: Dict[Tuple[int, ...], Dict[int, float]] = {}

    def of(self, routing_genes: Sequence[int]) -> Dict[int, float]:
        """{link IP: Gbps}"""
        key = tuple(routing_genes)
        if key not in self._cache:
            loads: Dict[int, float] = {}
            for d, route in enumerate(routing_genes):
                for arc in self.arcs[d][route]:
                    loads[arc] = loads.get(arc, 0.0) + self.instance.demands[d].bandwidth
            self._cache[key] = loads
        return dict(self._cache[key])

    def after_move(self, loads: Dict[int, float], d: int, old: int, new: int) -> Dict[int, float]:
        """Tải sau khi demand ``d`` đổi từ đường ``old`` sang ``new``, không tính lại từ đầu."""
        changed = dict(loads)
        gbps = self.instance.demands[d].bandwidth
        for arc in self.arcs[d][old]:
            changed[arc] = changed.get(arc, 0.0) - gbps
            if changed[arc] <= 1e-9:
                changed.pop(arc, None)
        for arc in self.arcs[d][new]:
            changed[arc] = changed.get(arc, 0.0) + gbps
        return changed
