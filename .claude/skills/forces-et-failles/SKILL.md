---
name: "forces-et-failles"
description: "Crée, actualise ou vérifie les fiches pays SAPERE « Les Forces et les Failles » dans leur périmètre mondial. Produit le dossier MASTER et la page PUBLIC pour Elementor Pro, avec les neuf piliers, la grille adaptée à la série et ses nomenclatures. Sert aussi à reprendre une série régionale dès que l’auteur nomme une région avec la série (« Forces et Failles, Asie du Sud-Est »). À utiliser pour cette série, pas pour une histoire nationale."
---

# Les Forces et les Failles : monde

**Révision de la skill : 2026-11-30-c** (page de référence et générateurs embarqués, `gabarit_v32.py`, contrôle bloquant dans la dérivation). Précédente : 2026-11-30-b (dix repères obligatoires dont les services, comparaison bloc par bloc à la fiche Corée). Précédente : 2026-11-30-a (gabarit public « Grille SAPERE v3.2 », fiche de référence : Corée du Sud ; règles éditoriales grand public ; France à un seul endroit ; virgule des milliers contrôlée ; date de révision affichée seulement si elle diffère de l’arrêt). Précédentes : 2026-11-09-a (chaque affirmation illustrée), 2026-11-06-a (aucun mot d’atelier publié), 2026-11-05-a (protocole léger PMA), 2026-10-31-a (contrôle patrimonial, verrous, grille v3.1).

Produire en français les fiches de robustesse structurelle dans le périmètre mondial de 195 pays annoncé par SAPERE. Conserver la charte, les neuf piliers et les deux livrables HTML. Les nomenclatures livrées couvrent les 54 pays africains et les 47 pays de la série asiatique ; elles ne constituent pas à elles seules une liste mondiale de 195 pays. Pour une autre région, vérifier ou établir avec l’auteur le périmètre éditorial avant de prétendre à un lot exhaustif. Respecter la portée de la demande : une vérification, une correction ou un travail sur la nomenclature ne déclenche pas la rédaction d'une fiche complète.

## Références et ordre d'application

Les chemins sont relatifs à ce dossier. Lire selon le travail demandé :

- Pour un pays africain : [nomenclature de l’Union africaine](references/regions-afrique.md), 54 pays, répartition 6 + 15 + 9 + 14 + 10.
- Pour un pays asiatique, sa région ou une carte : [nomenclature asiatique](references/regions-asie.md) et [codes des 47 pays](references/pays-asie.json). Répartition : 8 + 8 + 11 + 6 + 14 = 47. Taïwan et Palestine inclus ; Russie, Turquie et Chypre hors série. Ce périmètre est éditorial ; il ne détermine pas un statut diplomatique.
- Pour toute notation : [grille v2](references/grille-9-piliers-v2.md) pour la série africaine 2025–2026 ; [grille v3.1](references/grille-9-piliers-v3-1.md) pour toute fiche produite ou révisée à partir du 28 octobre 2026, toutes séries hors Afrique (signée « Grille SAPERE v3.2 » depuis le 30 novembre 2026 : mêmes règles et mêmes notes que la v3.1, seul le gabarit public change ; comparaison v3.1/v3.2 sans réserve) ; [grille v3](references/grille-9-piliers-v3.md) pour les fiches notées entre le 24 septembre et le 27 octobre 2026. La version employée fait foi pour les critères ; l’[échelle commune](references/echelle-5-niveaux.md) pour les libellés, bornes et couleurs. Ne pas convertir silencieusement une fiche v2 en v3 : une migration exige sa réévaluation complète et la mention du changement de méthode. Une fiche v3 passe en v3.1 après un contrôle d’impact pilier par pilier ; si aucune note ne change, seule sa mention de grille change, inscrite au journal du MASTER.
- Pour une fiche : [charte SAPERE](references/charte-sapere.md), puis [recherche, rédaction et vérification du MASTER](references/production-master.md).
- Pour le PUBLIC ou une correction HTML : [dérivation et composition publique](references/production-public.md), [CSS Elementor](references/css-elementor.md) et [outils et fichiers](references/ressources.md).
- Pour une carte : [cartographie](references/cartographie.md).
- Pour la trajectoire depuis 2020, second chiffre officiel de toute fiche : [robustesse et trajectoire](references/trajectoire.md).
- Pour l’encadré « Les verrous » et la phrase de méthodologie sur les limites du score, obligatoires depuis le 28 octobre 2026 : [les verrous](references/verrous.md).
- Pour chaque force, faille ou verrou retenu, depuis le 31 octobre 2026 : la section « Contrôle patrimonial transversal » ci-dessous, à lire avec [les verrous](references/verrous.md).
- Pour l’Union européenne ou une question de marché unique : [acteur supranational et marché unique](references/union-europeenne.md).
- Pour reprendre une série régionale : [reprise d’une série](references/reprise-serie.md), avec `scripts/etat-serie.py`.

Les références de production conservent les règles et retours d’expérience du paquet mondial fourni le 26 septembre 2026. Les arbitrages ci-dessous et les critères de la version applicable priment sur les exemples historiques. [L’historique de la source](references/historique-source.md) est documentaire, non prescriptif. Les gabarits Niger et Afrique du Sud sont des exemples de structure ; remplacer intégralement leurs données, dates, pays et notes.

## Reprendre une série

Dès que l’auteur nomme une région, une sous-région ou un continent avec la série (« Forces et Failles, Asie du Sud-Est », « on continue l’Afrique de l’Ouest »), dérouler d’abord [la reprise d’une série](references/reprise-serie.md) : trouver le dossier SAPERE sans supposer son chemin (`/Users/sapere/SAPERE` sur la machine de l’auteur, `$HOME/mnt/SAPERE` dans un espace relié), mesurer l’état avec `scripts/etat-serie.py`, lire le cadre régional, présenter les alertes, puis proposer le pays suivant. Aucune fiche ne s’écrit avant.

## Cadrer la production

