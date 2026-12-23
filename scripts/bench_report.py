#!/usr/bin/env python3
"""Builds docs/BENCHMARKS-DETAILED.md and its charts from the raw CSVs in docs/bench. Usage: python scripts/bench_report.py"""
import math, statistics as st, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bench import frametimes, stats

B = Path(__file__).parent.parent / "docs" / "bench"
OUT = Path(__file__).parent.parent / "docs"
COLORS = ["#8b95a1", "#7aa7e0", "#4a8fe0", "#257de0", "#1a5bb0", "#30a46c"]
# game -> (title, note, [(config label, [files])]); the first config is the baseline
GAMES = {
    "metro-ll": ("Metro: Last Light, benchmark scene D6", "Advanced PhysX on, DirectX 10, 1024x768, Quality Low, AF 4x, 3 runs per launch, frame limit off. The last row is the same scene with Advanced PhysX switched off in the game, for reference.", [
        ("UnhobbleX off", sorted((B / "metro-ll-v2/off").glob("*.csv"))),
        ("UnhobbleX on, 2 threads", sorted((B / "metro-ll-v2/on2").glob("*.csv"))),
        ("UnhobbleX on, 4 threads", sorted((B / "metro-ll-v2/on4").glob("*.csv"))),
        ("UnhobbleX on, 6 threads", sorted((B / "metro-ll-v2/on6").glob("*.csv"))),
        ("UnhobbleX on, 8 threads", sorted((B / "metro-ll-v2/on8").glob("*.csv"))),
        ("Advanced PhysX off (reference)", sorted((B / "metro-ll-v2/physxoff").glob("*.csv")))]),
    "metro-2033-light": ("Metro 2033, frontline benchmark, lighter graphics", "Advanced PhysX on, 1024x768, Quality Low, AAA, AF 4x, 3 runs per launch, frame limit off. With less GPU work the scene is CPU-bound, so the physics speed-up shows fully. The runs without UnhobbleX vary a lot (31 to 46 FPS), which is why they are listed one by one.", [
        ("UnhobbleX off", sorted((B / "metro-2033-light/off").glob("*.csv"))),
        ("UnhobbleX on, 4 threads", sorted((B / "metro-2033-light/on4").glob("*.csv"))),
        ("UnhobbleX on, 8 threads", sorted((B / "metro-2033-light/on8").glob("*.csv")))]),
    "metro-2033": ("Metro 2033, frontline benchmark, Medium and MSAA 4x", "Advanced PhysX on, 1024x768, Medium, MSAA 4x. Partly GPU-bound, so the gain is smaller.", [
        ("UnhobbleX off", sorted((B / "metro-2033/unhobblex-off").glob("*.csv"))),
        ("UnhobbleX on, 8 threads", sorted((B / "metro-2033/unhobblex-on-8t").glob("*.csv")))]),
    "borderlands2": ("Borderlands 2, scripted fight near Sanctuary", "PhysX High, frame limit off. Not CPU-bound: the CPU is mostly idle and FPS sits at the screen's 60.", [
        ("UnhobbleX off", sorted(B.glob("borderlands2/b_off*.csv"))),
        ("UnhobbleX on, 8 threads", sorted(B.glob("borderlands2/b_on*.csv")))]),
    "mafia-2": ("Mafia II, built-in benchmark", "APEX PhysX High, VSync off, frame limit off. Release = UnhobbleX 0.0.1 loader; PR = villevu/UnhobbleX PR #3 at 7b83da0.", [
        ("UnhobbleX off", sorted(B.glob("mafia-2/bm_off*.csv"))),
        ("UnhobbleX on, 8 threads", sorted(B.glob("mafia-2/bm_release*.csv"))),
        ("PR loader, 8 threads", sorted(B.glob("mafia-2/bm_pr*.csv")))]),
}

