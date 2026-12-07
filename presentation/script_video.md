# Script vidéo · Rapport technique (10 à 12 minutes)

**Comment l'utiliser :** lisez à voix haute, à un rythme normal. ≈ 1 650 mots, soit environ 11 minutes de parole avec les clics de démo : chronométrez une fois pour rester sous 12 minutes.
**4 clips, à coller dans cet ordre :**
1. **Intro, ensemble à la caméra** (diapo 1) : Rayane parle, puis Mohamed.
2. **Rayane seul** (diapos 2 à 8) : motivation, données, nettoyage, survol, maquette, composantes.
3. **Mohamed seul** (diapos 9 à 15) : les 6 sections et les ressources.
4. **Conclusion, ensemble à la caméra** (diapo 16) : Rayane parle, puis Mohamed.

`[DIAPO]` = montrer une diapo · `[DÉMO]` = montrer le tableau de bord en direct · `[CAMÉRA]` = vos deux visages visibles.

---

# CLIP 1 · INTRO, ENSEMBLE À LA CAMÉRA (diapo 1)

## 1 · Titre, équipe, utilisateurs (≈ 20 s)

`[CAMÉRA, les deux visages + DIAPO titre]`

**RAYANE :**

> Bonjour, je suis Rayane Slimane-Kadi. Notre projet s'appelle « Comment vont les pays du monde ? Au-delà du PIB ».

**MOHAMED :**

> Et moi, je suis Mohamed Elsobky. Notre tableau de bord s'adresse aux étudiants en économie, aux journalistes et aux analystes de politiques publiques, qui veulent comparer des pays sans manipuler eux-mêmes les données.

---

# CLIP 2 · RAYANE SEUL (diapos 2 à 8)

## Motivation (≈ 30 s) — RAYANE

`[DIAPO motivation]`

> On résume souvent un pays avec un seul chiffre, le PIB. Mais un pays, c'est aussi l'emploi, les prix, la santé, l'éducation, la place des femmes et l'environnement. Notre tableau de bord met ces six dimensions côte à côte, pour 177 pays, de 1991 à 2021.
>
> Un tableau de bord interactif est idéal pour ça : il y a trop de pays, d'années et d'indicateurs pour un graphique fixe. L'utilisateur choisit sa région, sa période et son indicateur, et le tableau répond à sa question.

---

## 2 · Jeux de données et analyse exploratoire (≈ 2 min 30)

### Les jeux de données et l'AED — RAYANE

`[DIAPO données]`

> On utilise trois jeux de données qui se complètent :
> - Sur Kaggle, le **chômage** de la Banque mondiale et de l'OIT, de 1991 à 2021.
> - Toujours sur Kaggle, le **Global Dataset of Inflation** de la Banque mondiale. On garde l'inflation globale, alimentaire et de l'énergie.
> - Le **Rapport sur le développement humain 2023-2024 du PNUD** : plus de mille colonnes, dont on garde 20 variables, comme l'IDH, l'espérance de vie, la scolarité, le revenu par habitant, l'égalité femmes-hommes et le CO₂.
>
> Les deux premiers donnent l'économie à court terme. Le PNUD donne tout le reste, plus la région et le groupe de développement de chaque pays, qui servent à nos filtres.

`[DIAPO AED]`

> Pour l'analyse exploratoire, on a regardé les dimensions, les types, le pourcentage de valeurs manquantes et les distributions. L'inflation et le CO₂ sont très asymétriques : quelques pays ont des valeurs énormes, comme l'hyperinflation au Venezuela. Dans le tableau de bord, on masque donc l'inflation au-dessus de 50 %, et on utilise une échelle logarithmique pour le revenu et le CO₂.

### Nettoyage, doublons, imputation — RAYANE

`[DIAPO nettoyage]`

> Pour le nettoyage, on a d'abord lu chaque fichier avec le bon encodage : l'inflation est en latin-1, sinon « Côte d'Ivoire » devient illisible. On a passé les tableaux du format large, une colonne par année, au format long, une ligne par pays et par année. On a retiré les agrégats comme « Monde », puis joint les trois jeux sur le code pays ISO3 et l'année.
>
> Pour vérifier la jointure et éviter les doublons, on a comparé les noms de pays avec une mesure de similarité de texte. 13 paires avaient des noms différents, comme « Kyrgyz Republic » et « Kyrgyzstan ». On les a vérifiées à la main : toutes étaient correctes.
>
> Pour l'imputation, on a interpolé seulement les trous de deux ans ou moins, soit 42 valeurs d'inflation. Les trous plus longs restent vides. Et on a complété 4 valeurs d'IDH avec une régression linéaire sur ses composantes, avec un R² de 0,999. Au final : 177 pays, 31 ans, 5 487 lignes et 32 colonnes.

---

