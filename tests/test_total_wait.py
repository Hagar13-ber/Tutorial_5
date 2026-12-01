import pytest

from shipping import total_wait_days


def test_standard_500km_includes_packing():
    assert total_wait_days(500) == 6


def test_express_500km_includes_packing():
    assert total_wait_days(500, express=True) == 4


def test_zero_distance_is_an_error():
    with pytest.raises(ValueError):
        total_wait_days(0)
