"""Dạy GNN mà không cần lời giải mẫu.

Cách thường gặp (REINFORCE) chấm cả lời giải bằng một con số rồi khen chê chung 400
demand, rất nhiễu. Ở đây tính được hẳn chi phí khi TỪNG demand đổi sang TỪNG đường
(cost.py), nên mỗi demand được khen chê đúng phần của mình:

    lợi(d, k)   = chi phí hiện tại - chi phí nếu d đổi sang k
    đích(d, k)  ~ xác_suất(d, k)^(1 - quên) x exp(lợi(d, k) / nhiệt độ)
    loss        = kéo xác suất về phía đích (cross-entropy)

Vì sao không lấy đạo hàm thẳng của chi phí kỳ vọng: đạo hàm đó nhân với xác suất, nên
đường nào đang gần 0 thì dù tốt cũng không bao giờ được thử lại, và GNN kẹt ở "luôn giữ
đường cũ". Cách này thì đường tốt luôn kéo được xác suất lên. ``quên`` giữ cho các xác
suất không dính chặt vào 0 hay 1.
"""

from __future__ import annotations

import torch

from eon.part12_gnn.cost import deviation_costs
from eon.part12_gnn.graph import SlotGraph

TEMPERATURE = 0.1
FORGET = 0.1


def policy_loss(
    graph: SlotGraph, log_p: torch.Tensor, weights: torch.Tensor, samples: int,
    temperature: float = TEMPERATURE, forget: float = FORGET,
) -> tuple[torch.Tensor, float]:
    """(loss để đạo hàm, chi phí trung bình của các mẫu để theo dõi)."""
    batch, demands, routes = log_p.shape
    missing = ~graph.exists
    with torch.no_grad():
        drawn = torch.multinomial(log_p.exp().reshape(-1, routes), samples, replacement=True)
        drawn = drawn.view(batch, demands, samples).permute(0, 2, 1).reshape(-1, demands)   # [B*S, D]
        costs = deviation_costs(graph, drawn, weights.repeat_interleave(samples, 0))
        current = costs.gather(2, drawn.unsqueeze(-1))
        gain = (current - costs).view(batch, samples, demands, routes).mean(1)
        target = (1 - forget) * log_p + gain / temperature
        target = target.masked_fill(missing, -1e9).softmax(-1)
    loss = -(target * log_p.masked_fill(missing, 0.0)).sum(-1).mean()
    return loss, current[:, 0].mean().item()
