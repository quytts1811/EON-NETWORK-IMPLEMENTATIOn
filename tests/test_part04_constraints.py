"""Mỗi test cố tình phá đúng một ràng buộc."""

from dataclasses import replace

from eon.part01_objects.chromosome import StrictChromosome
from eon.part01_objects.decoded_solution import DecodedSolution
from eon.part01_objects.lightpath import LightpathAllocation
from eon.part04_constraints.validator import StrictValidator
from examples.toy import toy_instance


def judge(instance, routes=None, change=lambda allocations: None):
    z0 = instance.baseline
    allocations = [LightpathAllocation(g.ip_arc, g.optical_path, g.slot_hint) for g in z0.lightpaths]
    change(allocations)
    chrom = StrictChromosome(routes or list(z0.routing_genes), z0.lightpaths)
    return StrictValidator(instance).evaluate(DecodedSolution(chrom, allocations))


def test_z0_is_feasible():
    report = judge(toy_instance())
    assert report.feasible and report.violation_score == 0


def test_c1_unknown_route():
    assert judge(toy_instance(), [9, 0, 0, 0, 0]).flow_violations == 1


def test_c2_capacity():
    report = judge(toy_instance(), change=lambda a: a.pop(1))
    assert report.capacity_violations == 1 and report.capacity_excess == 5.0


def test_c3_block_outside_the_band():
    report = judge(toy_instance(), change=lambda a: a.append(LightpathAllocation(0, 0, 19)))
    assert report.mapping_violations == 1


def test_c4_two_lightpaths_on_the_same_slots():
    report = judge(toy_instance(), change=lambda a: a.append(LightpathAllocation(0, 0, 2)))
    assert report.spectrum_violations == 1


def test_c5_transceivers():
    # Router 1 có 4 lightpath chạm vào.
    assert judge(replace(toy_instance(), transceivers={1: 4})).feasible
    assert judge(replace(toy_instance(), transceivers={1: 3})).transceiver_excess == 1


def test_c6_new_lightpath_on_slots_being_released():
    """Trạng thái cuối không đụng phổ, nhưng lúc chuyển tiếp thì có."""
    def move(allocations):
        allocations[0] = LightpathAllocation(0, 0, 1)
    report = judge(toy_instance(), change=move)
    assert report.spectrum_violations == 0 and report.mbb_spectrum_violations == 1


def test_c7_budget_and_reroutes():
    report = judge(toy_instance(rho=0), [0, 1, 0, 0, 0], lambda a: a.pop(5))
    assert report.reconfiguration_violations == 1 and report.reroute_count == 1
