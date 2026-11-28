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

LANG = "en"  # set per pass in __main__; "en" writes _name.md, others _name.<lang>.md
MONTHS_L = {
    "en": MONTHS,
    "fr": "janv. févr. mars avr. mai juin juil. août sept. oct. nov. déc.".split(),
    "ar": "يناير فبراير مارس أبريل مايو يونيو يوليو أغشت سبتمبر أكتوبر نوفمبر دجمبر".split(),
}
S = {  # every word the charts say, per language
    "en": dict(
        inf_title="Annual inflation in Mauritania, February 2021 to October 2026",
        inf_desc="Two lines: all prices and food. Both peak in October 2022 (12.7 and 20.0 percent), fall below 1 percent in early 2025, and climb again through 2026 to 10.3 and 9.6 percent in October.",
        fuel="fuel +10%", food="food", allp="all prices",
        inf_cap="annual inflation, %, each month against the same month a year earlier · ANSADE · dotted: months we could not find · the food line breaks where two series do not join",
        gr_title="Real growth of the economy and of output per person, 2021 to 2026",
        gr_desc="Paired columns per year: the economy, and output per person after population growth of about 3 percent a year.",
        economy="the economy", per="per person", projected="projected",
        gr_cap="real growth, % per year · IMF (economy) · per person: divided by population growth of about 3% a year, World Bank",
        fu_rows=["four companies, one quarter", "your economy, a year", "your state budget, a year", "your gas, first year", "your remittances, a year"],
        fu_hover=["Microsoft, Alphabet, Amazon, Meta · capital spending, Q3 2026", "Mauritania · GDP 2025", "Mauritania · revised budget 2026", "Mauritania · LNG exports 2025", "Mauritania · recorded remittances received 2024"],
        fu_note="your whole economy every 5 days",
        fu_title="One quarter of compute spending by four companies, against a year of Mauritania",
        fu_desc="Horizontal bars, linear scale, billions of US dollars: 208.7 spent on computing by four companies in Q3 2026; Mauritania's economy 11.68 (2025), state budget 3.51 (2026), first year of gas exports 0.237, recorded remittances 0.0945 (2024).",
        fu_cap="US dollars, linear scale · bars narrower than one pixel are drawn at one · computing: Microsoft, Alphabet, Amazon and Meta, Q3 2026 · Mauritania: GDP 2025, budget 2026, LNG exports 2025, recorded remittances 2024",
        bn="bn",
        gd_yours="yours · the economy, 2025", gd_theirs="one chip designer · 322 of yours",
        gd_title="One chip designer, counted in Mauritanias",
        gd_desc="One amber square is the economy of Mauritania in 2025, 11.68 billion dollars; 322 squares of the same size make up Nvidia's market value on 17 November 2026, 3.76 trillion dollars.",
        gd_hover="Nvidia · market value, 17 November 2026 · $3.76 tn · 322 times the economy of Mauritania",
        gd_cap="each square: Mauritania's GDP in 2025, $11.68 bn · Nvidia's market value on 17 November 2026, $3.76 tn",
    ),
    "fr": dict(
        inf_title="Inflation annuelle en Mauritanie, de février 2021 à octobre 2026",
        inf_desc="Deux courbes : l'ensemble des prix et l'alimentation. Toutes deux culminent en octobre 2022 (12,7 et 20,0 %), passent sous 1 % début 2025, puis remontent en 2026 jusqu'à 10,3 et 9,6 % en octobre.",
        fuel="carburant +10 %", food="alimentation", allp="tous les prix",
        inf_cap="inflation annuelle, %, chaque mois comparé au même mois de l'année précédente · ANSADE · pointillés : mois introuvables · la courbe alimentaire se rompt là où deux séries ne se raccordent pas",
        gr_title="Croissance réelle de l'économie et de la production par habitant, 2021-2026",
        gr_desc="Colonnes appariées par année : l'économie, et la production par habitant après une croissance démographique d'environ 3 % par an.",
        economy="l'économie", per="par habitant", projected="prévision",
        gr_cap="croissance réelle, % par an · FMI (économie) · par habitant : rapportée à une croissance démographique d'environ 3 % par an, Banque mondiale",
        fu_rows=["quatre entreprises, un trimestre", "votre économie, un an", "votre budget de l'État, un an", "votre gaz, première année", "vos transferts, un an"],
        fu_hover=["Microsoft, Alphabet, Amazon, Meta · investissements, T3 2026", "Mauritanie · PIB 2025", "Mauritanie · budget rectifié 2026", "Mauritanie · exportations de GNL 2025", "Mauritanie · transferts de fonds enregistrés 2024"],
        fu_note="toute votre économie en 5 jours",
        fu_title="Un trimestre de dépenses de calcul de quatre entreprises, face à une année de Mauritanie",
        fu_desc="Barres horizontales, échelle linéaire, milliards de dollars : 208,7 dépensés en calcul par quatre entreprises au T3 2026 ; économie mauritanienne 11,68 (2025), budget de l'État 3,51 (2026), première année d'exportations de gaz 0,237, transferts enregistrés 0,0945 (2024).",
        fu_cap="dollars américains, échelle linéaire · les barres de moins d'un pixel sont tracées à un pixel · calcul : Microsoft, Alphabet, Amazon et Meta, T3 2026 · Mauritanie : PIB 2025, budget 2026, exportations de GNL 2025, transferts enregistrés 2024",
        bn="Md",
        gd_yours="la vôtre · l'économie, 2025", gd_theirs="un concepteur de puces · 322 des vôtres",
        gd_title="Un concepteur de puces, compté en Mauritanies",
        gd_desc="Un carré ambre représente l'économie mauritanienne en 2025, 11,68 milliards de dollars ; 322 carrés identiques forment la valeur boursière de Nvidia le 17 novembre 2026, 3 760 milliards de dollars.",
        gd_hover="Nvidia · valeur boursière, 17 novembre 2026 · 3 760 Md$ · 322 fois l'économie de la Mauritanie",
        gd_cap="chaque carré : le PIB de la Mauritanie en 2025, 11,68 Md$ · valeur boursière de Nvidia le 17 novembre 2026, 3 760 Md$",
    ),
    "ar": dict(
        inf_title="التضخم السنوي في موريتانيا من فبراير 2021 إلى أكتوبر 2026",
        inf_desc="خطان: الأسعار كلها والغذاء. بلغ كلاهما ذروته في أكتوبر 2022 (12.7 و20.0 بالمئة)، ثم نزل دون 1 بالمئة مطلع 2025، ثم صعد في 2026 حتى 10.3 و9.6 بالمئة في أكتوبر.",
        fuel="الوقود ‎+10%", food="الغذاء", allp="الأسعار كلها",
        inf_cap="التضخم السنوي بالمئة، كل شهر مقارنةً بالشهر نفسه من العام السابق · الوكالة الوطنية للإحصاء (ANSADE) · المتقطّع: أشهر لم نعثر على أرقامها · ينقطع خط الغذاء حيث لا تتصل سلسلتان",
        gr_title="النمو الحقيقي للاقتصاد ولنصيب الفرد من الإنتاج، 2021 إلى 2026",
        gr_desc="عمودان لكل سنة: الاقتصاد، ونصيب الفرد بعد احتساب نمو السكان بنحو 3 بالمئة سنويًا.",
        economy="الاقتصاد", per="نصيب الفرد", projected="تقدير",
        gr_cap="النمو الحقيقي بالمئة سنويًا · صندوق النقد الدولي (الاقتصاد) · نصيب الفرد: بعد قسمة النمو على نمو السكان بنحو 3% سنويًا، البنك الدولي",
        fu_rows=["أربع شركات، ربع سنة", "اقتصادكم، سنة كاملة", "ميزانية دولتكم، سنة", "غازكم، سنته الأولى", "تحويلات مغتربيكم، سنة"],
        fu_hover=["مايكروسوفت وألفابت وأمازون وميتا · الإنفاق الرأسمالي، الربع الثالث 2026", "موريتانيا · الناتج المحلي 2025", "موريتانيا · الميزانية المعدّلة 2026", "موريتانيا · صادرات الغاز المسال 2025", "موريتانيا · التحويلات المسجّلة 2024"],
        fu_note="اقتصادكم كله كل 5 أيام",
        fu_title="ربع سنة من إنفاق أربع شركات على الحوسبة، مقابل سنة من موريتانيا",
        fu_desc="أشرطة أفقية بمقياس خطي، بمليارات الدولارات: 208.7 أنفقتها أربع شركات على الحوسبة في الربع الثالث 2026؛ اقتصاد موريتانيا 11.68 (2025)، ميزانية الدولة 3.51 (2026)، السنة الأولى من صادرات الغاز 0.237، التحويلات المسجّلة 0.0945 (2024).",
        fu_cap="بالدولار الأمريكي، مقياس خطي · الأشرطة الأدقّ من بكسل واحد رُسمت ببكسل واحد · الحوسبة: مايكروسوفت وألفابت وأمازون وميتا، الربع الثالث 2026 · موريتانيا: الناتج 2025، الميزانية 2026، صادرات الغاز المسال 2025، التحويلات المسجّلة 2024",
        bn="مليار",
        gd_yours="اقتصادكم · 2025", gd_theirs="شركة واحدة تصمّم الرقائق · 322 مثلًا لاقتصادكم",
        gd_title="شركة واحدة تصمّم الرقائق، محسوبةً بعدد الموريتانيات",
        gd_desc="مربع كهرماني واحد هو اقتصاد موريتانيا في 2025، 11.68 مليار دولار؛ و322 مربعًا مثله هي القيمة السوقية لإنفيديا في 17 نوفمبر 2026، 3.76 تريليون دولار.",
        gd_hover="إنفيديا · القيمة السوقية في 17 نوفمبر 2026 · 3.76 تريليون دولار · 322 ضعف اقتصاد موريتانيا",
        gd_cap="كل مربع: الناتج المحلي لموريتانيا في 2025، 11.68 مليار دولار · القيمة السوقية لإنفيديا في 17 نوفمبر 2026، 3.76 تريليون دولار",
    ),
}
L_ = lambda k: S[LANG][k]
RTL = lambda: LANG == "ar"


