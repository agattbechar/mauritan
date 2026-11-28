#!/usr/bin/env python3
"""Mauritan — static charts for the first glass.

Reads data/*.csv, writes site/charts/_*.md (raw-HTML includes holding inline SVG).
Standard library only. Inline SVG so the page fonts and matte.css apply; no JS.
Native <title> tooltips stand in for a hover layer; the YAML blocks in the text
are the table view.

    python3 scripts/charts.py
"""
import csv
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "site" / "charts"
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()

W = 320  # viewBox width ~ the text column on a 360px phone, so 1 unit ~ 1 css px there


def num(s):
    return None if s in ("", None) else float(s)


def fmt(v):
    return f"{v:.1f}".replace("-", "−")


def label_month(m):
    y, mo = m.split("-")
    return f"{MONTHS[int(mo) - 1]} {y}"


def wrap(svg, caption, name):
    body = f"""```{{=html}}
<figure class="chart" id="{name}">
{svg}
<figcaption>{caption}</figcaption>
</figure>
```
"""
    (OUT / f"_{name}.md").write_text(body)


def rounded_bar(x, y0, y1, w, r=4):
    """Column from baseline y0 to value y1, 4px rounded data-end, square at baseline."""
    up = y1 < y0
    h = abs(y0 - y1)
    r = min(r, h, w / 2)
    if up:
        return (f"M{x:.1f},{y0:.1f}V{y1 + r:.1f}Q{x:.1f},{y1:.1f} {x + r:.1f},{y1:.1f}"
                f"H{x + w - r:.1f}Q{x + w:.1f},{y1:.1f} {x + w:.1f},{y1 + r:.1f}V{y0:.1f}Z")
    return (f"M{x:.1f},{y0:.1f}V{y1 - r:.1f}Q{x:.1f},{y1:.1f} {x + r:.1f},{y1:.1f}"
            f"H{x + w - r:.1f}Q{x + w:.1f},{y1:.1f} {x + w:.1f},{y1 - r:.1f}V{y0:.1f}Z")


