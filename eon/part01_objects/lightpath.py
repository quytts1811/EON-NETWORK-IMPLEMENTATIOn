"""Lightpath: một kênh quang nối thẳng hai router IP.

Một lightpath có hai dạng trong code:

* ``LightpathGene``       - bản "yêu cầu": đi link IP nào, đường quang nào. Khe phổ có
  thể chưa biết (``slot_hint=None``), để decoder tìm sau.
* ``LightpathAllocation`` - bản "đã cấp": đã biết chính xác khe phổ bắt đầu.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

Arc = Tuple[int, int]             # một link (router hoặc nút quang, router hoặc nút quang)
Signature = Tuple[int, int, int]  # (link IP, đường quang, khe đầu): "căn cước" của lightpath

# Hai router đặt cùng một trạm (PoP): lightpath không đi qua sợi quang nào nên
# không chiếm phổ. Vẫn tốn transceiver ở hai đầu và vẫn được đếm vào N.
LOCAL_SLOT = -1


@dataclass(frozen=True)
class LightpathGene:
    ip_arc: int                      # chỉ số link IP
    optical_path: int                # chỉ số đường quang ứng viên của link đó
    slot_hint: Optional[int] = None  # khe đầu mong muốn; None = chưa có


@dataclass(frozen=True)
class LightpathAllocation:
    ip_arc: int
    optical_path: int
    slot: int                        # khe đầu; khối chiếm [slot, slot + độ rộng)

    @property
    def signature(self) -> Signature:
        return (self.ip_arc, self.optical_path, self.slot)
