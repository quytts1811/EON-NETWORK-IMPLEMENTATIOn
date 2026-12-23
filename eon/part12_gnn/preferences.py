"""Bộ trọng số (w1, w2, w3) cho ba mục tiêu (N, q+ + q-, R).

Một bộ trọng số ứng với một điểm trên mặt Pareto, nên hỏi GNN nhiều bộ là được cả mặt.
"""

from __future__ import annotations

import torch

FLOOR = 0.05  # không mục tiêu nào bị bỏ qua hẳn


def random_weights(count: int, generator: torch.Generator) -> torch.Tensor:
    """[count, 3], rải đều trên tam giác w1 + w2 + w3 = 1."""
    x = -torch.log(torch.rand(count, 3, generator=generator).clamp(min=1e-9))
    return FLOOR + (1 - 3 * FLOOR) * x / x.sum(-1, keepdim=True)


def weight_grid(steps: int = 4) -> torch.Tensor:
    """Lưới đều trên tam giác. steps=4 cho 15 bộ, gồm cả ba góc."""
    points = [
        (i / steps, j / steps, (steps - i - j) / steps)
        for i in range(steps + 1) for j in range(steps + 1 - i)
    ]
    return FLOOR + (1 - 3 * FLOOR) * torch.tensor(points)
