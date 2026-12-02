# CSS Elementor Pro — Fiche Forces et Failles SAPERE (9 piliers)

CSS complet à copier dans le `<style>` du fichier HTML. Extrait le 10 juillet 2026
depuis la fiche validée Afrique du Sud V11 (seule source réelle et à jour disponible ;
l'ancienne version de ce fichier, héritée d'`acs-cvs-serie-afrique`, était obsolète
et ne couvrait pas la moitié des classes réellement utilisées : navigation sticky,
tooltips `.sapere-abbr`, blocs d'influence `.sapere-v2-*`, légende à 4 onglets, etc.)

Toutes les propriétés critiques portent `!important` pour résister aux overrides Elementor Pro.

```css
:root{--paper:#ffffff;--plate:#E6ECF2;--ink:#111111;--ink-soft:#2A2A2A;--ash:#4A4A4A;--ash-soft:#777777;--ash-light:#A8A8A8;--rule:rgba(17,17,17,0.18);--rule-soft:rgba(17,17,17,0.08);--vert:#1A5C2E;--vert-mid:#3b6d11;--orange:#854F0B;--rouge-vif:#D35400;--rouge:#A32D2D;--n1:#14532D;--n2:#5F7A1A;--n3:#1E5C99;--n4:#D35400;--n5:#111111;--vert-bg:rgba(26,92,46,0.07);--rouge-bg:rgba(163,45,45,0.07);}
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0;}
body{font-family:Inter;color:var(--ink);background:var(--paper);font-size:14px;line-height:1.6;-webkit-font-smoothing:antialiased;}
.sapere-outer{max-width:1100px;margin:0 auto;padding:0 32px;}
.fiche-pays{font-size:14px;border:1px solid var(--rule);border-radius:4px;overflow:visible;margin-bottom:40px;}
.fiche-hero{display:flex;align-items:stretch;border-bottom:1px solid var(--rule);}
.fiche-flag{width:8px;flex-shrink:0;background:linear-gradient(to bottom,#007A4D 20%,#FFB612 20% 40%,#DE3831 40% 60%,#002395 60% 80%,#000000 80%);}
.fiche-hero-main{flex:1;padding:14px 18px 12px;}
.fiche-nom{font-size:26px !important;font-weight:700;letter-spacing:-0.03em;line-height:1.15;}
.fiche-accroche{font-size:13px !important;font-style:italic;color:var(--ash);margin-top:3px;line-height:1.4;}
.fiche-sub{font-size:9px !important;text-transform:uppercase;letter-spacing:0.15em;color:var(--ash-soft);margin-top:4px;}
.fiche-hero-right{padding:14px 18px;min-width:220px;border-left:1px solid var(--rule-soft);display:flex;flex-direction:column;align-items:flex-end;gap:5px;}
.fiche-score-label-badge{font-size:11px !important;font-weight:600;padding:2px 8px;border-radius:3px;text-transform:uppercase;letter-spacing:0.06em;white-space:nowrap;}
.fiche-score-num{font-size:32px !important;font-weight:700;letter-spacing:-0.04em;line-height:1;}
.fiche-score-sub{font-size:10px !important;color:var(--ash-soft);text-align:right;max-width:150px;line-height:1.3;}
.sec-head{padding:6px 18px;font-size:9px !important;font-weight:500;text-transform:uppercase;letter-spacing:0.2em;color:var(--ash);background:var(--plate);border-bottom:1px solid var(--rule-soft);border-top:3px solid var(--paper);margin-top:16px !important;}
.dep-row{padding:14px 20px;border-bottom:1px solid var(--rule-soft);display:flex;gap:12px;align-items:baseline;background:var(--plate);margin-top:14px !important;line-height:1.75 !important;}
.dep-lbl{font-size:9px !important;font-weight:500;text-transform:uppercase;letter-spacing:0.18em;color:var(--ash);flex-shrink:0;min-width:110px;padding-top:1px;}
.dep-txt{font-size:11.5px !important;color:var(--ink-soft);line-height:1.75;}
.verdict-bloc{padding:12px 18px;border-bottom:1px solid var(--rule);margin-top:14px !important;}
.verdict-intro{font-size:9px !important;font-weight:500;text-transform:uppercase;letter-spacing:0.2em;color:var(--ash);margin-bottom:5px;}
.verdict-txt{font-size:12px !important;color:var(--ink-soft);line-height:1.7 !important;}
.tendance-grid{display:grid;grid-template-columns:repeat(4,1fr);border-bottom:1px solid var(--rule);margin-top:14px !important;}
.t-cell{padding:10px 12px;border-right:1px solid var(--rule-soft);}
.t-cell:last-child{border-right:none;}
.t-lbl{font-size:10px !important;font-weight:600;color:var(--ink-soft);margin-bottom:5px;}
.t-row{display:flex;align-items:center;gap:5px;margin-bottom:3px;}
.t-year{font-size:9px !important;color:var(--ash-soft);min-width:34px;}
.t-bwrap{flex:1;height:5px;background:var(--plate);border-radius:3px;overflow:hidden;}
.t-bfill{height:100%;border-radius:3px;}
.fh{background:var(--vert);}.ch{color:var(--vert);}
.fm{background:var(--orange);}.cm{color:var(--orange);}
.fb{background:var(--rouge);}.cb{color:var(--rouge);}
.t-val{font-size:10px !important;font-weight:600;min-width:44px;text-align:right;}
.t-note{font-size:10px !important;color:var(--ash-soft);line-height:1.35;margin-top:3px;}
.forces-grid{display:grid;grid-template-columns:1fr 1fr;border-bottom:1px solid var(--rule);margin-top:14px !important;}
.force-cell{padding:12px 14px;border-right:1px solid var(--rule-soft);border-bottom:1px solid var(--rule-soft);}
.force-cell:nth-child(2n){border-right:none;}
.force-titre{font-size:12px !important;font-weight:600;color:var(--ink);line-height:1.3;margin-bottom:5px;}
.force-desc{font-size:11px !important;color:var(--ash);line-height:1.5;}
.force-badge-h{display:inline-flex;align-items:center;gap:3px;font-size:9px !important;font-weight:500;padding:2px 7px;border-radius:8px;border:1px solid rgba(26,92,46,0.35);background:var(--vert-bg);color:var(--vert);margin-top:5px;}
.faib-row{border-bottom:1px solid var(--rule-soft);}
.faib-head{display:flex;gap:8px;align-items:baseline;padding:10px 14px 6px;}
.faib-titre{font-size:12px !important;font-weight:600;color:var(--ink);flex:1;line-height:1.35;}
.faib-poids{display:flex;flex-direction:column;align-items:center;gap:1px;}
.faib-poids-num{font-size:13px !important;letter-spacing:1px;}
.faib-poids-lbl{font-size:8px !important;font-weight:600;text-transform:uppercase;letter-spacing:0.08em;}
.faib-desc{font-size:11px !important;color:var(--ash);line-height:1.55;padding:0 14px 10px;}
.watch-deux{display:grid;grid-template-columns:1fr 1fr;border-bottom:1px solid var(--rule);margin-top:14px !important;}
.watch-col{padding:10px 14px;border-right:1px solid var(--rule-soft);}
.watch-col:last-child{border-right:none;}
.watch-ttl{font-size:9px !important;font-weight:600;text-transform:uppercase;letter-spacing:0.12em;color:var(--ash);margin-bottom:6px;}
.watch-item{font-size:11px !important;color:var(--ink-soft);padding:3px 0;border-bottom:0.5px solid var(--rule-soft);line-height:1.4;}
.vois-row{padding:12px 20px;border-bottom:1px solid var(--rule-soft);display:flex;gap:12px;align-items:baseline;line-height:1.65 !important;}
.scen-deux{display:grid;grid-template-columns:1fr 1fr;border-bottom:1px solid var(--rule);margin-top:14px !important;}
.scen-col{padding:12px 14px;}
.scen-col:first-child{border-right:1px solid var(--rule-soft);}
.scen-ttl{font-size:10px !important;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;margin-bottom:5px;}
.scen-txt{font-size:11px !important;color:var(--ash);line-height:1.55;}
.part-sec{border-top:1px solid var(--rule);}
.fdi-bloc{padding:10px 18px 12px;border-bottom:1px solid var(--rule);}
.fdi-lbl{font-size:9px !important;font-weight:600;text-transform:uppercase;letter-spacing:0.12em;color:var(--ash);margin-bottom:2px;}
.fdi-val{font-size:22px !important;font-weight:700;letter-spacing:-0.03em;line-height:1.1;}
.fdi-sub{font-size:10px !important;color:var(--ash-soft);line-height:1.4;margin-top:2px;}
.part-deux{display:grid;grid-template-columns:1fr 1fr;border-bottom:1px solid var(--rule);}
.part-col{padding:10px 14px;border-right:1px solid var(--rule-soft);}
.part-col:last-child{border-right:none;}
.part-col-ttl{font-size:10px !important;font-weight:600;text-transform:uppercase;letter-spacing:0.1em;color:var(--ash);margin-bottom:8px;}
.part-table{width:100%;border-collapse:collapse;font-size:11px !important;line-height:1.35 !important;}
.part-table th{font-size:9px !important;font-weight:600;text-transform:uppercase;letter-spacing:0.08em;color:var(--ash);padding:4px 6px;border-bottom:1px solid var(--rule);text-align:left;}
.part-table th:last-child{text-align:right;}
.part-table td{padding:5px 6px;border-bottom:0.5px solid var(--rule-soft);text-align:left;vertical-align:top;font-size:11px !important;line-height:1.35;}
.part-table td:last-child{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap;font-size:10px !important;}
.part-table tbody tr:nth-child(even){background:var(--plate);}
.part-rank{font-weight:700;color:var(--ash);margin-right:3px;font-size:11px !important;}
.part-table td:first-child{white-space:nowrap;min-width:70px;max-width:120px;}
.part-table td:nth-child(2){font-size:10.5px !important;line-height:1.3;}
.part-note{font-size:10px !important;color:var(--ash-soft);font-style:italic;padding:6px 0 2px;line-height:1.4;}
.fiche-footer{padding:8px 14px;background:var(--plate);border-top:1px solid var(--rule);}
.fiche-tags{display:flex;flex-wrap:wrap;gap:5px;margin-bottom:5px;}
.fiche-tag{font-size:9px !important;padding:2px 7px;border-radius:10px;background:var(--paper);border:0.5px solid var(--rule);color:var(--ash);}
.fiche-sources{font-size:9px !important;color:var(--ash-soft);line-height:1.5;}
.pse-outer{border-bottom:1px solid var(--rule);margin-top:14px !important;}
.pse-scale{display:flex;flex-direction:column;}
.pse-niveau{display:flex;gap:0;border-bottom:0.5px solid var(--rule-soft);}
.pse-niveau:last-child{border-bottom:none;}
.pse-band{width:6px;flex-shrink:0;}
.pse-body{flex:1;padding:5px 10px;display:flex;flex-wrap:wrap;align-items:center;gap:5px;}
.pse-label{font-size:9px !important;font-weight:600;min-width:130px;flex-shrink:0;}
.pse-chips{display:flex;flex-wrap:wrap;gap:4px;}
.pse-chip{font-size:10px !important;font-weight:500;padding:2px 8px;border-radius:10px;white-space:nowrap;}
.pse-chip-score{font-size:9px !important;font-weight:700;opacity:0.8;margin-left:3px;}
.pse-recap{padding:5px 10px;font-size:10px !important;color:var(--ash);line-height:1.4;border-top:0.5px solid var(--rule-soft);}
.legende-outer{border-top:2px solid var(--rule);}
.leg-radio{position:absolute;opacity:0;pointer-events:none;}
.legende-tabs{display:flex;border-bottom:1px solid var(--rule);background:var(--plate);}
.leg-label{flex:1;padding:9px 6px;font-size:9px !important;font-weight:500;text-transform:uppercase;letter-spacing:0.1em;color:var(--ash);cursor:pointer;text-align:center;border-right:1px solid var(--rule-soft);background:var(--plate);transition:background .15s,color .15s;border-bottom:3px solid transparent;}
.legende-tabs label:last-child{border-right:none;}
.leg-panel{display:none;padding:10px 14px 14px;}
#leg-tab1:checked~#leg-panel1,#leg-tab2:checked~#leg-panel2,#leg-tab3:checked~#leg-panel3,#leg-tab4:checked~#leg-panel4{display:block !important;}
#leg-tab1:checked~.legende-tabs label[for="leg-tab1"],#leg-tab2:checked~.legende-tabs label[for="leg-tab2"],#leg-tab3:checked~.legende-tabs label[for="leg-tab3"],#leg-tab4:checked~.legende-tabs label[for="leg-tab4"]{background:var(--paper) !important;color:var(--ink) !important;border-bottom:3px solid var(--ink) !important;font-weight:600 !important;}
.sapere-v2-influence{border-bottom:1px solid var(--rule);margin-top:14px !important;}
.sapere-v2-influence-row{display:grid;grid-template-columns:90px 54px 1fr 1fr;gap:8px;align-items:start;padding:7px 18px;border-bottom:0.5px solid var(--rule-soft);}
.sapere-v2-influence-row:last-child{border-bottom:none;}
.sapere-v2-power{font-size:10px !important;font-weight:700;letter-spacing:0.08em;color:var(--ink);}
.sapere-v2-dots{font-size:9px !important;font-weight:700;letter-spacing:-1px;color:var(--rouge);white-space:nowrap;}
.sapere-v2-dots.mid{color:var(--orange);}
.sapere-v2-dots.low{color:var(--ash-soft);}
.sapere-v2-lever{font-size:11px !important;line-height:1.45;color:var(--ink-soft);}
.sapere-v2-risk{font-size:10.5px !important;line-height:1.45;color:var(--ash);font-style:italic;}
.sapere-nav{position:sticky !important;top:0 !important;z-index:100 !important;background:var(--paper) !important;border-bottom:1px solid var(--rule) !important;padding:0 !important;}
.sapere-nav-inner{display:flex !important;overflow-x:auto !important;scrollbar-width:none !important;}
.sapere-nav-inner::-webkit-scrollbar{display:none !important;}
.sapere-nav-link{flex-shrink:0 !important;font-size:10px !important;font-weight:500 !important;text-transform:uppercase !important;letter-spacing:0.1em !important;color:var(--ash) !important;padding:9px 14px !important;border-right:0.5px solid var(--rule-soft) !important;border-bottom:2px solid transparent !important;border-top:none !important;border-left:none !important;background:transparent !important;cursor:pointer !important;font-family:inherit !important;outline:none !important;}
.sapere-nav-link:hover{color:var(--ink) !important;border-bottom-color:var(--rouge) !important;background:var(--plate) !important;}
.sapere-anchor{display:block !important;position:relative !important;top:-52px !important;visibility:hidden !important;pointer-events:none !important;}
.sapere-abbr{position:relative;border-bottom:1px dotted var(--ash-soft);cursor:help;color:var(--ink-soft);font-weight:600;}
.sapere-abbr:hover::after,.sapere-abbr:focus::after{content:attr(data-tip);position:absolute;bottom:calc(100% + 6px);left:0;background:#111;color:#fff;font-size:10.5px !important;font-weight:400;line-height:1.5;padding:6px 10px;border-radius:4px;width:max-content;max-width:280px;white-space:normal;z-index:9999;box-shadow:0 4px 12px rgba(0,0,0,0.25);pointer-events:none;}
.sapere-abbr:hover::before,.sapere-abbr:focus::before{content:"";position:absolute;bottom:calc(100% + 2px);left:8px;border:4px solid transparent;border-top-color:#111;z-index:9999;}
a{color:#8B1A1A !important;text-decoration:underline;}```

---

## Liens hypertextes — indices et sources

Tous les liens vers des indices institutionnels utilisent `color:#8B1A1A !important`,
`target="_blank"` et `rel="noopener"` (règle posée dans `charte-sapere.md` et déjà
présente dans la règle globale `a{color:#8B1A1A !important;text-decoration:underline;}`
du CSS ci-dessus, qui s'applique par défaut à tous les liens de la fiche).

**Patrons d'URL** (remplacer les crochets) :

| Indice | Patron d'URL | Paramètre |
|---|---|---|
| Gini (Banque mondiale) | `https://data.worldbank.org/indicator/SI.POV.GINI?locations=[ISO2]` | Code pays ISO 2 lettres |
| IPC corruption (Transparency International) | `https://www.transparency.org/en/countries/[slug]` | Slug du pays en anglais, à vérifier sur le site (pas toujours = nom traduit) |
| Liberté de la presse (RSF) | `https://rsf.org/fr/pays/[slug]` | Slug du pays en français |
| IDH (PNUD) | `https://hdr.undp.org/data-center/specific-country-data#/countries/[ISO3]` | Code pays ISO 3 lettres |
| État de droit (World Justice Project) | `https://worldjusticeproject.org/rule-of-law-index/country/[Country]` | Nom du pays, casse et tirets à vérifier |
| Libertés civiles/politiques (Freedom House) | `https://freedomhouse.org/country/[country-name]` | Nom du pays en anglais, tirets |

**Slugs déjà vérifiés** (à compléter au fil des fiches produites) :

| Pays | ISO2 | ISO3 | Slug Transparency | Slug RSF |
|---|---|---|---|---|
| Afrique du Sud | ZA | ZAF | south-africa | afrique-du-sud |

**Notation souveraine** : lier systématiquement les trois agences si citées, avec leurs
URL de profil pays respectives (S&P `spglobal.com/ratings/en/research/articles/[pays]`,
Moody's `moodys.com/credit-ratings/[Pays]-Government-of-credit-rating-[id]`, Fitch
`fitchratings.com/entity/[pays]-[id]`) — l'identifiant numérique Moody's/Fitch est
propre à chaque pays et doit être recherché, pas deviné.

## Note d'usage — sigles à tooltip obligatoire

Tout sigle institutionnel doit être équipé d'un tooltip à sa première mention via
`<span class="sapere-abbr" data-tip="Définition complète" tabindex="0">SIGLE</span>`.
Jamais l'attribut `title=` natif (supprimé par Elementor Pro).

**Liste canonique des sigles déjà rencontrés** (à enrichir au fil des fiches) :
FMI, Banque mondiale, OMC, CNUCED, PNUD, IDH, IPC (corruption, à qualifier
systématiquement pour éviter la confusion avec l'indice des prix), RSF, WJP, BAD,
AFD, NDB, IDE, GAFI, S&P, Moody's, Fitch, ECFR, OCDE, SACU, SADC, BRICS, AGOA,
Article IV (FMI), ainsi que les institutions et sigles propres au pays traité
(ex. SARS, SARB, SANDF, Eskom, Transnet, GNU, DA pour l'Afrique du Sud).

Chaque nouvelle fiche pays introduit ses propres sigles nationaux : les repérer
en amont (étape 1 du workflow) et préparer leur tooltip avant la génération du HTML.

## Responsive

Le CSS ci-dessus n'inclut pas de bloc `@media` : la fiche V11 valide s'affiche en
largeur fixe (`max-width:1100px`) sans règles responsive dédiées. Si une adaptation
mobile est requise, ajouter un bloc `@media (max-width: 768px)` reprenant le principe
de l'ancienne version (grilles multi-colonnes qui repassent à `1fr`, hero qui repasse
en `flex-direction:column`) — à valider avec l'auteur avant d'être considéré comme canonique.

## Impression PDF — correctif full-bleed (validé le 11 juillet 2026)

Le thème WordPress de sapere.page contraint la largeur de la colonne de contenu, y
compris à l'impression : sans correctif, la fiche s'imprime en colonne étroite au lieu
de la pleine largeur de page. Le correctif est déjà présent dans `assets/template-fiche.html`
sur `#sapere-zaf` ; **à chaque nouvelle fiche pays, remplacer cet ID par l'ID réel du
conteneur racine de la fiche** (le `<div id="...">` qui ouvre le body), sinon la règle
ne s'applique à rien.

```css
@media print{
  #sapere-zaf{
    width:100vw!important;max-width:100vw!important;
    position:relative!important;
    left:50%!important;right:50%!important;
    margin-left:-50vw!important;margin-right:-50vw!important;
    box-sizing:border-box!important;
    padding-left:12mm!important;padding-right:12mm!important;
  }
}
```

**Ne jamais remplacer par `position:absolute`** : ça élargit bien mais sort l'élément
du flux normal, créant des superpositions avec les blocs WordPress qui suivent
(newsletter, navigation). La technique `width:100vw` + marges négatives reste dans
le flux, donc pas de superposition.

**Piège de test à connaître** : la génération PDF programmatique (`page.pdf()` en
Playwright / Chromium headless via CDP) gère mal les unités `vw` et peut afficher à
tort un contenu toujours étroit, même quand la règle CSS est correcte et fonctionne
bien à l'impression réelle (Ctrl+P navigateur, ou capture d'écran en émulation
`print`). Pour vérifier ce correctif, préférer un test par capture d'écran en
`emulate_media('print')` plutôt qu'une génération PDF directe, ou tester directement
sur le site en conditions réelles.


### Variables de couleur : deux usages distincts (révision 22 juillet 2026)

Ne pas confondre les deux familles, elles ne servent pas à la même chose :

- `--n1` à `--n5` : **échelle de robustesse des 9 piliers** (voir `echelle-5-niveaux.md`). Palette révisée : vert sapin, vert-kaki, bleu, rouge-vif, noir. C'est cette famille qu'il faut utiliser pour les chips de niveau, les badges de pilier et la légende.
- `--vert`, `--vert-mid`, `--orange`, `--rouge-vif`, `--rouge` : couleurs sémantiques héritées, conservées pour la **balance forces/failles** (compteurs, liserés de tuiles, axe dégradé) et les autres éléments non liés à l'échelle. Les modifier changerait la couleur des forces et des failles, ce qui est un choix distinct.

Piège : `--vert` et `--rouge` avaient historiquement le double usage. La révision du 22 juillet 2026 les a séparés. Un changement de palette de l'échelle ne doit plus toucher la balance.
