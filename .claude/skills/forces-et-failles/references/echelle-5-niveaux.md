# Échelle de robustesse à 5 niveaux SAPERE

## Principes

L'échelle mesure la **robustesse si un choc survient**, pas la richesse ni le potentiel.
Un pays peut être riche et fragile (Nigeria) ou pauvre et résilient (Botswana).

Le score global = somme pondérée des 9 piliers (voir `grille-9-piliers-v2.md` pour la pondération : 13,5 % × 4 piliers structurants, 9 % × 4 piliers de contexte, 10 % Autonomie stratégique). Le label qualitatif est **déterminé par le score**, pas par jugement.

---

## Les 5 niveaux

### Niveau 1 — Solidement ancré (4,0 - 5,0)
**Couleur CSS** : `#14532D` (vert sapin)
**Fond chip** : `rgba(20,83,45,0.1)` / **Bordure** : `rgba(20,83,45,0.25)`

Capacités structurelles prouvées sur la durée. Absorbe les chocs sans risque de basculement systémique.
Les vulnérabilités résiduelles sont gérées et ne menacent pas la stabilité d'ensemble.

**Exemples africains** : Botswana, Maurice, Maroc (sous conditions)
**Exemple historique fourni** : aucun des 54 pays africains de la série 2025 n’atteignait 5,0. Ce constat ne fixe aucune borne pour une autre série ou un autre millésime.

---

### Niveau 2 — Résilient sous contrainte (3,0 - 3,9)
**Couleur CSS** : `#5F7A1A` (vert-kaki olive)
**Fond chip** : `rgba(95,122,26,0.1)` / **Bordure** : `rgba(95,122,26,0.25)`

Forces et faiblesses en tension, le système tient par ses propres moyens sans béquille externe
indispensable. Trajectoire indéterminée à 24 mois. Surveillance requise sur 2 à 3 piliers.

**Exemples** : Afrique du Sud (3,0), Kenya (estimé 3,1), Sénégal (estimé 3,0)

---

### Niveau 3 — Sous tension structurelle (2,5 - 2,9)
**Couleur CSS** : `#1E5C99` (bleu)
**Fond chip** : `rgba(30,92,153,0.1)` / **Bordure** : `rgba(30,92,153,0.25)`

Plusieurs piliers en déficit simultané. Le système tient grâce à une rente externe, une béquille
politique ou un acteur stratégique unique. Risque de basculement à 12-24 mois si la béquille cède.

**Exemples** : Égypte (2,6), Côte d'Ivoire (estimé 2,7), Éthiopie (estimé 2,5)

---

### Niveau 4 — Fragile et dépendant (1,5 - 2,4)
**Couleur CSS** : `#D35400` (rouge-vif)
**Fond chip** : `rgba(211,84,0,0.1)` / **Bordure** : `rgba(211,84,0,0.25)`

Vulnérabilités existentielles sur au moins un pilier. L'État fonctionne mais sans maîtrise complète
de son territoire ou de ses ressources. Dépendance externe critique.

**Exemples** : Nigeria (2,4), Mali post-coup (estimé 1,8), Mozambique (estimé 2,0)

---

### Niveau 5 — Défaillance critique (1,0 - 1,4)
**Couleur CSS** : `#111` (noir)
**Fond chip** : `rgba(17,17,17,0.08)` / **Bordure** : `rgba(17,17,17,0.25)`

Risque de fragmentation ou d'effondrement systémique à court terme. Autorité de l'État contestée
sur une part significative du territoire. Crise humanitaire active ou imminente.

**Exemples** : Somalie, Soudan, République centrafricaine, Libye (zones non contrôlées)

---

## Règle de placement des chips

Chaque pilier est placé dans la bande correspondant à son score arrondi au dixième.

| Score pilier | Bande |
|---|---|
| ≥ 4,0 | Solidement ancré |
| 3,0 à 3,9 | Résilient sous contrainte |
| 2,5 à 2,9 | Sous tension structurelle |
| 1,5 à 2,4 | Fragile et dépendant |
| < 1,5 | Défaillance critique |

**Si une bande est vide** : afficher `<span class="pse-vide">aucun pilier dans cette zone</span>`

**Cas limite** : un score de 3,0 va dans "Résilient" (pas "Sous tension").
Un score de 2,9 va dans "Sous tension" (pas "Résilient").

---

## Badge qualitatif dans le hero de la fiche

Le badge reprend le label du niveau global avec les couleurs correspondantes.
Version courte pour l'en-tête (espace limité) :

| Niveau | Label court (badge hero) | Couleur texte | Fond badge |
|---|---|---|---|
| 4,0 - 5,0 | Solidement ancré | #14532D | rgba(20,83,45,0.1) |
| 3,0 - 3,9 | Résilient sous contrainte | #5F7A1A | rgba(95,122,26,0.1) |
| 2,5 - 2,9 | Sous tension structurelle | #1E5C99 | rgba(30,92,153,0.1) |
| 1,5 - 2,4 | Fragile et dépendant | #D35400 | rgba(211,84,0,0.1) |
| 1,0 - 1,4 | Défaillance critique | #111 | rgba(17,17,17,0.08) |

---

## Ligne récapitulative automatique

En bas de la section piliers, générer automatiquement :

```
Score global : 9 piliers · Grille SAPERE v2 ou v3 selon la fiche · somme pondérée = X,X/5.
Atouts : [piliers ≥ 3,0, du plus haut au plus bas].
Faiblesses prioritaires : [piliers < 2,5, du plus bas au plus haut].
```

