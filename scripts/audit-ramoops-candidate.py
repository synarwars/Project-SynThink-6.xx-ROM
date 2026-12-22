#!/usr/bin/env python3
"""Compare a historical beryllium ramoops range with fixed DTB reservations.

This is a collision screen only. It cannot prove that the range is ordinary RAM,
available to Linux, or unused by boot firmware / secure-world components.
"""
from __future__ import annotations
import argparse
import subprocess
import sys
from pathlib import Path


def fdtget(dtb: Path, *args: str) -> list[str]:
    return subprocess.check_output(
        ["fdtget", *args[:2], str(dtb), *args[2:]],
        text=True, stderr=subprocess.DEVNULL,
    ).split()


def read_cells(dtb: Path, node: str, prop: str) -> list[int]:
    return [int(x, 16) for x in fdtget(dtb, "-t", "x", str(dtb), node, prop)]


def cells_number(words: list[int]) -> int:
    value = 0
    for word in words:
        value = (value << 32) | word
    return value


def inspect(dtb: Path, candidate_start: int, candidate_size: int) -> bool:
    parent = "/reserved-memory"
    ac = read_cells(dtb, parent, "#address-cells")[0]
    sc = read_cells(dtb, parent, "#size-cells")[0]
    nodes = fdtget(dtb, "-l", str(dtb), parent)
    candidate_end = candidate_start + candidate_size
    print(f"DTB: {dtb}")
    print(f"Candidate ramoops: {candidate_start:#x}..{candidate_end:#x} (exclusive)")
    overlaps: list[str] = []
    ranges: list[tuple[int, int, str]] = []
    for node in nodes:
        path = parent + "/" + node
        try:
            raw = read_cells(dtb, path, "reg")
        except subprocess.CalledProcessError:
            continue
        stride = ac + sc
        if stride <= 0 or len(raw) % stride:
            raise RuntimeError(f"Malformed {path}/reg cell list: {raw}")
        for i in range(0, len(raw), stride):
            start = cells_number(raw[i:i + ac])
            size = cells_number(raw[i + ac:i + stride])
            end = start + size
            if end <= start:
                raise RuntimeError(f"Invalid reserved range: {path}")
            ranges.append((start, end, node))
            if candidate_start < end and start < candidate_end:
                overlaps.append(f"{node}: {start:#x}..{end:#x}")
    for start, end, node in sorted(ranges):
        print(f"  reserved {node}: {start:#x}..{end:#x}")
    if overlaps:
        print("RESULT: OVERLAP — candidate must not be used.")
        for item in overlaps:
            print("  collision:", item)
        return False
    print("RESULT: no collision with fixed /reserved-memory reg entries.")
    print("LIMIT: this does NOT establish RAM ownership or firmware/secure-world safety.")
    return True


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("dtb", nargs="+", type=Path)
    parser.add_argument("--start", type=lambda x: int(x, 0), default=0xB0000000)
    parser.add_argument("--size", type=lambda x: int(x, 0), default=0x600000)
    args = parser.parse_args()
    if args.size <= 0:
        parser.error("--size must be positive")
    ok = True
    for dtb in args.dtb:
        if not dtb.is_file():
            raise FileNotFoundError(dtb)
        ok = inspect(dtb, args.start, args.size) and ok
    return 0 if ok else 2


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, subprocess.CalledProcessError, RuntimeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