# ---------------------------------------------------------------- inflation
def inflation():
    rows = list(csv.DictReader(open(ROOT / "data" / "inflation_monthly.csv")))
    months = [r["month"] for r in rows]
    s_all = [num(r["all_yoy"]) for r in rows]
    s_food = [num(r["food_yoy"]) for r in rows]
    n = len(rows)

    H = 270
    L, R, T, B = 26, W - 46, 40, 236  # plot box; right margin holds the end labels
    ymax = 20
    X = lambda i: L + (R - L) * i / (n - 1)
    Y = lambda v: B - (B - T) * v / ymax

    o = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid meet" role="img" aria-labelledby="inf-t inf-d" class="chart-svg">',
         '<title id="inf-t">Annual inflation in Mauritania, February 2021 to October 2026</title>',
         '<desc id="inf-d">Two lines: all prices and food. Both peak in October 2022 (12.7 and 20.0 percent), '
         'fall below 1 percent in early 2025, and climb again through 2026 to 10.3 and 9.6 percent in October.</desc>']

    # grid + y ticks
    for v in (0, 5, 10, 15, 20):
        o.append(f'<line class="grid{" base" if v == 0 else ""}" x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        o.append(f'<text class="tick" x="{L - 6}" y="{Y(v) + 4:.1f}" text-anchor="end">{v}</text>')
    o.append(f'<text class="tick" x="{L - 6}" y="{T - 12}" text-anchor="end">%</text>')
    # x ticks at january
    for i, m in enumerate(months):
        if m.endswith("-01"):
            o.append(f'<line class="grid" x1="{X(i):.1f}" x2="{X(i):.1f}" y1="{B}" y2="{B + 4}"/>')
            o.append(f'<text class="tick" x="{X(i):.1f}" y="{B + 17}" text-anchor="middle">{m[:4]}</text>')

    # fuel annotation (april 2026)
    ia = months.index("2026-04")
    o.append(f'<line class="annot" x1="{X(ia):.1f}" x2="{X(ia):.1f}" y1="{T + 2}" y2="{B}"/>')
    o.append(f'<text class="note" x="{X(ia) - 4:.1f}" y="{T + 12}" text-anchor="end">fuel +10%</text>')

    def series(vals, cls, hard_break=None):
        # dotted across missing months; no connector at all across a change of source
        pts = [(i, v) for i, v in enumerate(vals) if v is not None]
        solid, dotted, run = [], [], []
        for k, (i, v) in enumerate(pts):
            if run and (i - pts[k - 1][0] > 1 or i == hard_break):
                solid.append(run)
                j, w = pts[k - 1]
                if i != hard_break:
                    dotted.append(f"M{X(j):.1f},{Y(w):.1f}L{X(i):.1f},{Y(v):.1f}")
                run = []
            run.append((i, v))
        solid.append(run)
        for r in solid:
            d = "M" + "L".join(f"{X(i):.1f},{Y(v):.1f}" for i, v in r)
            o.append(f'<path class="line {cls}" d="{d}"/>')
        for d in dotted:
            o.append(f'<path class="line gap {cls}" d="{d}"/>')

    series(s_food, "s2", hard_break=months.index("2026-01"))
    series(s_all, "s1")

    def dot(i, v, cls):
        o.append(f'<circle class="dot {cls}" cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4"/>')

    # selective labels: peak, low, end
    ip = months.index("2022-10")
    dot(ip, s_food[ip], "s2")
    dot(ip, s_all[ip], "s1")
    o.append(f'<text class="val" x="{X(ip) + 8:.1f}" y="{Y(s_food[ip]) + 4:.1f}">{fmt(s_food[ip])} food</text>')
    o.append(f'<text class="val" x="{X(ip) + 8:.1f}" y="{Y(s_all[ip]) + 4:.1f}">{fmt(s_all[ip])} all prices</text>')
    il = min(range(n), key=lambda i: s_all[i] if s_all[i] is not None else 99)
    dot(il, s_all[il], "s1")
    o.append(f'<text class="val" x="{X(il):.1f}" y="{Y(s_all[il]) - 10:.1f}" text-anchor="middle">{fmt(s_all[il])}</text>')
    ie = n - 1
    dot(ie, s_all[ie], "s1")
    dot(ie, s_food[ie], "s2")
    ya, yf = Y(s_all[ie]), Y(s_food[ie])
    la, lf = ya - 7, yf + 9  # pull the two end labels apart, joined by leaders
    o.append(f'<path class="leader" d="M{X(ie) + 5:.1f},{ya:.1f}L{X(ie) + 12:.1f},{la:.1f}"/>')
    o.append(f'<path class="leader" d="M{X(ie) + 5:.1f},{yf:.1f}L{X(ie) + 12:.1f},{lf:.1f}"/>')
    o.append(f'<text class="val" x="{X(ie) + 14:.1f}" y="{la + 4:.1f}">{fmt(s_all[ie])}</text>')
    o.append(f'<text class="val" x="{X(ie) + 14:.1f}" y="{lf + 4:.1f}">{fmt(s_food[ie])}</text>')

    # legend
    o.append(f'<path class="line s1" d="M{L},{14}h16"/><text class="leg" x="{L + 22}" y="18">all prices</text>')
    o.append(f'<path class="line s2" d="M{L + 112},{14}h16"/><text class="leg" x="{L + 134}" y="18">food</text>')

    # hover layer: one band per month, native tooltip
    bw = (R - L) / (n - 1)
    for i, m in enumerate(months):
        a = "—" if s_all[i] is None else fmt(s_all[i])
        f = "—" if s_food[i] is None else fmt(s_food[i])
        o.append(f'<rect class="hit" x="{X(i) - bw / 2:.1f}" y="{T}" width="{bw:.1f}" height="{B - T}">'
                 f'<title>{label_month(m)} · all prices {a}% · food {f}%</title></rect>')
    o.append("</svg>")

    cap = ("annual inflation, %, each month against the same month a year earlier · ANSADE · "
           "dotted: months we could not find · the food line breaks where two series do not join")
    wrap("\n".join(o), cap, "inflation")


# ---------------------------------------------------------------- growth
def growth():
    rows = list(csv.DictReader(open(ROOT / "data" / "growth_annual.csv")))
    years = [r["year"] for r in rows]
    g = [float(r["real_gdp_growth"]) for r in rows]
    p = [float(r["population_growth"]) for r in rows]
    pp = [((1 + a / 100) / (1 + b / 100) - 1) * 100 for a, b in zip(g, p)]
    proj = [r["projected"] == "1" for r in rows]

    H = 262
    L, R, T, B = 28, W - 8, 40, 222
    ymin, ymax = -4, 8
    Y = lambda v: B - (B - T) * (v - ymin) / (ymax - ymin)
    n = len(rows)
    gw = (R - L) / n
    bw = 17

    o = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid meet" role="img" aria-labelledby="gr-t gr-d" class="chart-svg">',
         '<title id="gr-t">Real growth of the economy and of output per person, 2021 to 2026</title>',
         '<desc id="gr-d">Paired columns per year. The economy grew 0.7, 6.8, 6.8, 6.3 and 3.6 percent from 2021 to 2025, '
         'and is projected at 4.4 in 2026. Per person, after population growth of about 3 percent a year: '
         + ", ".join(fmt(v) for v in pp) + ".</desc>"]
    for v in (-2, 0, 2, 4, 6, 8):
        o.append(f'<line class="grid{" base" if v == 0 else ""}" x1="{L}" x2="{R}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/>')
        o.append(f'<text class="tick" x="{L - 6}" y="{Y(v) + 4:.1f}" text-anchor="end">{fmt(v).replace(".0", "")}</text>')
    o.append(f'<text class="tick" x="{L - 6}" y="{T - 12}" text-anchor="end">%</text>')

    y0 = Y(0)
    for i in range(n):
        cx = L + gw * i + gw / 2
        for k, (v, cls) in enumerate(((g[i], "s1"), (pp[i], "s2"))):
            x = cx - bw - 1 if k == 0 else cx + 1  # 2px surface gap between the pair
            d = rounded_bar(x, y0, Y(v), bw)
            extra = " proj" if proj[i] else ""
            who = "economy" if k == 0 else "per person"
            o.append(f'<path class="bar {cls}{extra}" d="{d}"><title>{years[i]} · {who} {fmt(v)}%'
                     f'{" (projected)" if proj[i] else ""}</title></path>')
            ty = Y(v) - 5 if v >= 0 else Y(v) + 13
            o.append(f'<text class="val sm" x="{x + bw / 2:.1f}" y="{ty:.1f}" text-anchor="middle">{fmt(v)}</text>')
        o.append(f'<text class="tick" x="{cx:.1f}" y="{B + 17}" text-anchor="middle">{years[i]}</text>')
        if proj[i]:
            o.append(f'<text class="note" x="{cx:.1f}" y="{B + 31}" text-anchor="middle">projected</text>')

    o.append(f'<rect class="sw s1" x="{L}" y="7" width="12" height="12" rx="2"/><text class="leg" x="{L + 18}" y="18">the economy</text>')
    o.append(f'<rect class="sw s2" x="{L + 122}" y="7" width="12" height="12" rx="2"/><text class="leg" x="{L + 140}" y="18">per person</text>')
    o.append("</svg>")

    cap = ("real growth, % per year · IMF (economy) · per person: divided by population growth "
           "of about 3% a year, World Bank")
    wrap("\n".join(o), cap, "growth")
    return g, p, pp


