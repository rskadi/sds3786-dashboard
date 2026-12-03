"""Préparation des données : nettoyage, jointure, imputation, classification et regroupement (clustering).

Entrées (data/raw/) — 3 jeux de données seulement :
  - unemployment analysis.csv          JD1 : chômage (% pop. active, OIT modélisé), 1991-2021
  - Global Dataset of Inflation.csv    JD2 : inflation globale / alimentaire / énergie, 1970-2022
  - HDR23-24_Composite_indices_complete_time_series.csv
                                       JD3 : PNUD, Rapport sur le développement humain 2023-24 — UN SEUL
                                             grand jeu (206 lignes x 1 076 colonnes, 1990-2022) : IDH, espérance
                                             de vie, scolarité, RNB/hab., inégalités, genre, CO2, empreinte
                                             matérielle, population, région et groupe IDH

Sorties (data/clean/) :
  - panel.csv      1 ligne = 1 pays x 1 année (toutes les variables des 6 sections)
  - countries.csv  1 ligne = 1 pays : profils KMeans (section 6) et classification du groupe IDH (section 4)

Usage : python prepare_data.py
"""
import difflib
import re
import unicodedata
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LinearRegression
from sklearn.metrics import accuracy_score, silhouette_score
from sklearn.model_selection import cross_val_predict, StratifiedKFold
from sklearn.preprocessing import StandardScaler

RAW, CLEAN = Path("data/raw"), Path("data/clean")
YEARS = range(1991, 2022)  # période commune aux 3 jeux (JD1 s'arrête en 2021)
SERIES = {
    "Headline Consumer Price Inflation": "inflation",
    "Food Consumer Price Inflation": "food_inflation",
    "Energy Consumer Price Inflation": "energy_inflation",
}
INFL_COLS = list(SERIES.values())

# Variables gardées dans JD3 (préfixe des colonnes larges « le_1990 », « le_1991 », …) -> nom dans le panel
HDR_VARS = {
    "hdi": "hdi",               # Indice de développement humain (0-1)
    "le": "life_exp",           # espérance de vie à la naissance
    "le_f": "life_exp_f", "le_m": "life_exp_m",
    "eys": "school_expected",   # années de scolarité attendues
    "mys": "school_mean",       # années de scolarité moyennes (25 ans +)
    "gnipc": "gni_pc",          # RNB par habitant, PPA ($ 2017)
    "ihdi": "ihdi",             # IDH ajusté aux inégalités
    "coef_ineq": "ineq_coef",   # coefficient d'inégalité humaine (%)
    "ineq_inc": "ineq_income",  # inégalité de revenu (%)
    "gii": "gii",               # indice d'inégalité de genre (0-1)
    "lfpr_f": "lfpr_f", "lfpr_m": "lfpr_m",  # taux d'activité femmes / hommes (%)
    "pr_f": "parl_f",           # % de sièges au parlement occupés par des femmes
    "mmr": "maternal_mort",     # mortalité maternelle (pour 100 000 naissances)
    "abr": "adol_birth",        # naissances chez les adolescentes (pour 1 000 femmes 15-19 ans)
    "co2_prod": "co2_pc",       # émissions de CO2 par habitant (t)
    "mf": "material_fp",        # empreinte matérielle par habitant (t)
    "phdi": "phdi",             # IDH ajusté aux pressions planétaires
    "pop_total": "population",  # population (millions)
}
REGIONS_FR = {  # codes PNUD (texte abrégé) -> libellés
    "AS": "États arabes", "EAP": "Asie de l'Est et Pacifique", "ECA": "Europe et Asie centrale",
    "LAC": "Amérique latine et Caraïbes", "SA": "Asie du Sud", "SSA": "Afrique subsaharienne",
}
HDI_GROUPS_FR = {"Very High": "IDH très élevé", "High": "IDH élevé", "Medium": "IDH moyen", "Low": "IDH faible"}
MAX_GAP = 2  # trou maximal (années) comblé par interpolation
K_RANGE = range(2, 7)


# ---------------------------------------------------------------- lecture + nettoyage
def load_unemployment():
    df = pd.read_csv(RAW / "unemployment analysis.csv", encoding="utf-8-sig")  # BOM en tête de fichier
    long = df.melt(id_vars=["Country Name", "Country Code"], var_name="year", value_name="unemployment")
    long = long.rename(columns={"Country Name": "name_jd1", "Country Code": "iso3"})
    long["year"] = long["year"].astype(int)
    return long


