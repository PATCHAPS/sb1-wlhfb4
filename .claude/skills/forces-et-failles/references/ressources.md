# Outils et ressources de production

Paquet mondial réconcilié le 26 septembre 2026 : source `forces-et-failles.skill` (révision a), règles et correctifs de l’atelier Asie (révision du 25 septembre b), dont les profils mixtes du pilier I. Révision courante : 2026-09-26-g (fusion du 26 septembre 2026 : base locale -c, doctrine et outil de reprise du paquet -f, garde de trajectoire). La formulation des profils mixtes du pilier I est celle proposée par l’auteur le 26 septembre : un seul critère manquant au niveau haut, avec positionnement selon l’ampleur et la durée de l’écart. Les anciennes règles contradictoires sont remplacées par les arbitrages de `SKILL.md`. La v2 africaine reste une méthode historique distincte de la v3 ; les seuils de chaque grille et leurs poids sont conservés.

## Exécution

Utiliser les chemins absolus des scripts depuis le dossier de travail de la fiche. Les commandes ci-dessous utilisent `SKILL` pour désigner le dossier de cette skill, à remplacer par son chemin réel. Les variables ne sont que des exemples de commande.

Python 3 est nécessaire. `derive-public.py` demande `tinycss2` ; `verif-verdict.py` demande Playwright et Chromium ; `carte-voisinage.py` demande GeoPandas, Shapely et un jeu de contours couvrant les pays traités. Vérifier les dépendances disponibles, utiliser un environnement isolé si une installation est nécessaire. Les autres outils sont en bibliothèque standard. Les modèles Niger et Afrique du Sud sont des exemples historiques ; aucune donnée ne se transfère à un nouveau pays.

### Dériver une page

Le moteur lit un JSON de travail `<iso>-fiche.json` contenant `id` (`sapere-jpn`, par exemple), `html` (corps complet du MASTER avec `var DATA`) et `css` (sa feuille de style). Le livrable MASTER demeure un fichier HTML autonome ; le JSON est une entrée technique de travail.

Préparer `<iso>-volet1.html`, `<iso>-public.css` et `<iso>-pivots.txt` dans le dossier courant. Le fichier de pivots contient les chiffres structurants à retrouver dans les deux volets, un par ligne, avec unité et source en commentaire. La feuille publique se tire de `assets/feuille-publique.css.tpl`, en substituant `__NF__` par `sapere-<iso>-nf`. Assembler les fragments partagés au lieu de les recopier depuis une ancienne page.

```sh
python3 "$SKILL/scripts/derive-public.py" --fiche jpn-fiche.json --volet1 jpn-volet1.html --css1 jpn-public.css --sortie Claude-Sapere_JPN_Public_2026-09-24.html --volet2 template --arrete 2026-09-24 --revise 2026-09-24
```

Ces noms et dates illustrent le format ; les remplacer par le pays et les dates réels. Le moteur refuse d'écrire tant qu'un contrôle échoue. Dès qu’un volet affiche « Trajectoire depuis 2020 : N », il recalcule l’indice depuis les champs `tr` du MASTER, vérifie le libellé et les justifications `trx`, et refuse « % » ou « points » accolés ([trajectoire.md](trajectoire.md)). Réparer les données, le balisage ou les entrées ; ne pas basculer en mode `markup` ou `complet` pour éviter un contrôle. `--comparer` sert seulement à vérifier une reconstruction à l'identique d'une page existante.

Pour un classement, `rangs.txt` contient six colonnes séparées par des tabulations : région SAPERE, ISO3 minuscule, nom français, chemin du JSON MASTER, score rapporté non arrondi au dix-millième, score affiché. Ne l’alimenter qu’avec des fiches effectivement notées sous la même version de grille et appartenant à la série comparée. Un rang ne couvre pas des pays encore absents.

### Produire l’aperçu avec export Elementor

Après chaque dérivation réussie, reconstruire l’aperçu à partir du PUBLIC courant :

```sh
python3 "$SKILL/scripts/apercu-export.py" --public Claude-Sapere_JPN_Public_2026-09-24.html --sortie Apercu-Japon.html --titre Japon
```

