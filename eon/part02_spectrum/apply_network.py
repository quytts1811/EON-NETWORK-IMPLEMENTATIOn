"""Gắn loại mạng EON (part02/grid.py) vào topology vừa đọc từ CSV."""

from __future__ import annotations

from typing import List

from eon.part02_spectrum.bvt_paths import expand_bvt_paths
from eon.part02_spectrum.fixed_width_table import fixed_width_table
from eon.part02_spectrum.grid import SpectrumConfig


def apply_network(topology, spectrum: SpectrumConfig):
    """Gọi đúng một lần cho mỗi topology."""
    if topology.spectrum is not None:
        raise ValueError("Topology này đã được gắn loại mạng rồi")
    topology.spectrum = spectrum
    if spectrum.bvt:
        expand_bvt_paths(topology)
    return topology


def slot_widths(topology) -> List[List[int]]:
    """Bảng độ rộng khe [link IP][đường quang], đúng cho cả BVT và 100G cố định."""
    if topology.bvt is not None:
        return topology.bvt.widths
    return fixed_width_table(topology)
