"""Request: một kết nối có giờ đến, giờ đi và băng thông."""

from __future__ import annotations

from bisect import bisect_right
from dataclasses import dataclass
from typing import List, Optional, Sequence

ARRIVAL = "arrival"
DEPARTURE = "departure"


@dataclass(frozen=True)
class Request:
    request_id: str
    traffic_type: str       # "H" = của hypergiant, "BG" = lưu lượng nền
    arrival_time: float
    end_time: float
    bandwidth_gbps: float
    hypergiant_id: str      # rỗng nếu là BG
    dst_ip: int
    src_ip: Optional[int]   # BG: nguồn cố định. H: nguồn do part06 chọn lại

    @property
    def is_hypergiant(self) -> bool:
        return self.traffic_type == "H"

    @property
    def scope(self) -> str:
        """Dùng bộ đường IP nào (xem load_ip_paths.py)."""
        return self.hypergiant_id if self.is_hypergiant else "BG"


@dataclass(frozen=True)
class Event:
    time: float
    kind: str
    request: Request


class RequestStream:
    """Toàn bộ request, tra được theo thời gian."""

    def __init__(self, requests: Sequence[Request]):
        self._by_arrival = sorted(requests, key=lambda r: (r.arrival_time, r.request_id))
        self._arrivals = [r.arrival_time for r in self._by_arrival]
        self._by_end = sorted(requests, key=lambda r: (r.end_time, r.request_id))
        self._ends = [r.end_time for r in self._by_end]

    def __len__(self) -> int:
        return len(self._by_arrival)

    def active_at(self, t: float) -> List[Request]:
        """Các request đang sống tại ``t``: đến <= t < kết thúc."""
        upto = bisect_right(self._arrivals, t)
        return [r for r in self._by_arrival[:upto] if r.end_time > t]

    def events_in(self, start: float, end: float) -> List[Event]:
        """Các lần đến và đi trong khoảng (start, end), theo thứ tự thời gian.

        Trùng giờ thì cho đi trước, đến sau, để chỗ vừa trống dùng được ngay.
        """
        events = []
        for r in self._by_arrival[bisect_right(self._arrivals, start):]:
            if r.arrival_time >= end:
                break
            events.append(Event(r.arrival_time, ARRIVAL, r))
        for r in self._by_end[bisect_right(self._ends, start):]:
            if r.end_time > end:
                break
            events.append(Event(r.end_time, DEPARTURE, r))
        events.sort(key=lambda e: (e.time, 0 if e.kind == DEPARTURE else 1, e.request.request_id))
        return events
