# Robustesse et trajectoire : deux chiffres officiels

Arbitrage de l'auteur du 26 septembre 2026, révision 2026-09-26-g. Vaut pour toutes les séries, Afrique comprise, sans renotation.

## Principe

Toute fiche porte deux chiffres, la **robustesse** et la **trajectoire depuis 2020**, avec la même visibilité et des échelles distinctes. La robustesse dit où en est le pays ; la trajectoire dit dans quel sens il va. Leur couple fait voir deux situations que la robustesse seule masque : un pays solide qui se fragilise, et un pays encore fragile qui se renforce.

Constat fondateur, simulation du 26 septembre 2026 sur vingt acteurs : les robustesses tenaient entre 2,7 et 3,8, les trajectoires s'étalaient de −100 à +87. L'Allemagne et la Pologne, à un dixième l'une de l'autre en robustesse, se séparaient de 115 en trajectoire.

Nom : « indice de trajectoire » dans la méthode et le MASTER ; « Trajectoire depuis 2020 » sur la page.

## Calcul

Chaque pilier vaut +1 s'il progresse depuis 2020, 0 s'il est stable, −1 s'il recule : c'est le champ `tr` du littéral `var DATA` (`up`, `flat`, `down`). On multiplie par le poids actuel du pilier (aucune seconde pondération), on additionne, on multiplie par 100 et on arrondit à l'entier le plus proche (`Decimal`, `ROUND_HALF_UP`, jamais `round()`).

L'échelle va de −100 (les neuf piliers reculent) à +100 (les neuf progressent). Un pilier dont la flèche n'est pas documentée est exclu, et le total est rapporté au poids restant, comme pour la robustesse. Un pilier noté « n.d. » garde sa flèche si elle est documentée. Le signe s'écrit toujours : +36, 0, −46.

## Libellé, déduit de la valeur affichée

| Valeur | Libellé |
|---|---|
| +50 à +100 | En nette amélioration |
| +15 à +49 | En amélioration |
| −14 à +14 | Stable ; ou Contrasté, si au moins deux piliers progressent et deux reculent |
| −49 à −15 | En dégradation |
| −100 à −50 | En nette dégradation |

## Quatre règles d'usage

1. **Une direction, pas une vitesse.** Une petite amélioration et une transformation majeure valent toutes deux +1 dans un pilier. Le chiffre ne s'écrit jamais comme une variation : ni signe %, ni « points », ni « le pays progresse de 36 ». Ce n'est pas une évolution de la robustesse.
2. **La période accompagne toujours le chiffre.** « Depuis 2020 » décrit une évolution cumulée. Un pays peut rester en progrès depuis 2020 tout en se dégradant depuis deux ans : quand la direction récente contredit le cumul, une ligne d'inflexion, jugement rédigé et daté, le dit sous le chiffre (« Depuis 2024 : en dégradation »). Pas de seconde série de flèches à ce stade (choix du 26 septembre 2026, révisable).
3. **Zéro ne signifie pas immobilité.** Des avancées et des reculs peuvent se compenser, d'où le libellé « Contrasté ». Les neuf flèches restent toujours visibles, dans la matrice niveau × tendance : elles expliquent le chiffre.
4. **Une flèche se documente comme une note.** Même point de départ (2020), observations datées au dernier millésime, règle constante d'une fiche à l'autre, écrites dans le champ `trx`. Une tendance inconnue ne devient jamais « stable » par défaut : elle est exclue. Les flèches de la simulation du 26 septembre 2026 sont un prototype, non publiables en l'état.

## Affichage

- Cartouche du hero, dans les deux volets, sur la même ligne que le score et avec le même repère visuel (arbitrage de l’auteur du 27 septembre 2026) : à côté de « 3,6 /5 » et de sa pastille de niveau, un bloc séparé par un filet vertical porte l’intitulé « Trajectoire depuis 2020 » en petites capitales, le chiffre dans le corps du score, puis une pastille du libellé (vert au-dessus de +14, rouge en dessous de −14, gris sinon). Aucune aide ni légende dans le hero, ni pour le score ni pour la trajectoire : l’échelle a sa rubrique « Comprendre l’échelle de robustesse », la trajectoire son explication dans la méthodologie.
- Explication, dans « Méthodologie et sources » des deux volets, sous le titre « Comment lire la trajectoire depuis 2020 » : texte pédagogique en « piliers », jamais « domaines ». Il dit, dans cet ordre : la robustesse dit où en est le pays, la trajectoire dans quel sens il évolue depuis 2020 ; chaque pilier compare 2020 à la dernière donnée et compte +1, 0 ou −1 ; chaque pilier pèse autant que dans le score, on additionne et on ramène le total entre −100 et +100 ; c’est une direction, pas une vitesse, et un résultat proche de 0 peut cacher des progrès et des reculs qui s’équilibrent ; les cinq libellés et leurs bornes ; enfin le décompte du pays (« Ici : 1 pilier progresse, 7 sont stables, 1 recule. »). La méthodologie du MASTER peut détailler la flèche retenue pour chaque pilier.
- Tableaux de classement d'une série : une colonne « Trajectoire depuis 2020 » à côté de la colonne « Robustesse ».
- Couleur : les verts et rouges des tendances, jamais la palette de l'échelle, réservée aux niveaux.

