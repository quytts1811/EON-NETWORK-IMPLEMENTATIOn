"""Các đường quang ứng viên của từng link IP."""

from __future__ import annotations

from typing import Dict, FrozenSet, List, Sequence, Tuple

from eon.part01_objects.lightpath import Arc
from eon.part05_dataset import ids
from eon.part05_dataset.files import Dataset
from eon.part05_dataset.k_shortest_paths import extend_with_shortest, fibre_graph


def _dataset_paths(data: Dataset, arcs: Sequence[Arc]) -> Dict[Arc, List[int]]:
    """Đường có sẵn trong CSV, đảo chiều nếu cần để khớp với (nhỏ, lớn)."""
    known, found = set(arcs), {}
    for row in data.rows("optical_paths"):
        u, v = ids.ip(row["ip_src"]), ids.ip(row["ip_dst"])
        arc = (min(u, v), max(u, v))
        if arc in known and arc not in found:
            path = ids.optical_path(row["optical_path"])
            found[arc] = path if (u, v) == arc else path[::-1]
    return found


def load_optical_paths(
    data: Dataset, arcs: Sequence[Arc], site: Dict[int, int], fibres
) -> Tuple[List[List[List[int]]], FrozenSet[int]]:
    """(đường quang của từng link, tập link nội trạm)."""
    graph, known = fibre_graph(fibres), _dataset_paths(data, arcs)
    paths, local = [], set()
    for index, (u, v) in enumerate(arcs):
        if site[u] == site[v]:
            local.add(index)
            paths.append([[site[u]]])  # hai router cùng trạm: không đi qua sợi nào
            continue
        path = known.get((u, v))
        if path is None or (path[0], path[-1]) != (site[u], site[v]):
            raise ValueError(f"Link IP ({u}, {v}) không có đường quang hợp lệ")
        paths.append(extend_with_shortest(graph, path))
    return paths, frozenset(local)
