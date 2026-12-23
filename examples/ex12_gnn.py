"""GNN học trên mạng đồ chơi: lúc đầu chỉ biết giữ đường cũ, sau đó tuỳ trọng số mà đổi đường."""

import torch

from eon.part12_gnn.graph import build_graph
from eon.part12_gnn.loss import policy_loss
from eon.part12_gnn.model import RoutingGNN
from eon.part12_gnn.preferences import random_weights
from examples.toy import toy_instance

WISHES = {
    "chỉ cần ít lightpath": [0.90, 0.05, 0.05],
    "chỉ cần ít thay đổi ": [0.05, 0.90, 0.05],
}


def show(title, model, graph):
    print(title)
    for wish, weights in WISHES.items():
        p = model(graph, torch.tensor([weights])).exp()[0]
        moved = [
            f"d{d} đổi sang đường {k}" for d, k in enumerate(p.argmax(-1).tolist()) if k != graph.z0_route[d]
        ]
        print(f"  {wish}: {', '.join(moved) or 'giữ nguyên mọi đường'}")


def main():
    torch.set_num_threads(1)
    torch.manual_seed(0)
    graph, model = build_graph(toy_instance()), RoutingGNN()
    show("Chưa học", model, graph)
    optimizer = torch.optim.Adam(model.parameters(), lr=3e-3)
    generator = torch.Generator().manual_seed(0)
    for _ in range(300):
        weights = random_weights(8, generator)
        loss, _ = policy_loss(graph, model(graph, weights), weights, samples=4)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
    show("Sau 300 bước học", model, graph)


if __name__ == "__main__":
    main()
