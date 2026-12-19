#!/usr/bin/env python3
"""Builds the promo graphics (docs/img/promo-*.svg and .png) from the raw CSVs in docs/bench. Usage: python scripts/bench_promo.py
PNGs need Edge or Chrome (headless); without one only the SVGs are written."""
import shutil, statistics as st, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from bench import frametimes, stats

ROOT = Path(__file__).parent.parent
B, IMG = ROOT / "docs" / "bench", ROOT / "docs" / "img"
BG, PANEL, INK, MUTED, GRID = "#0e1116", "#171b22", "#f2f4f7", "#9aa3af", "#262c36"
OFF, ON = "#8d949e", "#338ced"        # baseline gray, accent blue (dark-surface blue from the reference palette)
FONT = "Inter,'Segoe UI',system-ui,sans-serif"
REPO = "github.com/mazillka/Decky-UnhobbleX"
LL = B / "metro-ll-v2"

def runs(d):
    return sorted(d.glob("run*.csv"))

def med(files, key):
    return st.median(stats(frametimes(f))[key] for f in files)

def nice(top, n=4):
    """(axis max, step): the step is 1, 2 or 5 times a power of ten, the max a whole number of steps."""
    import math
    raw = top / n; p = 10 ** math.floor(math.log10(raw))
    step = next(m * p for m in (1, 2, 2.5, 5, 10) if m * p >= raw)
    return step * math.ceil(top / step), step

def head(w, h, title, sub):
    return [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">',
            f'<rect width="{w}" height="{h}" fill="{BG}"/>',
            f'<text x="48" y="64" fill="{INK}" font-size="34" font-weight="700">{title}</text>',
            f'<text x="48" y="96" fill="{MUTED}" font-size="18">{sub}</text>']

def foot(w, h, note):
    return [f'<text x="48" y="{h-28}" fill="{MUTED}" font-size="14">{note}</text>',
            f'<text x="{w-48}" y="{h-28}" fill="{MUTED}" font-size="14" text-anchor="end">{REPO}</text>', "</svg>"]

def hbar_pair(o, x0, y0, w, label, vals, unit, scale):
    """Two thin bars (baseline gray, UnhobbleX blue) with direct value labels; scale is shared by the whole chart."""
    o.append(f'<text x="{x0}" y="{y0}" fill="{INK}" font-size="18" font-weight="600">{label}</text>')
    for i, (name, v, col) in enumerate(vals):
        y = y0 + 16 + i * 34
        bw = max(4, (w - 210) * v / scale)
        o.append(f'<text x="{x0}" y="{y+17}" fill="{MUTED}" font-size="15">{name}</text>')
        o.append(f'<path d="M{x0+150} {y} h{bw-6:.1f} a6 6 0 0 1 6 6 v12 a6 6 0 0 1 -6 6 h-{bw-6:.1f} z" fill="{col}"/>')
        o.append(f'<text x="{x0+150+bw+10:.1f}" y="{y+19}" fill="{INK}" font-size="18" font-weight="700">{v:.1f}{unit}</text>')

def hero(game, title, off_files, on_files, on_label, note, name):
    w, h = 1200, 630
    a0, a1 = med(off_files, "avg"), med(on_files, "avg")
    l0, l1 = med(off_files, "1%"), med(on_files, "1%")
    o = head(w, h, title, "Steam Deck, Advanced PhysX on, real game benchmark")
    tiles = [(f"+{100*(a1/a0-1):.0f}%", "average FPS"), (f"{l1/l0:.1f}x", "1% low FPS (stutter)")]
    for i, (big, small) in enumerate(tiles):
        x = 48 + i * 270
        o += [f'<rect x="{x}" y="132" width="250" height="132" rx="14" fill="{PANEL}"/>',
              f'<text x="{x+24}" y="204" fill="{ON}" font-size="58" font-weight="800">{big}</text>',
              f'<text x="{x+24}" y="240" fill="{MUTED}" font-size="17">{small}</text>']
    scale = max(a1, a0, l1, l0) * 1.12
    hbar_pair(o, 48, 330, 1100, "Average FPS", [("UnhobbleX off", a0, OFF), (on_label, a1, ON)], "", scale)
    hbar_pair(o, 48, 450, 1100, "1% low FPS: the slowest frames", [("UnhobbleX off", l0, OFF), (on_label, l1, ON)], "", scale)
    o += foot(w, h, note)
    (IMG / f"{name}.svg").write_text("\n".join(o), encoding="utf-8")

