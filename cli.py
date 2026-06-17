#!/usr/bin/env python3
"""Command-line interface for cashkit.

Pass cash flows as space-separated numbers, time-zero first (the initial
outlay is negative):

    python cli.py --rate 0.10 -- -1000 300 400 500 600
    python cli.py --rate 0.08 --csv cashflows.csv
"""
import argparse

from cashkit import (
    npv,
    irr,
    payback_period,
    discounted_payback_period,
    profitability_index,
)


def _read_csv(path: str):
    """Read one cash flow per line (ignores blanks and a header row)."""
    flows = []
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip().replace(",", "")
            if not line:
                continue
            try:
                flows.append(float(line))
            except ValueError:
                continue  # skip header / non-numeric lines
    return flows


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="NPV / IRR / payback analytics.")
    parser.add_argument("--rate", type=float, default=0.10,
                        help="discount rate per period (default 0.10)")
    parser.add_argument("--csv", help="file with one cash flow per line")
    parser.add_argument("cashflows", nargs="*", type=float,
                        help="cash flows, time-zero first (e.g. -1000 300 400)")
    args = parser.parse_args(argv)

    flows = _read_csv(args.csv) if args.csv else args.cashflows
    if len(flows) < 2:
        parser.error("provide at least two cash flows (or a --csv file)")

    print(f"Cash flows:           {flows}")
    print(f"Discount rate:        {args.rate * 100:.2f}%")
    print(f"NPV:                  {npv(args.rate, flows):,.2f}")
    try:
        print(f"IRR:                  {irr(flows) * 100:.4f}%")
    except ValueError as exc:
        print(f"IRR:                  n/a ({exc})")

    pb = payback_period(flows)
    print(f"Payback period:       {pb:.2f} periods" if pb is not None else
          "Payback period:       never recovered")
    dpb = discounted_payback_period(args.rate, flows)
    print(f"Discounted payback:   {dpb:.2f} periods" if dpb is not None else
          "Discounted payback:   never recovered")

    if flows[0] < 0:
        print(f"Profitability index:  {profitability_index(args.rate, flows):.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
