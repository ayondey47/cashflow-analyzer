"""Capital-budgeting metrics over a list of period cash flows.

Convention: ``cashflows[0]`` is the time-zero flow (usually a negative initial
outlay) and each subsequent entry is the net flow at the end of that period.
Rates are decimals (0.10 == 10%) and apply per period.
"""
from __future__ import annotations

from typing import List, Optional, Sequence


def npv(rate: float, cashflows: Sequence[float]) -> float:
    """Net present value of *cashflows* discounted at *rate* per period."""
    if rate <= -1.0:
        raise ValueError("rate must be greater than -100%")
    return sum(cf / (1.0 + rate) ** t for t, cf in enumerate(cashflows))


def _npv_derivative(rate: float, cashflows: Sequence[float]) -> float:
    return sum(-t * cf / (1.0 + rate) ** (t + 1) for t, cf in enumerate(cashflows))


def irr(
    cashflows: Sequence[float],
    *,
    guess: float = 0.1,
    tol: float = 1e-9,
    max_iter: int = 200,
) -> float:
    """Internal rate of return: the *rate* for which ``npv(rate) == 0``.

    Tries Newton's method from *guess*, then falls back to bisection over a wide
    bracket. Raises ``ValueError`` if no sign change exists (no real IRR).
    """
    if len(cashflows) < 2:
        raise ValueError("need at least two cash flows")
    if all(cf >= 0 for cf in cashflows) or all(cf <= 0 for cf in cashflows):
        raise ValueError("cashflows must contain both inflows and outflows")

    # Newton's method first — fast when it behaves.
    rate = guess
    for _ in range(max_iter):
        f = npv(rate, cashflows)
        if abs(f) < tol:
            return rate
        d = _npv_derivative(rate, cashflows)
        if d == 0:
            break
        step = f / d
        new_rate = rate - step
        if new_rate <= -1.0:  # keep inside the valid domain
            break
        rate = new_rate

    # Bisection fallback over a broad bracket.
    lo, hi = -0.9999, 10.0
    f_lo = npv(lo, cashflows)
    f_hi = npv(hi, cashflows)
    if f_lo * f_hi > 0:
        raise ValueError("no IRR found in the search range")
    for _ in range(1000):
        mid = (lo + hi) / 2.0
        f_mid = npv(mid, cashflows)
        if abs(f_mid) < tol:
            return mid
        if f_lo * f_mid < 0:
            hi = mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2.0


def payback_period(cashflows: Sequence[float]) -> Optional[float]:
    """Periods to recover the initial outlay (undiscounted).

    Returns a fractional period via linear interpolation within the recovery
    period, or ``None`` if the investment is never recovered.
    """
    cumulative = 0.0
    prev = 0.0
    for t, cf in enumerate(cashflows):
        prev = cumulative
        cumulative += cf
        if cumulative >= 0 and t > 0:
            shortfall = -prev
            return (t - 1) + shortfall / cf if cf != 0 else float(t)
    return None


def discounted_payback_period(
    rate: float, cashflows: Sequence[float]
) -> Optional[float]:
    """Payback period using discounted cash flows at *rate* per period."""
    discounted = [cf / (1.0 + rate) ** t for t, cf in enumerate(cashflows)]
    return payback_period(discounted)


def profitability_index(rate: float, cashflows: Sequence[float]) -> float:
    """PV of future inflows divided by the absolute initial outlay.

    PI > 1 indicates a value-creating project (equivalent to NPV > 0).
    """
    initial = cashflows[0]
    if initial >= 0:
        raise ValueError("cashflows[0] must be a negative initial outlay")
    pv_future = npv(rate, [0.0] + list(cashflows[1:]))
    return pv_future / abs(initial)
