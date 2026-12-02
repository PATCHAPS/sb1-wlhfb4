#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""L'état des cinquante-quatre, mesuré et non rappelé.

LE VERROU QUI MANQUAIT, ET IL EXPLIQUE LES OUBLIS. Rien, nulle part, ne tenait
la liste des cinquante-quatre pays en face de leur état. « Fini » voulait dire
« le lot que je viens de lancer s'est terminé », jamais « les cinquante-quatre
sont au gabarit ». Huit fiches d'Afrique centrale ont ainsi été aspirées,
vérifiées, inscrites au classement — puis laissées, sans que rien ne le signale.

Ce registre ne se tient pas à la main : il se MESURE à chaque passage, depuis
les fichiers eux-mêmes. Un registre qu'on met à jour se périme ; un registre
qu'on recalcule ne le peut pas.

Les couples MASTER/PUBLIC sont contrôlés avec la grille v2 et un dossier inerte.
Les anciennes entrées JSON restent reconnues comme travail à produire.
Usage : python3 etat-54.py [DOSSIER] [--court]
"""
import glob, io, json, os, re, sys

REGIONS = {
    "Afrique de l'Ouest": [
        ('ben', 'Bénin'), ('bfa', 'Burkina Faso'), ('civ', "Côte d'Ivoire"),
        ('cpv', 'Cap-Vert'), ('gha', 'Ghana'), ('gin', 'Guinée'), ('gmb', 'Gambie'),
        ('gnb', 'Guinée-Bissau'), ('lbr', 'Liberia'), ('mli', 'Mali'), ('ner', 'Niger'),
        ('nga', 'Nigeria'), ('sen', 'Sénégal'), ('sle', 'Sierra Leone'), ('tgo', 'Togo')],
    'Afrique du Nord': [
        ('dza', 'Algérie'), ('egy', 'Égypte'), ('lby', 'Libye'), ('mar', 'Maroc'),
        ('mrt', 'Mauritanie'), ('tun', 'Tunisie')],
    'Afrique centrale': [
        ('bdi', 'Burundi'), ('caf', 'Centrafrique'), ('cmr', 'Cameroun'),
        ('cod', 'RD Congo'), ('cog', 'Congo'), ('gab', 'Gabon'),
        ('gnq', 'Guinée équatoriale'), ('stp', 'São Tomé-et-Príncipe'), ('tcd', 'Tchad')],
    "Afrique de l'Est": [
        ('com', 'Comores'), ('dji', 'Djibouti'), ('eri', 'Érythrée'), ('eth', 'Éthiopie'),
        ('ken', 'Kenya'), ('mdg', 'Madagascar'), ('mus', 'Maurice'), ('rwa', 'Rwanda'),
        ('sdn', 'Soudan'), ('som', 'Somalie'), ('ssd', 'Soudan du Sud'),
        ('syc', 'Seychelles'), ('tza', 'Tanzanie'), ('uga', 'Ouganda')],
    'Afrique australe': [
        ('ago', 'Angola'), ('bwa', 'Botswana'), ('lso', 'Lesotho'), ('mwi', 'Malawi'), ('moz', 'Mozambique'),
        ('nam', 'Namibie'), ('swz', 'Eswatini'), ('zaf', 'Afrique du Sud'),
        ('zmb', 'Zambie'), ('zwe', 'Zimbabwe')],
}

DOSSIERS = ['.', 'ouest', 'nord', 'centre', 'est', 'australe', 'sud']


# LE DÉCOUPAGE SE VÉRIFIE À CHAQUE PASSAGE (révision -e du 19 septembre 2026,
# reconstituée le 20). L'Angola était rangé en Afrique centrale, selon l'ONU,
# alors que la skill prescrit l'Union africaine : il est en Afrique australe.
# Les effectifs de l'UA (Nord 6, Ouest 15, centrale 9, Est 14, australe 10) et
# l'absence de doublon sont contrôlés avant tout décompte.
EFFECTIFS_UA = {'Afrique du Nord': 6, "Afrique de l'Ouest": 15, 'Afrique centrale': 9,
                "Afrique de l'Est": 14, 'Afrique australe': 10}


def verifier_decoupage():
    erreurs = []
    for region, n in EFFECTIFS_UA.items():
        if len(REGIONS.get(region, [])) != n:
            erreurs.append('%s : %d pays, %d attendus' % (region, len(REGIONS.get(region, [])), n))
    tous = [iso for pays in REGIONS.values() for iso, _ in pays]
    doublons = sorted(set(i for i in tous if tous.count(i) > 1))
    if doublons:
        erreurs.append('doublons : ' + ', '.join(doublons))
    if len(tous) != 54:
        erreurs.append('%d pays au lieu de 54' % len(tous))
    if erreurs:
        sys.exit('DÉCOUPAGE DE L\'UNION AFRICAINE NON RESPECTÉ : ' + ' ; '.join(erreurs))


def dossier(iso):
    """Le MASTER JSON du pays, où qu'il soit rangé."""
    for d in DOSSIERS:
        for c in glob.glob(os.path.join(d, '*-fiche*.json')):
            try:
                if json.load(io.open(c, encoding='utf-8')).get('id') == 'sapere-' + iso:
                    return c
            except (ValueError, KeyError, IOError):
                continue
    return None


def livree(iso):
    # LA PLUS RÉCENTE, ET ELLE SEULE. Plusieurs millésimes cohabitent dans
    # l'atelier ; désigner le premier venu ferait passer une livraison du 13
    # pour l'état du jour.
    trouves = []
    for c in glob.glob('Claude-Sapere_%s_Public_*.html' % iso.upper()):
        t = io.open(c, encoding='utf-8', errors='replace').read()
        if 'data-role="dossier-analytique-sapere"' in t:
            trouves.append(c)
    return max(trouves) if trouves else None


def etat(iso):
    # Les livrables actuels exigent un couple MASTER/PUBLIC et une grille v2.
    from importlib.util import spec_from_file_location, module_from_spec
    from pathlib import Path
    spec = spec_from_file_location('etat_asie', Path(__file__).with_name('etat-asie.py'))
    mod = module_from_spec(spec)
    spec.loader.exec_module(mod)
    statut, fichier = mod.etat(Path('.'), iso, version='v2')
    if statut != 'ABSENTE':
        return statut, fichier
    if os.path.exists('%s-volet1.html' % iso):
        return 'À DÉRIVER', '%s-volet1.html' % iso
    d = dossier(iso)
    if d:
        return 'À ÉCRIRE', d
    return 'ABSENTE', ''


def main():
    import argparse
    ap = argparse.ArgumentParser(description='État des fichiers des 54 pays africains, sans certification de publication.')
    ap.add_argument('atelier', nargs='?', default='.')
    ap.add_argument('--court', action='store_true')
    args = ap.parse_args()
    if not os.path.isdir(args.atelier):
        ap.error('Dossier de travail introuvable.')
    os.chdir(args.atelier)
    verifier_decoupage()
    compte = {}
    for region, pays in REGIONS.items():
        lignes = [(iso, nom) + etat(iso) for iso, nom in pays]
        for _, _, e, _ in lignes:
            compte[e] = compte.get(e, 0) + 1
        print('%s : %d pays' % (region, len(lignes)))
        if not args.court:
            for iso, nom, e, fichier in lignes:
                print('  %s · %s · %s · %s' % (iso.upper(), nom, e, fichier))
    print('\n54 pays : ' + ', '.join('%d %s' % (n, e.lower()) for e, n in compte.items()))
    print('Présence sur disque seulement ; dérivation, sources et rendu restent à vérifier.')


if __name__ == '__main__':
    main()
