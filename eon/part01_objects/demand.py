"""Demand: một yêu cầu lưu lượng giữa hai router IP."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class DemandSpec:
    """Ví dụ: ``DemandSpec("h_dyn_0", 24, 1, 13.3)`` là 13,3 Gbps từ router 24 đến router 1."""

    id: str
    source: int
    destination: int
    bandwidth: float  # Gbps
