"""Préparation des données : nettoyage, jointure, imputation et regroupement (clustering).

Entrées (data/raw/) :
  - unemployment analysis.csv         JD1 : chômage (% pop. active, OIT modélisé), 1991-2021
  - Global Dataset of Inflation.csv   JD2 : inflation globale / alimentaire / énergie, 1970-2022
  - countries.json                    JD3 : métadonnées Banque mondiale (région, groupe de revenu)
  - wdi_NY.GDP.MKTP.KD.ZG.json        JD4 : croissance du PIB (% annuel), API Banque mondiale (WDI)
  - wdi_NY.GDP.PCAP.PP.KD.json        JD4 : PIB par habitant, PPA ($ internationaux constants 2021), WDI
  - happiness_owid.csv                JD5 : bonheur (échelle de Cantril 0-10), World Happiness Report via
                                            Our World in Data, 2011-2024

Sorties (data/clean/) :
  - panel.csv      1 ligne = 1 pays x 1 année (12 colonnes)
  - countries.csv  1 ligne = 1 pays, statistiques résumées + profils économiques (KMeans, k = 2 à 6)

Usage : python prepare_data.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

RAW, CLEAN = Path("data/raw"), Path("data/clean")
YEARS = range(1991, 2022)  # période commune aux deux jeux (JD1 s'arrête en 2021)
SERIES = {  # on garde les 3 séries d'inflation utiles ; sous-jacente et prix à la production ont 30-35 % de manquants
    "Headline Consumer Price Inflation": "inflation",
    "Food Consumer Price Inflation": "food_inflation",
    "Energy Consumer Price Inflation": "energy_inflation",
}
INFL_COLS = list(SERIES.values())
REGIONS_FR = {
    "East Asia & Pacific": "Asie de l'Est et Pacifique",
    "Europe & Central Asia": "Europe et Asie centrale",
    "Latin America & Caribbean": "Amérique latine et Caraïbes",
    "Middle East & North Africa": "Moyen-Orient et Afrique du Nord",
    "Middle East, North Africa, Afghanistan & Pakistan": "Moyen-Orient et Afrique du Nord",
    "North America": "Amérique du Nord",
    "South Asia": "Asie du Sud",
    "Sub-Saharan Africa": "Afrique subsaharienne",
}
INCOME_FR = {
    "High income": "Revenu élevé",
    "Upper middle income": "Revenu intermédiaire supérieur",
    "Lower middle income": "Revenu intermédiaire inférieur",
    "Low income": "Faible revenu",
    "Not classified": "Non classé",
}
N_CLUSTERS = 4  # k=2 a la meilleure silhouette mais ne sépare que « stable / instable » ; k=4 reste lisible
K_RANGE = range(2, 7)  # profils précalculés pour chaque k : le tableau de bord laisse choisir k
WDI = {"NY.GDP.MKTP.KD.ZG": "gdp_growth", "NY.GDP.PCAP.PP.KD": "gdp_pc"}


def load_unemployment():
    df = pd.read_csv(RAW / "unemployment analysis.csv", encoding="utf-8-sig")
    long = df.melt(id_vars=["Country Name", "Country Code"], var_name="year", value_name="unemployment")
    long = long.rename(columns={"Country Name": "country", "Country Code": "iso3"})
    long["year"] = long["year"].astype(int)
    return long


def load_inflation():
    # Fichier encodé en latin-1 (sinon « C�te d'Ivoire ») ; colonnes constantes/vides supprimées.
    df = pd.read_csv(RAW / "Global Dataset of Inflation.csv", encoding="latin-1")
    df = df[df["Series Name"].isin(SERIES)]
    year_cols = [str(y) for y in YEARS]
    long = df.melt(id_vars=["Country Code", "Series Name"], value_vars=year_cols, var_name="year", value_name="value")
    long["year"] = long["year"].astype(int)
    wide = long.pivot_table(index=["Country Code", "year"], columns="Series Name", values="value").reset_index()
    return wide.rename(columns={"Country Code": "iso3", **SERIES})


def load_metadata():
    rows = json.loads((RAW / "countries.json").read_text())[1]
    meta = pd.DataFrame(
        {"iso3": r["id"], "region": r["region"]["value"].strip(), "income_group": r["incomeLevel"]["value"].strip()}
        for r in rows
    )
    meta = meta[meta["region"] != "Aggregates"]  # retire les agrégats (Monde, régions, groupes de revenu)
    meta["region"] = meta["region"].map(REGIONS_FR)
    meta["income_group"] = meta["income_group"].map(INCOME_FR).fillna("Non classé")
    return meta


def load_wdi(indicator, name):
    """Indicateur de l'API Banque mondiale (déjà en format long : 1 ligne = 1 pays x 1 année)."""
    rows = json.loads((RAW / f"wdi_{indicator}.json").read_text())[1]
    return pd.DataFrame({"iso3": r["countryiso3code"], "year": int(r["date"]), name: r["value"]}
                        for r in rows if r["countryiso3code"])