def load_inflation():
    df = pd.read_csv(RAW / "Global Dataset of Inflation.csv", encoding="latin-1")  # sinon « C�te d'Ivoire »
    df = df[df["Series Name"].isin(SERIES)]
    year_cols = [str(y) for y in YEARS]
    long = df.melt(id_vars=["Country Code", "Series Name"], value_vars=year_cols, var_name="year", value_name="value")
    long["year"] = long["year"].astype(int)
    wide = long.pivot_table(index=["Country Code", "year"], columns="Series Name", values="value").reset_index()
    return wide.rename(columns={"Country Code": "iso3", **SERIES})


def load_hdr():
    """JD3 est en format très large (1 colonne par variable x année) : on le passe en format long."""
    df = pd.read_csv(RAW / "HDR23-24_Composite_indices_complete_time_series.csv", encoding="latin-1")
    df = df[~df.iso3.str.startswith("ZZ")]  # retire les 11 agrégats (Monde, régions, groupes IDH)
    meta = df[["iso3", "country", "region", "hdicode"]].copy()
    meta["region"] = meta["region"].map(REGIONS_FR).fillna("Pays développés (OCDE et autres)")  # région vide = pays développés
    meta["hdi_group"] = meta.pop("hdicode").map(HDI_GROUPS_FR)
    cols = [c for c in df.columns if re.fullmatch(r"[a-z_0-9]+_(\d{4})", c) and re.sub(r"_\d{4}$", "", c) in HDR_VARS]
    long = df.melt(id_vars="iso3", value_vars=cols, var_name="var_year", value_name="value")
    long["var"] = long.var_year.str.replace(r"_\d{4}$", "", regex=True).map(HDR_VARS)
    long["year"] = long.var_year.str[-4:].astype(int)
    long["value"] = pd.to_numeric(long["value"], errors="coerce")  # quelques cellules texte -> NaN
    wide = long.pivot_table(index=["iso3", "year"], columns="var", values="value").reset_index()
    return meta, wide[wide.year.isin(YEARS)]


def normalize(name):
    """Données textuelles : minuscules, sans accents ni ponctuation, mots triés."""
    s = unicodedata.normalize("NFKD", str(name)).encode("ascii", "ignore").decode().lower()
    return " ".join(sorted(re.sub(r"[^a-z ]", " ", s).split()))


def check_names(panel):
    """Contrôle de la jointure par code ISO3 : les noms de JD1 et JD3 se ressemblent-ils ? (similarité de texte)"""
    pairs = panel.drop_duplicates("iso3")[["iso3", "name_jd1", "country"]]
    pairs["sim"] = [difflib.SequenceMatcher(None, normalize(a), normalize(b)).ratio()
                    for a, b in zip(pairs.name_jd1, pairs.country)]
    low = pairs[pairs.sim < 0.6].sort_values("sim")
    print(f"Noms à vérifier (similarité < 0,6) : {len(low)} sur {len(pairs)}")
    print(low.to_string(index=False))


# ---------------------------------------------------------------- imputation
def fill_short_gaps(s, max_gap=MAX_GAP):
    """Interpolation linéaire des seuls trous d'au plus `max_gap` années entourés de vraies valeurs."""
    missing = s.isna()
    gap_len = missing.groupby((~missing).cumsum()).transform("sum")
    return s.mask(missing & (gap_len <= max_gap), s.interpolate(limit_area="inside"))


def impute(panel, cols):
    panel = panel.sort_values(["iso3", "year"]).copy()
    before = panel[cols].isna().sum()
    panel[cols] = panel.groupby("iso3")[cols].transform(fill_short_gaps)
    print("Imputées par interpolation (trous ≤ 2 ans) :", {k: int(v) for k, v in (before - panel[cols].isna().sum()).items() if v})
    return panel


def regression_impute(panel):
    """Imputation par régression : l'IDH manque pour ~6 % des lignes (surtout les années 1990), alors que ses
    composantes (espérance de vie, scolarité attendue et moyenne, RNB/hab.) sont présentes. On apprend
    IDH ~ espérance de vie + scolarité attendue + scolarité moyenne + log(RNB/hab.) sur les lignes complètes,
    puis on prédit les manquantes. Les valeurs imputées sont marquées (colonne hdi_imputed)."""
    feats = ["life_exp", "school_expected", "school_mean", "log_gni"]
    X = panel.assign(log_gni=np.log(panel.gni_pc))[feats]
    train = panel.hdi.notna() & X.notna().all(axis=1)
    model = LinearRegression().fit(X[train], panel.hdi[train])
    todo = panel.hdi.isna() & X.notna().all(axis=1)
    panel["hdi_imputed"] = todo
    panel.loc[todo, "hdi"] = model.predict(X[todo]).clip(0, 1)
    print(f"IDH imputé par régression : {todo.sum()} valeurs (R² = {model.score(X[train], panel.hdi[train]):.3f})")
    return panel


# ---------------------------------------------------------------- classification (section 4) et clustering (section 6)
CLASS_FEATS = ["gni_pc", "unemployment", "inflation", "co2_pc", "material_fp"]
CLUSTER_FEATS = ["co2_pc", "material_fp", "phdi"]