## Les quatre situations

Deux axes : robustesse à 3,0 (entrée de « Résilient sous contrainte »), trajectoire à +15 et −15.

| | Trajectoire ≥ +15 | Trajectoire ≤ −15 |
|---|---|---|
| **Robustesse ≥ 3,0** | Solide qui se renforce | Solide qui se fragilise |
| **Robustesse < 3,0** | Fragile qui se renforce | Fragile qui s'enfonce |

Un pays entre −14 et +14 se tient sur la ligne de partage, et la fiche le dit. Ces formules servent aux vues de série (classements, cartes, verdicts comparés) ; elles ne remplacent jamais le libellé du niveau.

## Règles de flèche par pilier (arbitrage du 26 septembre 2026, révision 2026-09-26-h)

Établies sur la revue des 81 flèches des neuf premières fiches d'Asie du Sud-Est : un même fait y était lu autrement d'un pays à l'autre. Elles valent pour toutes les séries et s'appliquent à toute fiche relivrée.

**A. Pilier IV, diplomatie : une mesure, pas une liste d'événements.**
1. Chaque série déclare dans son cadre une mesure régionale unique du pilier IV, comparée entre 2020 et la dernière édition. Asie : score « influence diplomatique » de l'indice Lowy de puissance en Asie (sur 100, mesure relative). Afrique, Europe et autres séries : mesure à déclarer dans leur cadre avant toute flèche IV.
2. La flèche ne bouge qu'au-delà d'un écart de 2 points ; en deçà, stable.
3. Pays non couvert en 2020 : seule compte une adhésion de plein droit à une organisation qui décide (ASEAN, OMC, Union africaine…) ; sinon, tendance non déterminée.
4. Ne comptent jamais : présidence tournante, initiative, déclaration, texte adopté, ouverture d'un média.

**B. Pilier VI, défense : le territoire d'abord.**
1. La flèche suit le contrôle du territoire et la menace : combats, pertes, incidents, datés en 2020 et dans la période récente.
2. Un équipement ne fait monter la flèche que s'il apporte une capacité absente en 2020 et opérationnelle. Le remplacement ou la modernisation d'une capacité existante ne compte pas.

**C. Pilier VII, innovation : le rang confirmé par les moyens.**
1. Le rang de l'indice mondial de l'innovation (OMPI) ne fait bouger la flèche qu'à partir de dix rangs d'écart entre 2020 et la dernière édition.
2. Il faut en outre qu'une mesure des moyens (dépense de recherche en part du PIB, chercheurs) n'aille pas en sens contraire ; si elle le contredit, stable.
3. Sans rang disponible, la mesure des moyens suffit.

**D. Pilier III, démographie et capital humain : deux mesures.**
1. Deux mesures obligatoires, 2020 et récente : une démographique (fécondité ou part des 65 ans et plus), une de capital humain (formation ou santé).
2. Même sens : la flèche suit. Sens opposés : stable, sauf fécondité inférieure à 1,3 enfant par femme (très basse fécondité), où le recul l'emporte.
3. La justification (`trx`) nomme les deux mesures et dit laquelle décide.

> *Une flèche se juge sur la même règle d'un pays à l'autre, ou elle ne se compare pas.*

## Contrôle mécanique

`derive-public.py` porte la garde « la trajectoire depuis 2020 affichée est celle des neuf flèches du dossier ». Elle ne s'éveille que si l'un des deux volets affiche « Trajectoire depuis 2020 : N » : les fiches publiées avant cette révision ne sont pas touchées. Elle refait le calcul depuis les champs `tr` du MASTER, vérifie le libellé, exige un `trx` pour chaque flèche comptée, refuse « % » et « points » accolés au chiffre, et compare les deux volets. Éprouvée le 26 septembre 2026 sur le Timor oriental (−26, En dégradation) : le cas juste passe ; un signe inversé, un « % », un libellé faux et une flèche sans justification sont refusés.

Pour les fiches déjà publiées, l'indice s'ajoute à leur prochaine relivraison, après vérification de leurs flèches.

> *La robustesse dit où en est le pays ; la trajectoire dit dans quel sens il va.*
