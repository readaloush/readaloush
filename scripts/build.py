#!/usr/bin/env python3
"""Draw the profile cards (hero, about, stack, stats, streak) as animated SVG.

Every card is made of small squares, like the GitHub contribution graph.
Reads data/content.json (hand-written) and data/stats.json (refreshed by
scripts/fetch.py) and writes assets/dark/*.svg and assets/light/*.svg.
Standard library only; Pillow is used only if assets/photo.(png|jpg) exists.
"""
import datetime as dt
import hashlib
import json
import math
import random
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
W = 900
CYCLE = 14  # seconds for one build, hold and clear loop
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"

THEMES = {
    "dark": {
        "bg": "#0a0a0c", "edge": "#1d1d22", "off": "#17171b", "text": "#ececf1",
        "muted": "#8a8a95", "faint": "#55555e",
        "red": ["#17171b", "#4a0f13", "#80161c", "#bd1f27", "#ff3b3f"],
    },
    "light": {
        "bg": "#ffffff", "edge": "#e4e4ea", "off": "#f1f1f4", "text": "#18181b",
        "muted": "#6b6b76", "faint": "#a1a1aa",
        "red": ["#f1f1f4", "#ffc9c9", "#ff8a8a", "#e5383b", "#a4161a"],
    },
}

# 5x7 square letters for the name
GLYPHS = {
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def load(name):
    return json.loads((ROOT / "data" / name).read_text(encoding="utf-8"))


def style(t):
    """Shared CSS: squares and lines appear one by one, hold, then clear."""
    return f"""<style>
  .t{{font-family:{MONO};fill:{t['text']}}}
  .m{{font-family:{MONO};fill:{t['muted']}}}
  .f{{font-family:{MONO};fill:{t['faint']}}}
  .a{{font-family:{MONO};fill:{t['red'][4]}}}
  .b{{font-weight:700}}
  .p{{opacity:0;animation:pop {CYCLE}s linear infinite both}}
  .s{{opacity:0;animation:slide {CYCLE}s ease-out infinite both}}
  @keyframes pop{{0%{{opacity:0}}3%{{opacity:1}}80%{{opacity:1}}84%{{opacity:0}}100%{{opacity:0}}}}
  @keyframes slide{{0%{{opacity:0;transform:translateX(-8px)}}4%{{opacity:1;transform:none}}80%{{opacity:1}}84%{{opacity:0}}100%{{opacity:0}}}}
  @media (prefers-reduced-motion:reduce){{.p,.s{{animation:none;opacity:1}}}}
</style>"""


def svg(t, h, body, title):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}" '
        f'role="img" aria-label="{escape(title)}">\n<title>{escape(title)}</title>\n{style(t)}\n'
        f'<rect x="0.5" y="0.5" width="{W-1}" height="{h-1}" rx="12" fill="{t["bg"]}" stroke="{t["edge"]}"/>\n'
        f"{body}\n</svg>\n"
    )


def sq(x, y, s, fill, delay=None, cls="p"):
    a = f' class="{cls}" style="animation-delay:{delay:.2f}s"' if delay is not None else ""
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{s*0.18:.1f}" fill="{fill}"{a}/>'


def header(t, x, y, label, cmd, right=""):
    out = [sq(x, y - 10, 10, t["red"][4]),
           f'<text x="{x+18}" y="{y}" font-size="14" class="t b">{escape(label)}</text>',
           f'<text x="{x+18+9*len(label)+12}" y="{y}" font-size="12.5" class="m">{escape(cmd)}</text>']
    if right:
        out.append(f'<text x="{W-28}" y="{y}" font-size="12.5" text-anchor="end" class="f">{escape(right)}</text>')
    return "\n".join(out)


# ---------------------------------------------------------------- hero
def avatar_levels(n):
    """Pixel picture for the left block: the user's photo if present, else a chip."""
    for ext in ("png", "jpg", "jpeg"):
        p = ROOT / "assets" / f"photo.{ext}"
        if p.exists():
            try:
                from PIL import Image, ImageOps
                im = ImageOps.fit(Image.open(p).convert("L"), (n, n), Image.LANCZOS)
                im = ImageOps.autocontrast(im, cutoff=0.5)
                th = 30  # darker than this stays an unlit square

                def level(v):
                    return 0 if v < th else min(4, 1 + int(((v - th) / (255 - th)) ** 0.65 * 4))
                return [[level(im.getpixel((c, r))) for c in range(n)] for r in range(n)]
            except ImportError:
                pass
    g = [[0] * n for _ in range(n)]
    lo, hi = 4, n - 5
    for r in range(lo, hi + 1):
        for c in range(lo, hi + 1):
            g[r][c] = 2 if r in (lo, hi) or c in (lo, hi) else 1
    for k in range(lo + 2, hi - 1, 2):  # pins on four sides
        for d in (1, 2):
            g[lo - d][k] = g[hi + d][k] = g[k][lo - d] = g[k][hi + d] = 3 if d == 1 else 2
    m = (lo + hi) // 2
    for r in range(m - 3, m + 4):  # die with traces
        for c in range(m - 3, m + 4):
            edge = r in (m - 3, m + 3) or c in (m - 3, m + 3)
            g[r][c] = 3 if edge else (4 if (r + c) % 3 == 0 else 2)
    g[lo + 2][lo + 2] = 4  # pin 1 mark
    return g


