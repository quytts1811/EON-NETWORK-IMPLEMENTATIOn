"""Mỗi link IP có tối đa 3 đường quang để chọn.

Dataset chỉ cho đúng một đường mỗi link. Giữ đường đó ở vị trí 0 rồi thêm các đường ngắn
kế tiếp, bỏ đường dài hơn 2 lần đường ngắn nhất (đi vòng xa thì tốn phổ trên nhiều sợi).
"""

from __future__ import annotations

from itertools import islice
from typing import List, Sequence, Tuple

import networkx as nx

MAX_PATHS = 3
MAX_STRETCH = 2.0


def fibre_graph(fibres: Sequence[Tuple[int, int, float]]) -> nx.Graph:
    graph = nx.Graph()
    for u, v, km in fibres:
        graph.add_edge(u, v, length_km=km)
    return graph


def _length(graph: nx.Graph, path: Sequence[int]) -> float:
    return sum(graph[u][v]["length_km"] for u, v in zip(path, path[1:]))


def extend_with_shortest(graph: nx.Graph, dataset_path: List[int]) -> List[List[int]]:
    source, target = dataset_path[0], dataset_path[-1]
    generated = list(islice(
        nx.shortest_simple_paths(graph, source, target, weight="length_km"), MAX_PATHS * 3
    ))
    limit = _length(graph, generated[0]) * MAX_STRETCH
    paths = [list(dataset_path)]
    for candidate in generated:
        if len(paths) >= MAX_PATHS:
            break
        if candidate not in paths and _length(graph, candidate) <= limit + 1e-9:
            paths.append(list(candidate))
    return paths