# ---------------------------------------------------------------- the furnace
def furnace():
    """One quarter of hyperscaler compute spending against a year of Mauritania's
    largest numbers. Linear scale on purpose: the slivers are the finding."""
    rows = [  # label, value in USD bn, what the hover says
        ("four companies, one quarter", 208.7, "Microsoft, Alphabet, Amazon, Meta · capital spending, Q3 2026"),
        ("your economy, a year", 11.68, "Mauritania · GDP 2025"),
        ("your state budget, a year", 3.51, "Mauritania · revised budget 2026"),
        ("your gas, first year", 0.237, "Mauritania · LNG exports 2025"),
        ("your remittances, a year", 0.0945, "Mauritania · recorded remittances received 2024"),
    ]
    L, R = 0, W - 2
    top, step, bh = 6, 50, 16
    H = top + step * len(rows) + 4
    sx = lambda v: (R - L) * v / rows[0][1]

    def money(v):
        return f"${v:,.1f} bn" if v >= 1 else f"${v:.2f} bn"

    o = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid meet" role="img" aria-labelledby="fu-t fu-d" class="chart-svg">',
         '<title id="fu-t">One quarter of compute spending by four companies, against a year of Mauritania</title>',
         '<desc id="fu-d">Horizontal bars on a linear scale, in billions of US dollars: four companies spent 208.7 on computing in the third quarter of 2026; '
         "Mauritania's economy was 11.68 in 2025, its state budget 3.51 in 2026, its first year of gas exports 0.237, "
         'and recorded remittances 0.0945 in 2024. The last two bars are narrower than one pixel.</desc>']
    for i, (lab, v, hover) in enumerate(rows):
        y = top + step * i
        o.append(f'<text class="leg" x="{L}" y="{y + 10}">{lab}</text>')
        o.append(f'<text class="val" x="{R}" y="{y + 10}" text-anchor="end">{money(v)}</text>')
        by = y + 18
        w = sx(v)
        if w >= 8:
            d = f"M{L},{by}H{L + w - 4:.1f}Q{L + w:.1f},{by} {L + w:.1f},{by + 4}V{by + bh - 4}Q{L + w:.1f},{by + bh} {L + w - 4:.1f},{by + bh}H{L}Z"
        else:
            w = max(w, 1)  # under one pixel: drawn at one, said in the caption
            d = f"M{L},{by}H{L + w:.2f}V{by + bh}H{L}Z"
        o.append(f'<path class="bar s1" d="{d}"/>')
        if i == 0:
            o.append(f'<text class="note on" x="{L + 8}" y="{by + 12}">your whole economy every 5 days</text>')
        o.append(f'<rect class="hit" x="{L}" y="{y - 2}" width="{R - L}" height="{step - 4}"><title>{hover} · {money(v)}</title></rect>')
    o.append("</svg>")
    cap = ("US dollars, linear scale · bars narrower than one pixel are drawn at one · "
           "computing: Microsoft, Alphabet, Amazon and Meta, Q3 2026 · Mauritania: GDP 2025, budget 2026, "
           "LNG exports 2025, recorded remittances 2024")
    wrap("\n".join(o), cap, "furnace")


