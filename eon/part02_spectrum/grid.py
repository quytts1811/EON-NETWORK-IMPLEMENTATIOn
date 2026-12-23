"""Lưới phổ: sợi quang được cắt thành các khe 12,5 GHz.

    băng 5 THz   = 400 khe
    băng 2,5 THz = 200 khe
"""

from __future__ import annotations

from dataclasses import dataclass

SLOT_GHZ = 12.5  # độ rộng một khe
GUARD_SLOTS = 1  # khe trống chèn giữa hai lightpath để chúng không nhiễu nhau


@dataclass(frozen=True)
class SpectrumConfig:
    """Chọn loại mạng EON để chạy."""

    slots: int = 400   # số khe trên mỗi sợi
    bvt: bool = True   # True: mỗi lightpath tự chọn 100/200/300/400G. False: luôn 100G

    @property
    def name(self) -> str:
        return f"{'bvt' if self.bvt else 'eon'}_{self.slots}"


# Bốn mạng đã dùng trong mọi thí nghiệm.
NETWORKS = {
    "bvt_400": SpectrumConfig(400, True),
    "bvt_200": SpectrumConfig(200, True),
    "eon_400": SpectrumConfig(400, False),
    "eon_200": SpectrumConfig(200, False),
}
