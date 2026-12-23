"""C6 - Make-before-break: lúc chuyển đổi, mạng chứa z0 VÀ mọi lightpath mới cùng lúc.

Trạng thái tạm này (z0 + q+) cũng phải không đụng phổ và đủ dung lượng.
"""

from __future__ import annotations

from collections import Counter
from typing import Dict, List

from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LightpathAllocation, Signature
from eon.part04_constraints.c2_capacity import arc_supply, capacity_violations
from eon.part04_constraints.c4_spectrum import spectrum_violations


def transient_state(instance: StrictInstance, added: Counter[Signature]) -> List[LightpathAllocation]:
    """z0 + q+: mọi lightpath cùng tồn tại trong lúc chuyển."""
    old = [LightpathAllocation(*sig) for sig in instance.baseline_signatures.elements()]
    return old + [LightpathAllocation(*sig) for sig in added.elements()]


def mbb_spectrum_violations(instance: StrictInstance, transient: List[LightpathAllocation]) -> int:
    return spectrum_violations(instance, transient)


def mbb_capacity_violations(
    instance: StrictInstance, loads: Dict[int, float], transient: List[LightpathAllocation]
) -> int:
    supply = arc_supply(instance, ((a.ip_arc, a.optical_path) for a in transient))
    return capacity_violations(loads, supply)[0]
