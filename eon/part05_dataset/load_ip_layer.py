"""Tầng IP: 29 router, 70 link.

Link IP là vô hướng: tải của cả hai chiều cộng chung vào một link. Vì vậy mỗi link được
ghi là (nhỏ, lớn).
"""

from __future__ import annotations

from typing import Dict, List, Tuple

from eon.part01_objects.lightpath import Arc
from eon.part05_dataset import ids
from eon.part05_dataset.files import Dataset


def load_routers(data: Dataset) -> Tuple[Dict[int, int], Dict[int, int]]:
    """(router -> nút quang đặt chung trạm, router -> số transceiver)."""
    site, transceivers = {}, {}
    for row in data.rows("ip_nodes"):
        node = ids.ip(row["ip_node_id"])
        site[node] = ids.optical(row["optical_node_id"])
        transceivers[node] = int(row["transceivers"])
    return site, transceivers


def load_ip_links(data: Dataset) -> Tuple[List[Arc], Dict[int, str]]:
    """(danh sách link, chỉ số -> tên trong dataset). Xếp theo (u, v) cho ổn định."""
    links = []
    for row in data.rows("ip_links"):
        u, v = ids.ip(row["src_ip_node_id"]), ids.ip(row["dst_ip_node_id"])
        links.append(((min(u, v), max(u, v)), row["ip_link_id"]))
    links.sort()
    return [arc for arc, _ in links], {i: name for i, (_, name) in enumerate(links)}
