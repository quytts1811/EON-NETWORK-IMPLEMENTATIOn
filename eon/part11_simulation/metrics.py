"""Các con số để so sánh thuật toán.

Mốc 0 không tính vào kết quả: đó là lúc dựng mạng từ y0 lên mức tải quan sát.
"""

from __future__ import annotations

from typing import Dict, List

from eon.part10_rolling.outcome import HELD, SlotOutcome
from eon.part11_simulation.spectrum_usage import spectrum_usage
from eon.part11_simulation.window import WindowTally


def slot_row(outcome: SlotOutcome, tally: WindowTally, dropped: int) -> Dict:
    report = outcome.report
    return {
        "slot": outcome.slot_index,
        "status": outcome.status,
        "demands": len(outcome.instance.demands),
        "lightpaths": report.total_lightpaths,
        "rho": outcome.instance.rho,
        "added": report.added_lightpaths,
        "removed": report.removed_lightpaths,
        "reroutes": report.reroute_count,
        "offered": round(tally.offered, 6),
        "carried": round(tally.carried, 6),
        "blocking": round(tally.blocking, 6),
        "arrivals": tally.arrivals,
        "blocked": sum(tally.blocked.values()),
        "dropped": dropped,
        "spectrum_usage": round(spectrum_usage(outcome), 6),
        "evaluations": outcome.evaluations,
        "runtime_s": round(outcome.runtime_s, 3),
    }


def summarize(rows: List[Dict]) -> Dict:
    reported = [row for row in rows if row["slot"] > 0] or rows
    offered = sum(row["offered"] for row in reported)
    return {
        "blocking": round(1.0 - sum(row["carried"] for row in reported) / offered, 6),
        "mean_lightpaths": round(sum(row["lightpaths"] for row in reported) / len(reported), 3),
        "reconfiguration": sum(row["added"] + row["removed"] for row in reported),
        "reroutes": sum(row["reroutes"] for row in reported),
        "held": sum(row["status"] == HELD for row in reported),
        "runtime_s": round(sum(row["runtime_s"] for row in rows), 1),
    }
