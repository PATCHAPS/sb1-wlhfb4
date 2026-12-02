# Charte SAPERE — Règles typographiques et stylistiques

## Typographie — INTERDITS ABSOLUS

| Ce qui est interdit | Ce qui le remplace |
|---|---|
| Cadratin — | Virgule, deux-points, parenthèses |
| Demi-cadratin – | Tiret simple dans les plages numériques |
| Espace insécable comme séparateur de milliers | Virgule anglo-saxonne |
| 1 200 000 (espace) | 1,200,000 (virgule) |

## Séparateurs numériques

- **Milliers** : virgule anglo-saxonne → 450,000 / 1,200,000 / 85,000,000,000
- **Décimales** : virgule française → 3,0 / 2,8 / 0,713 / 1,15
- **Années** : jamais de séparateur → 2020, 2025, 2026, 1994
- **Pourcentages** : espace insécable avant % → 33 % / 75 % (dans le corps du texte)
  Note HTML : utiliser `&nbsp;%` ou `&#x202F;%`

## Plages de scores

Écrire avec tiret simple (pas demi-cadratin) : 3,0 - 3,9 / 4,0 - 5,0 / 1,5 - 2,4

## Sources citables

**Autorisées** (sources primaires) :
- FMI (Fonds monétaire international), Banque mondiale
- CNUCED (Conférence des Nations Unies sur le commerce et le développement)
- Banques centrales nationales, bureaux nationaux de statistiques
- Human Rights Watch, Amnesty International, ACLED, SBM Intelligence
- Nations Unies, OMS, OIT, FAO, AIEA
- Autorités sectorielles (Suez Canal Authority, NNPC, Stats SA, etc.)
- COMTRADE, OEC (Observatory of Economic Complexity)

**Interdites** :
- Tout outil IA (DeepSeek, Gemini, Qwen, ChatGPT, Mistral, Perplexity, Claude)
- Données simulées ou scénarios présentés comme faits
- Sources non vérifiables ou forums

## Ton et style rédactionnel

- **Journalisme narratif** : immersif, accessible, précis
- **Phrases** : courtes et longues alternées, jamais de suite de phrases longues
- **Listes à puces** : interdites dans le corps narratif, autorisées uniquement dans les tableaux
- **Acronymes** : toujours explicités à la première occurrence
  → FMI (Fonds monétaire international), CEDEAO (Communauté économique des États de l'Afrique de l'Ouest)
- **Formulations** : accessibles au grand public cultivé, pas de jargon sans explication immédiate
  → Interdit : "État démographique incomplet", "souveraineté incomplète"
  → Autorisé : "un pays dont le gouvernement ne contrôle pas encore tout le territoire"
- **Négation par défaut interdite** : ne jamais formuler un constat positif comme la négation d'un échec attendu. Ce réflexe présuppose que l'effondrement ou le chaos est l'hypothèse par défaut pour un pays africain ou du Sud global, un cadrage qu'on n'appliquerait jamais à un pays occidental. Affirmer directement le fait plutôt que nier un référentiel de catastrophe implicite.
  → Interdit : "Le pays ne s'effondre pas ; il construit des barrages.", "Malgré les difficultés du continent, la croissance tient."
  → Autorisé : "Le pays poursuit ses chantiers : il construit des barrages.", "La croissance tient."
  Test de vigilance : si la phrase perd du sens une fois la négation retirée et remplacée par une affirmation directe, la négation n'était qu'un réflexe, pas une nécessité.

## Formulations interdites (technocratique / opaque)

- framework → modèle
- cluster → regroupement / concentration
- boom → envolée / accélération
- baseline → niveau de référence
- workflow → processus
- brain drain → exode des cerveaux / des compétences (ou "japa" pour le Nigeria avec explication)

## Palette SAPERE

Couleurs des niveaux de robustesse : solidement ancré `#14532D`, résilient sous contrainte `#5F7A1A`, sous tension structurelle `#1E5C99`, fragile et dépendant `#D35400`, défaillance critique `#111111`. Les seuils et leurs usages sont détaillés dans `references/echelle-5-niveaux.md`.

Les accents ont un autre rôle : bordeaux `#8B1A1A` pour les liens et accents, vert `#1A5C2E` et rouge `#A32D2D` pour la balance et les tendances, ocre `#854F0B` pour l’intensité des emprises et certains encadrés. Ne pas employer ces accents comme couleurs de niveaux. Neutres : `#111111`, `#4A4A4A`, `#777777`, `#E6ECF2`.

## Lisibilité pour le lectorat SAPERE

