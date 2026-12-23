"""Bộ điều khiển 12 mốc.

``solver(instance, previous)`` là hàm bất kỳ trả về ``SolveResult``. GA, NSGA-II và GNN
cắm vào cùng một chỗ này, nên chỉ khác nhau ở cách tìm lời giải.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Callable, List, Optional, Sequence

from eon.part01_objects.instance import StrictInstance
from eon.part03_assignment.decoder import SpectrumDecoder
from eon.part04_constraints.validator import StrictValidator
from eon.part07_search.result import SolveResult
from eon.part10_rolling.chain import chain
from eon.part10_rolling.outcome import HELD, SOLVED, SlotOutcome
from eon.part10_rolling.rho import rho_for

Solver = Callable[[StrictInstance, Optional[SlotOutcome]], SolveResult]


def _hold(instance: StrictInstance, result: SolveResult) -> SlotOutcome:
    """Giữ mạng cũ: q+ = q- = 0. Phần thiếu dung lượng (nếu có) sẽ thành blocking."""
    decoded = SpectrumDecoder(instance).decode(instance.baseline)
    report = StrictValidator(instance).evaluate(decoded)
    return SlotOutcome(
        instance.slot_index, HELD, instance, instance.baseline, decoded, report,
        result.evaluations, result.runtime_s, result.final_population,
    )


def run_rolling(
    instances: Sequence[StrictInstance], solver: Solver,
    progress: Optional[Callable[[SlotOutcome], None]] = None,
) -> List[SlotOutcome]:
    outcomes: List[SlotOutcome] = []
    previous: Optional[SlotOutcome] = None
    for slot, raw in enumerate(instances):
        if previous is None:
            instance = replace(raw, rho=rho_for(slot, 0))
        else:
            instance = chain(raw, previous, rho_for(slot, previous.report.total_lightpaths))
        result = solver(instance, previous)
        if result.report.feasible:
            outcome = SlotOutcome(
                slot, SOLVED, instance, result.chromosome, result.decoded, result.report,
                result.evaluations, result.runtime_s, result.final_population, result.pareto_front,
            )
        else:
            outcome = _hold(instance, result)
        outcomes.append(outcome)
        previous = outcome
        if progress is not None:
            progress(outcome)
    return outcomes
