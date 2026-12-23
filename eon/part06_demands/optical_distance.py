"""Khoảng cách quang (km, số chặng) giữa hai router, tính bằng Dijkstra."""

from __future__ import annotations

import heapq
from typing import Dict, List, Tuple

from eon.part05_dataset.topology import StaticTopology

Distance = Tuple[float, int]
UNREACHABLE: Distance = (float("inf"), 1 << 30)


class OpticalDistance:
    """Kết quả được nhớ lại vì bị hỏi rất nhiều lần."""

    def __init__(self, topology: StaticTopology):
        self._site = topology.ip_to_optical
        self._neighbours: Dict[int, List[Tuple[int, float]]] = {n: [] for n in topology.optical_nodes}
        for u, v, km in topology.optical_edges:
            self._neighbours[u].append((v, km))
            self._neighbours[v].append((u, km))
        self._cache: Dict[int, Dict[int, Distance]] = {}

    def _from(self, source: int) -> Dict[int, Distance]:
        if source not in self._cache:
            best: Dict[int, Distance] = {source: (0.0, 0)}
            queue = [(0.0, 0, source)]
            while queue:
                km, hops, node = heapq.heappop(queue)
                if (km, hops) > best.get(node, UNREACHABLE):
                    continue
                for neighbour, length in self._neighbours[node]:
                    candidate = (km + length, hops + 1)
                    if candidate < best.get(neighbour, UNREACHABLE):
                        best[neighbour] = candidate
                        heapq.heappush(queue, (*candidate, neighbour))
            self._cache[source] = best
        return self._cache[source]

    def between(self, router_a: int, router_b: int) -> Distance:
        return self._from(self._site[router_a]).get(self._site[router_b], UNREACHABLE)
