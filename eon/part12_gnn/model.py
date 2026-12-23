"""GNN định tuyến.

Mỗi vòng truyền tin gồm ba bước, giống một cuộc thương lượng:

  1. mỗi đường nghe các link nó đi qua: "đoạn này còn chỗ không?"
  2. mỗi demand tạm chia xác suất cho các đường của nó
  3. mỗi link cộng tải DỰ KIẾN từ các xác suất đó rồi cập nhật trạng thái

Sau vài vòng, xác suất ở bước 2 là câu trả lời. Mô hình còn nhận bộ trọng số (w1, w2, w3)
của ba mục tiêu, nên một mạng duy nhất sinh được nhiều điểm trên mặt Pareto.
"""

from __future__ import annotations

import torch
from torch import nn

from eon.part12_gnn.features import (
    LINK_FEATURES, LOAD_FEATURES, ROUTE_FEATURES, UNIT, link_features, load_features, route_features,
)
from eon.part12_gnn.graph import SlotGraph


def mlp(inputs: int, outputs: int, hidden: int = 64) -> nn.Sequential:
    return nn.Sequential(nn.Linear(inputs, hidden), nn.SiLU(), nn.Linear(hidden, outputs))


class Round(nn.Module):
    """Các lớp của một vòng truyền tin."""

    def __init__(self, size: int):
        super().__init__()
        self.route_update, self.route_norm = mlp(2 * size, size), nn.LayerNorm(size)
        self.link_update, self.link_norm = mlp(2 * size + LOAD_FEATURES, size), nn.LayerNorm(size)
        self.score = nn.Linear(size, 1)
        nn.init.zeros_(self.score.weight)
        nn.init.zeros_(self.score.bias)


class RoutingGNN(nn.Module):
    def __init__(self, size: int = 48, rounds: int = 3):
        super().__init__()
        self.settings = {"size": size, "rounds": rounds}
        self.link_in = mlp(LINK_FEATURES + LOAD_FEATURES + 3, size)
        self.route_in = mlp(ROUTE_FEATURES + 3, size)
        self.rounds = nn.ModuleList(Round(size) for _ in range(rounds))
        # Khi chưa học, mạng chỉ biết một điều: nên giữ đường cũ.
        self.keep_bias = nn.Parameter(torch.tensor(4.0))

    def forward(self, graph: SlotGraph, weights: torch.Tensor) -> torch.Tensor:
        """``weights`` [B, 3] -> log xác suất [B, D, K]."""
        batch, (demands, routes, links) = weights.shape[0], graph.uses.shape
        uses = graph.uses.reshape(demands * routes, links)              # [D*K, E]

        def log_softmax(logits: torch.Tensor) -> torch.Tensor:
            return torch.log_softmax(logits.masked_fill(~graph.exists, -1e9), dim=-1)

        def gbps_share(logits: torch.Tensor) -> torch.Tensor:
            """[B, D*K]: Gbps kỳ vọng trên từng đường."""
            return (log_softmax(logits).exp() * graph.gbps.view(1, -1, 1)).flatten(1)

        keep = nn.functional.one_hot(graph.z0_route, routes).float()
        logits = (self.keep_bias * keep).expand(batch, -1, -1)
        load = gbps_share(logits) @ uses                                # [B, E]

        per_link = weights.unsqueeze(1).expand(-1, links, -1)
        per_route = weights.view(batch, 1, 1, 3).expand(-1, demands, routes, -1)
        x = link_features(graph).expand(batch, -1, -1)
        link = self.link_in(torch.cat([x, load_features(graph, load), per_link], -1))
        x = route_features(graph).expand(batch, -1, -1, -1)
        route = self.route_in(torch.cat([x, per_route], -1)).flatten(1, 2)   # [B, D*K, size]

        for r in self.rounds:
            heard = uses @ link                                         # 1. link -> đường
            route = r.route_norm(route + r.route_update(torch.cat([route, heard], -1)))
            logits = logits + r.score(route).view(batch, demands, routes)  # 2. chia xác suất
            share = gbps_share(logits)
            load = share @ uses                                         # 3. đường -> link
            told = uses.T @ (route * share.unsqueeze(-1) / UNIT)
            link = r.link_norm(link + r.link_update(torch.cat([link, told, load_features(graph, load)], -1)))
        return log_softmax(logits)
