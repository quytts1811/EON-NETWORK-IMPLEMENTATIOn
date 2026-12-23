"""Vòng huấn luyện.

Mỗi luồng lưu lượng huấn luyện được chạy đủ 12 mốc bằng chính bộ điều khiển ở part10. Tại
mỗi mốc: cập nhật GNN vài bước, rồi để GNN quyết định và đi tiếp. Nhờ vậy GNN gặp đúng
loại z0 mà nó sẽ tự tạo ra khi chạy thật.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable, List, Optional, Sequence

import torch

from eon.part01_objects.instance import StrictInstance
from eon.part10_rolling.controller import run_rolling
from eon.part12_gnn.graph import build_graph
from eon.part12_gnn.loss import policy_loss
from eon.part12_gnn.model import RoutingGNN
from eon.part12_gnn.preferences import random_weights
from eon.part12_gnn.solver import solve_gnn


@dataclass
class TrainingConfig:
    seed: int = 42
    epochs: int = 2
    steps_per_slot: int = 3
    preferences: int = 6       # số bộ trọng số mỗi bước
    samples: int = 4           # số mẫu cho mỗi bộ trọng số
    learning_rate: float = 2e-3
    temperature: float = 0.1   # xem loss.py
    forget: float = 0.1
    decision_budget: int = 24  # số lần chấm thật để quyết định z0 của mốc sau


class Trainer:
    def __init__(self, model: RoutingGNN, cfg: TrainingConfig, total_steps: int):
        self.model, self.cfg, self.total, self.step = model, cfg, total_steps, 0
        self.optimizer = torch.optim.Adam(model.parameters(), lr=cfg.learning_rate)
        self.generator = torch.Generator().manual_seed(cfg.seed)
        self.costs: List[float] = []

    def update(self, instance: StrictInstance) -> None:
        graph = build_graph(instance)
        for _ in range(self.cfg.steps_per_slot):
            done = min(1.0, self.step / self.total)
            for group in self.optimizer.param_groups:   # giảm dần tốc độ học
                group["lr"] = self.cfg.learning_rate * (0.05 + 0.95 * (1 + math.cos(math.pi * done)) / 2)
            weights = random_weights(self.cfg.preferences, self.generator)
            loss, cost = policy_loss(graph, self.model(graph, weights), weights, self.cfg.samples,
                                     self.cfg.temperature, self.cfg.forget)
            self.optimizer.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
            self.optimizer.step()
            self.costs.append(cost)
            self.step += 1

    def solver(self, instance: StrictInstance, previous):
        """Vừa học vừa quyết định, dùng như một solver bình thường."""
        self.update(instance)
        return solve_gnn(instance, self.model, self.cfg.decision_budget, "ideal", self.step)


def train(
    streams: Sequence[Sequence[StrictInstance]], cfg: TrainingConfig,
    progress: Optional[Callable[[int, List[float]], None]] = None,
) -> RoutingGNN:
    """``streams`` = với mỗi luồng lưu lượng, danh sách đề bài của 12 mốc."""
    torch.manual_seed(cfg.seed)
    model = RoutingGNN()
    slots = sum(len(s) for s in streams)
    trainer = Trainer(model, cfg, cfg.epochs * slots * cfg.steps_per_slot)
    order = torch.Generator().manual_seed(cfg.seed)
    for epoch in range(cfg.epochs):
        for index in torch.randperm(len(streams), generator=order).tolist():
            trainer.costs = []
            run_rolling(streams[index], trainer.solver)
            if progress is not None:
                progress(epoch, trainer.costs)
    return model