Le bouton « exporter html elementor » est en haut de l’aperçu, hors du fragment exporté. La source UTF-8 est embarquée dans l’aperçu : le téléchargement fonctionne depuis un fichier local sans requête réseau et conserve le PUBLIC octet pour octet. Un aperçu n’est pas le fichier à coller dans Elementor. Cliquer le bouton et comparer le téléchargement au PUBLIC, y compris après ouverture d’un accordéon.

### Vérifier le paquet et l'état des fichiers

```sh
python3 "$SKILL/scripts/audit-skill.py"
python3 "$SKILL/scripts/etat-asie.py" /chemin/atelier --court
python3 "$SKILL/scripts/etat-54.py" /chemin/atelier --court
python3 "$SKILL/scripts/etat-serie.py" "<dossier SAPERE>" --region "Asie du Sud-Est" --ne-pas-ouvrir
python3 "$SKILL/scripts/verif-verdict.py" /chemin/fiche-public.html jpn
python3 "$SKILL/scripts/doublons_piliers.py" /chemin/fiche-public.html   # un fait par pilier : 0 doublon exigé
```

L'audit vérifie les ressources, les révisions, les neuf icônes, la syntaxe des scripts et la concordance des 47 pays et des cinq couleurs régionales entre JSON et document de référence. Les palettes régionales et de robustesse sont contrôlées séparément. Le registre externe est facultatif. Pour contrôler des tags produits dans une intégration autorisée, fournir `--registre /chemin/registre-ruptures-sapere --fiches /chemin/livraison` ; des tags sans registre ou sans notice font échouer l’audit. Un décompte réel remplace tout nombre historique figé.

`etat-serie.py` lit une série régionale sur le disque : fiches écrites (score recalculé depuis le MASTER, notes « n.d. » comprises), fiches à écrire (note de départ du cadre), alertes, page d’état HTML. Voir [reprise-serie.md](reprise-serie.md).

`etat-asie.py` distingue un MASTER seul, un PUBLIC sans MASTER, les doublons, un couple à corriger et un couple présent. Il prend le millésime le plus récent des fichiers et ignore les répertoires d'archives. « Couple présent » signifie présence des deux fichiers, de la mention v3 et du conteneur template attendu ; ce n'est ni une validation éditoriale ni une preuve de publication.

### Fonctions auxiliaires

- `sections_commerce.py` : `commerce`, `tendances`, `inserer`, à partir des données du MASTER.
- `bande_distribution.py` : bande de classement quand plus de six pays calibrés sont représentés.
- `palette.py` : couleurs des cinq classes, chips, jauge et score ; ne pas recolorer les tendances ou la balance comme des niveaux.
- `sources_sapere.py` : `lien` et `lien_nu`. Les URL historiques sont des points de départ à revérifier. Alimenter les sources du pays dans le dossier de travail, sans prétendre qu’une entrée historique couvre un nouveau pays.
- `carte-voisinage.py` : fonction `construire(..., contours=CHEMIN)`. Le jeu doit déclarer son CRS et `iso_a3` ou `ADM0_A3`. La fonction reprojette les coordonnées vers EPSG:4326 puis Equal Earth. Un contour absent produit une erreur explicite : pour un micro-État, compléter par un symbole ponctuel depuis des coordonnées vérifiées. Ne pas exécuter le fichier seul : sa démonstration historique représente la Tunisie.


Le contrôle CSS accepte `*-public.css` et `*-volet1.css`. Pour un premier pilote sans trois références voisines, il utilise les propriétés du gabarit canonique ; une référence absente reste une erreur. Le verdict accepte zéro comparateur, ou un rail de un à six pays réellement calibrés ; au-delà, utiliser une bande de distribution. Ne pas inventer de comparateurs.

Le relevé africain reconnaît les noms ISO3 actuels et les entrées JSON historiques. Il distingue la présence des deux livrables et leur version v2 de leur qualité ou de leur publication.

## Inventaire