def classify(prof):
    """Peut-on deviner le groupe IDH d'un pays SANS santé ni éducation ? Forêt aléatoire, validation croisée 5 plis."""
    X = prof[CLASS_FEATS].copy()
    X["gni_pc"] = np.log10(X["gni_pc"])
    ok = X.notna().all(axis=1) & prof.hdi_group.notna()
    clf = RandomForestClassifier(300, random_state=0, max_depth=5)
    pred = cross_val_predict(clf, X[ok], prof.hdi_group[ok], cv=StratifiedKFold(5, shuffle=True, random_state=0))
    prof.loc[ok, "hdi_group_pred"] = pred
    acc = accuracy_score(prof.hdi_group[ok], pred)
    imp = pd.Series(clf.fit(X[ok], prof.hdi_group[ok]).feature_importances_, CLASS_FEATS).sort_values(ascending=False)
    print(f"Classification du groupe IDH : exactitude {acc:.1%} (validation croisée) | importances {imp.round(3).to_dict()}")
    imp.rename("importance").to_csv(CLEAN / "feature_importance.csv")
    return prof


def cluster(prof):
    """KMeans sur l'empreinte environnementale (CO2, empreinte matérielle, IDH planétaire), k = 2 à 6."""
    F = prof[CLUSTER_FEATS].copy()
    F[["co2_pc", "material_fp"]] = np.log1p(F[["co2_pc", "material_fp"]])  # très asymétriques -> log
    ok = F.notna().all(axis=1)
    X = StandardScaler().fit_transform(F[ok])
    print("Silhouette selon k :", {k: round(silhouette_score(X, KMeans(k, n_init=10, random_state=0).fit_predict(X)), 3)
                                   for k in K_RANGE})
    for k in K_RANGE:
        lab = pd.Series(KMeans(k, n_init=10, random_state=0).fit_predict(X), index=F.index[ok])
        # Nom de chaque groupe d'après son CO2 médian (du plus sobre au plus émetteur)
        order = prof.loc[ok].groupby(lab)["co2_pc"].median().sort_values().index
        names = {c: f"Profil {i + 1} · CO₂ ≈ {prof.loc[lab[lab == c].index, 'co2_pc'].median():.1f} t/hab."
                 for i, c in enumerate(order)}
        prof[f"profile_k{k}"] = lab.map(names).reindex(prof.index).fillna("Données insuffisantes")
    return prof


def main():
    unemp, infl = load_unemployment(), load_inflation()
    meta, hdr = load_hdr()
    print(f"JD1 chômage : {unemp.iso3.nunique()} entités | JD2 inflation : {infl.iso3.nunique()} pays | "
          f"JD3 PNUD : {len(meta)} pays, {hdr.shape[1] - 2} variables")

    # Jointure sur ISO3 + année : la jointure interne avec les pays de JD3 retire les agrégats de JD1
    panel = unemp.merge(meta, on="iso3").merge(infl, on=["iso3", "year"], how="left")
    panel = panel[panel.iso3.isin(infl.iso3)].merge(hdr, on=["iso3", "year"], how="left")
    check_names(panel)
    panel = panel.drop(columns="name_jd1")

    num_cols = INFL_COLS + list(HDR_VARS.values())
    panel = impute(panel, num_cols)
    panel = regression_impute(panel)
    # Série temporelle dérivée : croissance annuelle du RNB/hab. et variation du chômage
    panel["gni_growth"] = panel.groupby("iso3")["gni_pc"].pct_change(fill_method=None) * 100
    panel["d_unemp"] = panel.groupby("iso3")["unemployment"].diff()

    print("Manquants restants (%) :", (panel[num_cols].isna().mean() * 100).round(1).to_dict())
    print(f"Panel final : {panel.iso3.nunique()} pays, {len(panel)} lignes, {panel.shape[1]} colonnes")

    # Un pays = médiane 2011-2021 (période la mieux couverte)
    recent = panel[panel.year >= 2011]
    prof = recent.groupby("iso3")[CLASS_FEATS + ["phdi", "hdi", "life_exp"]].median().reset_index()
    prof = prof.merge(meta, on="iso3")
    CLEAN.mkdir(exist_ok=True)
    prof = cluster(classify(prof))
    print("Profils (k = 4) :", prof.profile_k4.value_counts().to_dict())

    panel.round(3).to_csv(CLEAN / "panel.csv", index=False)
    prof.round(3).to_csv(CLEAN / "countries.csv", index=False)
    print("Écrit :", CLEAN / "panel.csv", CLEAN / "countries.csv", CLEAN / "feature_importance.csv")


if __name__ == "__main__":
    main()
