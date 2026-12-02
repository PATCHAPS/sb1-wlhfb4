#!/usr/bin/env python3
"""Mesure des tics d'écriture IA dans l'onglet Article d'un HTML SAPERE.

Usage : python3 mesure_ia.py article.html [--id content1] [--famille "porte,serrure,verrou,guichet"]
        python3 mesure_ia.py article.html --tout      # tout le document (séries sans onglet content1)
Sans onglet `content1`, le script mesure tout le document (hors style, script, template MASTER).
Signes ajoutés le 21 octobre 2026 d'après Wikipédia « Signs of AI writing » (oldid 1381194493) :
participes de fin de phrase, langage promotionnel, liens vagues, copule évitée, vocabulaire IA en
grappe, conclusions « malgré ces défis », Markdown et balisage de chatbot, gabarits non remplis,
guillemets droits, titres en casse anglaise.
Sortie : un bilan chiffré par catégorie, comparé aux seuils de
references/controle-ecriture-ia.md, puis la liste des phrases candidates.
Les détections sont heuristiques : chaque candidat se juge à l'oreille.
La prose mesurée exclut les formules détachées (p.sap-formule), les notes et les encadrés.
"""
import re, sys, html as H

SEUILS = {  # pour 1,500 mots environ ; proportionner si l'article est plus court ou plus long
    "parallelismes": 4, "triades": 2, "questions": 3,
    "chutes": 0.34, "deux_points_100": 1.0, "phrases_8_20": 0.60,
}
LEXIQUE = ["tient en un mot", "tient en quatre mots", "en somme", "c'est bien là", "peu importe :",
    "réponse :", "souligne", "témoigne", "incarne", "crucial", "charnière", "pivot", "héritage durable",
    "paysage", "s'inscrit dans", "rôle clé", "met en lumière", "mettre en lumière", "force est de",
    "ce texte", "il s'agit de", "les historiens", "les spécialistes", "certains observateurs",
    "l'ironie", "ironie de l'histoire", "stipulations"]

def texte_onglet(path, ident):
    s = open(path, encoding="utf-8").read()
    s = re.sub(r"<svg.*?</svg>", "", s, flags=re.S)
    i = -1 if "--tout" in sys.argv else s.find(f'id="{ident}"')
    if i >= 0:
        j = s.find('class="sapere-tab-content"', i + 10)
        seg = s[i:j if j > 0 else None]
        motif = r"<p>(.*?)</p>"  # prose seule : ni notes, ni titres, ni formules
    else:  # document entier, hors style, script et dossier MASTER inerte
        seg = re.sub(r"<(style|script|template)\b.*?</\1>", "", s, flags=re.S | re.I)
        motif = r"<p(?:\s[^>]*)?>(.*?)</p>"
    seg = re.sub(r'<span class="sap-bulle-texte">.*?</span>', "", seg, flags=re.S)
    paras = []
    for p in re.findall(motif, seg, flags=re.S):
        t = H.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", p))).strip()
        if t: paras.append(t)
    return paras


# Signes Wikipédia « Signs of AI writing » (ajout du 21 octobre 2026), transposés en français
WIKI_PROSE = {
    "participe de fin de phrase (analyse superficielle, §2.3)": r", (?:soulignant|illustrant|témoignant|reflétant|marquant|confirmant|démontrant|révélant|garantissant|renforçant|consolidant|contribuant|offrant|permettant|rappelant|traduisant)\b[^.?!]*[.?!]?$",
    "langage promotionnel (§2.4)": r"\b(?:niché|nichée|au cœur de|incontournable|emblématique|riche patrimoine|patrimoine riche|dynamique et|vibrant|époustouflant|à couper le souffle|joyau|véritable trésor|haut lieu)\b",
    "lien vague (§2.5)": r"\b(?:en lien avec|lié à|liée à|liés à|liées à|associé à|associée à|en relation avec|en rapport avec)\b",
    "copule évitée (§3.2)": r"\b(?:constitue|constituent|se pose en|fait figure de|s'impose comme|s’impose comme|se veut|sert de|servent de|représente un|représente une)\b",
    "« non seulement… mais » (§3.3.1)": r"\bnon seulement\b",
    "emphase sur la portée (§2.1)": r"\b(?:tournant majeur|moment charnière|témoigne de|témoignent de|marque un tournant|héritage durable|s'inscrit dans|s’inscrit dans|demeure un symbole|reste un symbole)\b",
    "conclusion « malgré ces défis » (§2.7)": r"\b(?:malgré ces défis|malgré ces difficultés|perspectives d'avenir|perspectives d’avenir|reste à voir|l'avenir dira|l’avenir dira)\b",
}
GRAPPE = ["par ailleurs", "en outre", "de plus", "crucial", "cruciale", "essentiel", "essentielle", "fondamental",
          "véritable", "plonger", "naviguer", "mosaïque", "tapisserie", "paysage", "écosystème", "enjeux majeurs",
          "pierre angulaire", "levier", "catalyseur", "complexe", "nuancé", "nuancée"]
