# Gabarit public v3.2 : fiche de référence et générateurs d'exemple

**Point de départ obligatoire de toute page PUBLIC arrêtée depuis le 30 novembre 2026.**
Ne pas partir de `assets/template-page-deux-volets.html` (exemple Niger, grille v2 : il porte encore le schéma « Mécanisme » et l'ancienne mise en page) ni d'une ancienne page publiée.

- `Claude-Sapere_KOR_Public_2026-11-30.html` : page de référence (Corée du Sud). La comparer à la fiche produite : `python3 scripts/comparer_reference.py assets/reference-v32/Claude-Sapere_KOR_Public_2026-11-30.html <PUBLIC>`.
- `exemple_build_public_KOR.py`, `exemple_build_public_JPN.py` : générateurs réels (Corée, Japon). Ils montrent l'enchaînement complet : sections dérivées du MASTER, repères (dix vignettes, pastilles `_QUALIF`, rangs `_LIGNES`), encadré France (`_vign`, `_ligne`, `_FLAG`), carte « Autres dépendances », réécriture publique, gabarit Forces et failles, dérivation. Les chemins `/home/user/...` sont ceux de l'atelier : les adapter.
- `exemple_reecriture_KOR.py` : table de réécriture publique (rang en tête des repères, services).

Enchaînement minimal :
1. Construire le volet 1 (sections dans l'ordre de la référence, sans « Mécanisme »).
2. `public = gabarit_v32.appliquer(public, chapeau=..., idees=..., histoire=..., note_services=...)`.
3. `gabarit_ff.appliquer(...)` puis `gabarit_ff.controler(...)`.
4. `derive-public.py ... --arrete AAAA-MM-JJ --revise AAAA-MM-JJ` : la dérivation refuse d'écrire si `gabarit_v32.controler` trouve un écart (Mécanisme, dix repères dont services, fonds ivoire et vert, encadré France, carte Autres dépendances, verrous, bascules, règle de la dette, date unique).
5. `controle_milliers.py`, `doublons_piliers.py`, `comparer_reference.py`, rendu 1180/820/380 px.

La feuille de style vient de `assets/socle-ff.css` (version du 30/11/2026 : règles `.ivoire`, `#verdict` vert profond, `fr-*`, `kpi-verdict`, `kpi-barres`) via `feuille.py` ; une feuille plus ancienne fait échouer le contrôle des fonds.