Écrire pour un public francophone passionné de géopolitique sans formation spécialisée. Relire la totalité des textes livrés : accroche, tableaux, légendes, neuf piliers, scénarios, verdict, méthode et justifications du dossier.

Expliquer les mécanismes avec des acteurs et des conséquences concrètes : qui achète, qui paie, qui décide, ce qui se passe si une livraison manque. Remplacer le vocabulaire de cabinet de conseil quand une formulation courante suffit. Un terme utile comme « réserves de change » est expliqué immédiatement. Les infobulles complètent le texte ; elles ne doivent pas porter seules une explication indispensable. Définir le sens, l’unité et les limites des chiffres avant d’en tirer une conclusion. Les noms officiels des piliers et les règles de notation sont conservés, avec une explication en français courant.


## Composition des textes et du HTML

Résumé des points critiques :
- **Accroche** : ouvre TOUJOURS par la population du pays en phrase nominale courte ("38 millions d'habitants.").
- **Négation par défaut interdite** : jamais de constat positif formulé comme la négation d'un échec attendu ("le pays ne s'effondre pas", "malgré les difficultés du continent"). Ce cadrage présuppose l'effondrement comme hypothèse par défaut pour un pays africain ou du Sud global, un réflexe qu'on n'appliquerait jamais à un pays occidental. Affirmer directement le fait. Voir `references/charte-sapere.md` section "Ton et style rédactionnel".
- **Interdit absolu** : cadratin (—), demi-cadratin (–)
- **Milliers** : virgule anglo-saxonne → 450,000 / 1,200,000
- **Années** : jamais de séparateur → 2020, 2025, 2026
- **Sources** : primaires uniquement, jamais d'outils IA
- **Elementor Pro** : `font-size !important` partout, `<div>` jamais `<p>` dans faib-desc. IMPORTANT : tout texte mis en `<p>` (blocs "En résumé", encadrés multi-paragraphes comme "La contradiction diplomatique") DOIT porter un `font-size:XXpx!important` explicite sur le sélecteur `p` lui-même. Sinon le thème WordPress applique sa propre taille aux `<p>` (souvent 16-18 px) et le bloc s'affiche démesurément grand par rapport au reste, alors qu'en local tout paraît correct. Ne jamais compter sur l'héritage depuis `.pad` pour les `<p>`.
- **Liens indices** : Gini → `data.worldbank.org/indicator/SI.POV.GINI?locations=[ISO2]` ; IPC corruption → `transparency.org/en/countries/[slug]` (qualifier systématiquement "corruption" ≠ prix) ; RSF, WJP, IDH, Freedom House si cités. Couleur `#8B1A1A`, `target="_blank" rel="noopener"`. Slugs complets dans `references/css-elementor.md`.
- **Tooltips** : sigles institutionnels équipés à leur première mention avec `<span class="sapere-abbr" data-tip="..." tabindex="0">SIGLE</span>`. JAMAIS d'attribut `title=` natif (Elementor le supprime). Voir `references/css-elementor.md`.
- **Différenciation piliers / forces et failles (règle anti-redite)** : les deux sections ne font PAS le même travail et ne doivent pas se répéter littéralement.
  - **Piliers = la MESURE.** Les colonnes "Ce qui tient / Ce qui fragilise" (objet JS `DATA`) sont des inventaires factuels, secs, exhaustifs et notés : on liste les éléments structurels (banques, ports, Cour, réseau électrique…) sans les raconter. Registre analytique, phrases nominales ou brèves, pas de formule-choc.
  - **Forces et failles = le RÉCIT hiérarchisé.** On ne reprend PAS l'inventaire du pilier : on sélectionne ce qui compte le plus, on l'incarne (scène, chiffre parlant, mécanisme) et on lui donne un titre aphoristique. Registre narratif, gradation de gravité (●●●●●), une idée par carte.
  - **Test anti-redite** : si une force ou une faille répète mot pour mot ce qu'un pilier a déjà listé, elle est mal écrite. Le fait peut apparaître dans les deux, mais sous deux angles distincts : le pilier le POSE (mesure), la force/faille l'EXPLIQUE et le HIÉRARCHISE (récit). Exemple : pilier V liste "réseau vieillissant, équipements solaires importés" (mesure) ; la faille correspondante raconte "Le solaire libère le pays d'Eskom mais le rapproche de la Chine" (mécanisme + enjeu). Jamais la même phrase des deux côtés.
  - Chaque force/faille doit pouvoir se rattacher mentalement à un pilier parent, mais apporter un angle que la colonne du pilier n'a pas.