# Hand-written: these CSVs need the loading cut described in docs/bench/bl2-builtin/README.md, so they are not recomputed here.
BL2_TITLE = "Borderlands 2, built-in benchmark"
BL2_BUILTIN = """## Borderlands 2, built-in benchmark

PhysX Effects High, frame limit off, `Benchmark -benchmark -seconds=85`, frame times from MangoHud. Raw files and the method: [bench/bl2-builtin](bench/bl2-builtin). Loader from villevu/UnhobbleX PR #3, 8 threads. Computed straight from the CSVs, so a cell can differ by about 0.2 FPS from the rounded summary in [BENCHMARKS.md](BENCHMARKS.md).

| In-game Framerate | Config | Run | Avg FPS | 1% low |
| --- | --- | --- | --- | --- |
| Smoothed 22-62 | original PhysX | 1 | 39.8 | 13.3 |
| Smoothed 22-62 | original PhysX | 2 | 40.4 | 16.0 |
| Smoothed 22-62 | UnhobbleX | 1 | 61.3 | 22.9 |
| Smoothed 22-62 | UnhobbleX | 2 | 61.3 | 24.3 |
| Capped 120 | original PhysX | 2 (run 1 dropped) | 48.8 | 16.1 |
| Capped 120 | UnhobbleX | 1 | 80.6 | 31.7 |
| Capped 120 | UnhobbleX | 2 | 81.2 | 32.0 |
| Unlimited | original PhysX | 1 | 48.9 | 14.8 |
| Unlimited | original PhysX | 2 | 47.6 | 15.7 |
| Unlimited | UnhobbleX | 1 | 81.5 | 30.2 |
| Unlimited | UnhobbleX | 2 | 82.8 | 29.6 |"""


def anchor(title):
    return "".join(c for c in title.lower() if c.isalnum() or c in " -").replace(" ", "-")


def pct(sorted_ms, p):
    return sorted_ms[min(len(sorted_ms) - 1, int(p * len(sorted_ms)))]

def row(ft):
    s = stats(ft); a = sorted(ft)
    return dict(avg=s["avg"], low1=s["1%"], low01=s["0.1%"], p50=pct(a, .5), p95=pct(a, .95), p99=pct(a, .99), worst=a[-1],
                over33=100 * sum(x > 33.4 for x in ft) / len(ft), over50=100 * sum(x > 50 for x in ft) / len(ft), frames=len(ft))

def chart(game, configs):
    """Frame time (ms) against how rare the frame is: right side = the worst frames. One line per config, all runs pooled."""
    W, H, L, R, Bm = 640, 340, 56, 16, 44
    T = 16 + 20 * ((len(configs) + 1) // 2)  # room for the legend rows
    series = []
    for i, (name, files) in enumerate(configs):
        ft = sorted(x for f in files for x in frametimes(f))
        series.append((name, COLORS[i % len(COLORS)], ft))
    ymax = max(pct(s[2], .999) for s in series) * 1.08
    X = lambda t: L + (W - L - R) * t / 3.0                 # t = -log10(1 - percentile), 0..3 (p50 .. p99.9)
    Y = lambda ms: T + (H - T - Bm) * (1 - min(ms, ymax) / ymax)
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="system-ui,sans-serif" font-size="12">',
         f'<rect width="{W}" height="{H}" fill="#fff"/>']
    for k in range(5):
        ms = ymax * k / 4
        o.append(f'<line x1="{L}" x2="{W-R}" y1="{Y(ms):.1f}" y2="{Y(ms):.1f}" stroke="#e6e8eb"/><text x="{L-6}" y="{Y(ms)+4:.1f}" text-anchor="end" fill="#555">{ms:.0f}</text>')
    for t, lab in ((0.301, "50%"), (1, "90%"), (2, "99%"), (3, "99.9%")):
        o.append(f'<line x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{T}" y2="{H-Bm}" stroke="#e6e8eb"/><text x="{X(t):.1f}" y="{H-Bm+16}" text-anchor="middle" fill="#555">{lab}</text>')
    o.append(f'<text x="{(L+W-R)/2}" y="{H-8}" text-anchor="middle" fill="#555">share of frames at least this fast (right side = the worst frames)</text>')
    o.append(f'<text x="14" y="{(T+H-Bm)/2}" fill="#555" transform="rotate(-90 14 {(T+H-Bm)/2})" text-anchor="middle">frame time, ms (lower is better)</text>')
    for name, col, ft in series:
        n = len(ft)
        pts = " ".join(f"{X(t):.1f},{Y(ft[min(n-1, int((1-10**-t)*n))]):.1f}" for t in [i * 0.02 for i in range(15, 151)])
        o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2.2"/>')
    for i, (name, col, _) in enumerate(series):
        o.append(f'<rect x="{L+8+(i%2)*280}" y="{8+(i//2)*20}" width="12" height="12" rx="2" fill="{col}"/><text x="{L+26+(i%2)*280}" y="{18+(i//2)*20}" fill="#222">{name}</text>')
    o.append("</svg>")
    p = OUT / "img" / f"frametimes-{game}.svg"; p.write_text("\n".join(o), encoding="utf-8")
    return p.name

