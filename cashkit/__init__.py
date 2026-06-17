"""cashkit — dependency-free capital-budgeting analytics.

NPV, IRR, payback period, discounted payback, and profitability index for a
series of period cash flows.
"""
from .metrics import (
    npv,
    irr,
    payback_period,
    discounted_payback_period,
    profitability_index,
)

__all__ = [
    "npv",
    "irr",
    "payback_period",
    "discounted_payback_period",
    "profitability_index",
]
