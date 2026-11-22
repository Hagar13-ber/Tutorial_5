# The lab's reference tests. The numbers come from real measurements.
import pytest

from cooling import minutes_to_cool


def test_default_mug():
    assert minutes_to_cool(85, 60) == pytest.approx(11.23, abs=0.01)


def test_hot_cup():
    assert minutes_to_cool(88, 60) == pytest.approx(12.27, abs=0.01)


def test_warmer_room_is_slower():
    assert minutes_to_cool(85, 60, t_room=30) > minutes_to_cool(85, 60)


def test_already_cool():
    assert minutes_to_cool(50, 60) == 0.0


def test_never_below_room():
    with pytest.raises(ValueError):
        minutes_to_cool(85, 20)