def num(s):
    return None if s in ("", None) else float(s)


def fmt(v):
    s = f"{v:.1f}".replace("-", "−")
    return s.replace(".", ",") if LANG == "fr" else s


def label_month(m):
    y, mo = m.split("-")
    return f"{MONTHS_L[LANG][int(mo) - 1]} {y}"


def wrap(svg, caption, name):
    body = f"""```{{=html}}
<figure class="chart" id="{name}">
{svg}
<figcaption>{caption}</figcaption>
</figure>
```
"""
    suffix = "" if LANG == "en" else f".{LANG}"
    (OUT / f"_{name}{suffix}.md").write_text(body)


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
         f'<title id="inf-t">{L_("inf_title")}</title>',
         f'<desc id="inf-d">{L_("inf_desc")}</desc>']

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
    o.append(f'<text class="note" x="{X(ia) - 4:.1f}" y="{T + 12}" text-anchor="end">{L_("fuel")}</text>')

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
    o.append(f'<text class="val" x="{X(ip) + 8:.1f}" y="{Y(s_food[ip]) + 4:.1f}">{fmt(s_food[ip])} {L_("food")}</text>')
    o.append(f'<text class="val" x="{X(ip) + 8:.1f}" y="{Y(s_all[ip]) + 4:.1f}">{fmt(s_all[ip])} {L_("allp")}</text>')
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
    o.append(f'<path class="line s1" d="M{L},{14}h16"/><text class="leg" x="{L + 22}" y="18">{L_("allp")}</text>')
    o.append(f'<path class="line s2" d="M{L + 112},{14}h16"/><text class="leg" x="{L + 134}" y="18">{L_("food")}</text>')

    # hover layer: one band per month, native tooltip
    bw = (R - L) / (n - 1)
    for i, m in enumerate(months):
        a = "—" if s_all[i] is None else fmt(s_all[i])
        f = "—" if s_food[i] is None else fmt(s_food[i])
        o.append(f'<rect class="hit" x="{X(i) - bw / 2:.1f}" y="{T}" width="{bw:.1f}" height="{B - T}">'
                 f'<title>{label_month(m)} · {L_("allp")} {a}% · {L_("food")} {f}%</title></rect>')
    o.append("</svg>")

    wrap("\n".join(o), L_("inf_cap"), "inflation")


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
         f'<title id="gr-t">{L_("gr_title")}</title>',
         f'<desc id="gr-d">{L_("gr_desc")} ' + " / ".join(fmt(v) for v in g) + " · " + " / ".join(fmt(v) for v in pp) + "</desc>"]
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
            who = L_("economy") if k == 0 else L_("per")
            o.append(f'<path class="bar {cls}{extra}" d="{d}"><title>{years[i]} · {who} {fmt(v)}%'
                     f'{" (" + L_("projected") + ")" if proj[i] else ""}</title></path>')
            ty = Y(v) - 5 if v >= 0 else Y(v) + 13
            o.append(f'<text class="val sm" x="{x + bw / 2:.1f}" y="{ty:.1f}" text-anchor="middle">{fmt(v)}</text>')
        o.append(f'<text class="tick" x="{cx:.1f}" y="{B + 17}" text-anchor="middle">{years[i]}</text>')
        if proj[i]:
            o.append(f'<text class="note" x="{cx:.1f}" y="{B + 31}" text-anchor="middle">{L_("projected")}</text>')

    o.append(f'<rect class="sw s1" x="{L}" y="7" width="12" height="12" rx="2"/><text class="leg" x="{L + 18}" y="18">{L_("economy")}</text>')
    o.append(f'<rect class="sw s2" x="{L + 122}" y="7" width="12" height="12" rx="2"/><text class="leg" x="{L + 140}" y="18">{L_("per")}</text>')
    o.append("</svg>")

    wrap("\n".join(o), L_("gr_cap"), "growth")
    return g, p, pp


