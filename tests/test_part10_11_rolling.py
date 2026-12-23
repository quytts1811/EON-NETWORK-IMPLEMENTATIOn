from dataclasses import replace

from eon.part05_dataset.requests import Request, RequestStream
from eon.part07_search.config import SearchConfig
from eon.part10_rolling.controller import run_rolling
from eon.part10_rolling.evolution_solvers import evolution_solver
from eon.part10_rolling.outcome import HELD
from eon.part10_rolling.project_routes import closest_route, project_routes
from eon.part10_rolling.rho import rho_for
from eon.part11_simulation.network_state import NetworkState
from examples.toy import toy_instance


def test_rho():
    assert rho_for(3, 190) == 29
    assert rho_for(0, 190) >= 10 ** 9


def test_project_routes_keeps_known_and_uses_shortest_for_new():
    instance = toy_instance()
    previous = {"d0": (1, 3, 2), "d1": (1, 4, 3)}
    assert project_routes(previous, instance) == [1, 2, 0, 0, 0]
    assert closest_route([1, 2, 3, 4], [[1, 9, 4], [1, 2, 3, 5, 4]]) == 1


def test_each_slot_starts_from_the_previous_decision():
    slots = [replace(toy_instance(), slot_index=n) for n in range(3)]
    outcomes = run_rolling(slots, evolution_solver(SearchConfig(evaluation_budget=60, max_generations=3)))
    for before, after in zip(outcomes, outcomes[1:]):
        kept = sorted(a.signature for a in before.decoded.allocations)
        assert sorted(after.instance.baseline_signatures.elements()) == kept


def test_infeasible_slot_is_held():
    slot = toy_instance(slots=10)
    slot.demands[0] = replace(slot.demands[0], bandwidth=9999.0)
    outcome = run_rolling([slot], evolution_solver(SearchConfig(evaluation_budget=30)))[0]
    assert outcome.status == HELD and outcome.report.reconfiguration_distance == 0


def request(name, start, end, gbps=10.0):
    return Request(name, "BG", start, end, gbps, "", 2, 1)


def test_stream_boundaries():
    stream = RequestStream([request("a", 0, 5), request("b", 5, 9), request("c", 2, 5)])
    assert [r.request_id for r in stream.active_at(5)] == ["b"]
    assert [(e.time, e.kind) for e in stream.events_in(0, 5)] == [
        (2, "arrival"), (5, "departure"), (5, "departure")]


def test_blocked_request_counts_as_offered_but_not_carried():
    state = NetworkState({0: 15.0}, allocator=None)
    for name in ("a", "b"):
        state.active[name] = 10.0
        if state.fits([0], 10.0):
            state.install(request(name, 0, 1), [0], None)
    assert (state.offered, state.carried) == (20.0, 10.0)
    state.remove(request("a", 0, 1))
    assert state.load[0] == 0.0 and state.carried == 0.0
