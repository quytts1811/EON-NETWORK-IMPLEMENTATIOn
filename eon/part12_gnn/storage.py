"""Ghi và đọc mô hình đã học (mỗi file khoảng 300 KB)."""

from __future__ import annotations

from pathlib import Path

import torch

from eon.part12_gnn.model import RoutingGNN


def save_model(model: RoutingGNN, path: str | Path) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    torch.save({"settings": model.settings, "weights": model.state_dict()}, path)


def load_model(path: str | Path) -> RoutingGNN:
    saved = torch.load(path, weights_only=True)
    model = RoutingGNN(**saved["settings"])
    model.load_state_dict(saved["weights"])
    return model.eval()
