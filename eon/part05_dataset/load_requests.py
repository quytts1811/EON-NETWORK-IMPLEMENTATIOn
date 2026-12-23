"""Đọc ``all_dynamic_requests.csv``."""

from __future__ import annotations

from typing import Dict

from eon.part05_dataset import ids
from eon.part05_dataset.files import Dataset
from eon.part05_dataset.requests import Request, RequestStream


def parse_request(row: Dict[str, str]) -> Request:
    source = row.get("src_ip_node_id") or ""
    return Request(
        request_id=row["request_id"],
        traffic_type=row["traffic_type"],
        arrival_time=float(row["arrival_time"]),
        end_time=float(row["end_time"]),
        bandwidth_gbps=float(row["bandwidth_gbps"]),
        hypergiant_id=row.get("hypergiant_id") or "",
        dst_ip=ids.ip(row["dst_ip_node_id"]),
        src_ip=ids.ip(source) if source else None,
    )


def load_requests(data: Dataset) -> RequestStream:
    return RequestStream([parse_request(row) for row in data.rows("requests")])
