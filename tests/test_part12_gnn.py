import random
from types import SimpleNamespace

import pytest

torch = pytest.importorskip("torch")
torch.set_num_threads(1)  # bài toán nhỏ, nhiều luồng chỉ chậm thêm

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.lightpath import LightpathGene
from eon.part03_assignment.decoder import SpectrumDecoder
from eon.part07_search.config import SearchConfig
from eon.part07_search.context import SearchContext
from eon.part07_search.mutate import mutate
from eon.part07_search.repair import repair
from eon.part12_gnn.cost import deviation_costs, per_link, link_loads, prices_at, total_cost
from eon.part12_gnn.fallback import with_fallback
from eon.part12_gnn.graph import build_graph
from eon.part12_gnn.loss import policy_loss
from eon.part12_gnn.model import RoutingGNN
from eon.part12_gnn.place import place_new_lightpaths
from eon.part12_gnn.preferences import random_weights, weight_grid
from eon.part12_gnn.solver import solve_gnn
from eon.part12_gnn.storage import load_model, save_model
from eon.part12_gnn.training import TrainingConfig, train
from examples.toy import toy_instance


def random_routes(instance, rng):
    return [rng.randrange(len(paths)) for paths in instance.demand_paths]


def fast_cost(graph, routes, weights):
    loads = link_loads(graph, routes)
    totals = per_link(graph, loads, prices_at(graph, loads)).map(lambda x: x.sum(-1))
    reroutes = graph.rerouted[torch.arange(routes.shape[1]), routes].sum(-1)
    return total_cost(totals, reroutes, weights, graph.rho)


def test_fast_cost_equals_the_real_decoder_when_feasible():
    instance, rng = toy_instance(), random.Random(0)
    ctx, graph = SearchContext(instance, SearchConfig(), mutate), build_graph(instance)
    checked = 0
    for _ in range(60):
        routes = random_routes(instance, rng)
        fixed = repair(ctx, StrictChromosome(routes, list(instance.baseline.lightpaths)))
        report = ctx.evaluator.evaluate(fixed)
        if not report.feasible or fixed.routing_genes != routes:
            continue
        checked += 1
        real = (report.total_lightpaths, report.reconfiguration_distance, report.reroute_count)
        for axis, value in enumerate(real):
            weights = torch.eye(3)[axis].unsqueeze(0)
            assert fast_cost(graph, torch.tensor([routes]), weights).item() == pytest.approx(value)
    assert checked >= 10


def test_deviation_costs_equal_moving_each_demand_by_hand():
    instance, rng = toy_instance(), random.Random(1)
    graph, weights = build_graph(instance), torch.tensor([[0.5, 0.3, 0.2]])
    for _ in range(10):
        routes = random_routes(instance, rng)
        table = deviation_costs(graph, torch.tensor([routes]), weights)[0]
        for d, paths in enumerate(instance.demand_paths):
            for k in range(len(paths)):
                moved = routes[:d] + [k] + routes[d + 1:]
                by_hand = fast_cost(graph, torch.tensor([moved]), weights).item()
                assert table[d, k].item() == pytest.approx(by_hand, abs=1e-4)


def test_model_gives_probabilities_and_never_picks_a_missing_route():
    graph = build_graph(toy_instance())
    p = RoutingGNN()(graph, weight_grid()).exp()
    assert torch.allclose(p.sum(-1), torch.ones(p.shape[:2]), atol=1e-5)
    assert p[:, ~graph.exists].max() < 1e-6


def test_untrained_model_keeps_the_old_routes():
    graph = build_graph(toy_instance())
    assert (RoutingGNN()(graph, weight_grid()).argmax(-1) == graph.z0_route).all()


def test_learning_lowers_the_cost():
    torch.manual_seed(0)
    graph, model, draw = build_graph(toy_instance()), RoutingGNN(), torch.Generator().manual_seed(0)
    optimizer = torch.optim.Adam(model.parameters(), lr=3e-3)

    def cost():
        torch.manual_seed(1)
        with torch.no_grad():
            return policy_loss(graph, model(graph, weight_grid()), weight_grid(), 64)[1]

    before = cost()
    for _ in range(150):
        weights = random_weights(8, draw)
        loss, _ = policy_loss(graph, model(graph, weights), weights, 4)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    assert cost() < before


def test_learning_finds_a_good_route_that_starts_almost_impossible():
    """d3 đi vòng thì bớt được một lightpath, nhưng lúc đầu GNN gần như không bao giờ thử."""
    torch.manual_seed(0)
    graph, model = build_graph(toy_instance()), RoutingGNN()
    only_lightpaths = torch.tensor([[0.9, 0.05, 0.05]])
    assert model(graph, only_lightpaths).exp()[0, 3, 1] < 0.05
    optimizer = torch.optim.Adam(model.parameters(), lr=3e-3)
    for _ in range(60):
        loss, _ = policy_loss(graph, model(graph, only_lightpaths), only_lightpaths, 4)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    kept = model(graph, only_lightpaths).argmax(-1)[0] == graph.z0_route
    assert not kept.all()


def test_train_then_save_then_solve(tmp_path):
    instance = toy_instance()
    model = train([[instance]], TrainingConfig(epochs=2, decision_budget=5))
    save_model(model, tmp_path / "toy.pt")
    a = solve_gnn(instance, model, 40, "ideal", 1)
    b = solve_gnn(instance, load_model(tmp_path / "toy.pt"), 40, "ideal", 1)
    assert a.report.feasible and a.pareto_front == b.pareto_front


def test_blocked_lightpath_moves_to_another_optical_path():
    """Link 1-3 có hai đường quang. Sợi 1-2 đầy thì phải đi vòng 1-4-3."""
    instance = toy_instance()
    wanted = StrictChromosome([0] * 5, list(instance.baseline.lightpaths) + [LightpathGene(1, 0, None)])
    free = place_new_lightpaths(instance, wanted)
    assert free.lightpaths[-1].optical_path == 0
    crowded = toy_instance(slots=16)
    filler = [LightpathGene(0, 0, None)] * 4
    wanted = StrictChromosome([0] * 5, list(crowded.baseline.lightpaths) + filler + [LightpathGene(1, 0, None)])
    before = SpectrumDecoder(crowded).decode(wanted).decode_failures
    after = SpectrumDecoder(crowded).decode(place_new_lightpaths(crowded, wanted)).decode_failures
    assert after < before


def test_fibre_use_adds_up_links_that_share_a_fibre():
    graph = build_graph(toy_instance())
    links = graph.links
    nothing_new = links.fibre_use(links.capacity)
    assert nothing_new.max() == 0
    one = links.capacity + torch.tensor([1.0, 0, 0, 0, 0])
    two = links.capacity + torch.tensor([1.0, 1.0, 0, 0, 0])
    assert links.fibre_use(two).max() >= links.fibre_use(one).max() > 0


def test_fallback_is_called_only_when_the_fast_solver_fails():
    good, bad = (SimpleNamespace(report=SimpleNamespace(feasible=f), runtime_s=1.0) for f in (True, False))
    rescued, instance = [], SimpleNamespace(slot_index=7)
    assert with_fallback(lambda i, p: good, None, rescued.append)(instance, None) is good
    assert rescued == []
    rescue = SimpleNamespace(report=good.report, runtime_s=5.0)
    assert with_fallback(lambda i, p: bad, lambda i, p: rescue, rescued.append)(instance, None) is rescue
    assert rescued == [7] and rescue.runtime_s == 6.0
