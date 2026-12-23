"""Nối hai mốc: cấu hình vừa quyết ở mốc trước trở thành z0 của mốc sau."""

from __future__ import annotations

from dataclasses import replace
from typing import List

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.decoded_solution import DecodedSolution
from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LightpathGene
from eon.part10_rolling.outcome import SlotOutcome
from eon.part10_rolling.project_routes import project_routes, routes_by_id


def lightpaths_in_use(decoded: DecodedSolution) -> List[LightpathGene]:
    """Lấy từ kết quả decoder, vì gen của con có thể chưa biết khe phổ."""
    genes = [LightpathGene(a.ip_arc, a.optical_path, a.slot) for a in decoded.allocations]
    return sorted(genes, key=lambda g: (g.ip_arc, g.optical_path, g.slot_hint))


def chain(raw: StrictInstance, previous: SlotOutcome, rho: int) -> StrictInstance:
    routes = routes_by_id(previous.instance, previous.chromosome)
    baseline = StrictChromosome(project_routes(routes, raw), lightpaths_in_use(previous.decoded))
    return replace(raw, baseline=baseline, previous_routes=routes, rho=rho)
