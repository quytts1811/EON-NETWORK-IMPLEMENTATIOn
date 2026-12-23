"""Điểm nhanh (surrogate): đoán một cách định tuyến tốt hay xấu mà KHÔNG cấp phổ.

Chấm thật phải chạy decoder và validator, tốn vài mili giây. Điểm nhanh chỉ cộng tải,
nên các phép đột biến có thể thử hàng chục phương án rồi mới chấm thật một cái.

Trả về bộ ba, so sánh theo thứ tự từ trái sang:
    (số lightpath cần + phạt thiếu transceiver, số lightpath phải thêm so với z0, Gbps x chặng)
"""

from __future__ import annotations

from collections import Counter
from typing import Dict, Sequence, Tuple

from eon.part01_objects.instance import StrictInstance
from eon.part07_search.required_lightpaths import required_lightpaths
from eon.part07_search.transceiver_pressure import transceivers_missing, transceivers_used

Score = Tuple[int, int, float]
TRANSCEIVER_PENALTY = 1000  # thiếu một transceiver nặng hơn mọi khoản tiết kiệm lightpath


def quick_score(instance: StrictInstance, routing_genes: Sequence[int], loads: Dict[int, float]) -> Score:
    required = required_lightpaths(instance, loads)
    missing = sum(transceivers_missing(instance, transceivers_used(instance, required)).values())
    have = Counter(g.ip_arc for g in instance.baseline.lightpaths)
    additions = sum(max(0, count - have.get(arc, 0)) for arc, count in required.items())
    delay = 0.0
    for d, route in enumerate(routing_genes):
        delay += instance.demands[d].bandwidth * (len(instance.demand_paths[d][route]) - 1)
    return sum(required.values()) + TRANSCEIVER_PENALTY * missing, additions, delay