Identifier le pays, la date d'arrêt des données et la demande exacte. Si aucun millésime n'est imposé, arrêter les données à la date de collecte ; distinguer année de référence, année de publication, estimation et prévision. Le millésime de la donnée récente s’adapte aux observations disponibles. **2020 reste le point de départ commun des tendances** : comparer 2020 à la dernière observation disponible, en donnant les deux dates. Une variation de 2024 à 2025 ou de quelques mois récents peut compléter le diagnostic, mais ne remplace pas cette comparaison.

La date de révision éditoriale peut avancer sans que la date d'arrêt des données change. Depuis le 6 octobre 2026, la page publique n'affiche que la date d'arrêt des données ; la révision reste au MASTER. Produire les fichiers dans un dossier de travail propre au pays. Conserver les preuves et les chiffres pivots utilisés pour rapprocher MASTER et PUBLIC.

## Recherche et notation

Rechercher les sources primaires avec les outils disponibles : instituts nationaux, banques centrales, FMI, Banque mondiale, ONU et producteurs des indices cités. Vérifier les URL et les dates lors de la production ; un ancien code HTTP enregistré dans un gabarit ne prouve pas l'accessibilité actuelle. Distinguer une déclaration officielle de sa réalisation matérielle. Une donnée introuvable reste « n.d. ».

Appliquer les critères de la version choisie tels qu’ils sont écrits. Lire d’abord la doctrine de la maîtrise des capacités, en tête de la v3.1 : une capacité est propre, mutualisée ou empruntée, et seule la capacité propre vaut pleinement. Pour la v3.1, les points de vigilance sont les suivants ; ne pas transposer automatiquement ses critères spécifiques à une fiche v2 :

- Pilier I : moyennes sur trois ans pour les deux niveaux hauts, exercice unique pour les chocs des niveaux bas ; appliquer la règle des profils mixtes reformulée le 26 septembre 2026 dans la grille : un seul critère empêchant l’accès au niveau haut conduit à la bande 3,0 à 3,9, sous réserve des critères de dégradation sévère ; placer la note plus bas lorsque l’écart est plus grand et durable, et documenter aussi les intérêts rapportés aux recettes publiques. Une période manquante reste signalée ; un plafond de classe ne vaut pas attribution automatique de sa note maximale. Depuis la v3.1, une croissance positive inférieure à 2 % n’est pas une branche de crise, une récession d’un seul exercice ouvre un examen et non une classe, et les réserves d’un membre d’une union monétaire se lisent au périmètre de l’union.
- Pilier II : haute technologie en part des exportations manufacturières, avec une base manufacturière significative.
- Pilier III : les deux ruptures requises au niveau 5 sont étayées dans ce pilier. Le niveau haut est ouvert au vieillissement compensé (v3.1) : conditions cumulatives, deux indicateurs sur quatre jugés contre une référence nommée.
- Pilier IV : un fait informationnel daté ; médias transfrontaliers et capacité à imposer un thème sont les deux composantes retenues.
- Pilier V : poids de la première source, dépendance nette aux importations et fiabilité du réseau.
- Pilier VI : appliquer les critères de contrôle territorial et de commandement de la grille. Le seul constat d'un conflit ne déclenche pas automatiquement une note inférieure à 1,5. Le niveau haut exige une capacité opérationnelle propre démontrée (v3.1) : une acquisition n’est pas une capacité, et les moyens empruntés à un allié se notent au IX-C.
- Pilier VIII : l'IPC corruption est un repère daté, pas une condition automatique de classement.
- Pilier IX : cinq sous-indicateurs A à E ; IX = (A+B+C+D+E) ÷ 5, plafonné à 2,5 dès que deux sont à 2 ou moins, arrondi après le plafond. B regarde les produits et les destinations des biens d’origine nationale, réexportations et transit isolés (v3.1) ; un débouché au-delà de la moitié interdit B à 4 ou 5.

Pour l’Union européenne, appliquer [la règle des acteurs supranationaux](references/union-europeenne.md) : piliers de décision notés sur ce que l’Union exerce elle-même, piliers de ressources sur l’agrégat des 27, pas de numéro de rang. Pour un État membre, le sous-indicateur B du IX se calcule sur les exportations hors UE ; cette règle ne s’étend ni à l’UEMOA, ni à la CEMAC, ni à la SACU.

Conserver neuf piliers, y compris pour les micro-États. La taille du pays ne justifie pas à elle seule de supprimer un pilier. En l’absence de sources suffisantes ou de classement méthodologiquement défendable, afficher « Analysé, non noté », expliquer la cause, déclarer exactement les piliers non notés et rapporter la somme au poids réellement documenté. Au-delà de trois piliers non notés, ne pas calculer de score global ni de rang ; signaler que le moteur de dérivation actuel nécessite un score pour sa sortie standard et ne pas contourner ses contrôles.

Poids : I, II, VI et VIII à 13,5 % ; III, IV, V et VII à 9 % ; IX à 10 %. Calcul en décimal, arrondi au dixième avec `ROUND_HALF_UP`. Le niveau qualitatif dépend du score affiché. Le score global est une moyenne pondérée, et non une moyenne simple. Écrire « Grille SAPERE v2 », « v3 », « v3.1 » ou « v3.2 », selon la méthode réellement appliquée, dans la méthodologie des deux livrables, à proximité de la règle du IX. Une comparaison entre deux versions indique la différence de méthode et ne présente pas un classement homogène. Une correction de barème n’est pas une amélioration économique observée.

## Écrire et composer

L'accroche commence par une phrase nominale donnant la population. Les piliers mesurent ; les forces et failles expliquent les mécanismes et les hiérarchisent, sans recopier les mêmes phrases. Conserver les règles SAPERE sur les sigles, les liens, les titres et les couleurs. **Milliers :** tout nombre de mille ou plus porte la virgule (« 4,272 km »), au PUBLIC comme au MASTER, années et numéros exclus ; jamais milliers et décimales mêlés. Contrôle bloquant : `scripts/controle_milliers.py <PUBLIC.html> <MASTER.md>` rend « conforme ». Reprendre les tracés de [pil-icons.json](assets/pil-icons.json).

