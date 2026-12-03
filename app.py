"""Tableau de bord : comment vont les pays du monde ? Économie, santé, éducation, égalité, environnement (1991-2021).

Lancer :  panel serve app.py --show
(Exécuter d'abord `python prepare_data.py` pour créer data/clean/.)

6 sections, chacune avec ses propres variables et ses propres filtres (filtres locaux) :
  1 Chômage vs inflation   2 Revenu et croissance   3 Santé   4 Développement humain et éducation
  5 Égalité et genre       6 Environnement et profils de pays
Les filtres de la barre latérale (régions, groupes IDH, pays) s'appliquent à toutes les sections.
"""
import sys

import numpy as np
import pandas as pd
import panel as pn
import plotly.express as px
import plotly.graph_objects as go

pn.extension("plotly", "tabulator", sizing_mode="stretch_width")


# ================================================================ données
def read_data(name):
    """Fichier local avec `panel serve` ; dans le navigateur (GitHub Pages / Pyodide), le navigateur télécharge le texte."""
    if "pyodide" in sys.modules:
        from urllib.parse import urljoin
        import js
        from pyodide.http import open_url
        return pd.read_csv(open_url(urljoin(str(js.location.href), f"data/clean/{name}")))
    return pd.read_csv(f"data/clean/{name}")


PANEL = read_data("panel.csv")
PROFILES = read_data("countries.csv")
IMPORTANCE = read_data("feature_importance.csv")
NAMES = PANEL.drop_duplicates("iso3").set_index("iso3")["country"].sort_values()
FIRST, LAST = int(PANEL.year.min()), int(PANEL.year.max())
PERIODS = {"Toutes les années": (1991, 2021), "Années 1990": (1991, 2000), "Années 2000": (2001, 2010),
           "Années 2010": (2011, 2021)}
SHOCKS = {1997: "Crise asiatique", 2009: "Crise financière", 2020: "COVID-19"}
HYPER = 50  # hyperinflation masquée (ex. Venezuela 65 374 %)
HDI_ORDER = ["IDH très élevé", "IDH élevé", "IDH moyen", "IDH faible"]

# ================================================================ thème sombre
FONT = "Inter, system-ui, sans-serif"
BG, SURFACE, SURFACE2 = "#111110", "#1a1a19", "#232321"
BORDER, GRID = "#2c2c2a", "#262624"
TEXT, TEXT2, TEXT3 = "#f0efec", "#c3c2b7", "#8d8c85"
BLUE, ORANGE, AQUA, YELLOW, RED, GRAY = "#3987e5", "#d95926", "#199e70", "#c98500", "#e66767", "#7d7c76"
PINK, VIOLET, GREEN, SAND = "#d55181", "#9085e9", "#2f9e44", "#cfc8a8"
ACCENT = BLUE
PALETTE = [BLUE, ORANGE, AQUA, YELLOW, PINK, VIOLET, SAND, RED]
REGION_COLORS = dict(zip(sorted(PANEL.region.unique()), PALETTE))
HDI_COLORS = dict(zip(HDI_ORDER, [BLUE, AQUA, YELLOW, ORANGE]))
DIVERGING = [[0, BLUE], [0.5, "#383835"], [1, RED]]
SECTION_COLORS = [BLUE, ORANGE, RED, AQUA, PINK, GREEN]

STATUS = {"good": ("#0ca30c", "✓"), "warn": ("#fab219", "!"), "bad": ("#e5484d", "⚠"), "neutral": (TEXT3, "")}


def level(v, good, bad, higher_is_better=True):
    """Couleur d'état : vert / jaune / rouge, selon deux seuils."""
    if v is None or pd.isna(v):
        return "neutral"
    if higher_is_better:
        return "good" if v >= good else ("bad" if v < bad else "warn")
    return "good" if v <= good else ("bad" if v > bad else "warn")


# ================================================================ filtres globaux (barre latérale)
g_region = pn.widgets.MultiChoice(name="Régions", options=sorted(PANEL.region.unique()), placeholder="Toutes")
g_group = pn.widgets.MultiChoice(name="Groupes IDH", options=HDI_ORDER, placeholder="Tous")
g_country = pn.widgets.MultiChoice(name="Pays", options={n: i for i, n in NAMES.items()}, placeholder="Tous",
                                   max_items=10)
reset = pn.widgets.Button(name="Réinitialiser", button_type="light", button_style="outline")
reset.on_click(lambda _: [setattr(w, "value", []) for w in (g_region, g_group, g_country)])


def filtered(regions, groups, countries):
    d = PANEL
    if regions:
        d = d[d.region.isin(regions)]
    if groups:
        d = d[d.hdi_group.isin(groups)]
    if countries:
        d = d[d.iso3.isin(countries)]
    return d


data = pn.bind(filtered, g_region, g_group, g_country)

# ================================================================ filtres locaux (un jeu par section)
TOGGLE = dict(button_type="primary", button_style="outline", sizing_mode="fixed")


def year_slider(value=LAST, start=FIRST):
    return pn.widgets.IntSlider(name="Année", start=start, end=LAST, value=value, width=260, sizing_mode="fixed")


# 1 Chômage vs inflation
s1_period = pn.widgets.RadioButtonGroup(options=list(PERIODS), value="Toutes les années", **TOGGLE)
s1_measure = pn.widgets.RadioButtonGroup(options={"Globale": "inflation", "Alimentaire": "food_inflation",
                                                  "Énergie": "energy_inflation"}, value="inflation", **TOGGLE)
s1_thr = pn.widgets.IntSlider(name="Zone de stagflation si inflation > (%)", start=5, end=30, value=10, width=260,
                              sizing_mode="fixed")
# 2 Revenu et croissance
s2_year = year_slider()
s2_start = pn.widgets.RadioButtonGroup(options={"Depuis 1991": 1991, "Depuis 2001": 2001, "Depuis 2011": 2011},
                                       value=1991, **TOGGLE)
s2_recession = pn.widgets.FloatSlider(name="Récession si croissance < (%)", start=-5, end=1, step=0.5, value=0,
                                      width=240, sizing_mode="fixed")
