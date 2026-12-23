"""Chi phí của một cách định tuyến, và chi phí nếu MỘT demand đổi ý.

    chi phí = w1*N + w2*(q+ + q-) + w3*R + phạt vi phạm

Đây là bản tính nhanh bằng tensor, bám theo repair ở part07 (kể cả việc trả lại lightpath
cũ khi vượt rho). Nó chỉ dùng để dạy GNN. Lời giải GNN đưa ra vẫn được chấm bằng decoder
và validator thật.

Ký hiệu chiều: B = số cách định tuyến, D = demand, K = đường, E = link.
"""

from __future__ import annotations

from dataclasses import astuple, dataclass

import torch

from eon.part12_gnn.graph import SlotGraph

PENALTY = 3.0      # một đơn vị vi phạm đắt bằng 3 lightpath
NEARLY_FULL = 0.7  # khe trống thường vụn, dùng tới 70% là đã khó tìm được khối liền


@dataclass
class Totals:
    """Các số cộng dồn. Cộng, trừ được như số thường."""

    lightpaths: torch.Tensor
    added: torch.Tensor
    removed: torch.Tensor
    penalty: torch.Tensor

    def __add__(self, other: "Totals") -> "Totals":
        return Totals(*(a + b for a, b in zip(astuple(self), astuple(other))))

    def __sub__(self, other: "Totals") -> "Totals":
        return Totals(*(a - b for a, b in zip(astuple(self), astuple(other))))

    def map(self, function) -> "Totals":
        return Totals(*(function(x) for x in astuple(self)))


def link_loads(graph: SlotGraph, routes: torch.Tensor) -> torch.Tensor:
    """``routes`` [B, D] -> tải [B, E]."""
    chosen = graph.uses[torch.arange(routes.shape[1]), routes]      # [B, D, E]
    return torch.einsum("bde,d->be", chosen, graph.gbps)


def transceiver_price(graph: SlotGraph, loads: torch.Tensor) -> torch.Tensor:
    """[B, E]: link có mấy đầu nằm ở router đã dùng hết transceiver.

    Phạt từ lúc vừa hết, chứ không đợi vượt, để GNN chừa lại một cái: nó bốc thăm nên
    nếu nhắm đúng sát giới hạn thì khoảng một nửa số lần sẽ vượt.
    """
    used = graph.links.lightpaths(loads) @ graph.links.ends          # [B, V]
    short = (used >= graph.links.transceivers).float()
    return short @ graph.links.ends.T


def fibre_price(graph: SlotGraph, loads: torch.Tensor) -> torch.Tensor:
    """[B, E]: thêm một lightpath ở link e thì đè lên mấy sợi quang đã gần hết khe."""
    full = (graph.links.fibre_use(loads) > NEARLY_FULL).float()
    return full @ (graph.links.fibre_slots > 0).float().T


def per_link(graph: SlotGraph, load: torch.Tensor, prices: tuple[torch.Tensor, torch.Tensor]) -> Totals:
    """Đóng góp của từng link vào các tổng. ``prices`` = (giá transceiver, giá sợi quang)."""
    n = graph.links.lightpaths(load)
    added = (n - graph.links.count).clamp(min=0.0)
    removed = (graph.links.count - n).clamp(min=0.0)
    no_spectrum = (added - graph.links.room).clamp(min=0.0)
    return Totals(n, added, removed, no_spectrum + prices[0] * n + prices[1] * added)


def prices_at(graph: SlotGraph, loads: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    return transceiver_price(graph, loads), fibre_price(graph, loads)


def total_cost(t: Totals, reroutes: torch.Tensor, weights: torch.Tensor, rho: float) -> torch.Tensor:
    """``weights`` dạng [..., 3]."""
    over = (t.added + t.removed - rho).clamp(min=0.0)
    returned = torch.minimum(over, t.removed)  # trả lại lightpath cũ: q giảm 1, N tăng 1
    objectives = torch.stack([t.lightpaths + returned, t.added + t.removed - returned, reroutes], -1)
    return (weights * objectives).sum(-1) + PENALTY * (t.penalty + over - returned)


def deviation_costs(graph: SlotGraph, routes: torch.Tensor, weights: torch.Tensor) -> torch.Tensor:
    """[B, D, K]: chi phí toàn mạng nếu demand d chuyển sang đường k, người khác giữ nguyên.

    Ô k = đường d đang đi chính là chi phí hiện tại. ``weights`` dạng [B, 3].
    """
    everyone = torch.arange(routes.shape[1])
    loads = link_loads(graph, routes)                                # [B, E]
    prices = prices_at(graph, loads)
    gbps = graph.gbps.view(1, -1, 1)

    # Nhấc demand d ra khỏi mạng, rồi hỏi từng link: thêm d vào đây thì tốn gì?
    without = loads.unsqueeze(1) - gbps * graph.uses[everyone, routes]            # [B, D, E]
    each = tuple(p.unsqueeze(1) for p in prices)
    extra = per_link(graph, without + gbps, each) - per_link(graph, without, each)
    # Cộng các link trên đường k.
    on_route = extra.map(lambda x: torch.einsum("bde,dke->bdk", x, graph.uses))   # [B, D, K]

    now = per_link(graph, loads, prices).map(lambda x: x.sum(-1)[:, None, None])
    mine = routes.unsqueeze(-1)                                                   # [B, D, 1]
    totals = now - on_route.map(lambda x: x.gather(2, mine)) + on_route
    reroutes_now = graph.rerouted[everyone, routes]                               # [B, D]
    reroutes = (reroutes_now.sum(-1, keepdim=True) - reroutes_now).unsqueeze(-1) + graph.rerouted
    return total_cost(totals, reroutes, weights[:, None, None, :], graph.rho)
