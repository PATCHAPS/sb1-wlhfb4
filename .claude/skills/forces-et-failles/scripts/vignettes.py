#!/usr/bin/env python3
"""Vignettes : une section racontée en cartes (réseaux, infrastructures, fonctions critiques).

    from vignettes import vignettes_html
    html = vignettes_html([
        {'picto': 'rail', 'etiquette': 'Rail', 'chiffre': 'Fin 2026', 'legende': 'liaison rapide vers Johor Bahru',
         'texte': 'Le métro gagne des stations…', 'sources': src('rail', 'rts')},
        {'picto': 'avion', 'etiquette': 'Fonction critique', 'ton': 'alerte', …},
    ], chapeau='Sur une île…')

Chaque vignette : un pictogramme, une étiquette, un repère chiffré (facultatif) et sa
légende, un texte court, ses sources. Le ton « alerte » signale une dépendance.
Même logique que les emprises : la figure porte le repère, le texte porte le mécanisme.
"""
from html import escape

PICTOS = {
    'rail': '<path d="M7 3h10a3 3 0 0 1 3 3v8a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3zM4 10h16M8 14h.01M16 14h.01M8 17l-3 4M16 17l3 4"/>',
    'port': '<path d="M12 3a2 2 0 1 1 0 4 2 2 0 0 1 0-4zM12 7v14M5 12H3a9 9 0 0 0 18 0h-2M8 10h8"/>',
    'reseau': '<path d="M2 9a15 15 0 0 1 20 0M5 12.5a10 10 0 0 1 14 0M8.5 16a5 5 0 0 1 7 0M12 19.5h.01"/>',
    'paiement': '<path d="M3 6h18v12H3zM3 10h18M7 15h4"/>',
    'avion': '<path d="M2 16l20-8-2-2-7 3-5-5-2 1 3 6-4 2-2-1-1 1 3 3z"/>',
    'route': '<path d="M9 3L5 21M15 3l4 18M12 5v2M12 11v2M12 17v2"/>',
    'energie': '<path d="M13 2L4 14h7l-1 8 9-12h-7z"/>',
    'eau': '<path d="M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11z"/>',
    'cable': '<path d="M4 12h4l2-5 4 10 2-5h4"/>',
}

def _picto(nom):
    d = PICTOS.get(nom, PICTOS['cable'])
    return ('<svg class="vg-picto" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" '
            'stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">%s</svg>' % d)

def vignettes_html(items, chapeau=None):
    cartes = []
    for it in items:
        repere = ''
        if it.get('chiffre'):
            repere = '<div class="vg-repere"><span class="vg-chiffre">%s</span>%s</div>' % (
                it['chiffre'], ('<span class="vg-unite">%s</span>' % it['legende']) if it.get('legende') else '')
        cartes.append(
            '<li class="vg-carte%s"><div class="vg-tete">%s<span class="vg-etiquette">%s</span></div>%s'
            '<h3 class="vg-titre">%s</h3><p class="vg-texte">%s</p>%s</li>'
            % (' vg-alerte' if it.get('ton') == 'alerte' else '', _picto(it.get('picto')), escape(it['etiquette']),
               repere, it['titre'], it['texte'], it.get('sources', '')))
    return (('<p class="vg-chapeau">%s</p>' % chapeau if chapeau else '')
            + '<ul class="vg-grille">%s</ul>' % ''.join(cartes))