**Tendances depuis 2020.** Pour chacun des quatre indicateurs de la section Tendances, conserver la valeur de 2020, la valeur récente, leurs dates, la source et une lecture de l’évolution. Pour chaque pilier, étayer la flèche par un repère de 2020 et un fait récent ; rendre cette justification lisible dans le MASTER et le PUBLIC. Si les signaux sont opposés, expliquer le classement stable. Signaler les ruptures de méthode, le caractère exceptionnel de 2020 et les données absentes ; ne pas remplacer silencieusement 2020 par une autre année, ni inventer une note SAPERE rétrospective.

**Robustesse et trajectoire.** Toute fiche porte deux chiffres de même visibilité : la robustesse (score sur 5) et la trajectoire depuis 2020, de −100 à +100, solde pondéré des neuf flèches. Calcul, libellés, quatre règles d’usage et affichage : [trajectoire.md](references/trajectoire.md). Jamais de « % » ni de « points » accolés à ce chiffre ; une flèche sans justification datée est exclue, jamais comptée « stable ». Les piliers III, IV, VI et VII suivent des règles de flèche communes (A à D, même référence) : une flèche se juge sur la même règle d’un pays à l’autre. Le moteur de dérivation vérifie l’indice dès qu’une page l’affiche.

Le MASTER fait foi : notes, chiffres pivots, acteurs et emprises, tendances, dates et thèse passent de ce dossier au PUBLIC. Les seuils quantifiés de veille restent dans un fichier interne ; la page explique les bascules en langage accessible. Une demande de fiche ne crée pas automatiquement une tâche de veille.

**Ce qui change en ligne remonte aux sources (règle du 19 octobre 2026).** La page publiée s'assemble à partir de deux sources : le MASTER et les fragments du volet public (`<iso>-volet1*.html`, `<iso>-public.css`). Toute modification faite directement dans WordPress, qu'il s'agisse d'un renvoi vers un autre article, d'une phrase retirée, d'un titre ou d'un chiffre corrigé, se reporte dans le fragment concerné, et dans le MASTER si elle touche une note, un chiffre ou la thèse. Avant de reprendre ou de relivrer une fiche publiée, extraire le contenu du widget en ligne et rejouer la dérivation avec `--comparer` sur ce contenu : tout écart se reporte dans les sources, il ne s'écrase jamais. Cas d'origine : la fiche Rwanda portait le 19 octobre 2026 quatre modifications faites en ligne et absentes de ses sources (un renvoi, la phrase « Le diagnostic est falsifiable » retirée, le titre passé de h1 à h2, deux chiffres de la légende).

**Renvois internes.** Un renvoi vers un autre article de sapere.page vit dans le volet public : un paragraphe autonome, placé après le paragraphe qu'il prolonge, avec un lien au style en ligne `color:#8B1A1A;text-decoration:underline`. Depuis le 30 novembre 2026, les renvois vont uniquement vers les autres fiches Forces et Failles publiées de la même région ; aucun n'est posé sans l'accord de l'auteur.