# 3 Santé
s3_sex = pn.widgets.RadioButtonGroup(options={"Ensemble": "life_exp", "Femmes": "life_exp_f", "Hommes": "life_exp_m"},
                                     value="life_exp", **TOGGLE)
s3_by = pn.widgets.RadioButtonGroup(options={"Par région": "region", "Par groupe IDH": "hdi_group"}, value="region",
                                    **TOGGLE)
s3_year = year_slider()
s3_mmr = pn.widgets.IntSlider(name="Alerte mortalité maternelle > (pour 100 000)", start=70, end=500, step=10,
                              value=140, width=280, sizing_mode="fixed")
# 4 Développement humain et éducation
S4_INDIC = {"IDH": "hdi", "Scolarité attendue (ans)": "school_expected", "Scolarité moyenne (ans)": "school_mean"}
s4_indic = pn.widgets.RadioButtonGroup(options=S4_INDIC, value="hdi", **TOGGLE)
s4_year = year_slider()
s4_errors = pn.widgets.Checkbox(name="Seulement les erreurs du modèle", value=False, width=240, sizing_mode="fixed",
                                margin=(12, 12))
# 5 Égalité et genre
s5_year = year_slider(2021, 1995)
s5_order = pn.widgets.RadioButtonGroup(options=["Plus grands écarts", "Plus petits écarts"], value="Plus grands écarts",
                                       **TOGGLE)
s5_n = pn.widgets.IntSlider(name="Nombre de pays", start=10, end=30, value=15, width=200, sizing_mode="fixed")
# 6 Environnement et profils
s6_k = pn.widgets.IntSlider(name="Nombre de profils (k)", start=2, end=6, value=4, width=220, sizing_mode="fixed")
s6_x = pn.widgets.RadioButtonGroup(options={"IDH": "hdi", "IDH planétaire": "phdi", "Empreinte matérielle": "material_fp"},
                                   value="hdi", **TOGGLE)
s6_target = pn.widgets.FloatSlider(name="Objectif CO₂ (t/hab.)", start=1, end=5, step=0.5, value=2, width=220,
                                   sizing_mode="fixed")


# ================================================================ HTML : encadrés, KPI
CSS = f"""
:host {{ color:{TEXT}; font-family:{FONT} }}
.grid {{ display:grid; grid-template-columns:repeat(auto-fit, minmax(170px, 1fr)); gap:12px }}
.kpi {{ background:{SURFACE}; border:1px solid {BORDER}; border-radius:12px; padding:12px 14px 10px; position:relative }}
.kpi::before {{ content:""; position:absolute; left:0; top:12px; bottom:12px; width:3px; border-radius:3px; background:var(--s) }}
.kpi .t {{ font-size:10.5px; color:{TEXT3}; text-transform:uppercase; letter-spacing:.07em; font-weight:600 }}
.kpi .v {{ font-size:24px; font-weight:700; color:var(--c); letter-spacing:-.02em; line-height:1.25; margin-top:2px }}
.kpi .x {{ font-size:12px; color:{TEXT2}; margin-top:2px }}
.ans {{ background:color-mix(in srgb, {ACCENT} 10%, transparent); border-left:4px solid {ACCENT}; padding:10px 16px;
        border-radius:8px }}
.ans .q {{ font-size:12px; text-transform:uppercase; letter-spacing:.06em; color:{TEXT3}; font-weight:600 }}
.ans .a {{ font-size:17px; color:{TEXT}; font-weight:600; margin-top:3px }}
.ans .n {{ font-size:13px; color:{TEXT3}; margin-top:3px }}
.hero h1 {{ font-size:22px; font-weight:700; margin:0; color:{TEXT} }}
.hero p {{ margin:4px 0 0; color:{TEXT3}; font-size:13px }}
.lbl {{ font-size:11px; color:{TEXT3}; text-transform:uppercase; letter-spacing:.08em; font-weight:600; margin:6px 0 0 }}
.sub {{ color:{TEXT3}; font-size:13px }}
.legend div {{ margin:5px 0; font-size:12.5px; color:{TEXT2} }}
table.p {{ border-collapse:collapse; width:100%; font-size:13px; color:{TEXT2} }}
table.p td, table.p th {{ padding:8px 8px; border-bottom:1px solid {BORDER}; text-align:right }}
table.p th {{ color:{TEXT3}; font-weight:600; font-size:11px; text-transform:uppercase; letter-spacing:.06em }}
table.p td:first-child, table.p th:first-child {{ text-align:left; color:{TEXT}; white-space:nowrap }}
.chip {{ display:inline-block; width:9px; height:9px; border-radius:50%; margin-right:8px }}
"""


def html(obj, **kw):
    return pn.pane.HTML(obj, stylesheets=[CSS], **kw)


def answer(question, text, note=""):
    note = f'<div class="n">{note}</div>' if note else ""
    return f'<div class="ans"><div class="q">{question}</div><div class="a">{text}</div>{note}</div>'


def fmt(v, f="{:.1f}", unit=""):
    return "–" if v is None or pd.isna(v) else (f.format(v) + unit).replace(".", ",")


def kpi(section, title, value, lvl, context):
    return (f'<div class="kpi" style="--s:{SECTION_COLORS[section - 1]};--c:{STATUS[lvl][0]}">'
            f'<div class="t">{section} · {title}</div><div class="v">{STATUS[lvl][1]} {value}</div>'
            f'<div class="x">{context}</div></div>')