WIKI_BRUT = {  # signes objectifs, cherchés dans le HTML brut
    "Markdown resté dans le texte (§6.1)": r"\*\*[^*\n]{2,80}\*\*|^#{2,4} |\]\(https?://",
    "balisage de chatbot (§6.3, §7.6)": r"contentReference|oaicite|oai_citation|turn0search|\[cite:|【|attached_file|ppl-ai-file-upload|grok_card|:::writing|utm_source=",
    "gabarit non rempli (§5.3)": r"\[À compléter|\[A compléter|\[à compléter|\b20\d\d-xx|xx-xx|\{\{[A-Z_]+\}\}|\bTODO\b|Lorem ipsum",
    "adresse à l'utilisateur (§5.1, §5.2)": r"J'espère que|J’espère que|N'hésitez pas|N’hésitez pas|Souhaitez-vous|les informations disponibles sont limitées|selon les informations disponibles",
}

def signes_wikipedia(path, ph):
    brut = open(path, encoding="utf-8").read()
    corps = re.sub(r"<(style|script|template)\b.*?</\1>", "", brut, flags=re.S | re.I)
    res = {}
    for nom, rx in WIKI_PROSE.items():
        res[nom] = [x for x in ph if re.search(rx, x, re.I)]
    txt = " ".join(ph).lower()
    res["vocabulaire IA en grappe (§3.1)"] = [w for w in GRAPPE if re.search(r"\b" + re.escape(w) + r"\b", txt)]
    for nom, rx in WIKI_BRUT.items():
        res[nom] = sorted(set(m.group(0)[:60] for m in re.finditer(rx, corps, re.M)))
    texte = H.unescape(re.sub(r"<[^>]+>", " ", corps))
    res["guillemets droits dans la prose (§4.7)"] = re.findall(r'"[^"<>]{3,60}"', texte)[:10]
    titres = [H.unescape(re.sub(r"<[^>]+>", "", t)).strip() for t in re.findall(r"<h[1-4][^>]*>(.*?)</h[1-4]>", corps, flags=re.S)]
    res["titres en casse anglaise (§4.1)"] = [t for t in titres if len(t.split()) >= 4 and sum(1 for w in t.split() if w[:1].isupper() and len(w) > 3) >= 3]
    return res

def phrases(t):
    return [x.strip() for x in re.split(r"(?<=[.?!])\s+", t) if x.strip()]