def main():
    titles = [t for k, (t, _, c) in GAMES.items() if any(f for _, f in c)]
    titles.insert(titles.index(GAMES["borderlands2"][0]), BL2_TITLE)
    md = ["# 📈 Detailed benchmarks", "", "[← README](../README.md) · [Summary](BENCHMARKS.md)", "",
          "Every number here is computed from the raw per-frame files in [docs/bench](bench) by `scripts/bench_report.py`. Steam Deck, frame limit off (see notes per game), game's own benchmark where it has one. Summary and conclusions are in [BENCHMARKS.md](BENCHMARKS.md).", "",
          "**How to read it.** *1% low* and *0.1% low* are the FPS of the slowest 1% and 0.1% of frames: they describe stutter, which is what Advanced PhysX scenes hurt most. *p95* and *p99* are frame times (ms) that 95% and 99% of frames beat. *>33 ms* and *>50 ms* are the share of frames slower than 30 and 20 FPS. The chart pools all runs of a config; a line that is lower on the right is smoother.", "",
          "## Contents", ""] + [f"- [{t}](#{anchor(t)})" for t in titles] + [""]
    for game, (title, note, configs) in GAMES.items():
        configs = [(n, f) for n, f in configs if f]
        if not configs: continue
        if game == "borderlands2":
            md += [BL2_BUILTIN, ""]
        md += [f"## {title}", "", note, "", f"![{title}](img/{chart(game, configs)})", "",
               "| Config | Runs | Avg FPS | 1% low | 0.1% low | p50 ms | p95 ms | p99 ms | Worst ms | >33 ms | >50 ms |", "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        base, changes = None, []
        for name, files in configs:
            rows = [row(frametimes(f)) for f in files]
            m = lambda k: st.median(r[k] for r in rows)
            md.append(f"| {name} | {len(rows)} | {m('avg'):.1f} | {m('low1'):.1f} | {m('low01'):.1f} | {m('p50'):.1f} | {m('p95'):.1f} | {m('p99'):.1f} | {m('worst'):.0f} | {m('over33'):.1f}% | {m('over50'):.1f}% |")
            if base is None: base = (m('avg'), m('low1'))
            elif "reference" not in name:
                changes.append(f"- **{name}** vs {configs[0][0]}: average FPS {100*(m('avg')/base[0]-1):+.0f}%, 1% low {100*(m('low1')/base[1]-1):+.0f}%")
        md += [""] + changes + ["", "Median of the runs of each config. Per run:", "", "| Run | Avg FPS | 1% low | 0.1% low | p99 ms | Frames |", "| --- | --- | --- | --- | --- | --- |"]
        for name, files in configs:
            for f in files:
                r = row(frametimes(f)); md.append(f"| {name}, {f.stem} | {r['avg']:.1f} | {r['low1']:.1f} | {r['low01']:.1f} | {r['p99']:.1f} | {r['frames']} |")
        md.append("")
    (OUT / "BENCHMARKS-DETAILED.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("written", OUT / "BENCHMARKS-DETAILED.md")

if __name__ == "__main__":
    main()
