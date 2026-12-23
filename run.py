"""Chạy một thuật toán trên một mạng EON.

    python run.py --data <.../Data_Generation/Output> --network bvt_400 --method nsga2 --seed 42
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from eon.experiment import Scenario, run
from eon.part02_spectrum.grid import NETWORKS
from eon.part05_dataset.files import Dataset
from eon.part07_search.config import SearchConfig
from eon.part09_nsga2.config import Nsga2Config
from eon.part10_rolling.evolution_solvers import evolution_solver
from eon.part11_simulation.metrics import summarize


def make_solver(args):
    common = dict(seed=args.seed, evaluation_budget=args.budget)
    if args.method == "ga":
        return evolution_solver(SearchConfig(**common))
    if args.method == "gnn":
        import torch  # chỉ cần khi dùng GNN

        from eon.part12_gnn.fallback import with_fallback
        from eon.part12_gnn.solver import gnn_solver
        from eon.part12_gnn.storage import load_model

        torch.set_num_threads(1)  # như GA và NSGA-II, để so thời gian công bằng
        gnn = gnn_solver(load_model(args.model), args.budget, args.select, args.seed)
        if not args.fallback:
            return gnn
        rescue = Nsga2Config(seed=args.seed, evaluation_budget=args.fallback, selection=args.select)
        return with_fallback(gnn, evolution_solver(rescue), lambda slot: print(f"mốc {slot:2d} phải nhờ NSGA-II"))
    return evolution_solver(Nsga2Config(**common, selection=args.select, ejection_rate=args.ejection))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--data", required=True, help="thư mục Data_Generation/Output")
    parser.add_argument("--network", choices=sorted(NETWORKS), default="bvt_400")
    parser.add_argument("--method", choices=["ga", "nsga2", "gnn"], default="nsga2")
    parser.add_argument("--select", choices=["ideal", "lex"], default="ideal", help="cho nsga2 và gnn")
    parser.add_argument("--ejection", type=float, default=0.0, help="tỉ lệ Ejection Chain, vd 0.3")
    parser.add_argument("--model", help="file mô hình đã học, cho gnn, vd models/bvt_400_seed42.pt")
    parser.add_argument("--fallback", type=int, default=0, metavar="NGÂN_SÁCH",
                        help="cho gnn: mốc nào GNN không có lời giải hợp lệ thì gọi NSGA-II, vd 3000")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--budget", type=int, default=3000, help="số lần đánh giá mỗi mốc")
    parser.add_argument("--slots", type=int, default=12)
    parser.add_argument("--out", help="ghi bảng từng mốc ra file CSV này")
    args = parser.parse_args()
    if args.method == "gnn" and not args.model:
        parser.error("--method gnn cần --model")

    def progress(o):
        r = o.report
        print(f"mốc {o.slot_index:2d} {o.status:6s} N={r.total_lightpaths} "
              f"q={r.reconfiguration_distance} đổi đường={r.reroute_count} {o.runtime_s:.1f}s", flush=True)

    rows = run(Scenario(Dataset(args.data), args.network), make_solver(args), args.slots, progress)
    print(json.dumps(summarize(rows), ensure_ascii=False, indent=2))
    if args.out:
        Path(args.out).parent.mkdir(parents=True, exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


if __name__ == "__main__":
    main()