# ---------------------------------------------------------------- the furnace
def money(v):
    if LANG == "fr":
        return (f"{v:.1f}" if v >= 1 else f"{v:.2f}").replace(".", ",") + " Md$"
    if LANG == "ar":
        return (f"{v:.1f}" if v >= 1 else f"{v:.2f}") + " مليار دولار"
    return f"${v:,.1f} bn" if v >= 1 else f"${v:.2f} bn"


def furnace():
    """One quarter of hyperscaler compute spending against a year of Mauritania's
    largest numbers. Linear scale on purpose: the slivers are the finding.
    Arabic mirrors: labels on the right, bars grow leftward."""
    vals = [208.7, 11.68, 3.51, 0.237, 0.0945]
    labs, hov = L_("fu_rows"), L_("fu_hover")
    rtl = RTL()
    L, R = 0, W - 2
    top, step, bh = 6, 50, 16
    H = top + step * len(vals) + 4
    sx = lambda v: (R - L) * v / vals[0]
    o = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid meet" role="img" aria-labelledby="fu-t fu-d" class="chart-svg">',
         f'<title id="fu-t">{L_("fu_title")}</title>',
         f'<desc id="fu-d">{L_("fu_desc")}</desc>']
    for i, v in enumerate(vals):
        y = top + step * i
        if rtl:
            o.append(f'<text class="leg" x="{R}" y="{y + 10}" text-anchor="end">{labs[i]}</text>')
            o.append(f'<text class="val" x="{L}" y="{y + 10}" direction="ltr">{money(v)}</text>')
        else:
            o.append(f'<text class="leg" x="{L}" y="{y + 10}">{labs[i]}</text>')
            o.append(f'<text class="val" x="{R}" y="{y + 10}" text-anchor="end">{money(v)}</text>')
        by = y + 18
        w = sx(v)
        if w >= 8:
            if rtl:
                x0 = R - w
                d = (f"M{R},{by}H{x0 + 4:.1f}Q{x0:.1f},{by} {x0:.1f},{by + 4}V{by + bh - 4}"
                     f"Q{x0:.1f},{by + bh} {x0 + 4:.1f},{by + bh}H{R}Z")
            else:
                d = (f"M{L},{by}H{L + w - 4:.1f}Q{L + w:.1f},{by} {L + w:.1f},{by + 4}V{by + bh - 4}"
                     f"Q{L + w:.1f},{by + bh} {L + w - 4:.1f},{by + bh}H{L}Z")
        else:
            w = max(w, 1)  # under one pixel: drawn at one, said in the caption
            d = f"M{R - w:.2f},{by}H{R}V{by + bh}H{R - w:.2f}Z" if rtl else f"M{L},{by}H{L + w:.2f}V{by + bh}H{L}Z"
        o.append(f'<path class="bar s1" d="{d}"/>')
        if i == 0:
            if rtl:
                o.append(f'<text class="note on" x="{R - 8}" y="{by + 12}" text-anchor="end">{L_("fu_note")}</text>')
            else:
                o.append(f'<text class="note on" x="{L + 8}" y="{by + 12}">{L_("fu_note")}</text>')
        o.append(f'<rect class="hit" x="{L}" y="{y - 2}" width="{R - L}" height="{step - 4}"><title>{hov[i]} · {money(v)}</title></rect>')
    o.append("</svg>")
    wrap("\n".join(o), L_("fu_cap"), "furnace")


