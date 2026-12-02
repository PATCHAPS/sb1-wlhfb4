#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Carte de voisinage d'un pays, en projection Equal Earth (doctrine SAPERE § 5.2).

Sort un SVG autonome : le pays en bleu SAPERE, ses voisins en gris, la mer en
bleu pâle, et des cartouches reliés par un filet à chaque voisin nommé.

Contours : Natural Earth basse résolution (livré avec geopandas < 1.0).
Projection : Equal Earth (Šavrič, Patterson & Jenny, 2018), méridien central
réglable — jamais Mercator.
"""
import math, warnings
warnings.filterwarnings('ignore')
import geopandas as gpd
from shapely.geometry import Polygon, MultiPolygon

A1, A2, A3, A4 = 1.340264, -0.081106, 0.000893, 0.003796


def equal_earth(lon, lat, lon0=0.0):
    lam = math.radians(lon - lon0)
    phi = math.radians(lat)
    th = math.asin(math.sqrt(3) / 2 * math.sin(phi))
    den = 3 * (9 * A4 * th ** 8 + 7 * A3 * th ** 6 + 3 * A2 * th ** 2 + A1)
    x = 2 * math.sqrt(3) * lam * math.cos(th) / den
    y = A4 * th ** 9 + A3 * th ** 7 + A2 * th ** 3 + A1 * th
    return x, y


def anneaux(geom):
    if isinstance(geom, Polygon):
        polys = [geom]
    elif isinstance(geom, MultiPolygon):
        polys = list(geom.geoms)
    else:
        return []
    return [list(p.exterior.coords) for p in polys]


def construire(pays_iso, voisins, cartouches, lon0, bbox, taille=(640, 430),
               titre='', legende='', tolerance=0.06, mini=None, contours=None):
    if contours is None:
        try:
            contours = gpd.datasets.get_path('naturalearth_lowres')
        except AttributeError as exc:
            raise ValueError('Fournir contours=CHEMIN : jeu vectoriel EPSG:4326 avec iso_a3 ou ADM0_A3.') from exc
    monde = gpd.read_file(contours)
    if 'iso_a3' not in monde and 'ADM0_A3' in monde:
        monde = monde.rename(columns={'ADM0_A3': 'iso_a3'})
    if 'iso_a3' not in monde or monde.crs is None:
        raise ValueError('Les contours doivent déclarer un CRS et une colonne iso_a3 ou ADM0_A3.')
    monde = monde.to_crs('EPSG:4326')
    if pays_iso not in set(monde.iso_a3):
        raise ValueError('Contour absent pour %s : employer un symbole ponctuel aux coordonnées vérifiées.' % pays_iso)
    # allègement : Douglas-Peucker en degrés, le pays d'intérêt un cran plus fin
    monde['geometry'] = [g.simplify(tolerance / 3 if r == pays_iso else tolerance, preserve_topology=True)
                         for g, r in zip(monde.geometry, monde.iso_a3)]
    lonmin, lonmax, latmin, latmax = bbox
    # échelle commune, calculée sur la fenêtre géographique demandée
    coins = [equal_earth(lo, la, lon0) for lo in (lonmin, lonmax) for la in (latmin, latmax)]
    xs = [c[0] for c in coins]; ys = [c[1] for c in coins]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    W, H = taille
    marge = 8
    k = min((W - 2 * marge) / (x1 - x0), (H - 2 * marge) / (y1 - y0))
    dx = (W - k * (x1 - x0)) / 2
    dy = (H - k * (y1 - y0)) / 2

    def proj(lon, lat):
        x, y = equal_earth(lon, lat, lon0)
        return (dx + (x - x0) * k, dy + (y1 - y) * k)          # y inversé pour le SVG

    # --- découpe sur ce que le cadre montre réellement -------------------------
    # Rien ne doit sortir du viewBox : la géométrie hors champ ne se voit pas mais
    # pèse dans la page. On retrouve la fenêtre géographique effectivement visible
    # (le cadrage laisse du jeu sur un axe) en inversant la projection aux bords.
    from shapely.geometry import box as _box
    xa, xb = x0 - dx / k, x1 + dx / k
    ya, yb = y0 - dy / k, y1 + dy / k
    lats = [latmin + (latmax - latmin) * i / 40.0 for i in range(41)]
    lo_vues, la_vues = [], []
    for la in lats:
        th = math.asin(math.sqrt(3) / 2 * math.sin(math.radians(la)))
        den = 3 * (9 * A4 * th ** 8 + 7 * A3 * th ** 6 + 3 * A2 * th ** 2 + A1)
        f = 2 * math.sqrt(3) * math.cos(th) / den                # x = f · lam
        lo_vues += [lon0 + math.degrees(xa / f), lon0 + math.degrees(xb / f)]
    for yy in (ya, yb):                                          # latitudes visibles, par dichotomie
        lo_b, hi_b = -89.0, 89.0
        for _ in range(60):
            mid = (lo_b + hi_b) / 2
            if equal_earth(lon0, mid, lon0)[1] < yy:
                lo_b = mid
            else:
                hi_b = mid
        la_vues.append((lo_b + hi_b) / 2)
    cadre = _box(max(-180, min(lo_vues)), max(-90, min(la_vues)),
                 min(180, max(lo_vues)), min(90, max(la_vues)))
    monde = monde[monde.intersects(cadre)].copy()
    monde['geometry'] = [g.intersection(cadre) for g in monde.geometry]
    monde = monde[~monde.geometry.is_empty]

    def chemin(geom, pas=1):
        d = []
        for ring in anneaux(geom):
            pts = ring[::pas] if len(ring) > 60 else ring
            if pts[0] != pts[-1]:
                pts = pts + [pts[0]]
            p = ['M%.1f %.1f' % proj(*pts[0])]
            p += ['L%.1f %.1f' % proj(*c) for c in pts[1:]]
            d.append(' '.join(p) + ' Z')
        return ' '.join(d)

    out = []
    out.append('<svg viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">' % (W, H, W, H, titre))
    out.append('<rect x="0" y="0" width="%d" height="%d" fill="#EAF0F6"></rect>' % (W, H))   # la mer
    # les autres terres, en fond neutre
    for _, r in monde.iterrows():
        if r['iso_a3'] in (pays_iso,) or r['iso_a3'] in voisins:
            continue
        d = chemin(r.geometry)
        if d:
            out.append('<path d="%s" fill="#E4E0D6" stroke="#D5D0C4" stroke-width="0.6"></path>' % d)
    for iso in voisins:
        g = monde[monde.iso_a3 == iso]
        if len(g):
            out.append('<path d="%s" fill="#D9D4C7" stroke="#BDB7A8" stroke-width="0.8"></path>' % chemin(g.iloc[0].geometry))
    g = monde[monde.iso_a3 == pays_iso].iloc[0]
    out.append('<path d="%s" fill="#1E5C99" fill-opacity="0.92" stroke="#14406B" stroke-width="1"></path>' % chemin(g.geometry))

    # cartouches : {texte, ancre (lon,lat), boîte (x,y), largeur}
    # regroupés : sous 640 px, la feuille de style les masque — les textes de 10 px
    # deviendraient illisibles, et les quatre cartes sous la carte disent la même chose
    out.append('<g class="mapnotes">')
    for c in cartouches:
        ax, ay = proj(*c['ancre'])
        bx, by, bw = c['x'], c['y'], c['w']
        bh = c.get('h', 38)
        # filet du cartouche vers le point géographique
        cx = bx + bw / 2
        cy = by + bh if by + bh < ay else by
        out.append('<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" stroke="#55524C" stroke-width="1" stroke-dasharray="3 3"></line>' % (cx, cy, ax, ay))
        out.append('<circle cx="%.1f" cy="%.1f" r="3.2" fill="#8B1A1A"></circle>' % (ax, ay))
        out.append('<rect x="%.1f" y="%.1f" width="%.1f" height="%.1f" rx="4" fill="#FFFFFF" fill-opacity="0.94" stroke="#D5D0C4"></rect>' % (bx, by, bw, bh))
        out.append('<text x="%.1f" y="%.1f" font-size="11.5" font-weight="700" fill="#1A1A18">%s</text>' % (bx + 9, by + 15, c['titre']))
        ligne = by + 29
        for l in c['lignes']:
            out.append('<text x="%.1f" y="%.1f" font-size="10" fill="#55524C">%s</text>' % (bx + 9, ligne, l))
            ligne += 12
    out.append('</g>')
    if legende:
        out.append('<text x="%d" y="%d" font-size="9.5" fill="#7A766D">%s</text>' % (marge + 2, H - 6, legende))
    # COUCHE « mapmini » : sous 640 px, la feuille masque les cartouches et le SVG
    # tombe à 0,47 de son échelle ; un nom en corps 10 y fait cinq pixels. Cette
    # couche porte trois à cinq noms en corps 23 (onze pixels rendus), cernés de
    # blanc pour rester lisibles sur le pays comme sur la mer. Elle est masquée
    # au-dessus de 640 px. Sans elle, la carte d'un téléphone était muette sur les
    # quatre fiches d'Afrique de l'Est livrées le 18 septembre 2026.
    # mini : liste de (texte, lon, lat) ou (texte, lon, lat, couleur).
    if mini:
        out.append('<g class="mapmini">')
        for m in mini:
            t, lo, la = m[0], m[1], m[2]
            coul = m[3] if len(m) > 3 else '#1A1A18'
            x, y = proj(lo, la)
            out.append('<text x="%.1f" y="%.1f" text-anchor="middle" font-size="23" font-weight="800" fill="%s" '
                       'stroke="#FFFFFF" stroke-width="4" paint-order="stroke" letter-spacing="0.03em">%s</text>' % (x, y, coul, t))
        out.append('</g>')
    out.append('</svg>')
    return '\n'.join(out)


if __name__ == '__main__':
    svg = construire(
        pays_iso='TUN',
        voisins=['DZA', 'LBY', 'ITA'],
        lon0=12.0,
        bbox=(-2.5, 26.0, 24.0, 46.5),
        taille=(640, 430),
        titre='Carte du voisinage tunisien, projection Equal Earth',
        legende='',
        cartouches=[
            {'titre': 'Italie', 'lignes': ['Rive nord immédiate, premier point', "d'entrée des migrations irrégulières."],
             'ancre': (12.5, 42.0), 'x': 398, 'y': 14, 'w': 228, 'h': 46},
            # Chaque cartouche dit ce que SEULE la carte peut dire : le tracé, le couloir,
            # la façade. Les mesures (gaz, céréales, exportations) restent au schéma des
            # dépendances — une même donnée ne se lit jamais dans deux infographies.
            {'titre': 'Algérie', 'lignes': ["Le gazoduc algérien vers l'Italie", 'traverse le pays : redevance en gaz.'],
             'ancre': (3.0, 34.0), 'x': 12, 'y': 300, 'w': 222, 'h': 46},
            {'titre': 'Libye', 'lignes': ['Vide sécuritaire côté libyen : armes', 'et migrations passent par le sud-est.'],
             'ancre': (16.0, 30.0), 'x': 398, 'y': 356, 'w': 226, 'h': 46},
            {'titre': 'Tunisie', 'lignes': ["Ouverte sur la mer au nord et à l'est,", 'adossée au Sahara au sud.'],
             'ancre': (9.6, 34.5), 'x': 12, 'y': 120, 'w': 214, 'h': 46},
        ])
    open('carte-voisinage-tun.svg', 'w', encoding='utf-8').write(svg)
    print('SVG écrit :', len(svg), 'octets')
