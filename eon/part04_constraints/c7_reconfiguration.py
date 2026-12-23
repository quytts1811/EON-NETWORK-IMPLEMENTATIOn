"""C7 - Ngân sách thay đổi: q+ + q- <= rho.

q+ là các lightpath có trong lời giải mà z0 không có, q- là ngược lại.
"""

from __future__ import annotations

from collections import Counter
from typing import Iterable, Tuple

from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LightpathAllocation, Signature


def lightpath_changes(
    instance: StrictInstance, allocations: Iterable[LightpathAllocation]
) -> Tuple[Counter[Signature], Counter[Signature]]:
    """(q+, q-)."""
    final = Counter(alloc.signature for alloc in allocations)
    baseline = instance.baseline_signatures
    return final - baseline, baseline - final


def budget_violation(instance: StrictInstance, distance: int) -> int:
    return max(0, distance - instance.rho)