def kpis_html(d):
    """Un indicateur clé par section (année la plus récente, médiane des pays filtrés)."""
    if d.empty:
        return answer("Aucun pays", "Aucun pays ne correspond aux filtres.")
    y = d[d.year == LAST]
    u, i = y.unemployment.median(), y.inflation.median()
    g = y.gni_growth.median()
    le = y.life_exp.median()
    h = y.hdi.median()
    p = y.parl_f.median()
    c = y.co2_pc.median()
    return '<div class="grid">' + "".join([
        kpi(1, f"Chômage · inflation {LAST}", f"{fmt(u)} % · {fmt(i)} %",
            "bad" if u >= 10 or i > 10 else ("good" if u < 5 and 0 <= i <= 3 else "warn"), "médianes des pays"),
        kpi(2, f"Croissance RNB/hab. {LAST}", fmt(g, "{:+.1f}", " %"), level(g, 2, 0), "médiane, après la COVID-19"),
        kpi(3, f"Espérance de vie {LAST}", fmt(le, unit=" ans"), level(le, 75, 65), "médiane des pays"),
        kpi(4, f"IDH {LAST}", fmt(h, "{:.3f}"), level(h, 0.8, 0.55), "0 à 1 · ≥ 0,800 = très élevé"),
        kpi(5, f"Femmes au parlement {LAST}", fmt(p, unit=" %"), level(p, 40, 20), "objectif de parité : 50 %"),
        kpi(6, f"CO₂ par habitant {LAST}", fmt(c, unit=" t"), level(c, 2, 6, higher_is_better=False),
            "médiane · repère ≈ 2 t"),
    ]) + "</div>"


def legend_html():
    rows = [("good", "situation saine"), ("warn", "à surveiller"), ("bad", "préoccupante")]
    items = "".join(f'<div><b style="color:{STATUS[k][0]}">{STATUS[k][1]}</b>&nbsp; {t}</div>' for k, t in rows)
    return f'<div class="legend">{items}<div><b style="color:{BLUE}">●</b>&nbsp; bleu = r négatif (sens inverse)</div></div>'


# ================================================================ figures : style commun
def style(fig, title, height=420):
    fig.update_layout(
        template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=height,
        font=dict(family=FONT, size=12, color=TEXT2), margin=dict(l=12, r=12, t=48, b=12),
        title=dict(text=title, font=dict(size=14, color=TEXT), x=0.01, y=0.97),
        legend=dict(orientation="h", yanchor="top", y=-0.15, x=0, title_text="", font_color=TEXT2),
        hoverlabel=dict(bgcolor=SURFACE2, bordercolor=BORDER, font=dict(family=FONT, color=TEXT)),
    )
    fig.update_xaxes(gridcolor=GRID, zerolinecolor=BORDER, linecolor=BORDER)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor=BORDER, linecolor=BORDER)
    return fig


def empty(msg="Aucune donnée pour cette sélection"):
    return style(px.scatter().add_annotation(text=msg, showarrow=False, font=dict(size=14, color=TEXT3))
                 .update_xaxes(visible=False).update_yaxes(visible=False), "")


def choropleth(m, col, title, label, scale, rng=None, height=430, hover=None):
    fig = px.choropleth(m, locations="iso3", color=col, hover_name="country", color_continuous_scale=scale,
                        range_color=rng, labels={col: label}, hover_data=hover)
    fig.update_geos(bgcolor="rgba(0,0,0,0)", showframe=False, showcoastlines=False, landcolor="#2a2a28",
                    showland=True, projection_type="natural earth", lataxis_range=[-58, 85])
    fig.update_layout(coloraxis_colorbar=dict(title="", thickness=10, len=0.7))
    return style(fig, title, height).update_layout(margin=dict(l=0, r=0, t=48, b=0))


def r_of(g, x, y):
    g = g.dropna(subset=[x, y])
    return g[x].corr(g[y]) if len(g) >= 8 else np.nan


def r_words(r):
    a = abs(r)
    return "aucun lien" if a < 0.1 else "lien faible" if a < 0.3 else "lien modéré" if a < 0.5 else "lien fort"


def fit_line(x, y):
    ok = x.notna() & y.notna()
    if ok.sum() < 3:
        return None
    a, b = np.polyfit(x[ok], y[ok], 1)
    xs = np.linspace(x[ok].min(), x[ok].max(), 50)
    return xs, a * xs + b, a


# ================================================================ SECTION 1 · Chômage vs inflation
def s1_data(d, period, measure):
    a, b = PERIODS[period]
    d = d[(d.year >= a) & (d.year <= b)].copy()
    d["infl"] = d[measure].where(d[measure].abs() <= HYPER)  # hyperinflation masquée
    return d


def s1_answer(d):
    rs = d.groupby("iso3")[["unemployment", "infl"]].apply(lambda g: r_of(g, "unemployment", "infl")).dropna()
    if rs.empty:
        return answer("Chômage et inflation vont-ils ensemble ?", "Pas assez de données.")
    med = rs.median()
    return answer("Chômage et inflation vont-ils ensemble ? (courbe de Phillips)",
                  f"r médian par pays = {fmt(med, '{:+.2f}')} : {r_words(med)} · {(rs < 0).mean():.0%} des pays "
                  f"vont en sens inverse",
                  f"{len(rs)} pays avec ≥ 8 années complètes · hyperinflation (> {HYPER} %) masquée")


