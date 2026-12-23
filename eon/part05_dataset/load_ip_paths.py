"""Các đường IP ứng viên (tối đa 10) cho mỗi cặp (nguồn, đích).

Có thêm "phạm vi" vì luật đi qua khác nhau: lưu lượng nền (``BG``) không được đi ngang
router peering nào, còn lưu lượng của hypergiant ``hg_k`` không được đi ngang peering
khác của chính ``hg_k``.
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from eon.part05_dataset import ids
from eon.part05_dataset.files import Dataset

PathKey = Tuple[str, int, int]  # (phạm vi, router nguồn, router đích)


def load_ip_paths(data: Dataset) -> Dict[PathKey, List[List[int]]]:
    ranked: Dict[PathKey, List[Tuple[int, List[int]]]] = {}
    for row in data.rows("ip_paths"):
        key = (row["scope"], ids.ip(row["src_ip_node_id"]), ids.ip(row["dst_ip_node_id"]))
        ranked.setdefault(key, []).append((int(row["path_rank"]), ids.ip_path(row["ip_path"])))
    return {
        key: [path for _, path in sorted(entries, key=lambda item: item[0])]
        for key, entries in ranked.items()
    }
