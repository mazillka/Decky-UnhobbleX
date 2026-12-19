#!/usr/bin/env python3
"""Summarise MangoHud or Metro LL benchmark CSVs: avg FPS, 1% / 0.1% low. Usage: bench.py off.csv [on.csv]"""
import csv, sys


def frametimes(path):
    lines = open(path, newline="").read().splitlines()
    if lines[0].startswith("frame,"):  # Metro LL benchmark: frame, fps, time (seconds since start)
        t = [float(l.split(",")[2]) for l in lines[1:] if l.strip()]
        return [1000 * (b - a) for a, b in zip(t, t[1:])]
    i = next(n for n, l in enumerate(lines) if l.startswith("fps,"))  # skips MangoHud's system-info rows
    rows = csv.DictReader(lines[i:])
    return [float(r["frametime"]) for r in rows if r.get("frametime")]


def stats(ft):
    s = sorted(ft, reverse=True)  # slowest frames first
    low = lambda p: 1000 / (sum(s[: max(1, int(len(s) * p))]) / max(1, int(len(s) * p)))
    return {"frames": len(ft), "avg": 1000 * len(ft) / sum(ft), "1%": low(0.01), "0.1%": low(0.001)}


def main(paths):
    print("| run | frames | avg FPS | 1% low | 0.1% low |\n| --- | --- | --- | --- | --- |")
    res = []
    for p in paths:
        r = stats(frametimes(p)); res.append(r)
        print(f"| {p} | {r['frames']} | {r['avg']:.1f} | {r['1%']:.1f} | {r['0.1%']:.1f} |")
    if len(res) == 2:
        print(f"\navg FPS change: {100 * (res[1]['avg'] / res[0]['avg'] - 1):+.1f}%, 1% low change: {100 * (res[1]['1%'] / res[0]['1%'] - 1):+.1f}%")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    main(sys.argv[1:])