def curve(name, title, sub, configs, note):
    """Frame time against how rare the frame is, one thin line per config."""
    w, h, L, T, R, Bm = 1200, 630, 96, 150, 60, 110
    ser = [(n, c, sorted(x for f in fs for x in frametimes(f))) for n, c, fs in configs]
    ymax, ystep = nice(max(s[2][int(.999 * len(s[2]))] for s in ser) * 1.05)
    X = lambda t: L + (w - L - R) * t / 3.0
    Y = lambda ms: T + (h - T - Bm) * (1 - min(ms, ymax) / ymax)
    o = head(w, h, title, sub)
    for k in range(int(round(ymax / ystep)) + 1):
        ms = ystep * k
        o.append(f'<line x1="{L}" x2="{w-R}" y1="{Y(ms):.1f}" y2="{Y(ms):.1f}" stroke="{GRID}"/><text x="{L-12}" y="{Y(ms)+5:.1f}" text-anchor="end" fill="{MUTED}" font-size="15">{ms:.0f} ms</text>')
    for t, lab in ((0.301, "half of frames"), (1, "90%"), (2, "99%"), (3, "99.9%")):
        o.append(f'<text x="{X(t):.1f}" y="{h-Bm+28}" text-anchor="middle" fill="{MUTED}" font-size="15">{lab}</text>')
    o.append(f'<text x="{(L+w-R)/2}" y="{h-Bm+54}" text-anchor="middle" fill="{MUTED}" font-size="15">frames this fast or faster. The right edge is the worst stutter; lower is better.</text>')
    for n, c, ft in ser:
        pts = " ".join(f"{X(t):.1f},{Y(ft[min(len(ft)-1, int((1-10**-t)*len(ft)))]):.1f}" for t in [i * 0.02 for i in range(15, 151)])
        o.append(f'<polyline points="{pts}" fill="none" stroke="{c}" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>')
        yl = Y(ft[int(.999 * len(ft))])
        o.append(f'<text x="{w-R-8}" y="{yl-10:.1f}" text-anchor="end" fill="{INK}" font-size="17" font-weight="600">{n}</text>')
    o += foot(w, h, note)
    (IMG / f"{name}.svg").write_text("\n".join(o), encoding="utf-8")

