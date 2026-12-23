"""Hỏi GNN các cách định tuyến: lấy đường chắc nhất, rồi bốc thăm theo xác suất."""

from __future__ import annotations

from typing import Iterator, List

import torch

from eon.part12_gnn.graph import SlotGraph
from eon.part12_gnn.model import RoutingGNN


@torch.no_grad()
def propose_routes(
    model: RoutingGNN, graph: SlotGraph, weights: torch.Tensor, generator: torch.Generator
) -> Iterator[List[int]]:
    """Dòng vô tận các ``routing_genes``. Mạng chỉ chạy một lần, bốc thăm thì rất rẻ."""
    log_p = model(graph, weights)                          # [B, D, K]
    yield from log_p.argmax(-1).tolist()                   # mỗi bộ trọng số một lời giải chắc nhất
    probability = log_p.exp()
    while True:
        for p in probability:
            yield torch.multinomial(p, 1, generator=generator).squeeze(-1).tolist()
