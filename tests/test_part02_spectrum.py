from types import SimpleNamespace

import pytest

from eon.part02_spectrum.bvt_paths import expand_bvt_paths
from eon.part02_spectrum.bvt_rates import bvt_options
from eon.part02_spectrum.fixed_rate import eon_slot_width


@pytest.mark.parametrize("km, width", [(500, 3), (501, 4), (1000, 4), (2000, 5), (4000, 9)])
def test_fixed_rate_width(km, width):
    assert eon_slot_width(km) == width


def test_too_far_is_an_error():
    with pytest.raises(ValueError):
        eon_slot_width(4001)


def test_bvt_offers_fewer_rates_on_longer_paths():
    assert [rate for rate, _, _ in bvt_options(400)] == [100, 200, 300, 400]
    assert [rate for rate, _, _ in bvt_options(800)] == [100, 200, 300]
    assert [rate for rate, _, _ in bvt_options(3000)] == [100]


def test_expand_keeps_y0_at_100g():
    topology = SimpleNamespace(
        optical_edges=[(1, 2, 400.0), (1, 3, 400.0), (2, 3, 400.0)],
        optical_paths=[[[1, 2], [1, 3, 2]]], y0_optical_path={0: 0}, is_local=lambda arc: False,
    )
    expand_bvt_paths(topology)
    assert topology.bvt.rates == [[100, 200, 300, 400, 100, 200, 300]]
    assert topology.bvt.physical == [[0, 0, 0, 0, 1, 1, 1]]
    assert topology.y0_optical_path == {0: 0}
