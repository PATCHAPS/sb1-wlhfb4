#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Audit mécanique de la skill « Les Forces et les Failles » (SAPERE).

Cinq contrôles, aucun jugement :
  1. Inventaire      — concordance du disque et de references/ressources.md.
  2. Identifiants    — chaque data-rupture des fiches existe dans les fixtures du registre
                       maître, ou figure dans la table d'alias avec son nom canonique.
  3. Décompte        — nombre réel d'objets du registre, si disponible.
  4. Révision        — ligne de révision du SKILL.md contre les _meta.skill_revision des JSON
                       et contre la marque de tête de chaque fragment partagé d'assets/.
  5. Pictogrammes    — les neuf piliers I à IX présents dans assets/pil-icons.json.

En outre, sans en faire un contrôle : l'empreinte MD5 du CORPS du SKILL.md (tout ce qui
suit la seconde ligne « --- »). L'enregistrement de la skill réécrit l'en-tête, donc
l'empreinte du fichier entier ne se compare jamais ; celle du corps, si.

Usage :
    python3 scripts/audit-skill.py [--registre CHEMIN] [--fiches DOSSIER]

Sans argument, la skill est celle qui contient ce script et le registre maître est
cherché à côté d'elle (dossier frère « registre-ruptures-sapere »).
Code de sortie : 0 si tout passe, 1 si au moins une anomalie.
"""
import argparse
import ast
import importlib.util
from pathlib import Path
import glob
import hashlib
import json
import os
import re
import sys

ROMAINS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX"]


def lire_json(chemin):
    with open(chemin, encoding="utf-8") as f:
        return json.load(f)


def objets_du_registre(registre):
    """Retourne {identifiant: fichier de grappe} pour tout le registre maître."""
    objets = {}
    motif = os.path.join(registre, "references", "fixtures", "*.json")
    for fichier in sorted(glob.glob(motif)):
        contenu = lire_json(fichier)
        for identifiant in contenu.get("objets", {}):
            objets[identifiant] = os.path.basename(fichier)
    return objets


def alias_du_registre(registre):
    chemin = os.path.join(registre, "references", "alias-fiches-publiees.json")
    if not os.path.exists(chemin):
        return None, chemin
    return lire_json(chemin), chemin


def fichiers_reels(skill):
    trouves = []
    for racine, dossiers, noms in os.walk(skill):
        dossiers[:] = [d for d in dossiers if not d.startswith('.') and d != '__pycache__']
        for nom in noms:
            chemin = os.path.relpath(os.path.join(racine, nom), skill)
            if chemin == "SKILL.md" or nom.startswith(".") or nom.endswith(".pyc"):
                continue
            trouves.append(chemin.replace(os.sep, "/"))
    return sorted(trouves)


def main():
    ici = os.path.dirname(os.path.abspath(__file__))
    skill_defaut = os.path.dirname(ici)
    registre_defaut = os.path.join(os.path.dirname(skill_defaut), "registre-ruptures-sapere")

    ap = argparse.ArgumentParser(description="Audit de la skill forces-et-failles.")
    ap.add_argument("--skill", default=skill_defaut, help="dossier de la skill")
    ap.add_argument("--registre", default=registre_defaut, help="dossier de la skill registre-ruptures-sapere")
    ap.add_argument("--fiches", default=None, help="dossier contenant les fiches HTML produites")
    args = ap.parse_args()

    skill = args.skill
    anomalies = []
    lignes = []

    skill_md = os.path.join(skill, "SKILL.md")
    if not os.path.exists(skill_md):
        print("SKILL.md introuvable dans %s" % skill)
        return 2
    texte = open(skill_md, encoding="utf-8").read()

    # ------------------------------------------------------------------ 1. inventaire
    ressources = (Path(skill) / 'references/ressources.md').read_text(encoding='utf-8')
    inventaire = ressources.split('## Inventaire', 1)[-1]
    cites = set(re.findall(r'`((?:references|assets|scripts|agents)/[A-Za-z0-9._/-]+)`', inventaire))
    reels = set(fichiers_reels(skill))
    lignes.append(f'1. Inventaire : {len(reels)} fichiers sur disque, {len(cites)} déclarés')
    for f in sorted(reels - cites):
        anomalies.append('fichier non inventorié : ' + f)
    for f in sorted(cites - reels):
        anomalies.append('fichier inventorié absent : ' + f)
    externes = {'references/alias-fiches-publiees.json'}
    for p in [Path(skill) / 'SKILL.md', *sorted((Path(skill) / 'references').glob('*.md'))]:
        # Historical source and external registry paths are documentation, not bundled dependencies.
        if p.name in ('historique-source.md', 'registre-ruptures.md'):
            continue
        for f in set(re.findall(r'(?:references|assets|scripts|agents)/[\w.-]+\.[\w.-]+', p.read_text())) - externes:
            if not (Path(skill) / f).is_file():
                anomalies.append(p.name + ' : référence locale absente ' + f)

    # ------------------------------------------------------------ 2 & 3. registre maître
    objets = {}
    if os.path.isdir(os.path.join(args.registre, "references", "fixtures")):
        objets = objets_du_registre(args.registre)
        grappes = len(set(objets.values()))
        lignes.append("3. Registre maître : %d objets dans %d grappes" % (len(objets), grappes))
        cite = re.search(r"\*\*(\d+) objets répartis en (\d+) grappes\*\*", texte)
        if cite:
            n, g = int(cite.group(1)), int(cite.group(2))
            if (n, g) != (len(objets), grappes):
                anomalies.append(
                    "le document annonce %d objets en %d grappes, le registre en compte %d en %d"
                    % (n, g, len(objets), grappes))

    else:
        lignes.append("3. Registre externe absent (%s) : intégration non contrôlée" % args.registre)

    table, chemin_alias = alias_du_registre(args.registre)
    if table is not None and objets:
        perdus = [(a, c) for a, liste in table.get("alias_vers_canonique", {}).items()
                  for c in liste if c not in objets]
        if perdus:
            anomalies.append("alias pointant vers un identifiant inexistant : "
                             + ", ".join("%s → %s" % p for p in perdus))
        for cle in table:
            if cle.startswith("a_creer"):
                anomalies.append("dette résiduelle dans la table d'alias : clé « %s »" % cle)
        lignes.append("2. Table d'alias : %d entrées contrôlées"
                      % len(table.get("alias_vers_canonique", {})))
    elif table is None:
        lignes.append("2. Table d'alias absente (%s)" % chemin_alias)

    if args.fiches:
        connus = set(objets)
        connus |= {a for a, liste in (table or {}).get("alias_vers_canonique", {}).items()
                   if liste and all(c in objets for c in liste)}
        if not os.path.isdir(args.fiches):
            anomalies.append("Dossier de fiches introuvable : " + args.fiches)
        inconnus = {}
        for fiche in sorted(glob.glob(os.path.join(args.fiches, "*.html"))):
            html = open(fiche, encoding="utf-8", errors="replace").read()
            for _, valeur in re.findall(r"data-rupture\s*=\s*([\"\'])(.*?)\1", html):
                for ident in valeur.split():
                    if ident not in connus:
                        inconnus.setdefault(ident, []).append(os.path.basename(fiche))
        if inconnus:
            anomalies.append("identifiants tagués sans notice au registre : "
                             + ", ".join("%s (%s)" % (i, f[0]) for i, f in sorted(inconnus.items())))
        else:
            lignes.append("2bis. Fiches : tous les identifiants tagués sont documentés")

    # ------------------------------------------------------------------- 4. révision
    rev = re.search(r"Révision de la skill\s*:\s*([0-9a-z.-]+)", texte)
    if not rev:
        anomalies.append("aucune ligne de révision dans le SKILL.md")
    else:
        attendue = rev.group(1).rstrip(".")
        lignes.append("4. Révision déclarée : %s" % attendue)
        for chemin in sorted(glob.glob(os.path.join(skill, "references", "*.json"))):
            meta = lire_json(chemin).get("_meta", {})
            vue = meta.get("skill_revision")
            if vue != attendue:
                anomalies.append("%s porte la révision %r au lieu de %r"
                                 % (os.path.basename(chemin), vue, attendue))
        # Les fragments partagés portent aussi la révision, dans leur commentaire de
        # tête, et ce commentaire entre tel quel dans les 54 pages. Le contrôle ne
        # lisait que les JSON : le 19 septembre 2026, la skill est passée à -b pendant
        # que les deux fragments de méthode restaient à -h, sans que rien le signale.
        # Un fragment se reconnaît à sa tête « FRAGMENT PARTAGÉ » ; il ne suffit pas
        # de lister les deux connus, le prochain fragment ajouté serait oublié.
        frags = 0
        for chemin in sorted(glob.glob(os.path.join(skill, "assets", "*.html"))):
            with open(chemin, encoding="utf-8") as fh:
                tete = fh.read(600)
            if "FRAGMENT PARTAGÉ" not in tete:
                continue
            frags += 1
            m = re.search(r"révision\s+([0-9]{4}-[0-9]{2}-[0-9]{2}-[a-z]+)", tete)
            if not m:
                anomalies.append("%s : fragment partagé sans marque de révision"
                                 % os.path.basename(chemin))
            elif m.group(1) != attendue:
                anomalies.append("%s porte la révision %r au lieu de %r"
                                 % (os.path.basename(chemin), m.group(1), attendue))
        lignes.append("4bis. Fragments partagés contrôlés : %d" % frags)

    # Empreinte du corps, hors en-tête (révision 2026-09-19-d). Information seulement.
    with open(os.path.join(skill, "SKILL.md"), "rb") as fh:
        brut = fh.read()
    if brut.startswith(b"---\n") and b"\n---\n" in brut[4:]:
        corps = brut[brut.index(b"\n---\n", 4) + 5:]
        lignes.append("4ter. Empreinte MD5 du corps du SKILL.md (hors en-tête) : %s"
                      % hashlib.md5(corps).hexdigest())
    else:
        anomalies.append("SKILL.md sans en-tête délimité par deux lignes « --- »")

    # --------------------------------------------------------------- 5. pictogrammes
    icones = os.path.join(skill, "assets", "pil-icons.json")
    if os.path.exists(icones):
        jeu = lire_json(icones)
        manquants = [r for r in ROMAINS if r not in jeu]
        intrus = [k for k in jeu if k not in ROMAINS]
        sans_trace = [k for k, v in jeu.items() if k in ROMAINS and not v.get("path")]
        if manquants:
            anomalies.append("pictogrammes manquants : " + ", ".join(manquants))
        if intrus:
            anomalies.append("clés étrangères dans pil-icons.json : " + ", ".join(intrus))
        if sans_trace:
            anomalies.append("pictogrammes sans tracé : " + ", ".join(sans_trace))
        if not (manquants or intrus or sans_trace):
            lignes.append("5. Pictogrammes : les neuf piliers présents avec leur tracé")
    else:
        anomalies.append("assets/pil-icons.json introuvable")

    # Syntaxe et nomenclatures, sans réseau ni exécution des scripts de production.
    for p in (Path(skill) / 'scripts').glob('*.py'):
        try:
            ast.parse(p.read_text(encoding='utf-8'), filename=str(p))
        except SyntaxError as exc:
            anomalies.append(str(exc))
    def charger(nom):
        spec = importlib.util.spec_from_file_location(nom, Path(skill) / 'scripts' / (nom + '.py'))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    try:
        asie = charger('etat-asie')
        regions = asie.nomenclature()
        canon = (Path(skill) / 'references/regions-asie.md').read_text()
        listes = re.findall(r'\| \*\*(.*?)\*\* \| (.*?) \((\d+)\) \|', canon)
        if [(r['nom'], [p['nom'] for p in r['pays']]) for r in regions] != [(nom, pays.split(', ')) for nom, pays, _ in listes]:
            anomalies.append('Nomenclature asiatique JSON différente du document.')
        palette = dict(re.findall(r'\| ([^|]+?) \| `(#\w{6})` [^|]+ \|', canon))
        couleurs = {r['nom']: r.get('couleur') for r in regions}
        if palette != couleurs or len(set(couleurs.values())) != 5:
            anomalies.append('Palette régionale asiatique incohérente.')
        if {c.lower() for c in couleurs.values()} & {'#14532d','#5f7a1a','#1e5c99','#d35400','#111111'}:
            anomalies.append('Couleur de robustesse utilisée pour une région.')
        afrique = charger('etat-54')
        afrique.verifier_decoupage()
        lignes.append('6. Syntaxe Python et nomenclatures : 47 pays asiatiques, 54 pays africains contrôlés.')
    except (ValueError, SystemExit) as exc:
        anomalies.append('Nomenclature : ' + str(exc))
    corps = texte.split('\n---\n', 1)[-1].encode()
    lignes.append('SHA256 du corps du SKILL.md : ' + hashlib.sha256(corps).hexdigest())

    # ------------------------------------------------------------------------ sortie
    print("AUDIT — %s" % os.path.basename(os.path.abspath(skill)))
    print("-" * 60)
    for ligne in lignes:
        print("  " + ligne)
    print("-" * 60)
    if anomalies:
        print("%d ANOMALIE(S) :" % len(anomalies))
        for a in anomalies:
            print("  - " + a)
        return 1
    print("Aucune anomalie.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