def main():
    if len(sys.argv) < 2: sys.exit(__doc__)
    ident = sys.argv[sys.argv.index("--id") + 1] if "--id" in sys.argv else "content1"
    paras = texte_onglet(sys.argv[1], ident)
    txt = " ".join(paras); mots = len(txt.split()); ph = phrases(txt)
    L = [len(x.split()) for x in ph]
    neg = []
    for k, x in enumerate(ph):
        nxt = ph[k + 1] if k + 1 < len(ph) else ""
        if re.search(r"\b(n'|ne )[^.?!]*\b(pas|plus|point)\b", x, re.I) and re.match(r"(C'est|Il |Elle |Ils |Elles |On )", nxt):
            neg.append(x + " / " + nxt)
        elif re.search(r", pas (celui|celle|ceux|pour|de|la|le|les)\b|\bplutôt que\b|\bnon pas\b|\bmoins [^.]{1,40} que\b", x, re.I):
            neg.append(x)
        elif re.search(r"\b(n'|ne )[^.:]*\b(pas|plus)\b[^.]*: (elle|il|ils|elles|on) ", x, re.I):
            neg.append(x)
    tri = []
    def court(seg): return 1 <= len(seg.split()) <= 4
    for x in ph:
        segs = [g.strip(" .;:!?") for g in re.split(r",", x)]
        for k in range(len(segs) - 2):
            a, b, c = segs[k], segs[k + 1], segs[k + 2]
            c2 = re.sub(r"^(et|ou|ni) ", "", c)
            if not (court(a) and court(b) and court(c2)): continue
            premiers = [g.split()[0].lower() for g in (a, b, c2)]
            anaphore = len(set(premiers)) == 1
            liaison = bool(re.match(r"(et|ou|ni) ", c))
            infinitifs = all(re.search(r"(er|ir|re|oir)$", w) for w in premiers)
            participes = all(re.search(r"(ée?s?|ie?s?|ue?s?)$", w) for w in premiers)
            if anaphore or liaison or infinitifs or participes:
                tri.append(x); break
        m = re.search(r"(\b[\w'’-]+(?: [\w'’-]+){0,3}), ([\w'’-]+(?: [\w'’-]+){0,3}) et ([\w'’-]+(?: [\w'’-]+){0,3})\b", x)
        if m and x not in tri: tri.append(x)
    for k in range(len(ph) - 2):
        if all(len(ph[k + d].split()) <= 4 for d in range(3)):
            tri.append(" ".join(ph[k:k + 3]))
    ques = [x for x in ph if x.endswith("?")]
    def est_chute(p):
        d = phrases(p)[-1]
        return len(d.split()) <= 10 or " : " in d or d.endswith("?")
    sans_resp = [phrases(p)[-1] for p in paras if len(phrases(p)) > 1 and est_chute(p)]
    doubles = [" / ".join(phrases(p)[-2:]) for p in paras if len(phrases(p)) > 2 and all(len(x.split()) <= 10 for x in phrases(p)[-2:])]
    hachees = []
    k = 0
    while k < len(ph):
        j = k
        while j < len(ph) and len(ph[j].split()) < 10: j += 1
        if j - k >= 4: hachees.append(" ".join(ph[k:j]))
        k = max(j, k + 1)
    famille = []
    if "--famille" in sys.argv:
        mots_f = [m.strip().lower() for m in sys.argv[sys.argv.index("--famille") + 1].split(",") if m.strip()]
        famille = [x for x in ph if any(re.search(r"\b" + re.escape(m) + r"s?\b", x.lower()) for m in mots_f)]
    chutes = [phrases(p)[-1] for p in paras if len(phrases(p)) > 1 and len(phrases(p)[-1].split()) <= 8]
    lex = [w for w in LEXIQUE if w in txt.lower()]
    dp = txt.count(" :"); pv = txt.count(" ;"); par = txt.count("(")
    r = lambda ok: "OK " if ok else "À REVOIR"
    print(f"Prose : {mots} mots, {len(ph)} phrases, moyenne {sum(L)/max(len(L),1):.1f} mots par phrase")
    p820 = sum(1 for x in L if 8 <= x <= 20) / max(len(L), 1); plong = sum(1 for x in L if x > 25) / max(len(L), 1)
    print(f"{r(p820 <= SEUILS['phrases_8_20'])} phrases de 8 à 20 mots : {p820:.0%} (seuil {SEUILS['phrases_8_20']:.0%}) ; plus de 25 mots : {plong:.0%} (viser 10 % au moins)")
    print(f"{r(len(neg) <= SEUILS['parallelismes'])} parallélismes négatifs candidats : {len(neg)} (seuil {SEUILS['parallelismes']})")
    print(f"{r(len(tri) <= SEUILS['triades'])} triades candidates : {len(tri)} (seuil {SEUILS['triades']})")
    print(f"{r(len(ques) <= SEUILS['questions'])} questions : {len(ques)} (seuil {SEUILS['questions']} rhétoriques ; exclure les questions documentaires)")
    print(f"{r(len(chutes) <= SEUILS['chutes'] * len(paras))} chutes courtes en fin de paragraphe : {len(chutes)} sur {len(paras)} paragraphes")
    print(f"{r(dp / max(mots,1) * 100 <= SEUILS['deux_points_100'])} deux-points : {dp} ({dp / max(mots,1) * 100:.1f} pour 100 mots) ; points-virgules : {pv} ; parenthèses : {par}")
    print(f"{r(len(sans_resp) <= 0.5 * len(paras))} paragraphes sans respiration (fin sur chute, deux-points ou question) : {len(sans_resp)} sur {len(paras)} (la moitié au plus)")
    print(f"{r(not doubles)} doubles chutes (deux phrases brèves en fin de paragraphe) : {len(doubles)}")
    print(f"{r(not hachees)} séries hachées (4 phrases de moins de 10 mots d'affilée ou plus) : {len(hachees)}")
    if "--famille" in sys.argv:
        print(f"{r(len(famille) <= 3)} métaphore filée : {len(famille)} phrases (trois stations au plus)")
    print(f"{r(not lex)} lexique à surveiller : {', '.join(lex) if lex else 'aucun'}")
    wk = signes_wikipedia(sys.argv[1], ph)
    print("\nSignes Wikipédia « Signs of AI writing » (indices, pas preuves) :")
    seuils_wk = {"vocabulaire IA en grappe (§3.1)": 3, "copule évitée (§3.2)": 3, "lien vague (§2.5)": 2}
    for nom, lst in wk.items():
        print(f"{r(len(lst) <= seuils_wk.get(nom, 0))} {nom} : {len(lst)}")
    for nom, lst in wk.items():
        if lst:
            print(f"\n--- {nom.upper()}")
            for x in lst: print("  ·", str(x)[:220])
    for titre, lst in (("PARALLÉLISMES", neg), ("TRIADES", tri), ("QUESTIONS", ques), ("CHUTES", chutes),
                       ("SANS RESPIRATION", sans_resp), ("DOUBLES CHUTES", doubles), ("SÉRIES HACHÉES", hachees), ("MÉTAPHORE FILÉE", famille)):
        if lst:
            print(f"\n--- {titre}")
            for x in lst: print("  ·", x[:220])

if __name__ == "__main__":
    main()
