"""Mạng đồ chơi: 4 router, 4 sợi quang thành vòng tròn, 5 link IP.

        (1)---400km---(2)
         | \\           |
       900km  link IP  700km         link IP thứ 5 nối thẳng 1-3
         |     1-3 \\   |             (đi trên sợi 1-2-3 hoặc 1-4-3)
        (4)---300km---(3)
"""

from __future__ import annotations

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.demand import DemandSpec
from eon.part01_objects.instance import StrictInstance
from eon.part01_objects.lightpath import LightpathGene
from eon.part02_spectrum.fixed_rate import eon_slot_width
from eon.part02_spectrum.path_length import fibre_lengths, path_length_km

FIBRES = [(1, 2, 400.0), (1, 4, 900.0), (2, 3, 700.0), (3, 4, 300.0)]
LINKS = [(1, 2), (1, 3), (1, 4), (2, 3), (3, 4)]
OPTICAL_PATHS = [[[1, 2]], [[1, 2, 3], [1, 4, 3]], [[1, 4]], [[2, 3]], [[3, 4]]]
DEMANDS = [
    DemandSpec("d0", 1, 2, 30.0),
    DemandSpec("d1", 1, 3, 25.0),
    DemandSpec("d2", 1, 3, 30.0),
    DemandSpec("d3", 2, 3, 15.0),
    DemandSpec("d4", 1, 4, 20.0),
]
# Mỗi demand có vài đường IP để chọn.
IP_PATHS = {
    (1, 2): [[1, 2], [1, 3, 2]],
    (1, 3): [[1, 3], [1, 2, 3], [1, 4, 3]],
    (2, 3): [[2, 3], [2, 1, 3]],
    (1, 4): [[1, 4], [1, 3, 4]],
}


def toy_instance(rho: int = 4, slots: int = 20) -> StrictInstance:
    """z0: mỗi link IP có 1 lightpath, riêng link 1-3 có 2."""
    length = fibre_lengths(FIBRES)
    widths = [[eon_slot_width(path_length_km(length, p)) for p in paths] for paths in OPTICAL_PATHS]
    z0 = [
        LightpathGene(0, 0, 0), LightpathGene(1, 0, 4), LightpathGene(1, 1, 0),
        LightpathGene(2, 0, 6), LightpathGene(3, 0, 10), LightpathGene(4, 0, 6),
    ]
    paths = [IP_PATHS[(d.source, d.destination)] for d in DEMANDS]
    return StrictInstance(
        optical_edges=FIBRES, slots=slots, ip_arcs=LINKS,
        ip_to_optical={n: n for n in (1, 2, 3, 4)},
        optical_paths=OPTICAL_PATHS, widths=widths,
        demands=list(DEMANDS), demand_paths=paths,
        baseline=StrictChromosome([0] * len(DEMANDS), z0), rho=rho,
        previous_routes={d.id: tuple(p[0]) for d, p in zip(DEMANDS, paths)},
        slot_index=1,
    )
