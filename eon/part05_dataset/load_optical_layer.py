"""Tầng quang: 19 nút, 29 sợi."""

from __future__ import annotations

from typing import List, Tuple

from eon.part05_dataset import ids
from eon.part05_dataset.files import Dataset


def load_optical_nodes(data: Dataset) -> List[int]:
    return sorted(ids.optical(row["optical_node_id"]) for row in data.rows("optical_nodes"))


def load_fibres(data: Dataset) -> List[Tuple[int, int, float]]:
    fibres = []
    for row in data.rows("optical_links"):
        u, v = ids.optical(row["src_optical_node_id"]), ids.optical(row["dst_optical_node_id"])
        fibres.append((min(u, v), max(u, v), float(row["length_km"])))
    return sorted(fibres)
