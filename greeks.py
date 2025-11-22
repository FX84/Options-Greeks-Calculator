#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
greeks.py — Black-Scholes option pricing + Greeks calculator.

Modes:
    single  - calculate for one option
    csv     - batch calculation from CSV
    grid    - S/sigma grid-scan
    plot    - plot Greeks vs S
"""

import argparse
import logging
import sys
import numpy as np
import pandas as pd
from scipy.stats import norm
import matplotlib.pyplot as plt


# ---------------------------------------------------------
#  Logging
# ---------------------------------------------------------
logger = logging.getLogger("greeks")
handler = logging.StreamHandler(sys.stdout)
formatter = logging.Formatter("[%(levelname)s] %(message)s")
handler.setFormatter(formatter)
logger.addHandler(handler)
logger.setLevel(logging.WARNING)


# ---------------------------------------------------------
#  Black-Scholes pricing and Greeks
# ---------------------------------------------------------
def d1_d2(S, K, T, r, sigma):
    """Compute d1 and d2 for Black-Scholes."""
    d1 = (np.log(S / K) + (r + sigma * sigma / 2.0) * T) / (sigma * np.sqrt(T))
    d2 = d1 - sigma * np.sqrt(T)
    return d1, d2


def black_scholes_price(option_type, S, K, T, r, sigma):
    d1, d2 = d1_d2(S, K, T, r, sigma)
    if option_type.lower() == "call":
        return S * norm.cdf(d1) - K * np.exp(-r * T) * norm.cdf(d2)
    elif option_type.lower() == "put":
        return K * np.exp(-r * T) * norm.cdf(-d2) - S * norm.cdf(-d1)
    else:
        raise ValueError("option_type must be 'call' or 'put'")


def black_scholes_greeks(option_type, S, K, T, r, sigma):
    """Return price and Greeks dict."""
    option_type = option_type.lower()
    d1, d2 = d1_d2(S, K, T, r, sigma)

    price = black_scholes_price(option_type, S, K, T, r, sigma)

    # Delta
    if option_type == "call":
        delta = norm.cdf(d1)
    else:
        delta = norm.cdf(d1) - 1

    # Gamma
    gamma = norm.pdf(d1) / (S * sigma * np.sqrt(T))

    # Vega (per 1.0 volatility = 100%)
    vega = S * norm.pdf(d1) * np.sqrt(T)

    # Theta (per day)
    first_term = -(S * norm.pdf(d1) * sigma) / (2 * np.sqrt(T))
    if option_type == "call":
        theta = first_term - r * K * np.exp(-r * T) * norm.cdf(d2)
    else:
        theta = first_term + r * K * np.exp(-r * T) * norm.cdf(-d2)
    theta = theta / 365.0  # convert to per day

    # Rho
    if option_type == "call":
        rho = K * T * np.exp(-r * T) * norm.cdf(d2)
    else:
        rho = -K * T * np.exp(-r * T) * norm.cdf(-d2)

    return {
        "price": float(price),
        "delta": float(delta),
        "gamma": float(gamma),
        "vega": float(vega),
        "theta": float(theta),
        "rho": float(rho),
    }


# ---------------------------------------------------------
#  Mode: single
# ---------------------------------------------------------
def run_single(args):
    res = black_scholes_greeks(
        args.option_type, args.spot, args.strike, args.maturity, args.rate, args.vol
    )

    print(f"Option type : {args.option_type}")
    print(f"S           : {args.spot}")
    print(f"K           : {args.strike}")
    print(f"T (years)   : {args.maturity}")
    print(f"r           : {args.rate}")
    print(f"sigma       : {args.vol}")
    print("-" * 30)
    for k, v in res.items():
        print(f"{k.capitalize():12}: {v:.6f}")


# ---------------------------------------------------------
#  Mode: csv
# ---------------------------------------------------------
def run_csv(args):
    df = pd.read_csv(args.input)
    required = ["option_type", "S", "K", "T", "r", "sigma"]

    # Check missing fields
    missing_cols = [c for c in required if c not in df.columns]
    if missing_cols:
        logger.error(f"Missing columns in CSV: {missing_cols}")
        sys.exit(1)

    def process_row(row):
        return black_scholes_greeks(
            row["option_type"],
            row["S"],
            row["K"],
            row["T"],
            row["r"],
            row["sigma"],
        )

    greeks_dicts = df.apply(process_row, axis=1)
    greeks_df = pd.DataFrame(list(greeks_dicts))
    df = pd.concat([df, greeks_df], axis=1)

    if args.output:
        df.to_csv(args.output, index=False)
        print(f"Saved output to {args.output}")
    else:
        print(df.head())
        print("\n(Use --output to save full CSV)")


# ---------------------------------------------------------
#  Mode: grid
# ---------------------------------------------------------
def run_grid(args):
    # Determine 1D or 2D grid
    S_grid = None
    vol_grid = None

    if args.spot_min is not None and args.spot_max is not None:
        S_grid = np.linspace(args.spot_min, args.spot_max, args.spot_steps or 50)
    if args.vol_min is not None and args.vol_max is not None:
        vol_grid = np.linspace(args.vol_min, args.vol_max, args.vol_steps or 50)

    rows = []

    if S_grid is not None and vol_grid is not None:
        # 2D grid
        for S in S_grid:
            for sigma in vol_grid:
                g = black_scholes_greeks(args.option_type, S, args.strike,
                                         args.maturity, args.rate, sigma)
                row = {
                    "option_type": args.option_type,
                    "S": S,
                    "K": args.strike,
                    "T": args.maturity,
                    "r": args.rate,
                    "sigma": sigma,
                }
                row.update(g)
                rows.append(row)

    elif S_grid is not None:
        # Only S
        for S in S_grid:
            g = black_scholes_greeks(args.option_type, S, args.strike,
                                     args.maturity, args.rate, args.vol)
            row = {
                "option_type": args.option_type,
                "S": S,
                "K": args.strike,
                "T": args.maturity,
                "r": args.rate,
                "sigma": args.vol,
            }
            row.update(g)
            rows.append(row)

    elif vol_grid is not None:
        # Only sigma
        for sigma in vol_grid:
            g = black_scholes_greeks(args.option_type, args.spot, args.strike,
                                     args.maturity, args.rate, sigma)
            row = {
                "option_type": args.option_type,
                "S": args.spot,
                "K": args.strike,
                "T": args.maturity,
                "r": args.rate,
                "sigma": sigma,
            }
            row.update(g)
            rows.append(row)
    else:
        logger.error("grid mode requires spot_min/max or vol_min/max arguments.")
        sys.exit(1)

    df = pd.DataFrame(rows)

    if args.output:
        df.to_csv(args.output, index=False)
        print(f"Saved grid to {args.output}")
    else:
        print(df.head())
        print("\n(Use --output to save full CSV)")


# ---------------------------------------------------------
#  Mode: plot
# ---------------------------------------------------------
def run_plot(args):
    if args.spot_min is None or args.spot_max is None:
        logger.error("plot mode requires --spot_min and --spot_max")
        sys.exit(1)

    steps = args.spot_steps or 100
    S_grid = np.linspace(args.spot_min, args.spot_max, steps)

    # Which Greeks to show
    if args.show_greeks:
        show = [g.lower() for g in args.show_greeks]
    else:
        show = ["delta", "gamma", "vega", "theta", "rho"]

    # Compute values
    data = {g: [] for g in show}
    data["price"] = []

    for S in S_grid:
        g = black_scholes_greeks(args.option_type, S, args.strike,
                                 args.maturity, args.rate, args.vol)
        for key in show:
            data[key].append(g[key])
        data["price"].append(g["price"])

    # Plot
    plt.figure(figsize=(10, 6))

    if args.show_price:
        plt.plot(S_grid, data["price"], label="price")

    for key in show:
        plt.plot(S_grid, data[key], label=key)

    plt.title("Greeks vs Price of Underlying")
    plt.xlabel("Underlying price S")
    plt.legend()
    plt.grid(True)

    if args.save:
        plt.savefig(args.save, dpi=150)
        print(f"Saved plot to {args.save}")
    else:
        plt.show()


# ---------------------------------------------------------
#  Argparse
# ---------------------------------------------------------
def build_parser():
    p = argparse.ArgumentParser(description="Black-Scholes Greeks calculator")

    p.add_argument("--mode", default="single",
                   choices=["single", "csv", "grid", "plot"],
                   help="operation mode")

    # Common params
    p.add_argument("-t", "--option_type", type=str,
                   help="call or put")
    p.add_argument("-S", "--spot", type=float)
    p.add_argument("-K", "--strike", type=float)
    p.add_argument("-T", "--maturity", type=float)
    p.add_argument("-r", "--rate", type=float)
    p.add_argument("-v", "--vol", type=float)

    # CSV
    p.add_argument("-i", "--input")
    p.add_argument("-o", "--output")

    # Grid and plot ranges
    p.add_argument("--spot_min", type=float)
    p.add_argument("--spot_max", type=float)
    p.add_argument("--spot_steps", type=int)

    p.add_argument("--vol_min", type=float)
    p.add_argument("--vol_max", type=float)
    p.add_argument("--vol_steps", type=int)

    # Plot options
    p.add_argument("--show_price", action="store_true")
    p.add_argument("--show_greeks", nargs="*", help="delta gamma vega theta rho")
    p.add_argument("--save", type=str, help="path to save plot as PNG")

    # Verbose
    p.add_argument("--verbose", action="store_true")

    return p


# ---------------------------------------------------------
#  Main
# ---------------------------------------------------------
def main():
    parser = build_parser()
    args = parser.parse_args()

    if args.verbose:
        logger.setLevel(logging.INFO)

    logger.info(f"Mode selected: {args.mode}")

    if args.mode == "single":
        run_single(args)
    elif args.mode == "csv":
        run_csv(args)
    elif args.mode == "grid":
        run_grid(args)
    elif args.mode == "plot":
        run_plot(args)
    else:
        logger.error("Unknown mode")
        sys.exit(1)


if __name__ == "__main__":
    main()