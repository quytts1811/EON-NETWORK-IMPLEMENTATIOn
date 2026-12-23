"""Bảng độ rộng khe [link IP][đường quang] cho EON 100G cố định."""

from __future__ import annotations

from typing import List

from eon.part02_spectrum.fixed_rate import eon_slot_width
from eon.part02_spectrum.path_length import fibre_lengths, path_length_km


def fixed_width_table(topology) -> List[List[int]]:
    length = fibre_lengths(topology.optical_edges)
    table: List[List[int]] = []
    for arc, paths in enumerate(topology.optical_paths):
        row = []
        for path in paths:
            if topology.is_local(arc) or len(path) < 2:
                row.append(1)  # hai router cùng trạm: không dùng sợi quang
            else:
                row.append(eon_slot_width(path_length_km(length, path)))
        table.append(row)
    return table
