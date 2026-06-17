import pytest

from cashkit import (
    npv,
    irr,
    payback_period,
    discounted_payback_period,
    profitability_index,
)


def test_npv_zero_rate_is_sum():
    flows = [-1000, 300, 400, 500, 600]
    assert npv(0.0, flows) == pytest.approx(800.0)


def test_npv_known_value():
    # -1000 today, 500 for each of 3 years at 10%.
    flows = [-1000, 500, 500, 500]
    expected = -1000 + 500 / 1.1 + 500 / 1.1 ** 2 + 500 / 1.1 ** 3
    assert npv(0.10, flows) == pytest.approx(expected)


def test_npv_decreases_with_rate():
    flows = [-1000, 600, 600]
    assert npv(0.05, flows) > npv(0.15, flows)


def test_npv_rejects_rate_below_neg_one():
    with pytest.raises(ValueError):
        npv(-1.0, [-100, 50, 80])


def test_irr_makes_npv_zero():
    flows = [-1000, 300, 400, 500, 600]
    r = irr(flows)
    assert npv(r, flows) == pytest.approx(0.0, abs=1e-6)


def test_irr_simple_doubling():
    # Invest 100, receive 110 next period => IRR 10%.
    assert irr([-100, 110]) == pytest.approx(0.10, abs=1e-6)


def test_irr_requires_sign_change():
    with pytest.raises(ValueError):
        irr([-100, -50, -20])
    with pytest.raises(ValueError):
        irr([100, 50, 20])


def test_irr_needs_two_flows():
    with pytest.raises(ValueError):
        irr([-100])


def test_payback_exact_period():
    # Recovers exactly at end of period 2.
    assert payback_period([-1000, 500, 500]) == pytest.approx(2.0)


def test_payback_interpolates():
    # After period 1 cumulative = -600; period 2 brings +600 -> halfway.
    assert payback_period([-1000, 400, 1200]) == pytest.approx(1.5)


def test_payback_never_recovered():
    assert payback_period([-1000, 100, 100]) is None


def test_discounted_payback_longer_than_plain():
    flows = [-1000, 400, 400, 400, 400]
    plain = payback_period(flows)
    disc = discounted_payback_period(0.10, flows)
    assert disc > plain


def test_profitability_index_above_one_when_npv_positive():
    flows = [-1000, 600, 600]
    pi = profitability_index(0.10, flows)
    assert pi > 1.0
    assert npv(0.10, flows) > 0


def test_profitability_index_requires_negative_initial():
    with pytest.raises(ValueError):
        profitability_index(0.10, [1000, -600, -600])
