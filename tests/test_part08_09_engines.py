import random
from itertools import product

from eon.part07_search.config import SearchConfig
from eon.part07_search.context import SearchContext
from eon.part07_search.mutate import mutate
from eon.part08_ga.engine import solve_ga
from eon.part09_nsga2.config import Nsga2Config
from eon.part09_nsga2.crowding import assign_crowding
from eon.part09_nsga2.dominance import dominates
from eon.part09_nsga2.ejection_chain.mutate import ejection_chain
from eon.part09_nsga2.engine import solve_nsga2
from eon.part09_nsga2.individual import Individual
from eon.part09_nsga2.sorting import non_dominated_sort
from examples.ex09_ejection_chain import abc_instance
from examples.toy import toy_instance


def people(points, violation=0.0):
    return [Individual(None, None, p, violation) for p in points]


def test_dominance():
    assert dominates((190, 15, 20), (193, 15, 22))
    assert not dominates((190, 15, 20), (188, 30, 20))
    assert not dominates((1, 1, 1), (1, 1, 1))


def test_sort_puts_infeasible_last():
    good, bad = people([(5, 5, 5), (4, 6, 5)]), people([(1, 1, 1)], violation=2.0)
    assert [len(front) for front in non_dominated_sort(good + bad)] == [2, 1]


def test_crowding_prefers_sparse_regions():
    front = people([(0, 10, 0), (1, 9, 0), (2, 8, 0), (9, 1, 0), (10, 0, 0)])
    assign_crowding(front)
    assert front[0].crowding == front[-1].crowding == float("inf")
    assert front[3].crowding > front[1].crowding


def brute_force_front(instance):
    """Mặt Pareto thật, duyệt mọi cách định tuyến (chỉ làm được trên mạng đồ chơi)."""
    ctx = SearchContext(instance, SearchConfig(evaluation_budget=10 ** 6), mutate)
    points = set()
    genes = instance.baseline.lightpaths
    for routes in product(*(range(len(p)) for p in instance.demand_paths)):
        for mask in range(1 << len(genes)):
            chrom = instance.baseline.copy()
            chrom.routing_genes = list(routes)
            chrom.lightpaths = [g for i, g in enumerate(genes) if mask >> i & 1]
            r = ctx.evaluator.evaluate(chrom)
            if r.feasible:
                points.add((r.total_lightpaths, r.reconfiguration_distance, r.reroute_count))
    return sorted(p for p in points if not any(dominates(q, p) for q in points))


def test_both_engines_reach_the_true_optimum_on_the_toy_network():
    truth = brute_force_front(toy_instance())
    ga = solve_ga(toy_instance(), SearchConfig(evaluation_budget=300, max_generations=20)).report
    assert ga.feasible and ga.total_lightpaths == truth[0][0]
    front = solve_nsga2(toy_instance(), Nsga2Config(evaluation_budget=300, max_generations=20)).pareto_front
    assert front == truth


def test_ejection_chain_frees_one_lightpath():
    ctx = SearchContext(abc_instance(), Nsga2Config(), mutate)
    ctx.rng = random.Random(1)
    child = ejection_chain(ctx, ctx.instance.baseline)
    assert child.routing_genes[3:] == [1, 1]
    report = ctx.evaluator.evaluate(child)
    assert report.feasible and report.removed_lightpaths == 1 and report.reroute_count == 2
