import random

from eon.part07_search.config import SearchConfig
from eon.part07_search.context import SearchContext
from eon.part07_search.mutate import OPERATORS, mutate
from eon.part07_search.repair import repair
from eon.part07_search.required_lightpaths import required_lightpaths
from eon.part07_search.target_links import excess_gbps
from examples.toy import toy_instance


def context(**kwargs):
    return SearchContext(toy_instance(**kwargs), SearchConfig(), mutate)


def test_after_move_equals_full_recount():
    ctx, rng = context(), random.Random(3)
    routes = [0] * 5
    loads = ctx.routes.of(routes)
    for _ in range(50):
        d = rng.randrange(5)
        new = rng.randrange(len(ctx.instance.demand_paths[d]))
        loads = ctx.routes.after_move(loads, d, routes[d], new)
        routes[d] = new
        full = ctx.routes.of(routes)
        assert loads.keys() == full.keys()
        assert all(abs(loads[a] - full[a]) < 1e-9 for a in full)


def test_required_and_excess():
    instance = toy_instance()
    assert required_lightpaths(instance, {0: 50.0, 1: 50.1, 2: 0.0}) == {0: 1, 1: 2}
    assert excess_gbps(instance, 0, 53.0) == 3.0


def test_repair_covers_every_load_and_respects_rho():
    ctx = context(rho=2)
    for _ in range(40):
        child = repair(ctx, OPERATORS[ctx.rng.randrange(5)](ctx, ctx.instance.baseline))
        report = ctx.evaluator.evaluate(child)
        assert report.capacity_violations == 0
        assert report.reconfiguration_distance <= 2 or report.added_lightpaths > 1


def test_mutations_never_touch_the_parent():
    ctx = context()
    before = ctx.key(ctx.instance.baseline)
    for operator in OPERATORS:
        operator(ctx, ctx.instance.baseline)
    assert ctx.key(ctx.instance.baseline) == before
