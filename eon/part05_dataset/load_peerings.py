"""Các điểm peering của từng hypergiant."""

from __future__ import annotations

from typing import Dict, List

from eon.part05_dataset import ids
from eon.part05_dataset.files import Dataset
from eon.part05_dataset.topology import Peering


def load_peerings(data: Dataset, transceivers: Dict[int, int]) -> Dict[str, List[Peering]]:
    peerings = []
    for row in data.rows("peerings"):
        router = ids.ip(row["peering_ip_node_id"])
        peerings.append(Peering(
            row["cdn_node_id"], row["hypergiant_id"], router,
            float(row["peering_capacity_gbps"]), transceivers[router],
        ))
    by_hg: Dict[str, List[Peering]] = {}
    for peering in sorted(peerings, key=lambda p: (p.hypergiant_id, p.cdn_node_id)):
        by_hg.setdefault(peering.hypergiant_id, []).append(peering)
    return by_hg
