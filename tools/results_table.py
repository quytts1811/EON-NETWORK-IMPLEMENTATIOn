"""Gộp các file CSV trong ``results/`` thành bảng Markdown (trung bình các seed, bỏ mốc 0).

    python -m tools.results_table results
"""

from __future__ import annotations

import csv
import sys
from collections import defaultdict
from pathlib import Path
from statistics import mean

from eon.part11_simulation.metrics import summarize

NETWORKS = {"bvt_400": "EON+BVT 400", "bvt_200": "EON+BVT 200", "eon_400": "EON cố định 400", "eon_200": "EON cố định 200"}
METHODS = {
    "ga": "GA", "nsga2-lex": "NSGA-II lex", "nsga2-ideal": "NSGA-II ideal", "gnn64": "GNN thuần",
    "gnn64-nsga2": "GNN + NSGA-II khi bí", "keep-nsga2": "Đối chứng: GNN chưa học + NSGA-II khi bí",
}


def read(path: Path) -> dict:
    with open(path, encoding="utf-8", newline="") as handle:
        rows = [{k: v if k == "status" else float(v) for k, v in row.items()} for row in csv.DictReader(handle)]
    return summarize(rows)


def main() -> None:
    runs = defaultdict(list)
    for path in sorted(Path(sys.argv[1]).glob("*.csv")):
        network, method, _seed = path.stem.split("__")
        runs[network, method].append(read(path))
    print("| Mạng | Phương pháp | Blocking (các seed) | Lightpath TB | q⁺+q⁻ | Đổi đường | Mốc phải giữ nguyên |")
    print("|---|---|---|---|---|---|---|")
    for network, network_name in NETWORKS.items():
        for method, name in METHODS.items():
            found = runs.get((network, method))
            if not found:
                continue
            average = {key: mean(run[key] for run in found) for key in found[0]}
            low, high = (100 * f(run["blocking"] for run in found) for f in (min, max))
            print(f"| {network_name} | {name} | {100 * average['blocking']:.2f}% ({low:.2f} đến {high:.2f}) "
                  f"| {average['mean_lightpaths']:.1f} | {average['reconfiguration']:.0f} "
                  f"| {average['reroutes']:.0f} | {average['held']:.1f} |")


if __name__ == "__main__":
    main()
