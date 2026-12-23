"""Chạy một thuật toán qua trọn 24 giờ: dựng đề bài -> 12 mốc -> mô phỏng -> bảng số."""

from __future__ import annotations

from typing import Callable, Dict, List, Optional, Tuple

from eon.part02_spectrum.apply_network import apply_network
from eon.part02_spectrum.grid import NETWORKS
from eon.part03_assignment.initial_state import materialize_y0
from eon.part05_dataset.files import Dataset
from eon.part05_dataset.load_requests import load_requests
from eon.part05_dataset.load_topology import load_topology
from eon.part05_dataset.requests import RequestStream
from eon.part05_dataset.timeline import Timeline
from eon.part06_demands.build_instance import build_instance
from eon.part06_demands.optical_distance import OpticalDistance
from eon.part06_demands.slot_demands import build_slot_demands
from eon.part10_rolling.controller import Solver, run_rolling
from eon.part11_simulation.metrics import slot_row
from eon.part11_simulation.window import install_routes, replay


class Scenario:
    """Một mạng EON + một luồng request."""

    def __init__(self, data: Dataset, network: str, stream: Optional[RequestStream] = None):
        self.topology = apply_network(load_topology(data), NETWORKS[network])
        self.stream = stream if stream is not None else load_requests(data)
        self.timeline = Timeline()
        self.y0 = materialize_y0(self.topology)
        self.distance = OpticalDistance(self.topology)

    def slots(self, count: Optional[int] = None) -> Tuple[List, List]:
        """(demand, instance) của từng mốc."""
        times = [self.timeline.reopt_time(n) for n in range(count or self.timeline.num_slots)]
        demands = [
            build_slot_demands(self.topology, self.distance, self.stream.active_at(t)) for t in times
        ]
        return demands, [build_instance(self.topology, d, self.y0, n) for n, d in enumerate(demands)]


def run(scenario: Scenario, solver: Solver, slots: Optional[int] = None,
        progress: Optional[Callable] = None) -> List[Dict]:
    demands, instances = scenario.slots(slots)
    rows = []
    for outcome in run_rolling(instances, solver, progress):
        slot = outcome.slot_index
        state, dropped = install_routes(
            scenario.topology, demands[slot], outcome.chromosome.routing_genes, outcome.link_capacity
        )
        tally = replay(scenario.topology, state, scenario.stream, *scenario.timeline.window_bounds(slot))
        rows.append(slot_row(outcome, tally, dropped))
    return rows