Si aucun pilier n'est en dessous de 2,5 : "Aucune faiblesse critique identifiée."
Si aucun pilier n'est au-dessus de 3,0 : "Aucun atout dominant identifié."

---

## Palette : révision du 22 juillet 2026

La palette a été révisée pour rendre les cinq niveaux distinguables d'un coup d'oeil. Ne pas revenir à l'ancienne version sans arbitrage explicite.

| Niveau | Avant | Après | Motif |
|---|---|---|---|
| 1 Solidement ancré | #1A5C2E | **#14532D** | les deux verts n'étaient séparés que de 1,29:1 en luminosité |
| 2 Résilient sous contrainte | #3b6d11 | **#5F7A1A** | vert-kaki olive : séparation portée à 67° de teinte et 1,86:1 |
| 3 Sous tension structurelle | #854F0B | **#1E5C99** | l'orange se confondait avec le rouge-vif du niveau 4 |
| 4 Fragile, béquilles multiples | #D35400 | #D35400 | inchangé |
| 5 État en défaillance | #A32D2D | **#111** | le noir marque le point terminal de l'échelle |

Progression obtenue : vert sapin, vert-kaki, bleu, rouge-vif, noir. Deux verts pour ce qui tient, le bleu pour ce qui tient sous condition, le rouge puis le noir pour ce qui cède.

**Contrastes avec le texte blanc** : n1 9,11:1 ; n2 4,90:1 ; n3 6,89:1 ; n4 4,17:1 ; n5 18,88:1.

**Point ouvert** : le niveau 4 (#D35400) reste à 4,17:1, sous le seuil WCAG AA de 4,5:1, alors que c'est un niveau très fréquent. Correction envisagée mais NON validée : #B8490B (environ 5,6:1, tonalité conservée). À trancher.

**Règle d'affichage** : la légende affiche toujours les cinq niveaux, y compris ceux qu'aucun pilier du pays n'occupe. C'est ce qui rend les fiches comparables d'un pays à l'autre. Elle se place sous la liste des piliers.


---

## Renommage des niveaux 4 et 5 (22 juillet 2026)

| Avant | Après | Motif |
|---|---|---|
| Fragile, béquilles multiples | **Fragile et dépendant** | « béquilles multiples » suggérait à tort qu'une pluralité de soutiens vaut diversification ; la définition porte sur l'absence de maîtrise des moyens |
| État en défaillance | **Défaillance critique** | le sujet évalué est une FONCTION (défense, énergie, diplomatie), pas l'État entier. « Défense et sécurité — État en défaillance » était une discordance conceptuelle |

« État en défaillance » peut rester un verdict global de fiche, jamais un statut de pilier.

**Piège de classement au niveau 5** : ne pas y placer un pilier sur la seule gravité ressentie. Le niveau exige des faits observables — territoires durablement hors contrôle, emprises de l'État attaquées, progression mesurable des groupes armés. À l'inverse, ne pas rétrograder un pilier au motif qu'une phrase « ce qui tient » le contredit : vérifier d'abord si c'est cette phrase qui est fausse. Cas Niger juillet 2026 : la Défense a été maintenue au niveau 5 et c'est le « ce qui tient » (« l'armée contrôle les grandes villes et les sites stratégiques ») qui a été corrigé, les bases aériennes de Niamey et Tahoua ayant été attaquées en 2026.


---

## Harmonisation de la palette sur tous les supports (22 juillet 2026)

La palette canonique doit être identique partout : un même pays ne peut pas changer de couleur selon qu'on le lit dans une fiche détaillée, une fiche grand public ou le tableau de bord.

| Niveau | Couleur | Où elle doit figurer |
|---|---|---|
| 1 Solidement ancré | `#14532D` vert sapin | référentiel · CSS · template · logique.js · fiches |
| 2 Résilient sous contrainte | `#5F7A1A` vert-kaki | idem |
| 3 Sous tension structurelle | `#1E5C99` **bleu** | idem |
| 4 Fragile et dépendant | `#D35400` rouge-vif | idem |
| 5 Défaillance critique | `#111111` **noir** | idem |

**Cinq supports à tenir synchronisés** : `references/echelle-5-niveaux.md` (référence), `references/css-elementor.md` (variables `--n1`..`--n5`), `assets/template-fiche.html` (gabarit des fiches détaillées), `logique.js` de la skill `interconnexions-afrique-sapere` (constante `ANNEAU`), et les fiches déjà produites.

**Le template était le maillon oublié.** `assets/template-fiche.html` portait encore `#1A5C2E`, `#3b6d11`, `#854F0B`, `#A32D2D` sans aucune des nouvelles couleurs : toute fiche générée depuis ce gabarit aurait reproduit l'ancienne échelle. Les variables `--n1` à `--n5` y ont été ajoutées.

**Ne pas confondre échelle et balance.** Les variables historiques `--v` (vert) et `--rd` (rouge) servent à la **balance forces/failles** et aux **flèches de tendance** (hausse/baisse), pas à l'échelle des niveaux. Elles restent inchangées. De même, les couleurs de la carte SVG d'une fiche (identité du pays, flux bloqués) sont indépendantes. Modifier l'échelle ne doit jamais toucher ces usages : c'est le piège qui a fait basculer par erreur une couleur de charte en début de session.
