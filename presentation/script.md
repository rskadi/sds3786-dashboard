# Script : présentation de 4 minutes

**Partage :** Rayane parle pendant les diapos 1 à 4 (≈ 2 min), Mohamed pendant les diapos 5 à 8 (≈ 2 min).
**Total :** ≈ 560 mots, soit environ 4 minutes. Chronométrez-vous une fois : s'il faut couper, raccourcissez la diapo 2.

**Le fil :** une question (chômage et inflation vont-ils ensemble, et lequel fait le plus mal ?), découpée en 4 étapes, une par onglet numéroté. La croissance et le bonheur répondent aux étapes 2 et 3. Les 3 onglets « Explorer » servent à vérifier les réponses.

---

## Diapo 1 · Titre (Rayane, ~20 s)

Bonjour, je suis Rayane, et voici Mohamed. Notre tableau de bord répond à une question : le chômage et l'inflation vont-ils ensemble, et lequel des deux fait le plus mal ? Il s'adresse aux étudiants en économie, aux journalistes et aux analystes de politiques publiques, sur 180 pays de 1991 à 2021.

## Diapo 2 · Vue d'ensemble (Rayane, ~35 s)

*(Montrer les numéros.)* **Un** : à gauche, l'année et les filtres globaux, valables partout. **Deux** : sous la question, quatre cartes découpent la réponse en étapes, chacune avec sa réponse. **Trois** : juste dessous, trois onglets « Explorer » servent à vérifier ces réponses. **Quatre** : puis trois indicateurs de l'année, en vert, jaune ou rouge. **Cinq** : les onglets 1 à 4 sont les étapes. **Six** : chaque onglet a ses propres filtres, **sept** : et un encadré bleu qui pose sa question et donne la réponse, recalculée selon les filtres.

## Diapo 3 · Quatre étapes, trois onglets pour vérifier (Rayane, ~25 s)

Les quatre premiers onglets répondent à la question, une étape chacun ; c'est pour les étapes 2 et 3 qu'on a ajouté la croissance et le bonheur. Les trois onglets « Explorer » servent à vérifier : la carte montre où sont ces pays ; les pays semblables, regroupés par KMeans, montrent que le lien de l'étape 1 existe surtout dans les pays à inflation élevée et volatile ; et la fiche pays donne les réponses pour un seul pays. On passe maintenant les quatre étapes.

## Diapo 4 · Étape 1 (Rayane, ~40 s)

Étape 1 : quand le chômage monte, l'inflation baisse-t-elle ? L'encadré bleu répond tout de suite : pas vraiment. Le nuage montre un point par pays, le chômage en x et l'inflation en y, et la tendance est plate. Le graphique à droite mesure le lien dans chaque pays : seulement 55 % vont dans ce sens, en bleu. Et par décennie, le lien s'affaiblit : −0,10, puis −0,02 après 2011. L'utilisateur choisit la période, et un clic sur un point ajoute le pays.

Si l'inflation n'explique pas le chômage, qu'est-ce qui l'explique ? Je laisse Mohamed répondre avec l'étape 2.

## Diapo 5 · Étape 2 (Mohamed, ~30 s)

Merci. Étape 2 : si l'inflation n'explique pas le chômage, qu'est-ce qui l'explique ? C'est pour ça qu'on a ajouté la croissance du PIB. La réponse : la croissance, dans 89 % des pays ; quand l'économie accélère, le chômage baisse. Les barres comparent les deux liens : 89 % contre 55 %. Et la série annuelle montre les chutes de croissance en 2009 et 2020, avec le chômage qui monte. On peut choisir la période, et regarder l'effet la même année ou l'année suivante.

## Diapo 6 · Étape 3 (Mohamed, ~40 s)

Étape 3 : lequel fait le plus mal aux gens ? Pour le mesurer, on a ajouté le bonheur, de 0 à 10. La réponse est en haut : le chômage, environ six fois plus.

Le graphique de gauche le montre : +1 point de chômage coûte 0,036 point de bonheur, contre 0,006 pour +1 point d'inflation. Le trait gris est la marge d'erreur. À droite, le détail par pays, coloré par revenu. On a aussi ajouté le PIB par habitant pour la case « À revenu égal » : si on la décoche, l'inflation paraît pire, parce que les pays pauvres ont à la fois plus d'inflation et moins de bonheur.

## Diapo 7 · Étape 4 (Mohamed, ~35 s)

Étape 4 : où le chômage et l'inflation frappent-ils en même temps ? C'est la stagflation : une inflation forte et une économie qui ralentit. L'encadré donne la réponse pour l'année choisie : cinq pays en 2021, avec leurs noms. Les barres comptent ces pays chaque année, avec les crises annotées : le pic de 1996 et le retour en 2020 avec la COVID.

L'utilisateur règle les seuils, choisit la définition (chômage en hausse ou croissance sous 1 %) et clique sur une barre pour changer d'année. Le tableau classe les pays par gravité et s'exporte en CSV.

## Diapo 8 · Conclusion (Mohamed, ~20 s)

En résumé : la courbe de Phillips (chômage contre inflation) existe dans un peu plus de la moitié des pays, mais elle est faible et s'affaiblit. La loi d'Okun (la croissance fait baisser le chômage), elle, se vérifie dans 89 % des pays. Et pour le bien-être, c'est le chômage qui coûte le plus. Venez l'essayer pendant la démo. Merci !

---

### Si on vous pose une question

- **Pourquoi le PIB et le bonheur, si la question porte sur chômage et inflation ?** Ils répondent aux étapes 2 et 3. Le PIB montre ce qui fait vraiment bouger le chômage, puisque l'inflation ne le fait pas. Le bonheur montre lequel des deux coûte le plus aux gens.
- **À quoi servent les onglets « Explorer » ?** À vérifier les réponses. La carte montre où sont les pays. Les pays semblables (clustering KMeans) montrent que le lien de l'étape 1 dépend du type de pays : il est net dans 89 % des pays à inflation élevée et volatile. La fiche pays donne les réponses des étapes pour un seul pays.
- **Pourquoi « r » ?** C'est la corrélation entre deux séries, de −1 à +1. Près de 0, il n'y a pas de lien. Un r négatif entre chômage et inflation veut dire qu'ils vont en sens inverse : c'est la courbe de Phillips.
- **Pourquoi « à revenu égal » ?** Les pays pauvres ont plus d'inflation *et* moins de bonheur. Sans tenir compte du revenu, on attribuerait à l'inflation un effet qui vient de la pauvreté.
- **Stagflation ?** Une inflation au-dessus du seuil (10 % par défaut) avec un ralentissement : un chômage en hausse de plus de 0,2 point, ou une croissance sous 1 %.