def threads(name, title, cfgs, note):
    """Two small charts side by side (average FPS, 1% low) against physics threads; the off value is a dashed reference line."""
    w, h = 1200, 630
    o = head(w, h, title, "Steam Deck (4 cores, 8 threads), Metro: Last Light, Advanced PhysX on")
    xs = [2, 4, 6, 8]
    for ci, (key, lab) in enumerate((("avg", "Average FPS"), ("1%", "1% low FPS"))):
        x0, y0, pw, ph = 48 + ci * 570, 170, 500, 330
        vals = {t: med(runs(LL / f"on{t}"), key) for t in xs if runs(LL / f"on{t}")}
        base = med(runs(LL / "off"), key)
        top, tstep = nice(max(list(vals.values()) + [base]) * 1.12)
        Y = lambda v: y0 + ph * (1 - v / top)
        X = lambda t: x0 + 40 + (pw - 60) * (t - 2) / 6
        o.append(f'<text x="{x0}" y="{y0-18}" fill="{INK}" font-size="20" font-weight="600">{lab}</text>')
        for k in range(int(round(top / tstep)) + 1):
            v = tstep * k
            o.append(f'<line x1="{x0}" x2="{x0+pw}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{GRID}"/><text x="{x0-8}" y="{Y(v)+5:.1f}" text-anchor="end" fill="{MUTED}" font-size="14">{v:.0f}</text>')
        o.append(f'<line x1="{x0}" x2="{x0+pw}" y1="{Y(base):.1f}" y2="{Y(base):.1f}" stroke="{OFF}" stroke-width="2" stroke-dasharray="6 6"/>')
        o.append(f'<text x="{x0+pw}" y="{Y(base)-8:.1f}" text-anchor="end" fill="{MUTED}" font-size="15">UnhobbleX off: {base:.1f}</text>')
        pts = [(t, v) for t, v in vals.items()]
        o.append(f'<polyline points="{" ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in pts)}" fill="none" stroke="{ON}" stroke-width="3"/>')
        for t, v in pts:
            o.append(f'<circle cx="{X(t):.1f}" cy="{Y(v):.1f}" r="6" fill="{ON}" stroke="{BG}" stroke-width="2"/><text x="{X(t):.1f}" y="{Y(v)-14:.1f}" text-anchor="middle" fill="{INK}" font-size="16" font-weight="700">{v:.1f}</text>')
        for t in xs:
            o.append(f'<text x="{X(t):.1f}" y="{y0+ph+26}" text-anchor="middle" fill="{MUTED}" font-size="15">{t}</text>')
        o.append(f'<text x="{x0+pw/2}" y="{y0+ph+52}" text-anchor="middle" fill="{MUTED}" font-size="15">physics threads</text>')
    o += foot(w, h, note)
    (IMG / f"{name}.svg").write_text("\n".join(o), encoding="utf-8")

def png(name):
    exe = next((p for p in (shutil.which("msedge"), shutil.which("chrome"), r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                            r"C:\Program Files\Google\Chrome\Application\chrome.exe") if p and Path(p).exists()), None)
    if exe:
        subprocess.run([exe, "--headless", "--disable-gpu", "--hide-scrollbars", "--window-size=1200,630", f"--screenshot={IMG / (name + '.png')}", (IMG / f"{name}.svg").as_uri()],
                       capture_output=True)

def main():
    made = []
    if runs(LL / "off") and runs(LL / "on8"):
        hero("ll", "Metro: Last Light runs smoother", runs(LL / "off"), runs(LL / "on8"), "UnhobbleX on", f"{len(runs(LL/'off'))} runs off, {len(runs(LL/'on8'))} runs on, frame limit off. Median of runs.", "promo-metro-ll")
        curve("promo-metro-ll-frametimes", "The worst frames got twice as short", "Frame time across every frame of every run, Metro: Last Light",
              [("UnhobbleX off", OFF, runs(LL / "off")), ("UnhobbleX on", ON, runs(LL / "on8"))], "All runs pooled. Frame limit off.")
        made += ["promo-metro-ll", "promo-metro-ll-frametimes"]
    if all(runs(LL / f"on{t}") for t in (2, 4, 6, 8)) and runs(LL / "off"):
        threads("promo-threads", "How many physics threads?", None, "Median of 3-6 runs per point. Frame limit off.")
        made.append("promo-threads")
    m33l = B / "metro-2033-light"
    if runs(m33l / "off") and runs(m33l / "on8"):
        hero("m33l", "Metro 2033 runs about twice as fast", runs(m33l / "off"), runs(m33l / "on8"), "UnhobbleX on", f"{len(runs(m33l/'off'))} runs off, {len(runs(m33l/'on8'))} runs on, Quality Low, AAA, 1024x768, frame limit off. Median of runs.", "promo-metro-2033")
        made.append("promo-metro-2033")
    m33 = B / "metro-2033"
    if runs(m33 / "unhobblex-off") and runs(m33 / "unhobblex-on-8t"):
        hero("m33", "Metro 2033 at Medium, MSAA 4x: +23%", runs(m33 / "unhobblex-off"), runs(m33 / "unhobblex-on-8t"), "UnhobbleX on", "3 runs per config, 1024x768 Medium, MSAA 4x (partly GPU-bound). Median of runs.", "promo-metro-2033-medium")
        made.append("promo-metro-2033-medium")
    for n in made: png(n)
    print("made", ", ".join(made))

if __name__ == "__main__":
    main()