## 3 · Survol du tableau de bord (≈ 1 min 15) — RAYANE

`[DÉMO : page d'accueil]`

> Voici le tableau de bord, fait en Python avec Panel et Plotly, et en ligne sur GitHub Pages.
>
> La disposition va du général au détail. En haut, six indicateurs clés, un par section. À gauche, les filtres globaux, région, groupe de développement et pays, qui changent toutes les sections. Au centre, six onglets. Chaque onglet a ses propres filtres, un encadré qui pose la question et donne la réponse, puis les graphiques.
>
> `[DIAPO maquette]`
>
> Voici la maquette de notre proposition. On a gardé la structure : le titre et le bouton Guide en haut, les filtres à gauche, les indicateurs clés, puis la carte, le nuage de points et les séries temporelles, et l'alerte de stagflation. Ce qui a changé : on est passés d'une seule question, chômage et inflation, à six sections en onglets, avec un troisième jeu de données, celui du PNUD. On a six indicateurs clés au lieu de trois, en vert, jaune ou rouge, 19 graphiques au lieu de quatre, des filtres propres à chaque section, et deux méthodes du cours en plus : la forêt aléatoire et KMeans. Bref, plus de thèmes et beaucoup plus d'interactivité.
>
> `[DIAPO composantes]`
>
> On retrouve les quatre composantes :
> - **La vue d'ensemble** : les indicateurs clés.
> - **L'interactivité** : les filtres, le survol et le zoom.
> - **L'aide à l'utilisateur** : le bouton Guide, les encadrés question-réponse et la légende.
> - **L'aide à la décision** : un code couleur, vert, jaune ou rouge, et des seuils d'alerte réglables.
>
> Pour l'apparence, on a choisi un thème sombre et sobre, parce que c'est un outil d'analyse : les couleurs vives sont réservées aux signaux.
>
> Mohamed va maintenant vous présenter les six sections du tableau de bord.

---

# CLIP 3 · MOHAMED SEUL (diapos 9 à 15)

## 4 · Explication des panneaux (≈ 6 min)

### Section 1 · Chômage vs inflation — MOHAMED

`[DÉMO : onglet 1]`

> Première section : est-ce que le chômage et l'inflation vont ensemble ? En théorie, l'inflation baisse quand le chômage monte.
>
> - Le **nuage de points** montre chaque pays pour chaque année, coloré par décennie, avec une droite de tendance. La zone rouge, c'est la stagflation : inflation forte et chômage au-dessus de 10 %.
> - L'**histogramme** montre la corrélation de Pearson, r, calculée pays par pays.
> - La **carte choroplèthe** place ce r sur le monde. C'est notre analyse de données géographiques, jointe par le code ISO3.
>
> `[DÉMO : changer la période, puis l'inflation « Énergie »]` On choisit la période, le type d'inflation et le seuil de stagflation. La réponse : pas vraiment de lien. Le r médian est de −0,05, et seulement 56 % des pays vont en sens inverse.

### Section 2 · Revenu et croissance — MOHAMED

`[DÉMO : onglet 2]`

> Deuxième section : les pays pauvres rattrapent-ils les pays riches ?
>
> - La **carte** montre le revenu par habitant, sur une échelle logarithmique : d'environ 700 dollars au Soudan du Sud à plus de 90 000 au Qatar.
> - Le **nuage de convergence** met le revenu de départ en x et la croissance moyenne ensuite en y. La tendance descend : les pays plus pauvres ont grandi un peu plus vite, avec un r de −0,26.
> - Le **diagramme à barres** est une série temporelle de la croissance médiane chaque année, avec les récessions en rouge. En 2020, avec la COVID, 85 % des pays étaient en récession.
>
> `[DÉMO : « Depuis 2011 »]` On choisit l'année, le début de la période et le seuil de récession.

### Section 3 · Santé — MOHAMED

`[DÉMO : onglet 3]`

> Troisième section : vit-on plus longtemps ?
>
> - Le **graphique linéaire** suit l'espérance de vie médiane par région ou par groupe de développement. C'est une analyse de série temporelle. Elle passe de 67,7 à 71,7 ans, avec une baisse visible en 2020.
> - Le **nuage de points** croise les naissances chez les adolescentes et la mortalité maternelle, avec la population comme taille. En rouge, les 54 pays au-dessus du seuil d'alerte.
> - Le **graphique en haltères** montre les plus grands écarts d'espérance de vie entre femmes et hommes.
>
> `[DÉMO : « Femmes », puis « Par groupe IDH »]` On choisit le sexe, le regroupement, l'année et le seuil.

### Section 4 · Développement humain — MOHAMED

`[DÉMO : onglet 4]`

