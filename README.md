# Comment vont les pays du monde ? Au-delà du PIB (1991–2021)

Tableau de bord interactif (Panel + Plotly) — SDS3786, Automne 2026.
Rayane Slimane-Kadi · Mohamed Elsobky

**Version en ligne (aucune installation) :** https://rskadi.github.io/sds3786-dashboard/

**Question centrale :** au-delà du PIB, comment vont les pays ? Le tableau de bord garde la question de départ
(chômage et inflation vont-ils ensemble ?) et l'élargit à 5 autres dimensions : revenu, santé, développement humain,
égalité, environnement. **6 sections, chacune avec ses propres variables et ses propres filtres.**

## Lancer

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python prepare_data.py      # data/raw -> data/clean
.venv/bin/panel serve app.py --show   # http://localhost:5006/app
```

GitHub Pages : `./build_pages.sh` reconstruit `docs/` (Python dans le navigateur via Pyodide).

## Données : 3 jeux

| Jeu | Source | Contenu |
|---|---|---|
| JD1 | Kaggle *Unemployment dataset* (Banque mondiale / OIT) | chômage, 1991–2021 |
| JD2 | Kaggle *Global Dataset of Inflation* (Banque mondiale) | inflation globale, alimentaire, énergie |
| JD3 | PNUD, *HDR 2023-24 Composite indices complete time series* — **un seul grand jeu** (206 × 1 076) | IDH, espérance de vie, scolarité, RNB/hab., inégalités, genre, CO₂, empreinte matérielle, population, région, groupe IDH |

Jointure sur ISO3 + année → 177 pays, 5 487 lignes, 32 colonnes (`data/clean/panel.csv`).
`data/clean/countries.csv` : 1 ligne par pays, classification du groupe IDH et profils KMeans (k = 2 à 6).

## Les 6 sections

| Section | Question | Filtres de la section |
|---|---|---|
| 1 · Chômage vs inflation | Vont-ils ensemble ? (Phillips) | période, type d'inflation, seuil de stagflation |
| 2 · Revenu et croissance | Les pays pauvres rattrapent-ils les riches ? | année, début de la période, seuil de récession |
| 3 · Santé | Vit-on plus longtemps ? | sexe, regroupement, année, seuil de mortalité maternelle |
| 4 · Développement humain | L'économie suffit-elle à prédire l'IDH ? (forêt aléatoire) | indicateur, année, erreurs du modèle |
| 5 · Égalité et genre | Les femmes ont-elles la même place ? | année, ordre, nombre de pays |
| 6 · Environnement et profils | Peut-on bien vivre sans trop polluer ? (KMeans) | k, axe x, objectif CO₂ |

Filtres globaux (barre latérale) : régions, groupes IDH, pays. En haut : 6 indicateurs clés (un par section) en vert / jaune / rouge.

Méthodes et bibliothèques, étape par étape : voir **[METHODES.md](METHODES.md)**.

## Fichiers

| Fichier | Rôle |
|---|---|
| `prepare_data.py` | nettoyage, melt, jointure, contrôle des noms (texte), imputation (interpolation + régression), classification, KMeans |
| `app.py` | tableau de bord (6 sections) |
| `analyse_donnees.ipynb` | toutes les étapes pas à pas : AED, nettoyage, imputation, chiffres des 6 sections, forêt aléatoire, KMeans, analyse géospatiale (carte), vérification |
| `presentation/` | diapos (PDF + HTML source), captures d'écran, script |

ChatGPT et Claude ont été utilisés pour aider à la rédaction du code Python.
