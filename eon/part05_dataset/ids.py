"""Đổi tên trong dataset sang số: ``ip_13`` -> 13, ``opt_4`` -> 4.

Lấy đúng con số trong tên chứ không đánh số theo thứ tự dòng, để dataset sinh lại với
thứ tự dòng khác thì kết quả vẫn không đổi.
"""

from __future__ import annotations

import re
from typing import List

_IP = re.compile(r"^ip_(\d+)$")
_OPTICAL = re.compile(r"^opt_(\d+)$")


def _number(pattern: re.Pattern, name: str) -> int:
    match = pattern.match(name)
    if match is None:
        raise ValueError(f"Tên {name!r} không đúng dạng {pattern.pattern}")
    return int(match.group(1))


def ip(name: str) -> int:
    return _number(_IP, name)


def optical(name: str) -> int:
    return _number(_OPTICAL, name)


def ip_path(text: str) -> List[int]:
    """``ip_1-ip_5-ip_9`` -> [1, 5, 9]"""
    return [ip(name) for name in text.split("-") if name]


def optical_path(text: str) -> List[int]:
    return [optical(name) for name in text.split("-") if name]
