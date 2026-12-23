"""Đề bài -> đồ thị gồm ba loại nút: demand, đường IP ứng viên, link IP.

    demand d ── đường k ── các link IP mà đường k đi qua

Cạnh "đường - link" nằm trong bảng 0/1 ``uses[d, k, e]``. Nhờ bảng này, truyền tin trên đồ
thị chỉ là phép nhân ma trận.
"""

from __future__ import annotations

from dataclasses import dataclass

import torch

from eon.part01_objects.instance import StrictInstance
from eon.part12_gnn.link_state import LinkState, build_link_state


@dataclass
class SlotGraph:
    links: LinkState
    uses: torch.Tensor        # [D, K, E] 1 nếu đường k của demand d đi qua link e
    exists: torch.Tensor      # [D, K] demand d có đường thứ k không (các demand có số đường khác nhau)
    gbps: torch.Tensor        # [D]
    rerouted: torch.Tensor    # [D, K] 1 nếu chọn đường này bị tính là đổi đường
    is_new: torch.Tensor      # [D] 1 nếu demand vừa xuất hiện
    z0_route: torch.Tensor    # [D] đường mang sang từ mốc trước (demand mới: đường ngắn nhất)
    rho: float


def build_graph(instance: StrictInstance) -> SlotGraph:
    lookup, paths = instance.arc_lookup(), instance.demand_paths
    demands, routes = len(paths), max(len(p) for p in paths)
    uses = torch.zeros(demands, routes, len(instance.ip_arcs))
    exists = torch.zeros(demands, routes, dtype=torch.bool)
    rerouted, is_new = torch.zeros(demands, routes), torch.zeros(demands)
    for d, demand in enumerate(instance.demands):
        previous = instance.previous_routes.get(demand.id)
        is_new[d] = float(previous is None)
        for k, path in enumerate(paths[d]):
            exists[d, k] = True
            rerouted[d, k] = float(previous is not None and tuple(path) != tuple(previous))
            uses[d, k, [lookup[hop] for hop in zip(path, path[1:])]] = 1.0
    return SlotGraph(
        links=build_link_state(instance), uses=uses, exists=exists,
        gbps=torch.tensor([d.bandwidth for d in instance.demands]),
        rerouted=rerouted, is_new=is_new,
        z0_route=torch.tensor(instance.baseline.routing_genes), rho=float(instance.rho),
    )
