"""BVT: tách mỗi đường quang thành nhiều "đường quang + tốc độ".

Mẹo giúp phần còn lại của code không phải đổi gì. Trước khi tách, link A có 2 đường
quang: [P0, P1]. Sau khi tách:

    chỉ số       0         1         2         3
    ý nghĩa   P0@100G   P0@200G   P1@100G   P1@200G

Thuật toán vẫn chỉ chọn "chỉ số đường quang", nhưng nay chỉ số đó mang luôn tốc độ. Hệ
quả: đổi tốc độ một lightpath được tính là gỡ một cái và thêm một cái (tốn 2 rho).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Tuple

from eon.part02_spectrum.bvt_rates import BVT_RATES_GBPS, bvt_options
from eon.part02_spectrum.path_length import fibre_lengths, path_length_km


@dataclass
class BvtTables:
    """Bốn bảng cùng kích thước [link IP][chỉ số sau khi tách]."""

    rates: List[List[int]]      # tốc độ Gbps
    widths: List[List[int]]     # số khe
    formats: List[List[str]]    # điều chế
    physical: List[List[int]]   # đường quang vật lý gốc


def _options_for(topology, arc: int, path: List[int], length) -> List[Tuple[int, str, int]]:
    if topology.is_local(arc) or len(path) < 2:
        return [(rate, "local", 1) for rate in BVT_RATES_GBPS]
    km = path_length_km(length, path)
    options = bvt_options(km)
    if not options:
        raise ValueError(f"Không tốc độ BVT nào với tới {km:.0f} km trên link IP {arc}")
    return options


def expand_bvt_paths(topology):
    """Tách đường quang ngay trên ``topology``. Lightpath ban đầu (y0) giữ tốc độ 100G."""
    length = fibre_lengths(topology.optical_edges)
    tables = BvtTables([], [], [], [])
    expanded: List[List[List[int]]] = []
    y0_index: Dict[int, int] = {}
    for arc, paths in enumerate(topology.optical_paths):
        row_path, row_rate, row_width, row_format, row_physical = [], [], [], [], []
        for p_index, path in enumerate(paths):
            options = _options_for(topology, arc, path, length)
            slowest = min(rate for rate, _, _ in options)
            for rate, name, width in options:
                is_y0_path = p_index == topology.y0_optical_path.get(arc, 0)
                if is_y0_path and arc not in y0_index and rate == slowest:
                    y0_index[arc] = len(row_path)
                row_path.append(list(path))
                row_rate.append(int(rate))
                row_width.append(int(width))
                row_format.append(name)
                row_physical.append(p_index)
        expanded.append(row_path)
        tables.rates.append(row_rate)
        tables.widths.append(row_width)
        tables.formats.append(row_format)
        tables.physical.append(row_physical)
    topology.optical_paths = expanded
    topology.y0_optical_path = {arc: y0_index.get(arc, 0) for arc in topology.y0_optical_path}
    topology.bvt = tables
    return topology
