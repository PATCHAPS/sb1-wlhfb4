#!/usr/bin/env python3
"""Consolide une feuille de style SAPERE sans en changer le rendu.

Usage : css-consolide.py <entrée.css> <sortie.css> [--fusionner-media]

Ce que fait le script, et pourquoi c'est sans effet visuel :
1. Une déclaration est retirée quand une règle PLUS LOIN, au même sélecteur et
   dans le même contexte @media, redéfinit la même propriété (et que l'ancienne
   n'est pas !important face à une nouvelle qui ne l'est pas). Même sélecteur,
   même spécificité, même contexte : la seconde gagne toujours, la première ne
   s'applique jamais.
2. Les doublons à l'intérieur d'une même règle sont conservés : ce sont des
   repli volontaires (valeur ancienne puis valeur moderne).
3. Une règle vidée par l'étape 1 disparaît ; un bloc @media vidé aussi.
4. Avec --fusionner-media, les blocs @media de même requête sont regroupés à la
   place du DERNIER d'entre eux. Ce déplacement peut changer la cascade : il ne
   s'emploie que sous contrôle au pixel (voir references/ressources.md).
Les commentaires sont conservés à leur place.
"""
import sys, tinycss2

def decls(content):
    return tinycss2.parse_declaration_list(content, skip_whitespace=False, skip_comments=False)

def key(d):
    return d.lower_name

def run(css, fusion=False):
    top = tinycss2.parse_stylesheet(css, skip_whitespace=False, skip_comments=False)
    # aplatir : (contexte, index global, règle)
    items = []
    enfants = {}
    def kids(r):
        if id(r) not in enfants:
            enfants[id(r)] = tinycss2.parse_rule_list(r.content, skip_whitespace=False, skip_comments=False)
        return enfants[id(r)]
    def walk(rules, ctx):
        for r in rules:
            if r.type == 'qualified-rule':
                items.append((ctx, tinycss2.serialize(r.prelude).strip(), r))
            elif r.type == 'at-rule' and r.lower_at_keyword == 'media' and r.content is not None:
                q = ' '.join(tinycss2.serialize(r.prelude).split())
                walk(kids(r), ctx + (q,))
    walk(top, ())
    # dernière définition de chaque (contexte, sélecteur, propriété)
    last = {}
    parsed = {}
    for i, (ctx, sel, r) in enumerate(items):
        ds = [d for d in decls(r.content) if d.type == 'declaration']
        parsed[id(r)] = ds
        for d in ds:
            last[(ctx, sel, key(d))] = (i, d.important)
    removed = 0
    keep = {}
    for i, (ctx, sel, r) in enumerate(items):
        out = []
        for node in decls(r.content):
            if node.type == 'declaration':
                j, imp = last[(ctx, sel, key(node))]
                if j > i and not (node.important and not imp):
                    removed += 1
                    continue
            out.append(node)
        keep[id(r)] = out
    def ser_rule(r):
        body = tinycss2.serialize(keep[id(r)]).strip().rstrip(';').strip()
        if not any(n.type == 'declaration' for n in keep[id(r)]):
            return ''
        return tinycss2.serialize(r.prelude).strip() + '{' + body + '}'
    def ser(rules, ctx):
        parts = []
        for r in rules:
            if r.type == 'qualified-rule':
                parts.append(ser_rule(r))
            elif r.type == 'at-rule' and r.lower_at_keyword == 'media' and r.content is not None:
                q = ' '.join(tinycss2.serialize(r.prelude).split())
                inner = ser(kids(r), ctx + (q,)).strip()
                if inner:
                    parts.append(('@media ' + q + '{\n' + inner + '\n}', q))
            elif r.type == 'comment':
                parts.append('/*' + r.value + '*/')
            elif r.type == 'whitespace':
                continue
            else:
                parts.append(tinycss2.serialize([r]).strip())
        if fusion and not ctx:
            blocs = {}
            for p in parts:
                if isinstance(p, tuple):
                    blocs.setdefault(p[1], []).append(p[0])
            dernier = {}
            for n, p in enumerate(parts):
                if isinstance(p, tuple):
                    dernier[p[1]] = n
            res = []
            for n, p in enumerate(parts):
                if isinstance(p, tuple):
                    if dernier[p[1]] == n:
                        corps = '\n'.join(b[b.index('{') + 1:b.rindex('}')].strip() for b in blocs[p[1]])
                        res.append('@media ' + p[1] + '{\n' + corps + '\n}')
                else:
                    res.append(p)
            parts = res
        return '\n'.join(p if isinstance(p, str) else p[0] for p in parts if p)
    return ser(top, ()) + '\n', removed

if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    css = open(src, encoding='utf-8').read()
    res, n = run(css, '--fusionner-media' in sys.argv)
    open(dst, 'w', encoding='utf-8').write(res)
    print('%d déclarations mortes retirées ; %d → %d octets' % (n, len(css.encode()), len(res.encode())))
