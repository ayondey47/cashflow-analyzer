# Cashflow Analyzer

[![tests](https://github.com/ayondey47/cashflow-analyzer/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/cashflow-analyzer/actions/workflows/tests.yml)

Dependency-free capital-budgeting analytics for a series of period cash flows:
**NPV**, **IRR** (Newton's method with a bisection fallback), **payback
period**, **discounted payback**, and **profitability index**.

## Install

Python 3.10+ standard library only.

```bash
git clone https://github.com/ayondey47/cashflow-analyzer.git
cd cashflow-analyzer
```

## Usage

Pass cash flows time-zero first; the initial outlay is negative.

```bash
python cli.py --rate 0.10 -- -1000 300 400 500 600
```

```
Cash flows:           [-1000.0, 300.0, 400.0, 500.0, 600.0]
Discount rate:        10.00%
NPV:                  388.77
IRR:                  24.8883%
Payback period:       2.60 periods
Discounted payback:   3.05 periods
Profitability index:  1.3888
```

You can also read one cash flow per line from a file:

```bash
python cli.py --rate 0.08 --csv cashflows.csv
```

## Library use

```python
from cashkit import npv, irr, payback_period, profitability_index

flows = [-1000, 300, 400, 500, 600]
npv(0.10, flows)              # 388.77
irr(flows)                    # 0.2489
payback_period(flows)         # 2.60  (linear interpolation within the period)
profitability_index(0.10, flows)  # 1.3888  (>1 ⇒ value-creating)
```

`irr` raises `ValueError` when the cash flows have no sign change (no real IRR
exists). For series with multiple sign changes, IRR returns the first root
found — prefer NPV for those.

## Tests

```bash
python -m pytest
```

14 tests cover NPV against hand-computed values and its monotonicity in the
rate, IRR↔NPV consistency, payback interpolation and the never-recovered case,
discounted vs. plain payback ordering, and input validation.

## License

MIT — see [LICENSE](LICENSE).