def s1_scatter(d, thr):
    d = d.dropna(subset=["unemployment", "infl"])
    if d.empty:
        return empty()
    d = d.assign(décennie=(d.year // 10 * 10).astype(str) + "s")
    fig = px.scatter(d, x="unemployment", y="infl", color="décennie", hover_name="country", hover_data=["year"],
                     color_discrete_sequence=[BLUE, ORANGE, AQUA, YELLOW], opacity=0.45,
                     labels={"unemployment": "Chômage (%)", "infl": "Inflation (%)"})
    fig.update_traces(marker_size=5)
    # Signal : zone de stagflation (inflation forte ET chômage ≥ 10 %)
    fig.add_shape(type="rect", x0=10, x1=d.unemployment.max() + 1, y0=thr, y1=HYPER, fillcolor=STATUS["bad"][0],
                  opacity=0.10, line_width=0)
    n = ((d.unemployment >= 10) & (d.infl > thr)).sum()
    fig.add_annotation(x=10.3, y=HYPER - 2, text=f"⚠ Stagflation : {n} pays-années", showarrow=False, xanchor="left",
                       font=dict(color=STATUS["bad"][0], size=12))
    fl = fit_line(d.unemployment, d.infl)
    if fl:
        fig.add_scatter(x=fl[0], y=fl[1], mode="lines", line=dict(color=TEXT, width=2, dash="dash"),
                        name=f"Tendance (pente {fl[2]:+.2f})")
    return style(fig, "Chaque point = un pays une année", 520)


def s1_hist(d):
    if d.empty:
        return empty()
    rs = d.groupby(["iso3", "country"])[["unemployment", "infl"]].apply(lambda g: r_of(g, "unemployment", "infl"))
    rs = rs.dropna().rename("r").reset_index()
    if rs.empty:
        return empty()
    rs["sens"] = np.where(rs.r < 0, "Sens inverse (r < 0)", "Même sens (r ≥ 0)")
    fig = px.histogram(rs, x="r", color="sens", nbins=24, color_discrete_map={"Sens inverse (r < 0)": BLUE,
                                                                             "Même sens (r ≥ 0)": RED},
                       labels={"r": "Corrélation r (chômage, inflation) par pays"})
    fig.add_vline(x=rs.r.median(), line_dash="dot", line_color=TEXT, annotation_text="médiane",
                  annotation_font_color=TEXT2)
    return style(fig, "Le lien diffère selon les pays", 250).update_layout(
        bargap=0.05, yaxis_title="Pays", legend=dict(y=1.02, yanchor="bottom", x=1, xanchor="right"))


def s1_map(d):
    if d.empty:
        return empty()
    rs = d.groupby(["iso3", "country"])[["unemployment", "infl"]].apply(lambda g: r_of(g, "unemployment", "infl"))
    rs = rs.dropna().rename("r").reset_index()
    if rs.empty:
        return empty()
    return choropleth(rs, "r", "Où le chômage et l'inflation vont-ils en sens inverse ? (r par pays)", "r",
                      DIVERGING, (-1, 1), 250)


# ================================================================ SECTION 2 · Revenu et croissance
def s2_answer(d, start):
    g = d[d.year >= start]
    first = g[g.year == start].set_index("iso3").gni_pc
    growth = g.groupby("iso3").gni_growth.mean()
    both = pd.concat([np.log10(first), growth], axis=1, keys=["l", "g"]).dropna()
    if len(both) < 8:
        return answer("Les pays pauvres rattrapent-ils les pays riches ?", "Pas assez de pays.")
    r = both.l.corr(both.g)
    verdict = "oui, ils croissent plus vite (convergence)" if r < -0.1 else (
        "non, les riches croissent plus vite (divergence)" if r > 0.1 else "pas de rattrapage net")
    return answer("Les pays pauvres rattrapent-ils les pays riches ? (convergence du revenu)",
                  f"{verdict} · r = {fmt(r, '{:+.2f}')}",
                  f"revenu de départ ({start}) vs croissance annuelle moyenne du RNB/hab. ensuite · {len(both)} pays")


def s2_map(d, year):
    m = d[d.year == year].dropna(subset=["gni_pc"])
    if m.empty:
        return empty()
    m = m.assign(log=np.log10(m.gni_pc))
    fig = choropleth(m, "log", f"Revenu national brut par habitant, {year} ($ PPA 2017)", "RNB/hab.",
                     [[0, "#1c2b44"], [1, BLUE]], (2.8, 5), 430, hover={"gni_pc": ":,.0f", "log": False})
    ticks = [1000, 3000, 10000, 30000, 100000]
    fig.update_layout(coloraxis_colorbar=dict(tickvals=np.log10(ticks), ticktext=[f"{t // 1000} k$" for t in ticks]))
    return fig


def s2_bars(d, thr):
    s = d.groupby("year").gni_growth.median().dropna()
    if s.empty:
        return empty()
    share = ((d.gni_growth < thr).groupby(d.year).mean() * 100).reindex(s.index)
    colors = [STATUS["bad"][0] if v < thr else (STATUS["warn"][0] if v < 2 else STATUS["good"][0]) for v in s]
    fig = go.Figure(go.Bar(x=s.index, y=s.values, marker_color=colors, name="Croissance médiane (%)",
                           hovertemplate="%{x} : %{y:.1f} %<extra></extra>"))
    fig.add_scatter(x=share.index, y=share.values, yaxis="y2", mode="lines+markers", line=dict(color=TEXT2, width=1.5),
                    marker_size=4, name="% de pays en récession")
    for y, lbl in SHOCKS.items():
        if y in s.index:
            fig.add_annotation(x=y, y=s.get(y), text=lbl, showarrow=True, arrowcolor=TEXT3, font_color=TEXT2, ay=-30)
    fig.update_layout(yaxis=dict(title="Croissance RNB/hab. (%)"),
                      yaxis2=dict(overlaying="y", side="right", title="% pays en récession", showgrid=False,
                                  range=[0, 100]))
    return style(fig, "Croissance annuelle médiane du revenu par habitant (rouge = récession)", 360)


def s2_convergence(d, start):
    g = d[d.year >= start]
    first = g[g.year == start].set_index("iso3")[["country", "region", "gni_pc"]]
    first["growth"] = g.groupby("iso3").gni_growth.mean()
    first = first.dropna()
    if first.empty:
        return empty()
    fig = px.scatter(first.reset_index(), x="gni_pc", y="growth", color="region", hover_name="country", log_x=True,
                     color_discrete_map=REGION_COLORS, labels={"gni_pc": f"RNB/hab. en {start} ($, échelle log)",
                                                              "growth": "Croissance annuelle moyenne (%)"})
    fl = fit_line(np.log10(first.gni_pc), first.growth)
    if fl:
        fig.add_scatter(x=10 ** fl[0], y=fl[1], mode="lines", line=dict(color=TEXT, dash="dash"), name="Tendance")
    fig.add_hline(y=0, line_color=STATUS["bad"][0], line_dash="dot")
    return style(fig, f"Convergence : revenu de départ vs croissance depuis {start}", 430).update_layout(
        legend=dict(orientation="v", y=1, yanchor="top", x=1.02, xanchor="left", font_size=11))


# ================================================================ SECTION 3 · Santé
def s3_answer(d, col, year, mmr_thr):
    a = d[d.year == FIRST][col].median()
    b = d[d.year == year][col].median()
    y = d[d.year == year]
    n_alert = (y.maternal_mort > mmr_thr).sum()
    return answer("Vit-on plus longtemps, et où la santé reste-t-elle préoccupante ?",
                  f"Espérance de vie médiane : {fmt(a)} ans en {FIRST} → {fmt(b)} ans en {year} "
                  f"({fmt(b - a, '{:+.1f}')} ans)",
                  f"⚠ {n_alert} pays au-dessus de {mmr_thr} décès maternels pour 100 000 naissances en {year}")


def s3_lines(d, col, by):
    s = d.groupby([by, "year"])[col].median().reset_index()
    if s.empty:
        return empty()
    fig = px.line(s, x="year", y=col, color=by, color_discrete_map=REGION_COLORS | HDI_COLORS,
                  category_orders={"hdi_group": HDI_ORDER}, labels={col: "Espérance de vie (ans)", "year": ""})
    fig.add_hrect(y0=75, y1=90, fillcolor=STATUS["good"][0], opacity=0.07, line_width=0)
    fig.add_hline(y=65, line_dash="dot", line_color=STATUS["bad"][0], annotation_text="65 ans",
                  annotation_font_color=STATUS["bad"][0])
    fig.add_vline(x=2020, line_dash="dot", line_color=TEXT3, annotation_text="COVID-19", annotation_font_color=TEXT3)
    return style(fig, "Espérance de vie médiane dans le temps", 430)


def s3_scatter(d, year, mmr_thr):
    y = d[d.year == year].dropna(subset=["maternal_mort", "adol_birth"])
    if y.empty:
        return empty()
    y = y.assign(alerte=np.where(y.maternal_mort > mmr_thr, "⚠ Au-dessus du seuil", "Sous le seuil"))
    fig = px.scatter(y, x="adol_birth", y="maternal_mort", color="alerte", size="population", size_max=40,
                     hover_name="country", log_y=True, hover_data={"life_exp": ":.1f", "population": ":.1f"},
                     color_discrete_map={"⚠ Au-dessus du seuil": STATUS["bad"][0], "Sous le seuil": BLUE},
                     labels={"adol_birth": "Naissances chez les 15–19 ans (pour 1 000)",
                             "maternal_mort": "Mortalité maternelle (pour 100 000, log)", "life_exp": "Esp. de vie",
                             "population": "Population (M)"})
    fig.add_hline(y=mmr_thr, line_dash="dash", line_color=STATUS["bad"][0])
    return style(fig, f"Santé des mères, {year} (taille = population)", 430)


def s3_gap(d, year):
    y = d[d.year == year].dropna(subset=["life_exp_f", "life_exp_m"])
    if y.empty:
        return empty()
    y = y.assign(gap=y.life_exp_f - y.life_exp_m).nlargest(12, "gap").sort_values("gap")
    fig = go.Figure()
    for col, color, name in [("life_exp_m", BLUE, "Hommes"), ("life_exp_f", PINK, "Femmes")]:
        fig.add_scatter(x=y[col], y=y.country, mode="markers", marker=dict(color=color, size=10), name=name)
    for _, r in y.iterrows():
        fig.add_shape(type="line", x0=r.life_exp_m, x1=r.life_exp_f, y0=r.country, y1=r.country,
                      line=dict(color=TEXT3, width=2), layer="below")
    return style(fig, f"Les 12 plus grands écarts femmes–hommes, {year} (ans)", 430)


# ================================================================ SECTION 4 · Développement humain et éducation
def s4_answer(d, year):
    p = PROFILES[PROFILES.iso3.isin(d.iso3)].dropna(subset=["hdi_group_pred"])
    acc = (p.hdi_group == p.hdi_group_pred).mean() if len(p) else np.nan
    y = d[d.year == year]
    loss = (1 - y.ihdi / y.hdi).median() * 100
    loss_txt = f" · les inégalités enlèvent {fmt(loss, '{:.0f}')} % de l'IDH (médiane)" if pd.notna(loss) else ""
    return answer("Le développement humain progresse-t-il, et l'économie suffit-elle à le prédire ?",
                  f"IDH médian {fmt(d[d.year == FIRST].hdi.median(), '{:.3f}')} en {FIRST} → "
                  f"{fmt(y.hdi.median(), '{:.3f}')} en {year}{loss_txt}",
                  f"Classification (forêt aléatoire, sans santé ni éducation) : groupe IDH bien deviné pour "
                  f"{fmt(acc * 100, '{:.0f}')} % des {len(p)} pays")


S4_RANGE = {"hdi": (0.3, 1), "school_expected": (4, 20), "school_mean": (1, 14)}


def s4_map(d, col, year):
    m = d[d.year == year].dropna(subset=[col])
    if m.empty:
        return empty("Aucune donnée pour cette année")
    label = {v: k for k, v in S4_INDIC.items()}[col]
    return choropleth(m, col, f"{label}, {year}", label, [[0, ORANGE], [0.5, "#383835"], [1, AQUA]], S4_RANGE[col], 430)


def s4_ineq(d, year):
    y = d[d.year == year].dropna(subset=["hdi", "ihdi"])
    if y.empty:
        return empty("IDH ajusté aux inégalités : à partir de 2010")
    y = y.assign(perte=(1 - y.ihdi / y.hdi) * 100)
    fig = px.scatter(y, x="hdi", y="ihdi", color="perte", hover_name="country", color_continuous_scale=
                     [[0, AQUA], [0.5, YELLOW], [1, RED]], range_color=(5, 40),
                     hover_data={"perte": ":.0f", "school_mean": ":.1f"},
                     labels={"hdi": "IDH", "ihdi": "IDH ajusté aux inégalités", "perte": "Perte (%)",
                             "school_mean": "Scolarité moy."})
    fig.add_scatter(x=[0.3, 1], y=[0.3, 1], mode="lines", line=dict(color=TEXT3, dash="dot"), name="Aucune perte",
                    showlegend=False)
    fig.update_layout(coloraxis_colorbar=dict(title="Perte %", thickness=10))
    return style(fig, f"Ce que les inégalités coûtent au développement, {year}", 430)


def s4_confusion(d, only_errors):
    p = PROFILES[PROFILES.iso3.isin(d.iso3)].dropna(subset=["hdi_group_pred"])
    if p.empty:
        return empty()
    if only_errors:
        p = p[p.hdi_group != p.hdi_group_pred]
    cm = pd.crosstab(p.hdi_group, p.hdi_group_pred).reindex(index=HDI_ORDER, columns=HDI_ORDER, fill_value=0)
    fig = px.imshow(cm, text_auto=True, color_continuous_scale=[[0, SURFACE2], [1, BLUE]], aspect="auto",
                    labels=dict(x="Groupe prédit", y="Vrai groupe", color="Pays"))
    fig.update_layout(coloraxis_showscale=False)
    return style(fig, "Matrice de confusion (diagonale = bien classés)", 360)


def s4_importance():
    lbl = {"gni_pc": "RNB/hab. (log)", "co2_pc": "CO₂/hab.", "material_fp": "Empreinte matérielle",
           "inflation": "Inflation", "unemployment": "Chômage"}
    imp = IMPORTANCE.assign(var=IMPORTANCE.iloc[:, 0].map(lbl)).sort_values("importance")
    fig = px.bar(imp, x="importance", y="var", orientation="h", color_discrete_sequence=[AQUA],
                 labels={"importance": "Importance dans la forêt aléatoire", "var": ""})
    return style(fig, "Ce qui aide le plus à deviner le groupe IDH", 360)


# ================================================================ SECTION 5 · Égalité et genre
def s5_answer(d, year):
    y = d[d.year == year]
    gap = (y.lfpr_m - y.lfpr_f).median()
    parl = y.parl_f.median()
    n_low = (y.parl_f < 20).sum()
    return answer("Les femmes ont-elles la même place que les hommes ?",
                  f"Écart médian d'activité : {fmt(gap, '{:.0f}')} points · femmes au parlement : {fmt(parl)} %",
                  f"⚠ {n_low} pays sous 20 % de femmes au parlement en {year} · objectif de parité : 50 %")


def s5_dumbbell(d, year, order, n):
    y = d[d.year == year].dropna(subset=["lfpr_f", "lfpr_m"])
    if y.empty:
        return empty()
    y = y.assign(gap=y.lfpr_m - y.lfpr_f)
    y = (y.nlargest(n, "gap") if order == "Plus grands écarts" else y.nsmallest(n, "gap")).sort_values(
        "gap", ascending=order != "Plus grands écarts")
    fig = go.Figure()
    for _, r in y.iterrows():
        fig.add_shape(type="line", x0=r.lfpr_f, x1=r.lfpr_m, y0=r.country, y1=r.country,
                      line=dict(color=STATUS["bad"][0] if r.gap > 30 else TEXT3, width=3), layer="below")
    for col, color, name in [("lfpr_f", PINK, "Femmes"), ("lfpr_m", BLUE, "Hommes")]:
        fig.add_scatter(x=y[col], y=y.country, mode="markers", marker=dict(color=color, size=10), name=name,
                        hovertemplate="%{y} : %{x:.0f} %<extra>" + name + "</extra>")
    fig.update_xaxes(title="Taux d'activité (% des 15 ans et plus)")
    return style(fig, f"Taux d'activité femmes vs hommes, {year} (rouge = écart > 30 pts)", 30 * n + 120)


def s5_parl(d):
    s = d.groupby(["region", "year"]).parl_f.median().reset_index().dropna()
    if s.empty:
        return empty()
    fig = px.line(s, x="year", y="parl_f", color="region", color_discrete_map=REGION_COLORS,
                  labels={"parl_f": "Sièges occupés par des femmes (%)", "year": ""})
    fig.add_hline(y=50, line_dash="dash", line_color=STATUS["good"][0], annotation_text="Parité",
                  annotation_font_color=STATUS["good"][0])
    fig.add_hrect(y0=0, y1=20, fillcolor=STATUS["bad"][0], opacity=0.07, line_width=0)
    return style(fig, "Femmes au parlement, médiane par région", 400)


def s5_gii(d, year):
    y = d[d.year == year].dropna(subset=["gii"])
    if y.empty:
        return empty()
    return choropleth(y, "gii", f"Indice d'inégalité de genre, {year} (0 = égalité)", "IIG",
                      [[0, AQUA], [0.5, YELLOW], [1, RED]], (0, 0.75), 400, hover={"ineq_income": ":.1f"})


# ================================================================ SECTION 6 · Environnement et profils (clustering)
def s6_answer(d, target):
    p = PROFILES[PROFILES.iso3.isin(d.iso3)]
    high = p[p.hdi >= 0.8]
    ok = high[high.co2_pc <= target]
    return answer("Peut-on bien vivre sans trop polluer ?",
                  f"Pays à IDH très élevé sous {fmt(target)} t de CO₂ par habitant : seulement {len(ok)} sur {len(high)}",
                  "valeurs médianes 2011–2021 · profils formés par KMeans sur CO₂, empreinte matérielle et IDH planétaire")


def s6_colors(k):
    names = sorted(n for n in PROFILES[f"profile_k{k}"].unique() if n != "Données insuffisantes")
    return dict(zip(names, [AQUA, BLUE, YELLOW, ORANGE, RED, VIOLET])) | {"Données insuffisantes": GRAY}


def s6_scatter(d, k, x, target):
    p = PROFILES[PROFILES.iso3.isin(d.iso3)].dropna(subset=[x, "co2_pc"])
    if p.empty:
        return empty()
    col = f"profile_k{k}"
    lbl = {"hdi": "IDH", "phdi": "IDH ajusté aux pressions planétaires", "material_fp": "Empreinte matérielle (t/hab.)"}
    fig = px.scatter(p, x=x, y="co2_pc", color=col, hover_name="country", log_y=True,
                     log_x=x == "material_fp", color_discrete_map=s6_colors(k),
                     category_orders={col: sorted(p[col].unique())},
                     labels={x: lbl[x], "co2_pc": "CO₂ par habitant (t, log)", col: "Profil"})
    fig.update_traces(marker=dict(size=9, line=dict(width=0.5, color=BG)))
    fig.add_hline(y=target, line_dash="dash", line_color=STATUS["good"][0], annotation_text=f"Objectif {target:g} t",
                  annotation_font_color=STATUS["good"][0])
    if x == "hdi":
        fig.add_shape(type="rect", x0=0.8, x1=1, y0=0.01, y1=target, fillcolor=STATUS["good"][0], opacity=0.10,
                      line_width=0, yref="y", xref="x")
        fig.update_yaxes(range=[-1.7, 1.6])
    return style(fig, "Profils de pays : développement vs émissions (1 point = 1 pays)", 520)


def s6_table(d, k):
    p = PROFILES[PROFILES.iso3.isin(d.iso3)]
    col = f"profile_k{k}"
    t = p[p[col] != "Données insuffisantes"].groupby(col).agg(
        n=("iso3", "size"), co2=("co2_pc", "median"), mf=("material_fp", "median"), hdi=("hdi", "median"),
        ex=("country", lambda s: ", ".join(s.head(3))))
    colors = s6_colors(k)
    rows = "".join(f'<tr><td><span class="chip" style="background:{colors.get(i, GRAY)}"></span>{i.split(" ·")[0]}</td>'
                   f'<td>{r.n}</td><td>{fmt(r.co2)}</td><td>{fmt(r.mf)}</td><td>{fmt(r.hdi, "{:.2f}")}</td>'
                   f'<td style="text-align:left;font-size:12px">{r.ex}</td></tr>' for i, r in t.iterrows())
    return (f'<div class="lbl">Médianes de chaque profil</div><table class="p"><tr><th>Profil</th><th>Pays</th>'
            f'<th>CO₂ t</th><th>Empr. t</th><th>IDH</th><th style="text-align:left">Exemples</th></tr>{rows}</table>')


def s6_trend(d):
    s = d.groupby(["hdi_group", "year"]).co2_pc.median().reset_index().dropna()
    if s.empty:
        return empty()
    fig = px.line(s, x="year", y="co2_pc", color="hdi_group", color_discrete_map=HDI_COLORS,
                  category_orders={"hdi_group": HDI_ORDER}, labels={"co2_pc": "CO₂ par habitant (t)", "year": ""})
    return style(fig, "Émissions médianes par groupe IDH", 330)


# ================================================================ page
def plot(fn, *args, height=None):
    return pn.pane.Plotly(pn.bind(fn, *args), height=height, config={"displaylogo": False, "displayModeBar": "hover"})


def box(*objects, flex="1 1 400px"):
    return pn.Column(*objects, min_width=260, margin=7, styles={
        "flex": flex, "background": SURFACE, "border": f"1px solid {BORDER}", "border-radius": "12px",
        "padding": "6px 4px"})


def row(*objects):
    return pn.FlexBox(*objects, flex_wrap="wrap", align_items="flex-start")


def field(text):
    return html(f'<div class="sub" style="padding-top:9px">{text}</div>', margin=(4, 2, 4, 8), sizing_mode="fixed",
                width=len(text) * 7 + 12)


def toolbar(*widgets):
    """Filtres locaux : ils ne touchent que la section où ils se trouvent."""
    return pn.FlexBox(html('<div class="lbl" style="padding-top:8px">Filtres de la section</div>', margin=(4, 10),
                           sizing_mode="fixed", width=160), *widgets, align_items="center", margin=(0, 0, 4, 0))


d1 = pn.bind(s1_data, data, s1_period, s1_measure)
sec1 = pn.Column(
    toolbar(field("Période :"), s1_period, field("Inflation :"), s1_measure, s1_thr),
    html(pn.bind(s1_answer, d1), margin=(4, 7)),
    row(box(plot(s1_scatter, d1, s1_thr, height=520), flex="3 1 520px"),
        pn.Column(box(plot(s1_hist, d1, height=250), flex="0 0 auto"), box(plot(s1_map, d1, height=250), flex="0 0 auto"),
                  styles={"flex": "2 1 340px"}, min_width=260)),
)
sec2 = pn.Column(
    toolbar(s2_year, field("Convergence :"), s2_start, s2_recession),
    html(pn.bind(s2_answer, data, s2_start), margin=(4, 7)),
    row(box(plot(s2_map, data, s2_year, height=430), flex="3 1 520px"),
        box(plot(s2_convergence, data, s2_start, height=430), flex="2 1 380px")),
    box(plot(s2_bars, data, s2_recession, height=360), flex="1 1 100%"),
)
sec3 = pn.Column(
    toolbar(s3_sex, s3_by, s3_year, s3_mmr),
    html(pn.bind(s3_answer, data, s3_sex, s3_year, s3_mmr), margin=(4, 7)),
    row(box(plot(s3_lines, data, s3_sex, s3_by, height=430), flex="3 1 480px"),
        box(plot(s3_scatter, data, s3_year, s3_mmr, height=430), flex="3 1 420px")),
    box(plot(s3_gap, data, s3_year, height=430), flex="1 1 100%"),
)
sec4 = pn.Column(
    toolbar(s4_indic, s4_year, s4_errors),
    html(pn.bind(s4_answer, data, s4_year), margin=(4, 7)),
    row(box(plot(s4_map, data, s4_indic, s4_year, height=430), flex="3 1 520px"),
        box(plot(s4_ineq, data, s4_year, height=430), flex="2 1 380px")),
    row(box(plot(s4_confusion, data, s4_errors, height=360), flex="1 1 420px"),
        box(pn.pane.Plotly(s4_importance(), height=360, config={"displaylogo": False}), flex="1 1 420px")),
)
sec5 = pn.Column(
    toolbar(s5_year, s5_order, s5_n),
    html(pn.bind(s5_answer, data, s5_year), margin=(4, 7)),
    row(box(plot(s5_dumbbell, data, s5_year, s5_order, s5_n), flex="2 1 460px"),
        pn.Column(box(plot(s5_parl, data, height=400), flex="0 0 auto"),
                  box(plot(s5_gii, data, s5_year, height=400), flex="0 0 auto"),
                  styles={"flex": "3 1 480px"}, min_width=260)),
)
sec6 = pn.Column(
    toolbar(s6_k, field("Axe x :"), s6_x, s6_target),
    html(pn.bind(s6_answer, data, s6_target), margin=(4, 7)),
    row(box(plot(s6_scatter, data, s6_k, s6_x, s6_target, height=520), flex="3 1 520px"),
        pn.Column(box(html(pn.bind(s6_table, data, s6_k), margin=(10, 14)), flex="0 0 auto"),
                  box(plot(s6_trend, data, height=330), flex="0 0 auto"), styles={"flex": "2 1 400px"}, min_width=260)),
)

TABS_CSS = f"""
.bk-header {{ border-bottom:1px solid {BORDER}; margin-bottom:10px; flex-wrap:wrap; min-width:0 }}
.bk-tab {{ color:{TEXT3}; background:transparent !important; border:none !important; font-family:{FONT};
           font-size:14px; font-weight:500; padding:10px 12px; border-bottom:2px solid transparent !important;
           white-space:nowrap }}
.bk-tab:hover {{ color:{TEXT} }}
.bk-tab.bk-active {{ color:{TEXT}; border-bottom:2px solid {ACCENT} !important }}
"""
tabs = pn.Tabs(("1 · Chômage vs inflation", sec1), ("2 · Revenu et croissance", sec2), ("3 · Santé", sec3),
               ("4 · Développement humain", sec4), ("5 · Égalité et genre", sec5),
               ("6 · Environnement et profils", sec6), dynamic=True, margin=(18, 0, 0, 0), stylesheets=[TABS_CSS])

GUIDE = """
## Comment lire ce tableau de bord

**La question :** comment vont les pays du monde, au-delà du PIB ? 6 sections, chacune avec ses propres variables :

| Section | Question | Variables | Filtres de la section |
|---|---|---|---|
| 1 · Chômage vs inflation | Vont-ils ensemble ? | chômage, inflation (globale, alimentaire, énergie) | période, type d'inflation, seuil de stagflation |
| 2 · Revenu et croissance | Les pauvres rattrapent-ils les riches ? | RNB/hab., croissance | année, début de la période, seuil de récession |
| 3 · Santé | Vit-on plus longtemps ? | espérance de vie (F/H), mortalité maternelle, naissances adolescentes | sexe, regroupement, année, seuil d'alerte |
| 4 · Développement humain | L'économie suffit-elle à prédire l'IDH ? | IDH, scolarité, IDH ajusté aux inégalités | indicateur, année, erreurs du modèle |
| 5 · Égalité et genre | Les femmes ont-elles la même place ? | taux d'activité F/H, femmes au parlement, IIG | année, ordre, nombre de pays |
| 6 · Environnement et profils | Peut-on bien vivre sans trop polluer ? | CO₂, empreinte matérielle, IDH planétaire | k (profils), axe x, objectif CO₂ |

1. **À gauche**, les filtres globaux (régions, groupes IDH, pays) s'appliquent à toutes les sections.
2. **Dans chaque section**, la ligne « Filtres de la section » ne change que cette section ; l'encadré bleu donne la réponse.
3. **Couleurs :** vert = sain · jaune = à surveiller · rouge = préoccupant.

Données : Kaggle (chômage, inflation) + PNUD, Rapport sur le développement humain 2023-24 (un seul grand jeu).
"""

guide_btn = pn.widgets.Button(name="Guide", icon="help-circle", button_type="primary", button_style="outline",
                              width=100, sizing_mode="fixed")


def active_html(regions, groups, countries, d):
    if not (regions or groups or countries):
        return f'<div class="sub">Tous les pays ({d.iso3.nunique()}) · aucun filtre global</div>'
    parts = regions + groups + [NAMES[i] for i in countries]
    return (f'<div class="sub">Filtres globaux actifs : <b style="color:{TEXT}">{" · ".join(parts)}</b> '
            f'→ {d.iso3.nunique()} pays dans toutes les sections</div>')


main = pn.Column(
    html('<div class="hero"><h1>Comment vont les pays du monde ? Au-delà du PIB</h1>'
         f'<p>{len(NAMES)} pays · {FIRST}–{LAST} · 3 jeux de données · 6 sections : économie, revenu, santé, '
         'développement humain, égalité, environnement</p></div>', margin=(0, 7, 10, 7)),
    html(pn.bind(kpis_html, data), margin=(0, 7)),
    html(pn.bind(active_html, g_region, g_group, g_country, data), margin=(8, 7, 0, 7)),
    tabs,
)


def label(text):
    return html(f'<div class="lbl">{text}</div>', margin=(14, 10, 0, 10))


sidebar = [label("Filtres globaux · toutes les sections"), g_region, g_group, g_country,
           label("Légende"), html(legend_html(), margin=(4, 10)), pn.Spacer(height=10), reset]

template = pn.template.FastListTemplate(
    title="Comment vont les pays ?", sidebar=sidebar, main=[main], header=[guide_btn], theme="dark", theme_toggle=False,
    sidebar_width=290, main_max_width="1500px", main_layout=None, accent_base_color=ACCENT,
    header_background=BG, header_color=TEXT, background_color=BG, neutral_color=SURFACE, corner_radius=10,
    shadow=False, font=FONT, font_url="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap",
)
template.config.raw_css.append(f"""
#header {{ border-bottom:1px solid {BORDER}; box-shadow:none }}
#sidebar {{ background:{BG}; border-right:1px solid {BORDER} }}
#main {{ background:{BG} }}
""")
template.modal.append(pn.pane.Markdown(GUIDE))
guide_btn.on_click(lambda _: template.open_modal())
template.servable()
