# Chômage, inflation, croissance et bien-être dans le monde (1991–2021)

Tableau de bord interactif (Panel + Plotly) — SDS3786, Automne 2026.
Rayane Slimane-Kadi · Mohamed Elsobky

**Question centrale :** chômage et inflation vont-ils ensemble, et lequel fait le plus mal ? En détail : existe-t-il une relation entre l'inflation et le chômage (courbe de Phillips), diffère-t-elle
selon les pays et dans le temps ? Et pour aller plus loin : la croissance fait-elle baisser le chômage (loi d'Okun), et
lequel, du chômage ou de l'inflation, coûte le plus au bien-être ?

## Lancer

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python prepare_data.py      # data/raw -> data/clean
.venv/bin/jupyter lab analyse_donnees.ipynb   # (optionnel) AED et préparation pas à pas
.venv/bin/panel serve app.py --show   # http://localhost:5006/app
```

## Publier sur GitHub Pages

```bash
./build_pages.sh   # construit docs/ (à relancer après chaque modification)
```

Puis, sur GitHub : *Settings → Pages → Deploy from a branch → main / `docs`*. La page fait tourner Python dans le
navigateur (Pyodide) : le premier chargement prend 10–30 s, ensuite tout est instantané.

## Fichiers

| Fichier | Rôle |
|---|---|
| `prepare_data.py` | Nettoyage, melt, jointure des 5 sources, imputation, regroupement KMeans (k = 2 à 6) |
| `analyse_donnees.ipynb` | Les mêmes étapes expliquées, avec l'AED en graphiques (exécuté, résultats inclus) |
| `app.py` | Tableau de bord (filtres, calculs, figures, mise en page) |
| `build_pages.sh` / `docs/` | Version statique pour GitHub Pages |
| `data/raw/` | Données brutes (Kaggle, API Banque mondiale, Our World in Data) |
| `data/clean/panel.csv` | 1 ligne = 1 pays × 1 année |
| `data/clean/countries.csv` | 1 ligne = 1 pays : statistiques résumées + profil (cluster) |

## Données : 5 sources complémentaires

| Source | Apporte | Pourquoi on en a besoin |
|---|---|---|
| JD1 – Kaggle *Unemployment dataset* (Banque mondiale / OIT) | chômage | 1re variable de la question |
| JD2 – Kaggle *Global Inflation Dataset* (Banque mondiale, Ha-Kose-Ohnsorge) | inflation globale, alimentaire, énergie | 2e variable + décomposition de l'inflation |
| JD3 – API Banque mondiale `/v2/country` | région, groupe de revenu | séparer pays et agrégats ; filtres et comparaison régionale |
| JD4 – API Banque mondiale (WDI) `NY.GDP.MKTP.KD.ZG`, `NY.GDP.PCAP.PP.KD` | croissance du PIB, PIB par habitant (PPA) | loi d'Okun, 2e définition de la stagflation, contrôle du niveau de vie |
| JD5 – World Happiness Report (via Our World in Data) | bonheur (échelle de Cantril 0–10), 2011–2021 | mesurer ce que chômage et inflation coûtent au bien-être |

Jointure sur **code ISO3 + année** → 180 pays, 5 580 lignes. JD4 et JD5 sont joints à gauche (aucune ligne perdue) :
couverture croissance 98 %, PIB/hab. 96 %, bonheur 27 % (161 pays, à partir de 2011 seulement).

**Les 12 colonnes du jeu final, et où chacune sert :**

| Colonne | Utilisée dans |
|---|---|
| `iso3` | clé de jointure, cartes, clic → pays |
| `country` | libellés, infobulles, tableau |
| `region` | filtre global, médiane régionale (Pays, Alertes), couleur (Bien-être) |
| `income_group` | filtre global, couleur (Bien-être) |
| `year` | année affichée, périodes, séries temporelles, alertes |
| `unemployment` | tous les onglets ; Δ chômage (Okun, alertes) ; indice de misère |
| `inflation` | Monde, Phillips, Bien-être, Profils, Pays, Alertes |
| `food_inflation` | inflation par catégorie (Pays) |
| `energy_inflation` | inflation par catégorie (Pays) |
| `gdp_growth` | Monde, KPI, Okun, Pays, Alertes (stagflation « croissance < 1 % ») |
| `gdp_pc` | Bien-être (axe et contrôle de la régression), Profils (axe, description) |
| `happiness` | Monde, Bien-être, Pays, Profils (description) |

Écartées volontairement : inflation sous-jacente et prix à la production (30–35 % de manquants, n'aident à répondre à aucune question),
code FMI, `Indicator Type` (constante), `Note`, colonnes vides.

## Méthodes d'analyse (exigences des labos)

- **AED / nettoyage / imputation** (`prepare_data.py`) : encodage latin-1 corrigé, agrégats retirés via JD3,
  melt large → long, interpolation linéaire par pays des seuls trous de 2 ans ou moins, les trous plus longs restant vides (22 valeurs alimentaires, 20 énergie),
  hyperinflation (> 50 %) toujours masquée dans le tableau de bord (la ligne reste, seule la valeur est retirée).
- **Regroupement** : KMeans sur 5 attributs par pays — chômage médian, inflation médiane, écart-type de chacun,
  r de Phillips (inflation en log signé, standardisation). Profils précalculés pour k = 2 à 6 (k = 4 par défaut, choisi
  dans l'onglet), nommés automatiquement d'après leurs médianes ; PIB/hab. et bonheur médians les décrivent sans les former.
- **Régression** (Bien-être) : moindres carrés, bonheur ~ chômage + inflation (+ log PIB/hab.), intervalles à 95 %.
- **Géospatial** : cartes choroplèthes (5 indicateurs par année dans *Monde* ; r par pays dans *Phillips*).
- **Séries temporelles** : évolution par pays vs médiane régionale, chocs 1997/2008/2020, corrélation par décennie,
  croissance et Δ chômage médians par année (Okun), décalage d'un an.

## Comment le tableau de bord répond aux questions

| Question | Onglet(s) |
|---|---|
| Q1 – Inflation et chômage sont-ils liés ? | Chômage vs inflation (nuage + tendance), KPI r médian |
| Q2 – La relation diffère-t-elle selon le pays ? | Chômage vs inflation : histogramme des r, carte et classement du r ; Pays semblables |
| Q3 – … et dans le temps ? | Chômage vs inflation : sélecteur de période, r par décennie ; Fiche pays : séries avec crises |
| Q4 – L'inflation vient-elle de l'alimentation ou de l'énergie ? | Fiche pays : barres globale / alimentaire / énergie |
| Q5 – La croissance fait-elle baisser le chômage ? | Croissance vs chômage (loi d'Okun) : nuage, comparaison des deux liens, médianes annuelles |
| Q6 – Chômage ou inflation : lequel nuit le plus au bien-être ? | Effet sur le bonheur : régression avec/sans contrôle du revenu, nuage |
| Action – Quels pays surveiller ? | Pays à surveiller : stagflation (2 définitions), seuils, historique, export CSV ; KPI |

Constats : r de Phillips médian ≈ −0,10 en 1991–2000 et 2001–2010, ≈ −0,02 en 2011–2021 (aplatissement) ;
la loi d'Okun se vérifie dans 89 % des pays (r médian −0,43) contre 55 % pour Phillips ; à PIB/hab. égal,
+1 pt de chômage réduit le bonheur environ 6 fois plus que +1 pt d'inflation (−0,036 contre −0,006 sur 10).

## Mise en page et repères

Thème sombre unique (police Inter, cartes arrondies, palette validée pour fond sombre ; tous les jetons de couleur sont définis en tête de `app.py`, section « thème sombre »).

En haut, toujours visibles : la question de recherche, une rangée de **4 étapes** qui la découpe et donne chaque réponse
en une ligne (chaque étape a son onglet numéroté), puis 3 KPI pour l'**année affichée** (chômage, inflation, croissance).
Dessous, les 4 onglets des étapes, puis 3 onglets « Explorer » qui servent à vérifier les réponses (où, quel type de pays, un pays précis). Chaque onglet a une ligne « Filtres de l'onglet » (filtres locaux) :

| Onglet | Question | Filtres locaux |
|---|---|---|
| 📉 1 · Chômage vs inflation | Vont-ils ensemble ? Nuage, r par pays, par décennie, carte du r | période (1991–2021 ou une décennie) |
| 📈 2 · Croissance vs chômage | Qu'est-ce qui fait bouger le chômage ? (loi d'Okun) | période, décalage (même année / année suivante) |
| 🙂 3 · Effet sur le bonheur | Lequel fait le plus mal aux gens ? Régression + nuage | à revenu égal, variable en x, couleur |
| 🚨 4 · Pays à surveiller | Où frappent-ils en même temps ? Stagflation par année + tableau | définition, seuils, seulement les alertes |
| 🌍 Explorer · Carte | Où se trouvent les pays des étapes ? Carte + 10 premiers | indicateur, ordre du classement |
| 🧩 Explorer · Pays semblables | Le lien de l'étape 1 dépend-il du type de pays ? KMeans + tableau | nombre de profils k (2–6), axe x |
| 🔎 Explorer · Fiche pays | Les réponses des étapes pour un seul pays, vs sa région | pays affiché, indicateurs (4), médiane de la région |

En haut de chaque onglet, un encadré bleu pose sa question et donne la réponse en une ligne, recalculée selon les filtres. Les filtres de la barre latérale (année, régions, revenu,
pays) s'appliquent à **tous** les onglets ; une ligne au-dessus des onglets rappelle les filtres actifs.
Un clic sur un pays (carte, classement, nuage, tableau) l'ajoute au filtre Pays.

Couleurs d'état (couleur + icône + libellé, identiques partout) :

| | Chômage | Inflation | Croissance | Bonheur | Misère |
|---|---|---|---|---|---|
| ✓ Sain (vert) | < 5 % | 0–3 % (cible : 2 %) | ≥ 2 % | ≥ 6,5 | < 10 |
| ! À surveiller (jaune) | 5–10 % | 3–10 % | 0–2 % | 5–6,5 | 10–20 |
| ⚠ Préoccupant (rouge) | ≥ 10 % | > 10 % | < 0 % | < 5 | ≥ 20 |
| ↓ Déflation (bleu clair) | – | < 0 % | – | – | – |

▲▼ rouges quand la variation va dans le mauvais sens. r est toujours en bleu et traduit en mots (aucun lien / faible / modéré / fort).

## Composantes exigées

1. **Interactivité**
   - Filtres globaux (barre latérale, tous les onglets) : année, régions, groupes de revenu, pays (jusqu'à 8).
   - Filtres locaux dans chacun des 7 onglets (voir tableau ci-dessus).
   - Liens entre graphiques : un clic sur un pays l'ajoute au filtre Pays (et ouvre sa fiche depuis la carte, le classement ou le tableau) ; un clic sur une barre d'Alertes choisit l'année.
   - Tri : classement des 10 pays (ordre au choix), tableau triable et filtrable ; zoom et survol sur tous les graphiques.
2. **Aperçu des données** : 4 étapes résumées, 3 KPI avec repère et tendance, fiche pays, tendances (séries, décennies, médianes annuelles),
   comparaisons (carte, classement, région, profils, Okun vs Phillips, régression).
3. **Guide d'utilisation** : question de recherche en titre, onglets nommés par leur sujet, encadré question → réponse en tête de chaque onglet, légende des couleurs, bouton *Guide* (3 gestes + tableau des onglets).
4. **Action / décision** : alertes de stagflation (icône + libellé + couleur), pays semblables, écart à la région, export CSV.

Types de graphiques : carte choroplèthe, barres horizontales (classement, coefficients avec intervalles), nuages de points
(Phillips, Okun, bonheur, profils en échelle log), histogramme, barres, barres + ligne (Okun annuel), lignes (1 à 4 panneaux),
barres groupées, tableau, KPI.
