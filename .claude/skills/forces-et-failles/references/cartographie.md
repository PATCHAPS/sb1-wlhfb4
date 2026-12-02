# Cartographie SAPERE

### 5.3 Toute carte est en projection Equal Earth

**Règle éditoriale : employer Equal Earth pour les cartes SAPERE, et non Mercator.** La nomenclature régionale et les palettes sont celles des références du continent traité.

Formules Equal Earth, avec A1 = 1.340264, A2 = −0.081106, A3 = 0.000893, A4 = 0.003796, λ en radians depuis le méridien central et φ la latitude en radians :

```
θ = arcsin(√3/2 · sin φ)
x = 2√3 · λ · cos θ / (3 · (9·A4·θ⁸ + 7·A3·θ⁶ + 3·A2·θ² + A1))
y = A4·θ⁹ + A3·θ⁷ + A2·θ³ + A1·θ        (y vers le haut : inverser pour le SVG)
```

Le méridien central se choisit par continent : **19° E pour l'Afrique**, **84° E pour l'Asie** telle que la série la définit. Même projection, cisaillement réduit aux marges est et ouest. L'Asie couvre environ 120° de longitude contre 70° pour l'Afrique : le cisaillement y est plus sensible sans empêcher une carte unique, à condition que la Russie reste hors série (voir `references/regions-asie.md`).

**Reprendre un tracé SVG existant dont la projection est inconnue.** Ne jamais supposer : la retrouver par ajustement. Prendre les bornes géographiques connues d'une dizaine de pays (lon/lat min et max), mesurer la `getBBox()` du tracé correspondant, et ajuster par moindres carrés `x = a·lon + b` puis, pour l'ordonnée, comparer l'ajustement équirectangulaire `y = c·lat + d` à l'ajustement mércatorien `y = c·ln(tan(π/4 + φ/2)) + d`. Le résidu tranche sans ambiguïté (dans le cas traité le 12 septembre 2026 : rms 3,7 px en équirectangulaire contre 0,8 px en Mercator). Une fois la projection d'origine connue, inverser vers lon/lat puis reprojeter chaque point en Equal Earth. Les tracés de ce type sont des polylignes `M`/`L`/`Z` : la conversion est purement mécanique.

**LA PALETTE DE L'ÉCHELLE EST RÉSERVÉE À LA MESURE (norme du 24 septembre 2026).** Les cinq couleurs canoniques `#14532D`, `#5F7A1A`, `#1E5C99`, `#D35400`, `#111111` disent un niveau de puissance, et rien d'autre. Les employer pour colorier des régions, des zones ou toute autre catégorie fait lire une mesure là où il n'y en a pas : une sous-région coloriée en `#D35400` sera comprise comme « fragile ». Toute carte de référence, qui nomme sans mesurer, emploie une **palette catégorielle distincte, validée avant emploi** : écart minimal exigé de 8 en vision déficiente et 15 en vision normale, toutes paires confrontées, les trois daltonismes simulés. Pour l'Asie, la palette validée figure dans `references/regions-asie.md`. Et le nom de chaque catégorie se pose sur la carte en plus de la légende : la couleur seule n'identifie jamais.

---



## Exécution locale

`construire(..., contours=CHEMIN)` reçoit un jeu vectoriel dont le CRS est déclaré et dont les codes figurent dans `iso_a3` ou `ADM0_A3`. Le script reprojette en EPSG:4326 avant Equal Earth. Ne pas dépendre de l’ancien jeu intégré à GeoPandas. Un contour absent exige un symbole ponctuel aux coordonnées vérifiées.

Asie : méridien central 84° E pour la carte continentale ; le voisinage d’un pays utilise un cadrage adapté. La carte `assets/asie-perimetre-retenu.html` illustre les 47 pays et cinq sous-régions du référentiel. Les couleurs régionales n’expriment aucune note.


**Îles trop petites pour être dessinées.** Cap-Vert, Seychelles, Maurice, Comores et São Tomé-et-Príncipe en Afrique, Singapour, les Maldives et Bahreïn en Asie, sont infra-pixels à l'échelle continentale. Les poser en **symboles ponctuels à leurs coordonnées réelles** (disque de la couleur de leur région sur une carte de référence ou de leur classe sur une carte de robustesse, halo fin, label), jamais dans des cartouches en marge : un cartouche déplace le pays hors de sa géographie et coûte la lecture d'ensemble. Ajouter une zone de clic transparente d'au moins 11 px de rayon, sans quoi l'île est intouchable à la souris comme au doigt.

Pour les cartes de référence, utiliser la palette catégorielle du chapitre « Palette des sous-régions » de `references/regions-asie.md`. Les mêmes valeurs sont disponibles dans le champ `couleur` de `references/pays-asie.json` ; l’audit vérifie leur concordance. Les couleurs de robustesse restent réservées aux cartes qui montrent des notes. Inscrire chaque nom de région sur la carte, en plus de la légende. Russie, Turquie et Chypre sont hors série et ne prennent pas une couleur de région asiatique.

