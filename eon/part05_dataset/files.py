"""Các file CSV cần có, tính từ thư mục ``Data_Generation/Output`` của dataset."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Dict, List

FILES: Dict[str, str] = {
    "ip_nodes": "Topology/Nodes/ip_nodes.csv",
    "optical_nodes": "Topology/Nodes/optical_nodes.csv",
    "ip_links": "Topology/Links/initial_ip_links.csv",
    "optical_links": "Topology/Links/optical_physical_links.csv",
    "peerings": "Topology/Mapping/cdn_ip_peering.csv",
    "ip_paths": "Topology/Candidate_Paths/candidate_ip_paths.csv",
    "optical_paths": "Topology/Candidate_Paths/candidate_optical_paths.csv",
    "y0": "Traffict/Initial_All_Traffict/all_initial_ip_lightpath_loads.csv",
    "requests": "Traffict/all_dynamic_requests.csv",
}


class Dataset:
    def __init__(self, root: str | Path):
        self.root = Path(root)
        missing = [name for name in FILES.values() if not (self.root / name).is_file()]
        if missing:
            raise FileNotFoundError(f"Thư mục {self.root} thiếu: {', '.join(missing)}")

    def rows(self, name: str) -> List[Dict[str, str]]:
        with open(self.root / FILES[name], encoding="utf-8", newline="") as handle:
            return list(csv.DictReader(handle))
