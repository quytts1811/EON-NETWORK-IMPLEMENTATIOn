"""Đặc trưng đầu vào của link và đường. Gbps được chia cho 50 để số nằm quanh 1."""

from __future__ import annotations

import torch

from eon.part12_gnn.graph import SlotGraph

UNIT = 50.0
LINK_FEATURES = 6
ROUTE_FEATURES = 5
LOAD_FEATURES = 5


def link_features(graph: SlotGraph) -> torch.Tensor:
    """[E, 6]: những gì đã biết về link trước khi định tuyến."""
    s = graph.links
    return torch.stack([
        s.capacity / UNIT / 4, s.count / 4, s.new_capacity / UNIT,
        s.room.clamp(max=10) / 10, (s.room == 0).float(), (s.count == 0).float(),
    ], dim=-1)


def route_features(graph: SlotGraph) -> torch.Tensor:
    """[D, K, 5]"""
    demands, routes = graph.exists.shape
    is_z0 = torch.nn.functional.one_hot(graph.z0_route, routes).float()
    return torch.stack([
        is_z0, graph.rerouted, graph.is_new.view(-1, 1).expand(demands, routes),
        graph.uses.sum(-1) / 4, (graph.gbps / UNIT).view(-1, 1).expand(demands, routes),
    ], dim=-1)


def load_features(graph: SlotGraph, load: torch.Tensor) -> torch.Tensor:
    """[B, E] -> [B, E, 5]: tải dự kiến đang đứng ở đâu so với các bậc thang của link.

    * vượt dung lượng z0 bao nhiêu,
    * số lightpath sẽ cần so với z0,
    * còn trống bao nhiêu tới bậc trên (nhét thêm miễn phí được bấy nhiêu),
    * dư bao nhiêu so với bậc dưới (chuyển đi bấy nhiêu là bớt được một lightpath),
    * sợi quang chật nhất dưới chân link này còn chỗ không.
    """
    s = graph.links
    steps = torch.where(torch.isinf(s.before), s.capacity.unsqueeze(-1), s.before)
    steps = torch.cat([steps, s.capacity.unsqueeze(-1)], dim=-1)     # steps[e, k] = dung lượng của k cái đầu
    link = torch.arange(load.shape[-1]).expand_as(load)

    def supply(k: torch.Tensor) -> torch.Tensor:
        """Dung lượng khi link có đúng k lightpath."""
        from_z0 = steps[link, k.clamp(max=steps.shape[1] - 1).long()]
        return torch.where(k <= s.count, from_z0, s.capacity + (k - s.count) * s.new_capacity)

    n = s.lightpaths(load)
    spare, surplus = supply(n) - load, load - supply((n - 1).clamp(min=0.0))
    tightest = (s.fibre_use(load).unsqueeze(-2) * (s.fibre_slots > 0)).amax(-1)
    return torch.stack([
        (load - s.capacity) / UNIT / 4, (n - s.count) / 4, spare / UNIT, surplus / UNIT,
        tightest.clamp(max=3.0),
    ], dim=-1)
