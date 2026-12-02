/* ---- Ajouts du 13 septembre 2026 : cartouche de score et matrice synthétique ---- */
__NF__ .sapere-stamp{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin:0 0 14px;padding:8px 0 0;border-top:1px solid var(--rule,#E6E2D9)}
__NF__ .stamp-key{font-size:9.5px!important;line-height:1.2!important;font-weight:800;letter-spacing:.13em;text-transform:uppercase;color:var(--muted,#55524C)}
__NF__ .stamp-score{font-size:19px!important;line-height:1!important;font-weight:800;color:var(--ink,#1A1A18);font-variant-numeric:tabular-nums}
__NF__ .stamp-den{font-size:12px!important;font-weight:700;color:var(--muted,#55524C)}
__NF__ .stamp-trend{font-size:10.5px!important;line-height:1.2!important;font-weight:700;letter-spacing:.02em;color:var(--muted,#55524C)}
__NF__ .stamp-trend .dn{color:#A32D2D}
__NF__ .sapere-stamp .status{font-size:9.5px!important;padding:4px 9px}
__NF__ .matrix-lite{margin:0 0 18px;border:1px solid var(--rule,#E6E2D9);border-radius:6px;background:#fff}
__NF__ .matrix-lite>summary{list-style:none;cursor:pointer;display:flex;align-items:center;justify-content:space-between;gap:12px;padding:11px 14px;font-size:12px!important;line-height:1.3!important;font-weight:800;letter-spacing:.02em;color:var(--ink,#1A1A18)}
__NF__ .matrix-lite>summary::-webkit-details-marker{display:none}
__NF__ .matrix-lite[open]>summary{border-bottom:1px solid var(--rule,#E6E2D9)}
__NF__ .matrix-lite .mx-chev{font-size:14px!important;font-weight:700;color:var(--muted,#55524C)}
__NF__ .matrix-lite[open] .mx-chev{transform:rotate(45deg)}
__NF__ .mx{padding:12px 14px 4px}
__NF__ .mx-head{display:grid;grid-template-columns:118px repeat(3,1fr);gap:8px;padding-bottom:6px}
__NF__ .mx-head span{font-size:9.5px!important;line-height:1.2!important;font-weight:800;letter-spacing:.08em;text-transform:uppercase;color:var(--muted,#55524C)}
__NF__ .mx-line{display:grid;grid-template-columns:118px repeat(3,1fr);gap:8px;align-items:start;padding:7px 0;border-top:1px solid #F0EDE6}
__NF__ .mx-lab{font-size:10.5px!important;line-height:1.25!important;font-weight:800;color:var(--ink,#1A1A18);border-left:3px solid var(--muted,#55524C);padding-left:8px}
__NF__ .mx-lab small{display:block;font-size:9.5px!important;font-weight:600;color:var(--muted,#55524C)}
__NF__ .mx-line.n1 .mx-lab{border-color:var(--n1)}
__NF__ .mx-line.n2 .mx-lab{border-color:var(--n2)}
__NF__ .mx-line.n3 .mx-lab{border-color:var(--n3)}
__NF__ .mx-line.n4 .mx-lab{border-color:var(--n4)}
__NF__ .mx-line.n5 .mx-lab{border-color:var(--n5)}
__NF__ .mx-cel{display:flex;flex-wrap:wrap;gap:5px;min-height:20px}
__NF__ .mx-chip{display:inline-flex;align-items:baseline;gap:5px;border-radius:4px;padding:4px 7px;font-size:10px!important;line-height:1.2!important;font-weight:700;color:#fff}
__NF__ .mx-chip b{font-weight:800;font-variant-numeric:tabular-nums}
__NF__ .mx-chip.n1{background:var(--n1)}
__NF__ .mx-chip.n2{background:var(--n2)}
__NF__ .mx-chip.n3{background:var(--n3)}
__NF__ .mx-chip.n4{background:var(--n4)}
__NF__ .mx-chip.n5{background:var(--n5)}
__NF__ .mx-chip .ar{opacity:.85;font-weight:800}
__NF__ .mx-cel:empty::before{content:"·";color:#C9C4B8;font-size:11px!important}
__NF__ .mx-reca{padding:10px 14px 13px;border-top:1px solid var(--rule,#E6E2D9);font-size:11px!important;line-height:1.5!important;color:var(--muted,#55524C)}
__NF__ .mx-reca strong{color:var(--ink,#1A1A18)}
@media (max-width:640px){
__NF__ .mx-head{display:none}
__NF__ .mx-line{grid-template-columns:1fr;gap:6px}
__NF__ .mx-lab{padding-left:7px}
__NF__ .mx-cel{min-height:0}
__NF__ .mx-cel:empty{display:none}
__NF__ .mx-cel:empty::before{content:none}
__NF__ .stamp-score{font-size:17px!important}
}
__NF__ .mx-line.vide{grid-template-columns:118px 1fr}
__NF__ .mx-line.vide .mx-lab{border-color:#D8D3C7;color:var(--muted,#55524C)}
__NF__ .mx-txt{font-size:10.5px!important;line-height:1.45!important;color:var(--muted,#55524C)}
@media (max-width:640px){
__NF__ .mx-line.vide{grid-template-columns:1fr}
}
__NF__ .sapere-stamp.signature{margin:16px 0 0;padding:12px 0 0;border-top:1px solid var(--rule,#E6E2D9);justify-content:flex-start}
__NF__ .power-card p+p{margin-top:10px}
__NF__ .scenario p+p{margin-top:9px}
__NF__ .method-body p+p{margin-top:11px}
/* ---- Carte de voisinage : cartouches masqués sur petit écran ---- */
@media (max-width:640px){
__NF__ .mapnotes{display:none}
}
/* ---- Table des emprises : défilement horizontal sur petit écran ---- */
__NF__ .table-scroll{overflow-x:auto;-webkit-overflow-scrolling:touch;margin:0 0 2px}
__NF__ .scroll-hint{display:none}
@media (max-width:640px){
__NF__ .table-scroll .lever-table{min-width:520px}
__NF__ .scroll-hint{display:block;font-size:10.5px!important;line-height:1.3!important;color:var(--muted,#55524C);font-style:italic;margin:6px 0 0}
}
/* ---- Grilles : un enfant à largeur minimale ne doit pas bloquer le repli ---- */
__NF__ .power-card,__NF__ .power-grid>*{min-width:0}
__NF__ .table-scroll{min-width:0;max-width:100%}
/* fleche de tendance a la hausse : la CSS ne colorait que la baisse */
__NF__ .stamp-trend .up{color:#1A5C2E}
__NF__ .stamp-trend .flat{color:var(--muted,#55524C)}
/* bloc de sources : il traverse les deux colonnes de la methodologie */
__NF__ .method-body .sources{grid-column:1 / -1;padding-top:12px;border-top:1px solid var(--rule,#E4E0D8)}
__NF__ .sheet a{color:#8B1A1A;text-decoration:underline}
/* ---- Verdict SAPERE : infographie de l'écart, et non plus un pavé sur fond noir ----
   Le verdict ne redit pas la fiche : il montre en une image ce que les neuf piliers
   ont établi séparément, puis il conclut en trois phrases. Deux colonnes qui se
   font face, une ligne de temps, une phrase isolée. */
__NF__ .footer-verdict{padding:0 30px;background:transparent;color:var(--text,#2A2A2A);
  border-top:3px solid var(--ink,#111);margin-top:26px}
__NF__ .footer-verdict .section-label{color:var(--muted,#6B6B6B);margin:20px 0 4px}
__NF__ .footer-verdict h2{font-size:23px!important;line-height:1.22!important;font-weight:800;
  letter-spacing:-.015em;margin:0 0 16px;color:var(--ink,#111)}
__NF__ .footer-verdict p{font-size:15.5px!important;line-height:1.62!important;font-weight:400;
  margin:0;max-width:76ch;color:var(--text,#2A2A2A)}
__NF__ .footer-verdict p+p{margin-top:10px}
/* Position de la fiche dans sa region : le seul chiffre neuf du verdict, parce
   que c'est une comparaison et non une mesure deja portee ailleurs. */
__NF__ .rang{border:1px solid var(--rule,#E4E0D8);background:var(--wash,#F6F8FA);
  padding:15px 17px 13px;margin:0 0 18px}
__NF__ .rang-lab{font-size:10.5px!important;line-height:1.3!important;font-weight:800;
  letter-spacing:.09em;text-transform:uppercase;color:var(--muted,#6B6B6B);margin:0 0 12px}
__NF__ .rang-rail{display:grid;grid-template-columns:repeat(auto-fit,minmax(78px,1fr));gap:8px}
__NF__ .rang-e{display:block;padding:9px 10px;background:#fff;border:1px solid var(--rule,#E4E0D8);
  min-width:0}
__NF__ .rang-e.ici{background:var(--ink,#111);border-color:var(--ink,#111)}
__NF__ .rang-n{display:block;font-size:21px!important;line-height:1.08!important;font-weight:800;
  letter-spacing:-.025em;font-variant-numeric:tabular-nums;color:var(--ink,#111)}
__NF__ .rang-e.ici .rang-n{color:#fff}
__NF__ .rang-p{display:block;font-size:11.5px!important;line-height:1.3!important;
  color:var(--muted,#6B6B6B);margin-top:2px}
__NF__ .rang-e.ici .rang-p{color:rgba(255,255,255,.74)}
__NF__ .rang-cap{font-size:12px!important;line-height:1.45!important;color:var(--muted,#6B6B6B);
  margin:11px 0 0}
/* la phrase qui reste */
/* La chute ne redit ni la note ni la these : elle porte le mecanisme, et rien
   d'autre. Une seule phrase, en pleine largeur, sur le seul aplat sombre de la
   page : c'est le point final. */
__NF__ .verdict-chute{margin:18px 0 22px;padding:22px 24px;background:var(--ink,#111);color:#fff}
__NF__ .verdict-chute p{font-size:18.5px!important;line-height:1.46!important;font-weight:600;
  letter-spacing:-.008em;color:#fff;max-width:56ch;margin:0;text-wrap:balance}
@media (max-width:640px){
__NF__ .verdict-chute{padding:18px 16px}
__NF__ .verdict-chute p{font-size:16.5px!important}
}
/* ---- Gouttière du verdict, correctif du 16 septembre 2026 ----
   La règle du verdict est au PREMIER NIVEAU de cette feuille d'appoint, donc
   plus bas dans l'ordre des sources que le @media où le gabarit de base pose la
   gouttière commune au chapeau, aux sections et au verdict. Écrite en propriété
   raccourcie, « padding:0 » effaçait donc les côtés à TOUTES les largeurs, et
   pas seulement sur téléphone : le verdict était le seul bloc de la page collé
   aux deux bords, et il porte le titre le plus long de la fiche. Mesuré sur dix
   fiches livrées : 30 px de décalage au-dessus de 640, 16 px au-dessous.
   Le repli se déclare ICI et nulle part ailleurs : une règle de spécificité
   égale déclarée avant ne peut rien contre une règle déclarée après. */
@media (max-width:640px){
__NF__ .footer-verdict{padding-left:16px;padding-right:16px}
}