# ---------------------------------------------------------------- 322
def grid322():
    """Nvidia on 17 Nov 2026 as 322 Mauritanian economies; yours drawn once, apart."""
    cols, n, cell, sq = 23, 322, 13, 11
    rows_ = -(-n // cols)
    gx = (W - cols * cell + 2) / 2
    gy = 58
    H = gy + rows_ * cell + 2
    o = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid meet" role="img" aria-labelledby="gd-t gd-d" class="chart-svg">',
         '<title id="gd-t">One chip designer, counted in Mauritanias</title>',
         '<desc id="gd-d">A single amber square stands for the economy of Mauritania in 2025, 11.68 billion dollars. '
         'Below it, 322 squares of the same size make up the market value of Nvidia on 17 November 2026, 3.76 trillion dollars.</desc>']
    o.append(f'<rect class="u s2" x="{gx}" y="4" width="{sq}" height="{sq}" rx="2"><title>Mauritania · GDP 2025 · $11.68 bn</title></rect>')
    o.append(f'<text class="leg" x="{gx + 18}" y="14">yours · the economy, 2025</text>')
    o.append(f'<text class="leg" x="{gx}" y="44">one chip designer · 322 of yours</text>')
    o.append('<g><title>Nvidia · market value, 17 November 2026 · $3.76 tn · 322 times the economy of Mauritania</title>')
    for k in range(n):
        r, c = divmod(k, cols)
        o.append(f'<rect class="u s1" x="{gx + c * cell:.1f}" y="{gy + r * cell}" width="{sq}" height="{sq}" rx="2"/>')
    o.append("</g></svg>")
    cap = "each square: Mauritania's GDP in 2025, $11.68 bn · Nvidia's market value on 17 November 2026, $3.76 tn"
    wrap("\n".join(o), cap, "grid322")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    inflation()
    furnace()
    grid322()
    g, p, pp = growth()
    econ = per = 1.0
    for a, b, pr in zip(g, p, open(ROOT / "data" / "growth_annual.csv").read().splitlines()[1:]):
        if pr.split(",")[3] == "1":
            continue
        econ *= 1 + a / 100
        per *= (1 + a / 100) / (1 + b / 100)
    print(f"2021-2025 cumulative: economy +{(econ - 1) * 100:.1f}%, per person +{(per - 1) * 100:.1f}%")
    print("per person by year:", [round(v, 1) for v in pp])