def hero(t, c):
    rnd = random.Random(7)
    out = []
    # pixel picture
    has_photo = any((ROOT / "assets" / f"photo.{e}").exists() for e in ("png", "jpg", "jpeg"))
    n = 44 if has_photo else 22
    px = 220 / n
    x0, y0 = 26, 26
    lv = avatar_levels(n)
    # a photo always sits on a dark panel, like a lit display, in both themes
    pal = THEMES["dark"] if has_photo else t
    if has_photo and pal is not t:
        out.append(f'<rect x="{x0-8}" y="{y0-8}" width="{n*px+14:.1f}" height="{n*px+14:.1f}" rx="10" fill="{pal["bg"]}"/>')
    for r in range(n):
        for col in range(n):
            v = lv[r][col]
            fill = pal["red"][v] if v else pal["off"]
            if v:
                out.append(sq(x0 + col * px, y0 + r * px, px * 0.84, pal["off"]))
            out.append(sq(x0 + col * px, y0 + r * px, px * 0.84, fill, rnd.uniform(0, 2.2)))
    # name in squares
    word = c["name"].upper()
    cols = []
    for i, ch in enumerate(word):
        gl = GLYPHS.get(ch, GLYPHS[" "])
        for k in range(len(gl[0])):
            cols.append([gl[r][k] == "1" for r in range(7)])
        if i < len(word) - 1:
            cols.append([False] * 7)
    pitch = 9.0
    gx0 = 268
    ncol = int((W - gx0 - 24) // pitch)
    nrow = 13
    off_c = (ncol - len(cols)) // 2
    off_r = 3
    for r in range(nrow):
        for k in range(ncol):
            x = gx0 + k * pitch
            y = y0 + r * pitch
            out.append(sq(x, y, pitch - 1.7, t["off"]))
            kk, rr = k - off_c, r - off_r
            if 0 <= kk < len(cols) and 0 <= rr < 7 and cols[kk][rr]:
                shade = t["red"][4] if rnd.random() > 0.18 else t["red"][3]
                out.append(sq(x, y, pitch - 1.7, shade, 0.4 + kk * 0.035))
    ty = y0 + nrow * pitch + 34
    out.append(f'<text x="{gx0}" y="{ty}" font-size="17" class="t b s" style="animation-delay:2.6s">{escape(c["tagline"])}</text>')
    out.append(f'<text x="{gx0}" y="{ty+26}" font-size="13.5" class="m s" style="animation-delay:2.9s">{escape(c["subline"])}</text>')
    out.append(f'<g class="s" style="animation-delay:3.2s">{sq(gx0, ty+43, 9, t["red"][4])}'
               f'<text x="{gx0+16}" y="{ty+52}" font-size="12.5" class="m">{escape(c["location"])}   ·   {escape(c["site"])}</text></g>')
    return svg(t, 272, "\n".join(out), f'{c["name"]}, {c["tagline"]}')


# ---------------------------------------------------------------- about
def about(t, c, s):
    out = [header(t, 28, 40, "about", "git log --oneline --graph")]
    gx, y0, step = 46, 78, 34
    lines = c["about"]
    out.append(f'<line x1="{gx}" y1="{y0}" x2="{gx}" y2="{y0+step*(len(lines)-1)}" stroke="{t["red"][2]}" stroke-width="2" class="p" style="animation-delay:0.2s"/>')
    for i, ln in enumerate(lines):
        y = y0 + i * step
        d = 0.4 + i * 0.28
        sha = s.get("heads", {}).get(ln["repo"] or "", "") or hashlib.sha1(ln["msg"].encode()).hexdigest()[:7]
        dot = (f'<rect x="{gx-7}" y="{y-7}" width="14" height="14" rx="3" fill="{t["bg"]}" stroke="{t["red"][4]}" stroke-width="2"/>'
               f'<rect x="{gx-3}" y="{y-3}" width="6" height="6" rx="1" fill="{t["red"][4]}"/>') if i == 0 else \
              f'<rect x="{gx-5}" y="{y-5}" width="10" height="10" rx="2" fill="{t["red"][3]}"/>'
        head = '<tspan class="a b">(HEAD -&gt; main) </tspan>' if i == 0 else ""
        out.append(
            f'<g class="s" style="animation-delay:{d:.2f}s">{dot}'
            f'<text x="{gx+22}" y="{y+4.5}" font-size="13"><tspan class="f">{sha}</tspan>  {head}'
            f'<tspan class="t">{escape(ln["msg"])}</tspan></text>'
            f'<text x="{W-28}" y="{y+4.5}" font-size="12" text-anchor="end" class="f">{escape(ln["when"])}</text></g>')
    return svg(t, y0 + step * (len(lines) - 1) + 40, "\n".join(out), "About: git log of projects and milestones")


# ---------------------------------------------------------------- stack
def stack(t, c):
    rows = c["stack"]
    count = sum(len(r) for r in rows)
    out = [header(t, 28, 40, "stack", "ls ~/stack | wc -l", str(count))]
    x0, y0, tile, gap = 78, 62, 84, 6
    k = 0
    for ri, row in enumerate(rows):
        y = y0 + ri * (tile + gap)
        out.append(f'<text x="28" y="{y+tile/2+5}" font-size="13" class="f">{escape(c["stack_rows"][ri])}/</text>')
        for ci, (sym, name) in enumerate(row):
            k += 1
            x = x0 + ci * (tile + gap)
            d = 0.3 + k * 0.09
            hot = ri == 0
            fill = t["red"][1] if hot else t["off"]
            symcls = "t" if hot else "a"
            fs = 24 if len(sym) < 3 else 19
            out.append(
                f'<g class="p" style="animation-delay:{d:.2f}s">'
                f'<rect x="{x}" y="{y}" width="{tile}" height="{tile}" rx="8" fill="{fill}" stroke="{t["red"][2] if hot else t["edge"]}"/>'
                f'<text x="{x+8}" y="{y+16}" font-size="10" class="{"m" if hot else "f"}">{k}</text>'
                f'<text x="{x+tile/2}" y="{y+50}" font-size="{fs}" text-anchor="middle" class="{symcls} b">{escape(sym)}</text>'
                f'<text x="{x+tile/2}" y="{y+72}" font-size="10" text-anchor="middle" class="m">{escape(name)}</text></g>')
    return svg(t, y0 + len(rows) * (tile + gap) + 14, "\n".join(out), "Stack: " + ", ".join(n for r in rows for _, n in r))


# ---------------------------------------------------------------- calendar helpers
def calendar(s):
    end = dt.date.fromisoformat(s["updated"])
    start = end - dt.timedelta(days=(end.weekday() + 1) % 7) - dt.timedelta(weeks=52)
    days, d = [], start
    while d <= end:
        days.append((d, int(s["calendar"].get(d.isoformat(), 0))))
        d += dt.timedelta(days=1)
    return start, end, days


def streaks(days):
    """Longest run of active days, and the current run (today may still be empty)."""
    best = run = 0
    for _, n in days:
        run = run + 1 if n else 0
        best = max(best, run)
    seq = [n for _, n in days]
    if seq and seq[-1] == 0:
        seq.pop()
    cur = 0
    for n in reversed(seq):
        if not n:
            break
        cur += 1
    return best, cur


# ---------------------------------------------------------------- stats
def stats(t, c, s):
    _, _, days = calendar(s)
    active = sum(1 for _, n in days if n)
    bestday = max(n for _, n in days)
    out = [header(t, 28, 40, "stats", "gh stats --last-year")]
    bars = [(s["total"], "contributions"), (active, "active days"), (bestday, "best day"),
            (s["repos"], "repos"), (c["live_demos"], "live demos")]
    base, px, wide, maxh = 246, 10, 5, 14
    top = max(v for v, _ in bars)
    for i, (v, label) in enumerate(bars):
        x = 40 + i * 92
        h = max(1, round(maxh * math.sqrt(v / top)))
        for r in range(h):
            for k in range(wide):
                shade = t["red"][4] if r >= h - 1 else t["red"][3 if r > h * 0.45 else 2]
                out.append(sq(x + k * px, base - (r + 1) * px, px - 1.6, shade, 0.3 + i * 0.2 + r * 0.05))
        cx = x + wide * px / 2
        out.append(f'<text x="{cx}" y="{base-h*px-10}" font-size="15" text-anchor="middle" class="t b p" style="animation-delay:{0.6+i*0.2+h*0.05:.2f}s">{v:,}</text>')
        out.append(f'<text x="{cx}" y="{base+20}" font-size="11.5" text-anchor="middle" class="m">{label}</text>')
    # languages waffle
    langs = sorted(s["languages"].items(), key=lambda kv: -kv[1])
    tot = sum(v for _, v in langs)
    cells, acc = [], 0
    for i, (name, v) in enumerate(langs):
        n = round(100 * (acc + v) / tot) - round(100 * acc / tot)
        acc += v
        cells += [i] * n
    lx, ly, lp = 520, 66, 15
    shades = [t["red"][4], t["red"][3], t["red"][2], t["faint"]]
    out.append(f'<text x="{lx}" y="{ly-6}" font-size="12" class="f">primary language of {tot} repos</text>')
    for idx, li in enumerate(cells):
        r, k = divmod(idx, 10)
        out.append(sq(lx + k * lp, ly + r * lp, lp - 2.5, shades[min(li, 3)], 0.4 + idx * 0.022))
    for i, (name, v) in enumerate(langs):
        y = ly + 12 + i * 36
        out.append(f'<g class="s" style="animation-delay:{2.6+i*0.15:.2f}s">{sq(lx+168, y-10, 11, shades[min(i,3)])}'
                   f'<text x="{lx+186}" y="{y}" font-size="12.5" class="t">{escape(name)}</text>'
                   f'<text x="{lx+186}" y="{y+14}" font-size="11" class="m">{round(100*v/tot)}%  ·  {v} repo{"s" if v>1 else ""}</text></g>')
    return svg(t, 286, "\n".join(out), f'Stats: {s["total"]} contributions in the last year')


# ---------------------------------------------------------------- streak
def streak(t, c, s):
    start, end, days = calendar(s)
    best, cur = streaks(days)
    total = sum(n for _, n in days)
    top = max(n for _, n in days) or 1
    bestday = max(days, key=lambda x: x[1])
    out = [header(t, 28, 40, "streak", "git shortlog --since=1.year", f'updated {end.strftime("%b %-d, %Y")}')]
    x0, y0, p = 62, 76, 11.6
    for i, (d, n) in enumerate(days):
        w, r = divmod(i, 7)
        lv = 0 if n == 0 else 1 + min(3, int(4 * math.sqrt(n / top)))
        x, y = x0 + w * p, y0 + r * p
        out.append(sq(x, y, p - 2.4, t["off"]))
        if lv:
            out.append(sq(x, y, p - 2.4, t["red"][lv], 0.3 + w * 0.045))
        if d.day <= 7 and r == 0:
            out.append(f'<text x="{x}" y="{y0-9}" font-size="10.5" class="f">{d.strftime("%b")}</text>')
    for r, lab in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out.append(f'<text x="{x0-8}" y="{y0+r*p+8}" font-size="10" text-anchor="end" class="f">{lab}</text>')
    rx = x0 + 53 * p + 22
    out.append(f'<g class="s" style="animation-delay:2.8s"><text x="{rx}" y="{y0+18}" font-size="26" class="a b">{total:,}</text>'
               f'<text x="{rx}" y="{y0+36}" font-size="11" class="m">contributions in the last year</text></g>')
    out.append(f'<g class="s" style="animation-delay:3.1s"><text x="{rx}" y="{y0+62}" font-size="15" class="t b">{best} days</text>'
               f'<text x="{rx}" y="{y0+77}" font-size="11" class="m">longest streak</text></g>')
    note = f'{cur} day{"s" if cur != 1 else ""} now' if cur else f'best day: {bestday[1]} on {bestday[0].strftime("%b %-d")}'
    out.append(f'<text x="{rx}" y="{y0+98}" font-size="11" class="f s" style="animation-delay:3.3s">{escape(note)}</text>')
    lx = x0
    ly = y0 + 7 * p + 22
    out.append(f'<text x="{lx}" y="{ly}" font-size="10.5" class="f">less</text>')
    for i in range(5):
        out.append(sq(lx + 34 + i * 13, ly - 9, 10, t["red"][i] if i else t["off"]))
    out.append(f'<text x="{lx+34+5*13+6}" y="{ly}" font-size="10.5" class="f">more</text>')
    return svg(t, ly + 22, "\n".join(out), f"{total} contributions in the last year, longest streak {best} days")


def main():
    c, s = load("content.json"), load("stats.json")
    for name, t in THEMES.items():
        d = ROOT / "assets" / name
        d.mkdir(parents=True, exist_ok=True)
        for fn, body in (("hero", hero(t, c)), ("about", about(t, c, s)), ("stack", stack(t, c)),
                         ("stats", stats(t, c, s)), ("streak", streak(t, c, s))):
            (d / f"{fn}.svg").write_text(body, encoding="utf-8")
    print("wrote", ", ".join(p.name for p in sorted((ROOT / "assets" / "dark").glob("*.svg"))))


if __name__ == "__main__":
    main()
