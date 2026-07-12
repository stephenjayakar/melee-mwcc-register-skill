#!/usr/bin/env python3
"""Print recovered MWCC register-allocation facts and spill arithmetic."""

from __future__ import annotations

import argparse


CLASSES = {
    "gpr": {
        "normal": [0, *range(3, 13)],
        "fallback": list(range(31, 13, -1)),
        "capacity": 29,
        "prefix": "r",
    },
    "fpr": {
        "normal": list(range(14)),
        "fallback": list(range(31, 13, -1)),
        "capacity": 32,
        "prefix": "f",
    },
    "vr": {
        "normal": list(range(20)),
        "fallback": list(range(31, 19, -1)),
        "capacity": 32,
        "prefix": "v",
    },
}


def format_regs(prefix: str, registers: list[int]) -> str:
    return ", ".join(f"{prefix}{register}" for register in registers)


def describe(register_class: str, crosses_call: bool) -> None:
    info = CLASSES[register_class]
    normal = info["normal"]
    fallback = info["fallback"]
    prefix = info["prefix"]
    available = info["capacity"] - (len(normal) if crosses_call else 0)
    print(f"class: {register_class.upper()}")
    print(f"baseline colors: {info['capacity']}")
    print(f"normal order: {format_regs(prefix, normal)}")
    print(f"fallback order: {format_regs(prefix, fallback)}")
    if crosses_call:
        print(f"call-crossing colors: {available}")
        print(f"first clique spill pressure: {available + 1} values")


def spill_cost(uses: int, definitions: int, flow_weight: int, degree: int) -> None:
    cost = flow_weight * (2 * uses + definitions)
    print(f"spill cost: {cost}")
    print(f"selection score: {cost / degree:g}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    order = subparsers.add_parser("order", help="show color order and capacity")
    order.add_argument("register_class", choices=CLASSES)
    order.add_argument("--crosses-call", action="store_true")

    cost = subparsers.add_parser("spill-cost", help="compute EXE spill score")
    cost.add_argument("--uses", type=int, required=True)
    cost.add_argument("--definitions", type=int, required=True)
    cost.add_argument("--flow-weight", type=int, required=True)
    cost.add_argument("--degree", type=int, required=True)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "order":
        describe(args.register_class, args.crosses_call)
        return
    if min(args.uses, args.definitions, args.flow_weight) < 0 or args.degree <= 0:
        raise SystemExit("counts and weight must be nonnegative; degree must be positive")
    spill_cost(args.uses, args.definitions, args.flow_weight, args.degree)


if __name__ == "__main__":
    main()
