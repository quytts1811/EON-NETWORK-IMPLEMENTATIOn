"""Đang dùng bao nhiêu phần trăm phổ của toàn mạng?"""

from __future__ import annotations

from eon.part03_assignment.occupancy import new_occupancy, reserve
from eon.part10_rolling.outcome import SlotOutcome


def spectrum_usage(outcome: SlotOutcome) -> float:
    instance, used = outcome.instance, new_occupancy()
    for a in outcome.decoded.allocations:
        reserve(used, instance.optical_edges_for(a), a.slot, instance.slot_width(a.ip_arc, a.optical_path))
    return sum(bits.bit_count() for bits in used.values()) / (instance.slots * len(instance.optical_edges))