> Quatrième section : le développement humain progresse-t-il, et l'économie suffit-elle à le prédire ?
>
> - La **carte** montre l'IDH ou la scolarité. L'IDH médian passe de 0,630 à 0,730.
> - Le **nuage de points** compare l'IDH à l'IDH ajusté aux inégalités. En médiane, les inégalités enlèvent 19 % de l'IDH.
> - Ensuite, la **classification**. Une forêt aléatoire devine le groupe de développement d'un pays sans la santé ni l'éducation : seulement le revenu, le CO₂, l'empreinte matérielle, l'inflation et le chômage. Avec une validation croisée à cinq plis, elle a raison pour 77 % des pays.
>   - La **matrice de confusion** montre ses erreurs.
>   - Le **diagramme à barres** montre que le revenu compte le plus, 43 %, et le chômage le moins.
>
> `[DÉMO : cocher « Seulement les erreurs »]` On choisit l'indicateur, l'année, et on peut n'afficher que les erreurs.

### Section 5 · Égalité et genre — MOHAMED

`[DÉMO : onglet 5]`

> Cinquième section : les femmes ont-elles la même place que les hommes ?
>
> - Le **graphique en haltères** compare le taux d'activité des femmes, en rose, et des hommes, en bleu. En rouge, les écarts de plus de 30 points, comme au Yémen : 6 % des femmes contre 65 % des hommes.
> - Le **graphique linéaire** suit les femmes au parlement par région, avec la ligne de parité à 50 %. Toutes progressent, aucune n'y est.
> - La **carte** montre l'indice d'inégalité de genre du PNUD, où zéro veut dire égalité.
>
> `[DÉMO : « Plus petits écarts »]` On choisit l'année, l'ordre et le nombre de pays. En médiane, l'écart d'activité est de 16 points.

### Section 6 · Environnement et profils — MOHAMED

`[DÉMO : onglet 6]`

> Dernière section : peut-on bien vivre sans trop polluer ?
>
> On a fait un **clustering KMeans** sur le CO₂, l'empreinte matérielle et l'IDH ajusté aux pressions planétaires, standardisés. On a comparé le score de silhouette de k = 2 à 6, et on garde k = 4 par défaut, parce que les groupes sont lisibles : d'environ 0,3 à 17 tonnes de CO₂ par habitant.
>
> - Le **nuage de points** place chaque pays selon son développement et ses émissions, coloré par profil, avec une ligne d'objectif de CO₂.
> - Le **tableau** résume chaque profil.
> - Le **graphique linéaire** suit les émissions dans le temps.
>
> `[DÉMO : changer k, puis l'objectif]` La réponse : seulement 1 pays à développement très élevé sur 60 émet moins de 2 tonnes par habitant.

---

## 5 · Ressources (≈ 30 s) — MOHAMED

`[DIAPO ressources]`

> Pour le domaine, on s'est appuyés sur la documentation du PNUD sur l'IDH et sur la Banque mondiale. Pour les outils, sur les documentations et tutoriels de Panel, Plotly et scikit-learn. Et pour la conception, sur les exemples de la galerie Panel et les conseils vus en cours. Tous les liens sont sur la diapo.

---

---

# CLIP 4 · CONCLUSION, ENSEMBLE À LA CAMÉRA (diapo 16)

## 6 · Conclusion et travail futur (≈ 1 min)

`[CAMÉRA, les deux visages + DIAPO conclusion]`

**RAYANE :**

> Pour conclure, on a joint trois jeux de données en un panel de 177 pays sur 31 ans, et on a utilisé l'analyse exploratoire, la classification, le clustering et l'analyse géographique. On a appris qu'un pays ne se résume pas à un chiffre : le chômage et l'inflation ne vont pas vraiment ensemble, la santé et le revenu progressent, mais l'égalité et l'environnement restent loin du but.

**MOHAMED :**

> Avec plus de temps, on ajouterait des prévisions de séries temporelles, par exemple pour l'espérance de vie ou le CO₂.
>
> En classe, nos collègues ont apprécié la variété des graphiques, l'interactivité rapide et fluide, et les signaux de couleur. Ils nous ont suggéré plus de contraste pour le thème sombre et les filtres, des seuils d'alerte plus explicites, et des explications longues dans des sections qu'on peut replier. Ce seront nos prochaines améliorations.
>
> Le notebook, les données et les instructions sont dans notre dépôt GitHub. Merci de nous avoir écoutés !

---

### Avant d'enregistrer

- **Vrais liens sur la diapo ressources**, par exemple :
  - panel.holoviz.org
  - plotly.com/python
  - scikit-learn.org
  - hdr.undp.org/data-center
  - les deux pages Kaggle
- **Chronométrer une fois.** Si ça dépasse 12 minutes, raccourcissez les démos, pas les explications.
- **Nommer chaque graphique** (« graphique linéaire », « carte choroplèthe », « nuage de points ») : la grille le demande.
