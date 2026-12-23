import random

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.lightpath import LightpathGene
from eon.part03_assignment.decoder import SpectrumDecoder
from eon.part03_assignment.occupancy import free_starts, new_occupancy
from eon.part03_assignment.slot_policies import first_fit, least_fragmentation
from examples.toy import toy_instance


def test_bit_tricks_match_the_plain_definition():
    """So với cách viết ngây thơ bằng tập hợp, trên 300 tình huống ngẫu nhiên."""
    rng, slots = random.Random(0), 30
    for _ in range(300):
        edges = [(0, i) for i in range(rng.randint(1, 4))]
        width, density = rng.randint(1, 5), rng.random()
        used = {e: {s for s in range(slots) if rng.random() < density} for e in edges}
        occupancy = new_occupancy()
        for e in edges:
            occupancy[e] = sum(1 << s for s in used[e])
        starts = [
            s for s in range(slots - width + 1)
            if all(t not in used[e] for e in edges for t in range(s, s + width))
        ]
        free = free_starts(occupancy, edges, slots, width)
        assert [s for s in range(slots) if free >> s & 1] == starts
        if starts:
            def touching(s):
                return sum((s - 1 in used[e]) + (s + width in used[e]) for e in edges)
            assert first_fit(free) == starts[0]
            best = min(starts, key=lambda s: (-touching(s), s))
            assert least_fragmentation(free, occupancy, edges, width) == best


def test_new_lightpath_avoids_spectrum_of_removed_ones():
    """Make-before-break: khe của lightpath sắp gỡ vẫn bị coi là bận."""
    instance = toy_instance(slots=6)
    instance.baseline.lightpaths[:] = [LightpathGene(0, 0, 0)]
    decoded = SpectrumDecoder(instance).decode(StrictChromosome([0] * 5, [LightpathGene(0, 0)]))
    assert decoded.allocations[0].slot == 3


def test_full_fibre_reports_failure():
    instance = toy_instance(slots=5)
    instance.baseline.lightpaths[:] = [LightpathGene(0, 0, 0)]
    decoded = SpectrumDecoder(instance).decode(StrictChromosome([0] * 5, [LightpathGene(0, 0)]))
    assert decoded.decode_failures == 1