def load_happiness():
    df = pd.read_csv(RAW / "happiness_owid.csv").rename(columns={"code": "iso3", "cantril_ladder_score": "happiness"})
    return df.dropna(subset=["iso3"])[["iso3", "year", "happiness"]]  # sans code = régions agrégées


MAX_GAP = 2  # longueur maximale (en années) d'un trou que l'on comble


def fill_short_gaps(s, max_gap=MAX_GAP):
    """Interpolation linéaire des trous d'au plus `max_gap` années, entourés de vraies valeurs.
    Un trou plus long reste entièrement vide (`interpolate(limit=2)` en remplirait les 2 premières années)."""
    missing = s.isna()
    gap_len = missing.groupby((~missing).cumsum()).transform("sum")  # taille du trou auquel appartient chaque année
    return s.mask(missing & (gap_len <= max_gap), s.interpolate(limit_area="inside"))


def impute(panel):
    """Comble, pays par pays, les trous de 2 ans ou moins ; les trous plus longs et les bords restent vides."""
    panel = panel.sort_values(["iso3", "year"]).copy()
    before = panel[INFL_COLS].isna().sum()
    panel[INFL_COLS] = panel.groupby("iso3")[INFL_COLS].transform(fill_short_gaps)
    filled = before - panel[INFL_COLS].isna().sum()
    print("Valeurs imputées par interpolation :", filled.to_dict())
    return panel


def country_profiles(panel):
    """Statistiques par pays + KMeans sur 5 attributs -> profil économique."""
    def stats(g):
        both = g.dropna(subset=["unemployment", "inflation"])
        return pd.Series({
            "unemp_median": g["unemployment"].median(),
            "unemp_std": g["unemployment"].std(),
            "infl_median": g["inflation"].median(),
            "infl_std": g["inflation"].std(),
            "phillips_r": both["unemployment"].corr(both["inflation"]) if len(both) >= 20 else np.nan,
        })

    prof = panel.groupby("iso3").apply(stats, include_groups=False).reset_index()
    prof = prof.merge(panel[["iso3", "country", "region", "income_group"]].drop_duplicates(), on="iso3")

    feats = prof[["unemp_median", "unemp_std", "infl_median", "infl_std", "phillips_r"]].copy()
    # L'inflation est très asymétrique (hyperinflations) -> échelle log signée avant standardisation
    for c in ["infl_median", "infl_std"]:
        feats[c] = np.sign(feats[c]) * np.log1p(feats[c].abs())
    ok = feats.notna().all(axis=1)
    X = StandardScaler().fit_transform(feats[ok])

    print("Silhouette selon k :", {k: round(silhouette_score(X, KMeans(k, n_init=10, random_state=0).fit_predict(X)), 3)
                                   for k in K_RANGE})
    for k in K_RANGE:  # un profil par valeur de k ; « profile » = k retenu (4)
        prof.loc[ok, "cluster"] = KMeans(k, n_init=10, random_state=0).fit(X).labels_
        prof[f"profile_k{k}"] = prof["cluster"].map(name_clusters(prof[ok])).fillna("Données insuffisantes")
    prof["profile"] = prof[f"profile_k{N_CLUSTERS}"]
    # Repères de niveau de vie, pour décrire les profils (non utilisés pour les former)
    extra = panel.groupby("iso3")[["gdp_pc", "happiness"]].median().rename(
        columns={"gdp_pc": "gdp_pc_median", "happiness": "happiness_median"})
    return prof.drop(columns="cluster").merge(extra, on="iso3", how="left")


