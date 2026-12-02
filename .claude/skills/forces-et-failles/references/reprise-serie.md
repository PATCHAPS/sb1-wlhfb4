# Reprise d'une série régionale

Révision 2026-09-26-g (reprise de la règle des révisions e et f, chemins rendus indépendants de l'environnement).

**Déclencheur.** L'auteur nomme une région, une sous-région ou un continent avec la série (« Forces et Failles, Asie du Sud-Est », « on continue l'Afrique de l'Ouest », « où en est le Moyen-Orient ? »). Cette procédure passe avant tout le reste : aucune fiche ne s'écrit avant qu'elle ait été déroulée.

**L'auteur ne nomme rien et ne range rien.** Noms de fichiers, révisions du cadre, rangement en `actuel` : la séance s'en charge. L'auteur tranche les notes et choisit le pays ; le reste est mécanique.

**Pourquoi.** Le 26 septembre 2026, le cadre de l'Asie du Sud-Est donnait Singapour à 3,9 alors que sa fiche, écrite dans une autre discussion, était à 3,6 ; cinq fiches sur sept avaient changé depuis le calibrage sans que le cadre suive. Le disque est la seule mémoire commune à toutes les séances : la reprise part donc toujours de lui.

## Ouverture de séance, dans cet ordre

1. **Trouver le dossier SAPERE, sans le supposer.** Sur la machine de l'auteur, il se trouve en `/Users/sapere/SAPERE` ; dans un espace Cowork relié, en `$HOME/mnt/SAPERE`. Vérifier qu'il existe et contient `dossiers/forces-et-failles`. S'il est introuvable ou non relié, le demander, et ne rien affirmer sur la série avant d'y avoir accès. Ne jamais répondre de mémoire ni depuis le calibrage.
2. **Mesurer l'état.** Le script est dans la skill : `scripts/etat-serie.py`. Ne pas le chercher dans le dossier SAPERE, ne pas le réécrire, ne pas demander à l'auteur de le lancer. Commande :
   `python3 "$SKILL/scripts/etat-serie.py" "<dossier SAPERE>" --region "<région>" --ne-pas-ouvrir`
   Si l'environnement n'a pas accès au dossier de la skill (espace distant), en déposer une copie dans `SAPERE/outils/etat-serie.py` et vérifier que son MD5 lu sur la machine de l'auteur égale celui de la skill ; une copie de MD5 différent est périmée et se remplace. Relayer à l'auteur le résumé : N fiches écrites sur M, leurs scores, les pays à écrire, les alertes, et le chemin de la page d'état, écrite sous `SAPERE/dossiers/forces-et-failles/etat/`.
3. **Lire le cadre.** La révision la plus récente de `Cadre_FF_<Région>_*.md` (le script la nomme). Son § 2.1 fait foi pour les notes des fiches écrites ; le MASTER de chaque pays prime sur tout ; le calibrage n'est qu'un point de départ. S'il n'existe pas de cadre, le dire et le créer au premier arbitrage.
4. **Alertes d'abord.** Toute alerte (score non reporté, version hors `actuel`, pièce manquante) se présente à l'auteur avant de proposer un pays, avec la correction proposée.
5. **Proposer** le prochain pays (par défaut le mieux noté au calibrage parmi les pays à écrire, sauf consigne contraire du cadre) et attendre l'accord de l'auteur.

## Pendant la séance

La fiche se produit selon le SKILL.md. Les notes de départ sont celles du cadre ; tout changement de note se note au fil de l'eau, avec son motif.

## Clôture de séance, dans cet ordre

1. **Rangement.** Les livrables finaux vont dans `dossiers/forces-et-failles/[ISO3]/[année]/actuel/` ; la version remplacée part dans `historique/`. Un fichier laissé dans Téléchargements ou dans un dossier de sortie n'est pas livré.
2. **Nouvelle révision du cadre, si une note, un score ou un état a changé**, dans `dossiers/forces-et-failles/atelier-<continent>/<année>/<région>/`, nommée `Cadre_FF_<Région-avec-tirets>_<AAAA-MM-JJ><lettre>.md` : même jour, lettre suivante ; autre jour, nouvelle date sans lettre. Elle reprend la précédente en entier et y porte la ligne du pays (notes lues dans le MASTER, somme recalculée), le motif de chaque note qui s'écarte du calibrage et l'état. La révision précédente part dans `archives-cadre/`.
3. **Contrôle.** Relancer `etat-serie.py` : la fiche du jour doit apparaître écrite, sans alerte. Relayer le nouveau compte à l'auteur.

> *Le disque est la seule mémoire que toutes les séances partagent. Une décision qui n'y est pas écrite n'a pas été prise.*
