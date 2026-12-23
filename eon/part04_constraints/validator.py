"""Validator: chạy lần lượt C1..C7 rồi điền phiếu ``ConstraintReport``.

Validator không tin decoder: nó tự kiểm lại mọi thứ từ đầu. GA, NSGA-II và GNN đều bị
chấm bởi đúng một validator này nên so sánh mới công bằng.
"""

from __future__ import annotations

from eon.part01_objects.decoded_solution import DecodedSolution
from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.report import ConstraintReport
from eon.part04_constraints.c1_flow import route_loads
from eon.part04_constraints.c2_capacity import arc_supply, capacity_violations
from eon.part04_constraints.c3_mapping import mapping_violations, physical_fibres
from eon.part04_constraints.c4_spectrum import spectrum_violations
from eon.part04_constraints.c5_transceivers import transceiver_violations
from eon.part04_constraints.c6_make_before_break import (
    mbb_capacity_violations,
    mbb_spectrum_violations,
    transient_state,
)
from eon.part04_constraints.c7_reconfiguration import budget_violation, lightpath_changes
from eon.part04_constraints.reroutes import count_reroutes


class StrictValidator:
    def __init__(self, instance: StrictInstance):
        self.instance = instance
        self.arc_index = instance.arc_lookup()
        self.fibres = physical_fibres(instance)

    def evaluate(self, decoded: DecodedSolution) -> ConstraintReport:
        inst, allocations = self.instance, decoded.allocations

        c1, loads, delay = route_loads(inst, self.arc_index, decoded.chromosome)
        supply = arc_supply(inst, ((a.ip_arc, a.optical_path) for a in allocations))
        c2, excess = capacity_violations(loads, supply)
        c3 = mapping_violations(inst, self.fibres, allocations)
        c4 = spectrum_violations(inst, allocations)
        c5, c5_excess = transceiver_violations(inst, (a.ip_arc for a in allocations))

        added, removed = lightpath_changes(inst, allocations)
        transient = transient_state(inst, added)
        c6_spectrum = mbb_spectrum_violations(inst, transient)
        c6_capacity = mbb_capacity_violations(inst, loads, transient)
        distance = sum(added.values()) + sum(removed.values())
        c7 = budget_violation(inst, distance)

        hard = (c1, c2, c3, c4, c5, c6_spectrum, c6_capacity, c7, decoded.decode_failures)
        return ConstraintReport(
            feasible=all(v == 0 for v in hard),
            total_lightpaths=len(allocations),
            delay_cost=delay,
            flow_violations=c1,
            capacity_violations=c2,
            capacity_excess=excess,
            mapping_violations=c3,
            spectrum_violations=c4,
            mbb_spectrum_violations=c6_spectrum,
            mbb_capacity_violations=c6_capacity,
            reconfiguration_distance=distance,
            reconfiguration_violations=c7,
            added_lightpaths=sum(added.values()),
            removed_lightpaths=sum(removed.values()),
            decode_failures=decoded.decode_failures,
            notes=list(decoded.decode_notes),
            transceiver_violations=c5,
            transceiver_excess=c5_excess,
            local_lightpaths=sum(1 for a in allocations if a.ip_arc in inst.local_arcs),
            reroute_count=count_reroutes(inst, decoded.chromosome),
            weights=inst.objective_weights,
        )
