"""Sinh các luồng request độc lập để huấn luyện GNN.

GNN không được học trên đúng 24 giờ sẽ dùng để so sánh. Script này chép bộ sinh dữ liệu
sang thư mục tạm, đổi seed, chạy lại phần sinh lưu lượng và chỉ giữ file request. Mạng
giữ nguyên, chỉ lưu lượng khác. Dataset gốc không bị sửa.

    python -m tools.make_training_streams --generator <.../Data_Generation> --seeds 1000 1027 --out runs/streams
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

RUN_WITH_SEED = """
import sys
import Config
Config.RANDOM_SEED = int(sys.argv[1])
import generate_dynamic_traffic
generate_dynamic_traffic.main()
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    parser.add_argument("--generator", required=True, help="thư mục Data_Generation")
    parser.add_argument("--seeds", type=int, nargs=2, default=[1000, 1027], metavar=("ĐẦU", "CUỐI"))
    parser.add_argument("--out", default="runs/streams")
    args = parser.parse_args()

    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder) / "Data_Generation"
        shutil.copytree(args.generator, copy)
        for seed in range(args.seeds[0], args.seeds[1] + 1):
            subprocess.run([sys.executable, "-c", RUN_WITH_SEED, str(seed)], cwd=copy, check=True,
                           stdout=subprocess.DEVNULL)
            shutil.copy(copy / "Output" / "Traffict" / "all_dynamic_requests.csv", out / f"requests_{seed}.csv")
            print("đã sinh", out / f"requests_{seed}.csv", flush=True)


if __name__ == "__main__":
    main()
