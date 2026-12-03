# Script : présentation de 4 minutes (9 diapos)

**Partage :** Rayane : diapos 1 à 4 (≈ 2 min) · Mohamed : diapos 5 à 9 (≈ 2 min).

## 1 · Titre (Rayane, ~15 s)
Bonjour, je suis Rayane, et voici Mohamed. Notre tableau de bord demande : comment vont les pays du monde, au-delà du PIB ? 177 pays, de 1991 à 2021. Il s'adresse aux étudiants, journalistes et analystes de politiques publiques.

## 2 · Vue d'ensemble (Rayane, ~35 s)
Un : à gauche, les filtres globaux (région, groupe IDH, pays) valent pour tout le tableau. Deux : six indicateurs clés, un par section, en vert, jaune ou rouge. Trois : six onglets, six sections, chacune avec ses propres variables. Quatre : chaque section a ses propres filtres, qui ne changent qu'elle. Cinq : l'encadré bleu pose la question et donne la réponse, recalculée selon les filtres.

## 3 · Les données (Rayane, ~35 s)
Avant, on avait cinq petits jeux. Maintenant, trois : le chômage et l'inflation de Kaggle, et un seul grand jeu du PNUD, le Rapport sur le développement humain, avec 1 076 colonnes. On l'a nettoyé (encodage, agrégats retirés), passé en format long, joint par code ISO3 et année, en vérifiant les noms de pays par similarité de texte. On a comblé les petits trous par interpolation et l'IDH manquant par régression.

## 4 · Six sections (Rayane, ~25 s)
Chaque section répond à une question avec ses propres variables : chômage et inflation, revenu et croissance, santé, développement humain, égalité des genres, environnement. Mohamed va vous en montrer quatre.

## 5 · Section 1 (Mohamed, ~30 s)
On a gardé notre question de départ : chômage et inflation vont-ils ensemble ? Pas vraiment : r médian de −0,05, seulement 56 % des pays vont en sens inverse. La zone rouge signale la stagflation ; on règle son seuil, la période et le type d'inflation.

## 6 · Section 3 (Mohamed, ~25 s)
Santé : on vit quatre ans de plus qu'en 1991, avec un recul visible en 2020. Mais 54 pays restent en rouge pour la mortalité maternelle. On choisit femmes ou hommes, région ou groupe IDH, l'année et le seuil d'alerte.

## 7 · Section 4 (Mohamed, ~30 s)
Développement humain : une forêt aléatoire devine le groupe IDH de 77 % des pays sans jamais voir la santé ni l'éducation ; le revenu compte le plus. La matrice de confusion montre les erreurs, et une case n'affiche que celles-là. Les inégalités enlèvent en moyenne 19 % de l'IDH.

## 8 · Section 6 (Mohamed, ~25 s)
Environnement : KMeans regroupe les pays selon leur CO₂, leur empreinte matérielle et leur IDH planétaire. La zone verte, développé et sobre, est presque vide : un seul pays sur 60. On choisit k, l'axe et l'objectif de CO₂.

## 9 · Conclusion (Mohamed, ~15 s)
En résumé : chômage et inflation sont à peine liés, on vit plus longtemps, mais presque aucun pays très développé ne reste sobre en carbone. Venez essayer les six sections pendant la démo. Merci !