Le cartouche du hero porte, sur une ligne : `Robustesse X,Y/5 · [niveau] · Trajectoire depuis 2020 : ±N · [libellé]`. Le PUBLIC suit le gabarit v3.2 ci-dessous (repères, Commerce, Tendances, les neuf piliers, trois ou quatre forces et trois à cinq failles, au choix de l’auteur (une faille de plus que de forces est admise depuis les Pays-Bas, 28 octobre 2026), par défaut celles du MASTER, jamais tronquées à leur rang, l’encadré « Les verrous » ([verrous.md](references/verrous.md) : zéro, un ou deux verrous selon les faits, sans effet sur les notes), les emprises, le voisinage, les bascules et trajectoires, le verdict et la méthodologie. La France figure à un seul endroit : l’encadré « La France et [le pays] » du gabarit v3.2. Pour chaque partenaire commercial, afficher son poids dans les exportations ou importations totales du pays, avec l’année, la source et le dénominateur. Un ratio peut être calculé sur des montants non arrondis et un total de même source, périmètre et année, en le signalant. Ne jamais reconstituer un montant à partir d’une part arrondie. Préciser la nature des interruptions : « coupures d’électricité », et distinguer production, transport, distribution et stabilité de l’alimentation.

**Socle graphique (révision 2026-09-27-m).** La feuille de style d’une fiche vient d’un seul fichier, `assets/socle-ff.css`, par `scripts/feuille.py` : `feuille('sapere-xxx-nf', accent=accent_du_score(score), volet='public')`, et `volet='master'` pour le dossier. Le générateur n’ajoute aucune règle, ni `style="…"` en ligne (largeurs de colonnes et SVG exceptés) : une variation propre à une fiche est une règle qui manque au socle, et c’est au socle qu’on l’ajoute, une seule fois. Couleurs, tailles de texte et interlignes passent par les jetons de la racine ; un seul bloc par point de rupture (900 et 640 px, plus l’impression) ; `!important` réservé à la typographie, aux marges et retraits, aux tableaux, aux infobulles, à `[hidden]` et à l’impression. La police Inter est fournie par le site, jamais embarquée. Deux composants de la skill remplacent les tableaux : `scripts/emprises.py` (Dépendances extérieures, orbite et cartes ; intitulé « emprises » abandonné le 6 octobre 2026) et `scripts/vignettes.py` (réseaux, infrastructures, fonctions critiques en vignettes). La dérivation refuse une feuille qui diffère du socle, une règle redéfinie ou sans portée, une couleur hors jeton et tout style en ligne. Détail : [production-public.md](references/production-public.md).

## Gabarit public v3.2 (Corée du Sud, 30 novembre 2026)

Toute fiche nouvelle ou reprise suit ce gabarit. **Point de départ obligatoire : `assets/reference-v32/` (page Corée, générateurs d’exemple, LISEZMOI), jamais `template-page-deux-volets.html` ni une ancienne page publiée.** Transformations en une fois : `appliquer()` de `scripts/gabarit_v32.py` (retire « Mécanisme », cartes, sommaire avec France, habillage ivoire et verdict vert, verrous, bascules) ; classes : `assets/socle-ff.css`. Contrôle bloquant : `gabarit_v32.controler()`, appelé par `derive-public.py` pour toute fiche arrêtée depuis le 30/11/2026 (refus d’écrire si « Mécanisme », moins de dix repères ou services absents, fonds ivoire ou vert absents, encadré France ou « Autres dépendances » absents) ; `--gabarit-anterieur` seulement pour une fiche pas encore migrée, à signaler au registre.

**Principes.** Simplifier l’exposition, jamais la réflexion. Trois niveaux : deux minutes (bandeau, chapeau, trajectoire, six idées, repères), dix minutes (sections), vérification repliée. Ni seuil, ni dixième, ni arbitrage de grille au PUBLIC, sauf s’il change la lecture. Une absence de preuve s’écrit comme une limite (« les sources consultées ne montrent pas »), et un titre n’est jamais plus catégorique que son texte. « n.d. » devient « non documenté ». Une idée n’apparaît qu’une fois : la thèse énonce, le chapeau raconte, la trajectoire explique le solde, les six idées donnent les conséquences, le verdict conclut sans réénumérer.

**Ordre.**
1. Bandeau et chapeau en cartes à pictogramme, sur ivoire `--ivoire` (#F7F5EF), accents `--vert-profond` (#234B43). L’ivoire est réservé au premier niveau de lecture, jamais aux sections. Pas de mention « Évaluation éditoriale documentée, non mesure statistique ».
2. Sommaire collant et bien marqué, Tendances et France compris.
3. Trajectoire et repère historique côte à côte ; six idées en cartes à icône.
4. Repères en cartes, dix vignettes obligatoires : PIB nominal et en PPA (montant, puis rang) ; marchandises et services commerciaux, exportations et importations (OMC, même édition, UE comptée par États, note de périmètre `kpi-note`), en part mondiale puis « montant · rang » ; hors classement : « hors des 30 premiers » et montant national sourcé. Les vignettes de situation (réserves, recherche, énergie, fécondité) portent une pastille qualificative (`kpi-verdict v-bon` ou `v-alerte`) tirée d’une comparaison sourcée, un repère comparatif et une explication. Les mini-barres (`kpi-barres`) ne comparent qu’une même source et une même année ; un chiffre plus récent va en ligne secondaire datée (`kpi-sub`).
5. Tendances, neuf piliers, commerce replié après un résumé, réseaux en vignettes sans fond vert.
6. Forces et failles au gabarit figé (`gabarit_ff.py` « conforme »), triées par poids, horizon, pilier.
7. Verrous en étapes numérotées, hypothèse en pointillé ; trois états : risque, rupture extérieure sans verrou intérieur, verrou matérialisé.
8. Emprises : orbite, cartes, et une carte « Autres dépendances » non cotée dans la case libre. Un levier technologique se décrit par sa chaîne identifiable, non par une réserve générale.
9. Sous les cartes, encadré « La France et [le pays] » (filet tricolore, classes `fr-*`) : trois vignettes (échanges et rangs, stock d’investissements selon la Banque de France, entreprises implantées), trois lignes (coopération, rivalité, poids pour la France), une lecture prudente ; titre du type « Des liens solides, sans pouvoir de blocage démontré ». Détail au MASTER, chapitre Commerce.
10. Voisinage ; bascules en deux scénarios et une ligne d’alerte ; verdict sur fond vert profond ; sources repliées. Plus de schéma « Mécanisme ».

**Bandeau.** « Grille SAPERE v3.2 · Données arrêtées au [date] » ; la révision ne s’ajoute que si sa date diffère.

**Contrôles.** `comparer_reference.py assets/reference-v32/Claude-Sapere_KOR_Public_2026-11-30.html <PUBLIC fiche>` « conforme » (tout écart restant se justifie par le contenu du pays) ; `controle_milliers.py` (milliers à espace compris), `gabarit_ff.py`, `doublons_piliers.py` à 0, largeurs 1180/820/380 px sans débordement. Pas de France dans le commerce replié ; méthode avec « La règle commune de la dette ». Dans `derive-public.py` : chapeau cherché par `<p\b` (pas les `<path>` SVG) ; bandeau à date unique accepté. Si un de ces fichiers ou classes manque à la skill, le reprendre dans `forces-et-failles/asie-de-l-est/commun/skill-ff-maj-2026-11-30/` du projet.

**Livraison.** Aperçu, Public et Master joints dans le fil, déposés dans `forces-et-failles/<région>/<ISO>/actuel/` et copiés sur le Mac. Les questions de méthode vont au registre de la série.

**Justifier et sourcer sans alourdir (révision 2026-09-27-n, validée par l’auteur le 27 septembre 2026).** Dans le PUBLIC, chaque pilier se justifie par une chaîne en trois blocs, `chaine_html()` de `scripts/appels.py` : « Ce qu’on observe » (faits datés et sourcés), « Ce que dit la règle » (la bande de la grille que ces faits ouvrent), « Le jugement SAPERE » (le dixième retenu, présenté comme une appréciation). Les sources ne coupent plus le texte : `appels_html()` remplace chaque citation du volet public par un appel numéroté en exposant et réunit les références dans une section « Sources » unique, en fin de page, dans l’ordre d’apparition ; la grille de sources de la méthodologie publique disparaît. Le MASTER garde ses citations en ligne. Fiche de référence : Laos, 27 septembre 2026.

**Un fait par pilier (révision 2026-10-24-a, décision de l’auteur du 24 octobre 2026).** Dans la fenêtre de chaque pilier du PUBLIC, chaque bloc a son rôle et un fait n’y figure qu’une fois. « Ce qu’on observe » donne les chiffres qui fixent la note. « Ce qui tient » et « Ce qui fragilise » donnent les raisons de fond : institutions, acteurs, mécanismes, faits nouveaux. Ils ne redisent ni un chiffre, ni un fait, ni une idée déjà donnés par « Ce qu’on observe » ou par « Le jugement SAPERE », même reformulés. La tendance donne la situation de 2020 et le sens de l’évolution, sans redire les valeurs actuelles déjà affichées. Une même série de chiffres ne doit pas fournir à la fois l’observation, la force et la tendance. Contrôle obligatoire avant livraison : `python3 scripts/doublons_piliers.py <PUBLIC.html>` doit répondre 0 doublon (il compare, pilier par pilier, les chiffres et les suites de 6 mots). Le script ne voit pas les reformulations : relire aussi chaque pilier à l’œil. Une valeur pivot (`*-pivots.txt`) retirée de « Ce qui tient » ou « Ce qui fragilise » doit rester dans le MASTER, par exemple dans le complément du pilier, sinon la dérivation échoue. Pour une fiche déjà publiée dont la page en ligne a reçu des retouches après le générateur, corriger la copie conforme du widget avec `scripts/reecrire_piliers.py`, qui ne touche que ces trois blocs.

**Écrire pour le lecteur, pas pour l’atelier (révision 2026-10-16-a, demandée par l’auteur le 16 octobre 2026, fiche de référence : Philippines).** Quatre règles s’appliquent à toute page publique, et au MASTER pour ce qui est lu par l’auteur.

1. *Une idée par ligne.* Jamais quatre ou cinq idées dans le même paragraphe. « Ce qu’on observe » se compose de trois à cinq lignes courtes ; chaque ligne porte un seul fait, daté, avec son acteur et son chiffre éventuel, et commence par la date ou l’acteur (« Depuis 2023, quatre bases de plus sont ouvertes aux soldats américains. » / « En juin 2026, Pékin réplique en sanctionnant le ministre de la Défense. »). Une phrase qui enchaîne deux faits par « et », « puis » ou un point-virgule se coupe en deux lignes. Dans le générateur, l’observation est une liste de phrases, réunie par `'</p><p>'` avant l’appel à `chaine_html()` : `if isinstance(o,list): o='</p><p>'.join(o)`. La même discipline vaut pour les blocs « Pourquoi », les forces et failles et le verdict : un paragraphe porte une idée, développée, non une énumération.
2. *Un chiffre après la virgule au plus.* Les chiffres publics s’affichent à l’entier ou au dixième (« 0,7 % », « 84,5 »), jamais au centième. Exceptions : les notes et le score sur 5 (au dixième par construction) et le seuil de pauvreté de 8,30 dollars, nom officiel de la mesure. Un indice de 0 à 1 s’écrit sur 100 (« 72 sur 100 »). La somme pondérée non arrondie reste au MASTER et au journal. Un nombre en milliers qui, avec la virgule anglaise, peut se lire comme un décimal (« 35,526 km ») est arrondi ou reformulé (« 35,500 km », « environ 1,500 milliards »). Une proportion se dit comme on la dit à voix haute (« six habitants sur dix » pour 58,7 %), sans l’approximer à tort.
3. *Aucun vocabulaire d’atelier.* Le lecteur ne doit pas apprendre comment SAPERE fonctionne en coulisse : ni « base », « briques », « corpus de presse », « collecte », « calibrage », ni noms de scripts, ni « chaîne », « bande », « sous-indicateur » sans explication. Les intertitres sont des mots de lecteur (Le diagnostic, La dynamique, Le point de bascule, Le mécanisme). Un mécanisme économique s’explique en une phrase concrète avant tout chiffre ; une notion technique (haute technologie, réserves en mois d’importations) est définie dans la phrase où elle apparaît. Tester chaque bloc à voix haute : si un lecteur curieux de géopolitique doit relire pour comprendre, réécrire.
4. *Illustrer chaque affirmation (révision 2026-11-09-a, demandée par l’auteur le 9 novembre 2026, fiche de référence : Argentine).* Une affirmation générale ne reste jamais sèche : elle porte au moins un chiffre, un exemple nommé ou l’explication qui la rend concrète pour un lecteur francophone qui ne connaît pas le pays. Les cas relevés sur la fiche Argentine servent de modèle :
   - un constat qualitatif se chiffre : « la consommation reste affaiblie par la perte de pouvoir d’achat » devient « le salaire minimum achète 39 % de moins qu’en novembre 2023 » ;
   - un chiffre isolé se situe par une comparaison : voisins de la région, moyenne régionale ou mondiale, année de référence, objectif légal (taux d’homicides, dépense militaire, score PISA, budget de la science, rang RSF) ;
   - une décision se dit avec son motif (sortie de l’OMS, renoncement aux BRICS), un dysfonctionnement avec sa cause (pertes du réseau électrique) ;
   - une personne, une entreprise, un programme ou un palmarès peu connus en France reçoivent une apposition ou une infobulle (Rafael Grossi, Tenaris, Ternium, plan Bandera, les lauréats des prix Nobel) ;
   - une élection se dit avec son vainqueur et son score ; un achat d’armement, s’il est neuf ou d’occasion et qui a dû l’autoriser ; une note des agences, avec l’agence, la note et la date ;
   - un indicateur contre-intuitif (un taux de scolarisation supérieur à 100 %) s’explique dans la phrase ; une estimation sans décompte officiel se dit comme telle.

   Le chiffre ajouté dans « Ce qui tient » ou « Ce qui fragilise » ne reprend pas un chiffre de « Ce qu’on observe » (règle « Un fait par pilier ») : `doublons_piliers.py` reste à 0. Chaque ajout est sourcé, et sa source rejoint la liste du pilier. Contrôle avant livraison : relire chaque ligne de « Ce qu’on observe », « Ce qui tient », « Ce qui fragilise », des forces et des failles avec quatre questions : de combien ? par rapport à quoi ? pourquoi ? qui est-ce ? Une ligne qui n’y répond pas s’enrichit, ou se signale à l’auteur avec la raison.

Ces règles se corrigent dans le générateur, jamais dans une copie du PUBLIC. Le texte de la règle du IX, contrôlé mot à mot par la dérivation, ne se reformule pas ; les lettres A à E du IX gardent leur forme « A … = 4 ».


Si la pauvreté figure parmi les chiffres clés, mettre en avant la mesure internationale au seuil commun de **8,30 dollars par personne et par jour, en PPA de 2021**. Conserver le taux national dans l’analyse et son suivi temporel distinct. Appliquer les précautions de comparaison et de millésime de [production-public.md](references/production-public.md).

Livrer avec la convention commune :

- `Claude-Sapere_[ISO3]_Master_[AAAA-MM-JJ].html`
- `Claude-Sapere_[ISO3]_Public_[AAAA-MM-JJ].html`
- Le fichier de veille interne lorsque des seuils de bascule sont définis.

**Étiquettes WordPress (règle du 20 octobre 2026).** À la livraison, proposer les étiquettes de la fiche en une ligne, choisies avec la skill `etiquettes-sapere` dans le vocabulaire du site : le pays, sa région (et « Asie occidentale » pour un pays de la liste M49 de l'ONU), ses organisations régionales, l'année, ses repères nommés sous leur forme simple (entreprises, dirigeants, ressources, infrastructures, monnaies : « TotalEnergies », « João Lourenço », « Corridor de Lobito », « Kwanza »), deux à quatre thèmes existants. Ni le nom de la série, que porte la catégorie, ni des formules composées pour la seule fiche (« Kwanza inflation »).

**Aperçu publié sur claude.ai (révision 2026-10-24-a).** Un aperçu publié en Artifact reçoit deux boutons d’enregistrement, « enregistrer la page » (document autonome) et « enregistrer le code Elementor (texte) » : `python3 scripts/bouton_enregistrer.py <aperçu> <nom-de-base> "<titre>"`, puis publication avec `capabilities={"downloads": true}`.

**Aperçu et export Elementor.** Livrer aussi un aperçu HTML autonome avec, tout en haut, un bouton portant exactement « exporter html elementor ». Utiliser `scripts/apercu-export.py` après la dérivation. Le bouton télécharge les octets du fragment PUBLIC complet, avec ses styles, son script public et son dossier inerte. Le bouton et la barre de l’aperçu restent hors du fichier exporté. Vérifier le téléchargement réel et son identité avec le PUBLIC, sur ordinateur et mobile.

La date du nom est celle de l'arrêt des données. Le PUBLIC enferme le MASTER sans scripts ni CSS dans un `<template data-role="dossier-analytique-sapere">`. Ce contenu reste lisible dans le fichier HTML : il ne doit contenir ni secret ni donnée confidentielle. Le texte visible de la page demeure autonome. Ne publier sur WordPress que si la demande le prévoit.

**Rien d’atelier dans ce qui est publié, même invisible (règle de l’auteur du 6 novembre 2026).** Le `<template>` n’est pas affiché, mais il est servi avec la page : quiconque lit le code source le lit. Le journal de fabrication (`<div data-role="journal">`) reste au dossier, comme l’exige la dérivation, mais il s’écrit pour cette lecture-là. Il ne nomme aucun outil d’intelligence artificielle ni aucun service de recherche (ChatGPT, Perplexity, Claude, Codex, Gemini, Mistral, Copilot…), ni le coach ou tout autre relecteur, et n’emploie aucun mot d’atelier (« briques », « base », « corpus », noms de scripts). Écrire « après relecture », « la presse du 28 octobre », « fiches de presse ». Les arbitrages de l’auteur, les notes et les sommes pondérées y restent. Cas d’origine : les fiches Suisse et Pays-Bas, publiées avec un journal qui nommait des outils et le coach, épurées en ligne le 6 novembre 2026. Une fiche publiée avant cette date se corrige à sa prochaine reprise, dans le MASTER source d’abord.

## Contrôle patrimonial transversal (règle de l’auteur du 31 octobre 2026)

S’applique à toute fiche produite à partir du 31 octobre 2026 ; les fiches antérieures le reçoivent à leur prochaine révision. Le texte de la règle fait foi tel qu’il est écrit :

> **Contrôle patrimonial transversal — Forces et Failles**
>
> Pour chaque force, faiblesse ou verrou stratégique identifié, vérifier si sa portée et sa durabilité dépendent d'un patrimoine physique déterminant : eau, nappes, sols, forêts, ressources naturelles ou infrastructures essentielles.
>
> Examiner, lorsque les données le permettent :
>
> - L'état du stock physique et son accessibilité.
> - Son évolution : prélèvement, recharge, dégradation, préservation ou reconstitution.
> - Son rôle effectif dans le maintien de la capacité analysée.
> - Les conséquences observées lors d'un choc et les amortisseurs disponibles.
> - Les bénéficiaires, les coûts et les vulnérabilités éventuellement transférées.
>
> Ne transformer un risque patrimonial en verrou que si son mécanisme, sa portée et ses effets sur la liberté d'action sont suffisamment documentés selon les règles de preuve SAPERE.
>
> Une ressource abondante n'est pas automatiquement une force ; une ressource rare n'est pas automatiquement une faiblesse.
>
> Si le risque est plausible mais non démontré, le consigner dans la fiche de recherche ou de vigilance, sans créer de verrou.
>
> Ne pas dupliquer les dépendances extérieures déjà traitées dans le dispositif existant.
>
> Ce contrôle ne crée ni nouvelle catégorie, ni nouveau score, ni rubrique publique obligatoire.

Raccordement au reste de la skill :

- **Moment** : après la notation et le choix des forces et failles, avant la rédaction de l’encadré « Les verrous ». Le contrôle porte sur chaque force, chaque faille et chaque verrou ou risque de verrou retenu.
- **Règles de preuve** : celles de [verrous.md](references/verrous.md) (définition, risque de verrou, garde-fous) et de la [charte](references/charte-sapere.md). Un mécanisme patrimonial documenté qui menace plusieurs capacités sans les empêcher encore reste un « risque de verrou », jamais un verrou démontré.
- **Fiche de recherche ou de vigilance** : le dossier de travail du pays (candidats conservés à part, fichier de veille interne lorsque des seuils de bascule sont définis). Rien de ce qui y est consigné ne passe au PUBLIC.
- **Dépendances extérieures déjà traitées** : la section « Dépendances extérieures » (`scripts/emprises.py`), le pilier V et la règle anti-double-comptage du pilier IX. Le contrôle regarde le stock physique du pays ; il ne redécrit pas une dépendance d’approvisionnement déjà exposée.
- **Effet** : aucun sur les notes, le score ou la trajectoire. Le résultat peut nourrir la rédaction d’une force, d’une faille ou d’un verrou existant, sous les règles « un fait par pilier » et anti-redite, ou rester au dossier de travail.
- **Journal** : une ligne au MASTER indique que le contrôle a été fait et ce qu’il conclut (patrimoine déterminant identifié ou non, risque consigné ou non).
- **Fiche du protocole léger (règle du 5 novembre 2026)** : lorsque le contrôle identifie un patrimoine déterminant, remplir la fiche d'une page du protocole léger (rubrique A11 de la skill `patrimoine-metabolisme-assurance`), ligne « réfutation » comprise, au dossier de travail. Elle ne passe jamais au PUBLIC. Sans patrimoine déterminant, la ligne du journal suffit.

## Cartes et points de rupture

Pour une carte de référence des sous-régions, employer la palette catégorielle de [regions-asie.md](references/regions-asie.md), reprise dans le champ `couleur` de chaque région de `references/pays-asie.json`. Inscrire le nom de chaque région sur la carte et dans la légende. Réserver les cinq couleurs de robustesse à la notation. La Turquie peut être représentée comme voisine ou actrice extérieure, sans fiche ni rang dans la série asiatique.

Employer Equal Earth ; méridien central 84° E pour la carte continentale asiatique. [La carte de référence de l’Asie](assets/asie-perimetre-retenu.html) illustre le périmètre retenu. Singapour, Maldives et Bahreïn reçoivent au besoin des symboles à leurs coordonnées réelles, avec une cible de clic d'au moins 11 px de rayon. Un pays hors série peut apparaître comme voisin ou acteur extérieur sans être compté parmi les 47.

Le registre `registre-ruptures-sapere` est une intégration facultative, pas un fichier fourni dans ce paquet. Si disponible et demandé, lire [la doctrine des points de rupture](references/registre-ruptures.md), vérifier les identifiants et suivre son schéma. Sans registre, décrire les dépendances, conserver les candidats à part dans le dossier de travail et signaler l'intégration non effectuée ; ne pas créer de tag `data-rupture` présenté comme confirmé. L'ajout d'objets au registre et la relance d'un pipeline nécessitent une demande qui inclut cette intégration.

## Vérifier et livrer

Relire intégralement pour un lecteur francophone intéressé par la géopolitique mais non spécialiste. Expliquer les termes nécessaires dans la phrase, alléger les titres abstraits et vérifier les légendes, tableaux et textes de méthode au même titre que le récit. Contrôler en particulier les trois règles de la révision 2026-10-16-a : une idée par ligne, aucun centième dans les chiffres publics, aucun mot d’atelier.

Utiliser [ressources.md](references/ressources.md) pour les commandes, formats d'entrée et dépendances. La dérivation utilise `--volet2 template` et refuse une sortie incohérente. Le calcul, les listes de pays et les contrôles se font avec les scripts du paquet, sans repartir d'une copie d'atelier ancienne.

Avant la livraison, vérifier que le contrôle patrimonial transversal a été fait sur chaque force, faille et verrou, et que sa conclusion figure au journal du MASTER ; un risque patrimonial plausible mais non démontré reste au dossier de travail, sans verrou.

Avant la livraison, contrôler le PUBLIC entier, dossier embarqué compris, et le MASTER : `grep -Eoiw 'ChatGPT|Perplexity|Claude|Codex|Gemini|Mistral|Copilot|coach|briques?' <fichier.html> | sort | uniq -c` ne doit rien renvoyer (règle du 6 novembre 2026). Un résultat se corrige dans le MASTER et dans le générateur, puis la dérivation se rejoue ; jamais dans la seule copie publiée.

Avant la livraison, passer `scripts/doublons_piliers.py` sur le PUBLIC : 0 doublon exigé (règle « un fait par pilier »). Avant la livraison, vérifier que les quatre comparaisons commencent en 2020 et que les neuf flèches ont une justification temporelle explicite, identique dans les deux livrables.

Vérifier le rendu à 1180, 820 et 380 px, dans un harnais avec métadonnée viewport : absence de débordement global, matrices et tables lisibles, modal du MASTER réellement visible puis refermable au toucher, impression du PUBLIC avec détails dépliés, absence d'erreurs JavaScript. Les contrôles de source ne remplacent pas ce rendu.

Pour un lot, mesurer les fichiers présents au début et à la fin avec `scripts/etat-asie.py` pour l’Asie et `scripts/etat-54.py` pour l’Afrique. Les noms de statut décrivent des fichiers, pas leur publication ; pour une autre série, travailler depuis une liste explicite de pays attendus. Un couple de fichiers présent n'est pas une validation éditoriale. Un classement ne porte que sur les pays effectivement calibrés sous la même grille.

Terminer par les liens vers les livrables et une indication brève des vérifications réellement effectuées. Nommer les contrôles non exécutés ou les données manquantes ; ne pas déclarer une production complète à partir du seul succès d'un audit de fichiers.

## Maillage interne SAPERE : compléments (règle commune du 21 octobre 2026)

La règle « Renvois internes » ci-dessus fixe déjà l'emplacement, le style et la proposition de deux ou trois renvois à l'auteur. Elle est complétée ainsi.

### Trouver les articles à citer
- **Chercher** les articles publiés qui traitent le même pays, la même période ou le même mécanisme :
  `python3 scripts/chercher_renvois.py "<pays>" "<thème>"` (lecture seule, sans mot de passe), ou la
  recherche du site. L'outil classe par pertinence et signale les orphelins.
- **Lire** chaque candidat avant de le retenir : le lien doit prolonger le raisonnement, pas
  l'illustrer. À pertinence égale, préférer un article qu'aucun autre ne cite encore.

### À la publication : un renvoi entrant
- Proposer à l'auteur **un article ancien** qui recevra un renvoi vers le nouveau, selon les
  mêmes règles. Sans ce lien entrant, le nouvel article reste orphelin.

### Après pose : la livraison au relais
- Chaque renvoi posé, dans le nouvel article comme dans l'ancien, fait l'objet d'une livraison
  JSON dans `coordination-maillage/entrees/` (dépôt `PATCHAPS/sb1-8xpiqdek`, branche
  `coordination-maillage`), selon `PROTOCOLE.md` : identifiant WordPress, widget, HTML exact du
  lien et 140 caractères de contexte avant. Statut `proposition` tant que rien n'est publié.
- Sans cette livraison, le contrôle du maillage ignore le lien, et une relivraison depuis les
  sources peut l'effacer.

### Contrôle avant livraison
- 2 ou 3 renvois sortants (ou la fourchette propre à la série), tous validés par l'auteur.
- Aucun renvoi vers un article non publié ; aucune URL reconstruite de mémoire.
- Un renvoi entrant proposé ; livraison au relais prévue.

## Relecture d'écriture IA (règle commune du 21 octobre 2026)

Après la rédaction et les corrections de fond, avant la livraison HTML, puis de nouveau après
chaque correction, vérifier que l'article ne porte pas les marques d'écriture IA recensées par la
page Wikipédia « Signs of AI writing » (WikiProject AI Cleanup, version d'octobre 2026).

1. **Mesurer** : `python3 scripts/mesure_ia.py article.html` (ajouter `--tout` si l'article n'a pas
   d'onglet `content1`). Le script compte les tics de la charte SAPERE et les signes Wikipédia :
   parallélismes négatifs, triades, chutes, emphase sur la portée, participes de fin de phrase,
   langage promotionnel, liens vagues, copule évitée, vocabulaire IA en grappe, conclusion
   « malgré ces défis », Markdown, balisage de chatbot, gabarits non remplis.
2. **Lire** `references/controle-ecriture-ia.md`, qui donne pour chaque signe sa forme française,
   son seuil et sa correction.
3. **Proposer, ne pas effacer** : un tableau numéroté (passage, proposition, signe visé) et la
   liste de ce qui est gardé tel quel, avec la raison. N'appliquer que les numéros validés par
   l'auteur. Un signe est l'indice d'un problème de fond (affirmation plus forte que les faits,
   source vague, portée non démontrée) : c'est le fond qu'on corrige, pas seulement la phrase.
4. **Zéro signe objectif à la livraison** : ni Markdown, ni balisage de chatbot (contentReference,
   [cite: …], utm_source=), ni gabarit non rempli, ni adresse au lecteur du type « J'espère que ».

Ne se touchent pas : les phrases écrites ou choisies par l'auteur, les faits, la voix de l'auteur.
Les détecteurs automatiques ne font pas foi, et la grille ne doit jamais rendre le texte terne :
Wikipédia elle-même range parmi les faux indices une grammaire parfaite ou une prose soutenue.

## Référencement après validation (règle commune du 21 octobre 2026)

Une fois l'article validé par l'auteur, et seulement alors, livrer dans la conversation, hors
artefact et hors fichier, le paquet suivant. Il remplace les consignes antérieures de la série sur
le nombre et la longueur des descriptifs, des chapôs et des mots-clés ; les consignes de la série
sur l'angle, le ton et les termes à privilégier restent valables.

1. **Trois descriptifs de référencement**, 140 caractères au plus chacun, espaces compris, comptés
   par script et affichés entre parenthèses. Chacun nomme le sujet principal (pays, personne,
   événement) et l'angle de l'article. Les trois diffèrent par l'angle (la thèse, la curiosité,
   le titre), pas seulement par la formulation. Recommander l'un des trois en une phrase.
   Jamais « Dans cet article », « Découvrez », ni promesse que l'article ne tient pas.
2. **Trois chapôs de 4 à 7 lignes** (60 à 120 mots environ), compréhensibles sans avoir lu
   l'article, par trois entrées distinctes : une scène ou un fait, la thèse, une question.
   Aucun ne dévoile la formule ou le verdict final.
3. **Cinq à sept mots-clés SEO, chacun avec sa nature**, un par ligne : « Mot-clé (nature) ».
   - **Principal** (un seul) : la requête que l'article doit gagner, telle qu'un lecteur la tape.
     Elle figure dans le titre ou le premier paragraphe, et dans au moins un descriptif ; sinon,
     le signaler à l'auteur.
   - **Secondaire** (un ou deux) : variante ou synonyme du principal.
   - **Longue traîne** (un ou deux) : expression de trois à cinq mots, souvent une question.
   - **Entité** (un ou deux) : nom propre réellement recherché (personne, lieu, institution, accord).
   - **Contexte** (zéro ou un) : période, date ou notion qui situe la requête.
   Préférer le terme que le public tape au terme savant. Le nom de la série n'est pas un mot-clé,
   sauf demande de l'auteur. Les mots-clés ne sont jamais recopiés comme étiquettes.
4. **Étiquettes WordPress**, sur une ligne distincte : skill `etiquettes-sapere`, dix au plus,
   huit visées, avec leur nombre entre parenthèses.

**Contrôle** : trois descriptifs de 140 caractères au plus, comptés ; trois chapôs de 4 à 7
lignes ; cinq à sept mots-clés, nature indiquée, un seul principal ; dix étiquettes au plus.