def name_clusters(prof):
    """Nom lisible pour chaque groupe, déduit de ses médianes comparées à la médiane mondiale."""
    med = prof[["unemp_median", "infl_median", "infl_std"]].median()
    names = {}
    for k, g in prof.groupby("cluster"):
        c = g[["unemp_median", "infl_median", "infl_std"]].median()
        infl = "Inflation élevée et volatile" if c.infl_std > 2 * med.infl_std else (
            "Inflation élevée" if c.infl_median > med.infl_median else "Inflation faible")
        unemp = "chômage élevé" if c.unemp_median > med.unemp_median else "chômage faible"
        names[k] = f"{infl}, {unemp}"
    # Si deux groupes ont le même nom, on les distingue par le signe de leur courbe de Phillips
    base = dict(names)  # on teste les doublons sur les noms d'origine, avant d'en modifier aucun
    for k, g in prof.groupby("cluster"):
        if list(base.values()).count(base[k]) > 1:
            names[k] += " (r < 0)" if g["phillips_r"].median() < 0 else " (r ≥ 0)"
    seen = {}
    for k in sorted(names):  # avec k grand, des noms peuvent encore se répéter : on les numérote
        seen[names[k]] = seen.get(names[k], 0) + 1
        if list(names.values()).count(names[k]) > 1:
            names[k] += f" ({seen[names[k]]})"
    return names


def main():
    unemp, infl, meta = load_unemployment(), load_inflation(), load_metadata()
    print(f"JD1 chômage : {unemp.iso3.nunique()} entités | JD2 inflation : {infl.iso3.nunique()} pays | "
          f"JD3 métadonnées : {len(meta)} pays")

    # Jointure : pays présents dans les 3 sources (les agrégats de JD1 disparaissent via JD3)
    panel = unemp.merge(meta, on="iso3").merge(infl, on=["iso3", "year"], how="left")
    panel = panel[panel.iso3.isin(infl.iso3)]
    panel = impute(panel)

    # Jeux complémentaires (JD4, JD5) : jointure gauche sur pays + année, valeurs manquantes laissées vides
    for ind, name in WDI.items():
        panel = panel.merge(load_wdi(ind, name), on=["iso3", "year"], how="left")
    panel = panel.merge(load_happiness(), on=["iso3", "year"], how="left")
    print("Couverture des jeux complémentaires (%) :",
          (panel[["gdp_growth", "gdp_pc", "happiness"]].notna().mean() * 100).round(1).to_dict())

    cols = ["iso3", "country", "region", "income_group", "year", "unemployment"] + INFL_COLS + \
           ["gdp_growth", "gdp_pc", "happiness"]
    panel = panel[cols].round({c: 2 for c in cols[5:]} | {"gdp_pc": 0, "happiness": 3})
    print(f"Panel final : {panel.iso3.nunique()} pays, {len(panel)} lignes, "
          f"{panel.dropna(subset=['unemployment', 'inflation']).shape[0]} paires chômage-inflation complètes")
    print("Manquants restants (%) :", (panel[INFL_COLS].isna().mean() * 100).round(1).to_dict())

    prof = country_profiles(panel)
    print("Profils :", prof.profile.value_counts().to_dict())

    CLEAN.mkdir(exist_ok=True)
    panel.to_csv(CLEAN / "panel.csv", index=False)
    prof.round(3).to_csv(CLEAN / "countries.csv", index=False)
    print("Écrit :", CLEAN / "panel.csv", CLEAN / "countries.csv")


if __name__ == "__main__":
    main()
