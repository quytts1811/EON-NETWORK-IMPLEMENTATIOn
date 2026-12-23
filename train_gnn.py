"""Huấn luyện GNN cho một mạng EON (xem eon/part12_gnn/README.md).

    python -m tools.make_training_streams --generator <.../Data_Generation> --out runs/streams
    python train_gnn.py --data <.../Data_Generation/Output> --network bvt_400 --streams runs/streams/*.csv
"""

from __future__ import annotations

import argparse
import copy
import csv
from pathlib import Path
from time import perf_counter

import torch

from eon.experiment import Scenario
from eon.part02_spectrum.grid import NETWORKS
from eon.part05_dataset.files import Dataset
from eon.part05_dataset.load_requests import parse_request
from eon.part05_dataset.requests import RequestStream
from eon.part12_gnn.storage import save_model
from eon.part12_gnn.training import TrainingConfig, train


def read_stream(path: str) -> RequestStream:
    with open(path, encoding="utf-8", newline="") as handle:
        return RequestStream([parse_request(row) for row in csv.DictReader(handle)])


def slots_of(base: Scenario, path: str) -> list:
    """12 đề bài khi mạng ``base`` gặp luồng request trong ``path``."""
    scenario = copy.copy(base)
    scenario.stream = read_stream(path)
    return scenario.slots()[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--data", required=True, help="thư mục Data_Generation/Output")
    parser.add_argument("--network", choices=sorted(NETWORKS), default="bvt_400")
    parser.add_argument("--streams", nargs="+", required=True, help="các file request để học")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--epochs", type=int, default=TrainingConfig.epochs)
    parser.add_argument("--threads", type=int, default=1)
    parser.add_argument("--out", help="mặc định models/<mạng>_seed<seed>.pt")
    args = parser.parse_args()

    torch.set_num_threads(args.threads)
    base = Scenario(Dataset(args.data), args.network)
    streams = [slots_of(base, path) for path in args.streams]
    started = perf_counter()

    def progress(epoch, costs):
        print(f"vòng {epoch + 1}  chi phí {sum(costs) / len(costs):7.2f}  {perf_counter() - started:6.0f}s", flush=True)

    model = train(streams, TrainingConfig(seed=args.seed, epochs=args.epochs), progress)
    out = Path(args.out or f"models/{args.network}_seed{args.seed}.pt")
    save_model(model, out)
    print("đã lưu", out)


if __name__ == "__main__":
    main()