# ---------------------------------------------------------------- 322
def grid322():
    """Nvidia on 17 Nov 2026 as 322 Mauritanian economies; yours drawn once, apart."""
    cols, n, cell, sq = 23, 322, 13, 11
    rows_ = -(-n // cols)
    gx = (W - cols * cell + 2) / 2
    gy = 58
    H = gy + rows_ * cell + 2
    rtl = RTL()
    o = [f'<svg viewBox="0 0 {W} {H}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid meet" role="img" aria-labelledby="gd-t gd-d" class="chart-svg">',
         f'<title id="gd-t">{L_("gd_title")}</title>',
         f'<desc id="gd-d">{L_("gd_desc")}</desc>']
    if rtl:
        xr = W - gx
        o.append(f'<rect class="u s2" x="{xr - sq:.1f}" y="4" width="{sq}" height="{sq}" rx="2"><title>{L_("gd_yours")}</title></rect>')
        o.append(f'<text class="leg" x="{xr - sq - 7:.1f}" y="14" text-anchor="end">{L_("gd_yours")}</text>')
        o.append(f'<text class="leg" x="{xr:.1f}" y="44" text-anchor="end">{L_("gd_theirs")}</text>')
    else:
        o.append(f'<rect class="u s2" x="{gx}" y="4" width="{sq}" height="{sq}" rx="2"><title>{L_("gd_yours")}</title></rect>')
        o.append(f'<text class="leg" x="{gx + 18}" y="14">{L_("gd_yours")}</text>')
        o.append(f'<text class="leg" x="{gx}" y="44">{L_("gd_theirs")}</text>')
    o.append(f'<g><title>{L_("gd_hover")}</title>')
    for k in range(n):
        r, c = divmod(k, cols)
        o.append(f'<rect class="u s1" x="{gx + c * cell:.1f}" y="{gy + r * cell}" width="{sq}" height="{sq}" rx="2"/>')
    o.append("</g></svg>")
    wrap("\n".join(o), L_("gd_cap"), "grid322")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for LANG in ("fr", "ar", "en"):  # en last so the summary below prints its numbers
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