- `agents/openai.yaml`
- `assets/asie-perimetre-retenu.html`
- `assets/feuille-publique.css.tpl` (héritée : fiches d’Afrique, jusqu’à leur relivraison)
- `assets/legende-echelle.html`
- `assets/methode-bareme.html`
- `assets/methode-piliers.html`
- `assets/ner-pivots.txt`
- `assets/pil-icons.json`
- `assets/public-extra.css.tpl` (héritée : fiches d’Afrique, jusqu’à leur relivraison)
- `assets/socle-ff.css`
- `assets/rangs-exemple.txt`
- `assets/template-fiche.html`
- `assets/template-page-deux-volets.html`
- `assets/gabarit-forces-failles.html` (gabarit HTML de la fiche, révision 2026-11-30-c)
- `assets/reference-v32/LISEZMOI.md` (page de référence « Grille SAPERE v3.2 » : mode d’emploi)
- `assets/reference-v32/Claude-Sapere_KOR_Public_2026-11-30.html` (fiche de référence : Corée du Sud)
- `assets/reference-v32/exemple_build_public_KOR.py`
- `assets/reference-v32/exemple_build_public_JPN.py`
- `assets/reference-v32/exemple_reecriture_KOR.py`
- `references/cartographie.md`
- `references/charte-sapere.md`
- `references/controle-ecriture-ia.md` (signes d’écriture IA, forme française, seuil et correction ; règle commune du 21 octobre 2026)
- `references/css-elementor.md`
- `references/echelle-5-niveaux.md`
- `references/emojis-drapeaux.md`
- `references/grille-9-piliers-v2.md`
- `references/grille-9-piliers-v3.md`
- `references/grille-9-piliers-v3-1.md`
- `references/historique-source.md`
- `references/pays-asie.json`
- `references/production-master.md`
- `references/production-public.md`
- `references/regions-afrique.md`
- `references/regions-asie.md`
- `references/reprise-serie.md`
- `references/registre-ruptures.md`
- `references/ressources.md`
- `references/taxonomie-rupture.json`
- `references/trajectoire.md`
- `references/verrous.md`
- `references/union-europeenne.md`
- `scripts/apercu-export.py`
- `scripts/bouton_enregistrer.py`
- `scripts/doublons_piliers.py`
- `scripts/reecrire_piliers.py`
- `scripts/audit-skill.py`
- `scripts/bande_distribution.py`
- `scripts/carte-voisinage.py`
- `scripts/chercher_renvois.py` (recherche des articles publiés à citer en renvoi, lecture seule ; règle commune du 21 octobre 2026)
- `scripts/derive-public.py`
- `scripts/emprises.py`
- `scripts/etat-54.py`
- `scripts/etat-asie.py`
- `scripts/etat-serie.py`
- `scripts/mesure_ia.py` (mesure des signes d’écriture IA d’un article ; règle commune du 21 octobre 2026)
- `scripts/feuille.py`
- `scripts/css-consolide.py`
- `scripts/palette.py`
- `scripts/sections_commerce.py`
- `scripts/sources_sapere.py`
- `scripts/verif-verdict.py`
- `scripts/vignettes.py`
- `scripts/appels.py` (chaîne de justification des piliers et appels de sources numérotés, révision 2026-09-27-n)
- `scripts/chapeau_nav.py`
- `scripts/comparer_reference.py` (comparaison bloc par bloc à la fiche de référence Corée, révision 2026-11-30-b)
- `scripts/controle_milliers.py` (contrôle bloquant de la virgule des milliers, révision 2026-11-30-a)
- `scripts/gabarit-forces-failles.html`
- `scripts/gabarit_ff.py`
- `scripts/gabarit_v32.py` (transformations `appliquer()` et contrôle bloquant `controler()` du gabarit v3.2, révision 2026-11-30-c)
- `scripts/reecriture.py`

**Feuille d’une fiche (révision 2026-09-27-m).** `feuille(portee, accent, volet)` de `scripts/feuille.py` rend le socle `assets/socle-ff.css` pour une fiche : portée `sapere-<iso>-nf` (public) ou `sapere-<iso>` (master), accent `accent_du_score(score)`. Les blocs balisés `/*@public*/` et `/*@master*/` du socle ne gardent que le volet demandé. `css-consolide.py` reste l’outil des feuilles héritées.

**Consolider une feuille de style (révision 2026-09-27-k).** `python3 scripts/css-consolide.py <entrée.css> <sortie.css> [--fusionner-media]`. Sans option, le résultat est sûr par construction : seules les déclarations redéfinies plus loin au même sélecteur et dans le même contexte disparaissent. L’option `--fusionner-media` déplace des règles : elle n’est acceptée qu’après captures pleine page avant et après, à 1180, 820 et 380 px, sur PUBLIC et MASTER, avec zéro pixel d’écart.
