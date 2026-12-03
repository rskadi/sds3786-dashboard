# Technologies et méthodes — SDS3786

Tableau de bord « Comment vont les pays du monde ? Au-delà du PIB » · Rayane Slimane-Kadi, Mohamed Elsobky

## 1. Technologies et bibliothèques

| Outil | Rôle dans le projet |
|---|---|
| **Python 3** | Langage de tout le projet |
| **pandas** | Lecture des CSV, `melt` (large → long), `pivot_table`, jointures (`merge`), `groupby`, interpolation, `pct_change`, `diff` |
| **NumPy** | Calculs vectoriels, log, régression de tendance (`polyfit`) |
| **scikit-learn** | `LinearRegression` (imputation de l'IDH), `RandomForestClassifier` + `cross_val_predict` / `StratifiedKFold` (classification du groupe IDH), `KMeans` + `silhouette_score` + `StandardScaler` (profils de pays) |
| **difflib, unicodedata, re** (bibliothèque standard) | Données textuelles : normalisation des noms de pays et similarité de chaînes pour contrôler la jointure |
| **Plotly (express + graph_objects)** | Tous les graphiques : nuages de points, histogrammes, barres, lignes, haltères, matrice de confusion, cartes choroplèthes |
| **Panel (HoloViz)** + **Bokeh** | Tableau de bord interactif : widgets (filtres globaux et locaux), `pn.bind` (réactivité), onglets, gabarit `FastListTemplate` |
| **Pyodide** (`panel convert`) | Version statique sur GitHub Pages : Python tourne dans le navigateur |
| **Jupyter** + **Matplotlib** | Analyse exploratoire pas à pas (`analyse_donnees.ipynb`) |
| **Git / GitHub** | Versions du code et publication |

## 2. Les données (3 jeux au lieu de 5)

| Jeu | Source | Contenu |
|---|---|---|
| JD1 | Kaggle, *Unemployment dataset* (Banque mondiale / OIT) | Chômage (% pop. active), 1991–2021, 235 entités |
| JD2 | Kaggle, *Global Dataset of Inflation* (Banque mondiale) | Inflation globale, alimentaire, énergie, 1970–2022 |
| JD3 | PNUD, *Human Development Report 2023-24, Composite indices complete time series* | **Un seul grand jeu** : 206 lignes × 1 076 colonnes, 1990–2022. On garde 20 variables : IDH, IDH ajusté aux inégalités, IDH planétaire, espérance de vie (ensemble, F, H), scolarité attendue et moyenne, RNB/hab., coefficient d'inégalité, inégalité de revenu, indice d'inégalité de genre, taux d'activité F/H, femmes au parlement, mortalité maternelle, naissances adolescentes, CO₂/hab., empreinte matérielle, population, + région et groupe IDH |

JD3 remplace les 3 anciens jeux (métadonnées Banque mondiale, PIB WDI, bonheur OWID).
Résultat : **177 pays × 31 ans = 5 487 lignes, 32 colonnes** (`data/clean/panel.csv`).

## 3. Ce qu'on a fait aux données, dans l'ordre

Toutes les étapes 1 à 14 sont dans `prepare_data.py` ; l'étape 15 dans `app.py`. Entre parenthèses : la semaine du cours.

1. **Lecture des 3 fichiers avec le bon encodage** (S3) — chômage en UTF-8 avec BOM (`utf-8-sig`), inflation en latin-1 (sinon « C�te d'Ivoire »), PNUD en latin-1.
2. **Exploration** (S2) — dimensions, types, % de valeurs manquantes par variable, distributions (inflation et CO₂ très asymétriques).
3. **Sélection des colonnes** (S3) — inflation : on garde 3 séries (globale, alimentaire, énergie) et les années 1991–2021 ; on retire code FMI, `Indicator Type` (constant), `Note`, colonnes vides. PNUD : on garde 20 variables sur 44 (rangs et sous-indices retirés).
4. **Passage en format long** (S3) — `melt` des tableaux larges (une colonne par année, ou par variable × année pour le PNUD : `le_1990`, `le_1991`…), puis `pivot_table` → 1 ligne = 1 pays × 1 année. Les cellules texte deviennent des nombres (`to_numeric`).
5. **Retrait des agrégats** (S3) — 11 lignes « ZZ… » du PNUD (Monde, régions, groupes IDH) ; les agrégats du fichier chômage (« Africa Eastern and Southern »…) disparaissent à la jointure.
6. **Recodage** (S3, S9) — codes de région du PNUD (AS, EAP, ECA…) → libellés français ; région vide → « Pays développés (OCDE et autres) » ; groupe IDH traduit (très élevé / élevé / moyen / faible).
7. **Jointure sur code ISO3 + année** (S3) — jointure interne sur les pays présents dans les 3 jeux (177 pays), jointure gauche pour les valeurs (aucune année perdue).
8. **Contrôle de la jointure par le texte** (S9) — noms de pays normalisés (sans accents, minuscules, mots triés) puis comparés (`difflib`) : 13 paires sous 0,6 de similarité, vérifiées à la main, toutes correctes (ex. « Kyrgyz Republic » = « Kyrgyzstan »).
9. **Imputation par interpolation** (S4, S8) — par pays, interpolation linéaire des seuls trous de 2 ans ou moins entourés de vraies valeurs : 42 valeurs (22 inflation alimentaire, 20 énergie). Les trous plus longs restent vides.
10. **Imputation par régression** (S4) — IDH ~ espérance de vie + scolarité attendue + scolarité moyenne + log(RNB/hab.) (`LinearRegression`, R² = 0,999), appliquée là où l'IDH manque mais où ses composantes existent ; valeurs marquées (`hdi_imputed`).
11. **Variables dérivées dans le temps** (S8) — croissance annuelle du RNB/hab. (`pct_change`) et variation du chômage (`diff`), par pays. → export `panel.csv` (5 487 lignes, 32 colonnes).
12. **Résumé par pays** (S2) — médianes 2011–2021 (période la mieux couverte) : 1 ligne par pays.
13. **Classification** (S5) — forêt aléatoire (300 arbres) qui devine le groupe IDH à partir du RNB/hab. (log), chômage, inflation, CO₂, empreinte matérielle ; validation croisée stratifiée 5 plis : 77 % d'exactitude ; importance des variables enregistrée.
14. **Clustering** (S7) — KMeans sur CO₂, empreinte matérielle (log) et IDH planétaire, standardisés ; silhouette pour k = 2 à 6 ; profils nommés par leur CO₂ médian. → export `countries.csv` et `feature_importance.csv`.
15. **Dans le tableau de bord** (S2, S8, S10) — hyperinflation (> 50 %) masquée dans les graphiques ; filtres globaux et locaux ; corrélation chômage–inflation par pays et par période ; médianes annuelles par région ou groupe IDH ; droites de tendance ; cartes choroplèthes par ISO3.

## 4. Les 6 sections

| Section | Variables propres | Filtres locaux | Méthode principale |
|---|---|---|---|
| 1 · Chômage vs inflation | chômage, inflation globale / alimentaire / énergie | période, type d'inflation, seuil de stagflation | corrélation par pays, tendance, carte |
| 2 · Revenu et croissance | RNB/hab., croissance annuelle | année, début de la période, seuil de récession | convergence (régression), série temporelle |
| 3 · Santé | espérance de vie F/H, mortalité maternelle, naissances adolescentes | sexe, regroupement, année, seuil d'alerte | séries par groupe, alertes |
| 4 · Développement humain | IDH, scolarité, IDH ajusté aux inégalités | indicateur, année, erreurs du modèle | classification (forêt aléatoire), carte |
| 5 · Égalité et genre | taux d'activité F/H, femmes au parlement, IIG, inégalité de revenu | année, ordre, nombre de pays | classement, séries, carte |
| 6 · Environnement et profils | CO₂/hab., empreinte matérielle, IDH planétaire | k, axe x, objectif CO₂ | clustering KMeans |

Filtres globaux (barre latérale, toutes les sections) : régions, groupes IDH, pays.
