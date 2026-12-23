"""Trạng thái của từng link IP, và hàm "tải bao nhiêu thì cần mấy lightpath".

Hàm này bắt chước đúng repair ở part07: giữ lightpath cũ theo thứ tự tới khi đủ, thiếu
thì thêm lightpath tốc độ cao nhất. Ví dụ link có 2 lightpath cũ, mỗi cái 50 Gbps:

    tải (Gbps)     0    1..50   51..100   101..300 (thêm một cái 400G = 200 Gbps)
    số lightpath   0      1        2          3
"""

from __future__ import annotations

from dataclasses import dataclass

import torch

from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LightpathAllocation
from eon.part03_assignment.occupancy import free_starts, lowest, new_occupancy, reserve
from eon.part07_search.repair_common import group_by_link

EPS = 1e-3  # Gbps, dung sai cho số thực 32 bit
PLENTY = 99


@dataclass
class LinkState:
    before: torch.Tensor        # [E, M] dung lượng đã có TRƯỚC lightpath cũ thứ j (vô cực nếu không có)
    capacity: torch.Tensor      # [E] tổng dung lượng của z0
    count: torch.Tensor         # [E] số lightpath của z0
    new_capacity: torch.Tensor  # [E] dung lượng một lightpath mới (tốc độ cao nhất)
    room: torch.Tensor          # [E] còn thêm được mấy lightpath trước khi hết khe
    ends: torch.Tensor          # [E, V] 1 nếu link e chạm router v
    transceivers: torch.Tensor  # [V] giới hạn mỗi router
    fibre_slots: torch.Tensor   # [E, F] một lightpath mới của link e chiếm mấy khe trên sợi f
    free_slots: torch.Tensor    # [F] số khe còn trống trên sợi f

    def fibre_use(self, load: torch.Tensor) -> torch.Tensor:
        """``load`` [..., E] -> phần khe trống mà các lightpath mới cần, theo sợi [..., F].

        Hai link IP khác nhau có thể đi chung một sợi quang, nên từng link thấy còn chỗ
        nhưng cộng lại thì hết. Lớn hơn 1 nghĩa là chắc chắn thiếu khe.
        """
        added = (self.lightpaths(load) - self.count).clamp(min=0.0)
        return added @ self.fibre_slots / self.free_slots.clamp(min=1.0)

    def lightpaths(self, load: torch.Tensor) -> torch.Tensor:
        """``load`` [..., E] Gbps -> số lightpath cần [..., E]."""
        kept = (load.unsqueeze(-1) > self.before + EPS).sum(-1)
        missing = (load - self.capacity - EPS).clamp(min=0.0)
        return kept + torch.ceil(missing / self.new_capacity)


def count_free_blocks(instance: StrictInstance, occupancy, arc: int, path: int) -> int:
    """Số khối trống rời nhau trên đường quang, khi z0 vẫn đang chiếm chỗ."""
    if arc in instance.local_arcs:
        return PLENTY
    edges = instance.optical_edges_for(LightpathAllocation(arc, path, 0))
    width, total, start = instance.slot_width(arc, path), 0, 0
    free = free_starts(occupancy, edges, instance.slots, width)
    while free >> start:
        start += lowest(free >> start) + width
        total += 1
    return total


def best_new_lightpath(instance: StrictInstance, occupancy, arc: int) -> tuple[int, int]:
    """(chỉ số đường quang, số khối trống) của kiểu lightpath mới nên dùng.

    Ưu tiên còn chỗ, rồi tốc độ cao, rồi còn nhiều chỗ.
    """
    options = range(len(instance.optical_paths[arc]))
    blocks = {i: count_free_blocks(instance, occupancy, arc, i) for i in options}
    best = max(options, key=lambda i: (blocks[i] > 0, instance.lp_capacity(arc, i), blocks[i]))
    return best, blocks[best]


def build_link_state(instance: StrictInstance) -> LinkState:
    links, routers = len(instance.ip_arcs), max(instance.ip_to_optical) + 1
    old = group_by_link(instance.baseline.lightpaths)
    occupancy = new_occupancy()
    for gene in instance.baseline.lightpaths:
        width = instance.slot_width(gene.ip_arc, gene.optical_path)
        reserve(occupancy, instance.optical_edges_for(gene), gene.slot_hint, width)

    before = torch.full((links, max(len(genes) for genes in old.values())), float("inf"))
    capacity, count, new_capacity, room = (torch.zeros(links) for _ in range(4))
    ends = torch.zeros(links, routers)
    fibres = {edge: f for f, edge in enumerate(sorted(occupancy))}
    fibre_slots = torch.zeros(links, len(fibres))
    for arc in range(links):
        genes = old.get(arc, [])
        for j, gene in enumerate(genes):
            before[arc, j] = capacity[arc]
            capacity[arc] += instance.lp_capacity(arc, gene.optical_path)
        count[arc] = len(genes)
        path, room[arc] = best_new_lightpath(instance, occupancy, arc)
        new_capacity[arc] = instance.lp_capacity(arc, path)
        if arc not in instance.local_arcs:
            for edge in instance.optical_edges_for(LightpathAllocation(arc, path, 0)):
                if edge in fibres:
                    fibre_slots[arc, fibres[edge]] = instance.slot_width(arc, path)
        ends[arc, list(instance.ip_arcs[arc])] = 1.0
    limits = torch.full((routers,), float("inf"))
    for router, limit in instance.transceivers.items():
        limits[router] = limit
    free_slots = torch.tensor([float(instance.slots - occupancy[f].bit_count()) for f in fibres])
    return LinkState(
        before, capacity, count, new_capacity, room, ends, limits, fibre_slots, free_slots
    )
