"""Ghép các file ``load_*`` thành một ``StaticTopology``."""

from __future__ import annotations

from typing import Dict

from eon.part05_dataset.files import Dataset
from eon.part05_dataset.load_ip_layer import load_ip_links, load_routers
from eon.part05_dataset.load_ip_paths import load_ip_paths
from eon.part05_dataset.load_optical_layer import load_fibres, load_optical_nodes
from eon.part05_dataset.load_optical_paths import load_optical_paths
from eon.part05_dataset.load_peerings import load_peerings
from eon.part05_dataset.topology import StaticTopology


def _y0_counts(data: Dataset, link_index: Dict[str, int]) -> Dict[int, int]:
    """Mạng ban đầu: mỗi link IP có sẵn bao nhiêu lightpath (tổng 175)."""
    counts = {link_index[row["ip_link_id"]]: int(row["num_lightpaths"]) for row in data.rows("y0")}
    return {arc: count for arc, count in counts.items() if count}


def load_topology(data: Dataset) -> StaticTopology:
    site, transceivers = load_routers(data)
    fibres = load_fibres(data)
    arcs, names = load_ip_links(data)
    optical_paths, local = load_optical_paths(data, arcs, site, fibres)
    y0 = _y0_counts(data, {name: index for index, name in names.items()})
    return StaticTopology(
        optical_nodes=load_optical_nodes(data),
        optical_edges=fibres,
        ip_to_optical=site,
        transceivers=transceivers,
        ip_arcs=arcs,
        arc_index={arc: index for index, arc in enumerate(arcs)},
        arc_link_id=names,
        local_arcs=local,
        optical_paths=optical_paths,
        candidate_ip_paths=load_ip_paths(data),
        peerings_by_hg=load_peerings(data, transceivers),
        y0_lightpaths=y0,
        y0_optical_path={arc: 0 for arc in y0},
    )
