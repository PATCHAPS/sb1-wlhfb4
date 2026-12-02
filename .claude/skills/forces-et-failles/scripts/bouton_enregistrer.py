#!/usr/bin/env python3
"""Ajoute à un aperçu publié sur claude.ai deux boutons pour enregistrer le HTML sur le disque.
Demande de l'auteur du 24 octobre 2026.

  - « enregistrer la page » : document HTML complet et autonome (doctype, police Inter), lisible
    hors ligne dans un navigateur ;
  - « enregistrer le code Elementor (texte) » : le fragment exact, en .txt pour que le navigateur affiche le code au lieu de la page.

Les deux passent par la capacité `downloads` de claude.ai : la page doit être publiée avec
capabilities={"downloads": true}. Sans cette capacité (fichier ouvert hors de claude.ai), les
boutons restent masqués et l'aperçu fonctionne comme avant.

Deux familles d'aperçus sont reconnues :
  - barre .apx-bar, code dans <textarea id="apx-src"> (Forces et Failles, Anatomie) ;
  - barre #sapere-export-bar, code en base64 dans #sapere-elementor-source (outils/apercu-export.py,
    Puissances). Son ancien bouton de téléchargement, inopérant dans claude.ai, est alors masqué.

Usage : bouton_enregistrer.py APERCU.html NOM-DE-BASE "Titre de la page"
  ex. bouton_enregistrer.py Apercu-Suisse-claude.html forces-et-failles-suisse-2026 "Les Forces et les Failles de la Suisse"
Le fichier est modifié en place ; relancer le script sur un aperçu déjà équipé ne change rien.
"""
import json
import sys

MARQUE = 'data-sapere-enregistrer'

BOUTONS = ('<button type="button" %s="page" hidden>enregistrer la page</button>'
           '<button type="button" %s="code" hidden>enregistrer le code Elementor (texte)</button>') % (MARQUE, MARQUE)

SCRIPT = r'''<script>
(function(){
  var NOM=%(nom)s, TITRE=%(titre)s;
  function source(){
    var t=document.getElementById('apx-src');
    if(t) return t.value;
    var b=document.getElementById('sapere-elementor-source');
    var bin=atob(b.textContent.trim());
    return new TextDecoder('utf-8').decode(Uint8Array.from(bin,function(c){return c.charCodeAt(0);}));
  }
  function message(txt){
    var m=document.getElementById('apx-msg')||document.getElementById('sapere-export-status');
    if(m) m.textContent=txt;
  }
  function page(code){
    return '<!doctype html><html lang="fr"><head><meta charset="utf-8">'
      +'<meta name="viewport" content="width=device-width,initial-scale=1">'
      +'<title>'+TITRE.replace(/&/g,'&amp;').replace(/</g,'&lt;')+'</title>'
      +'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:ital,wght@0,400;0,500;0,600;0,700;0,800;1,400&display=swap">'
      +'<style>body{margin:0;background:#fff}</style></head><body>'+code+'</body></html>';
  }
  var boutons=document.querySelectorAll('[%(marque)s]');
  claude.use('downloads').then(function(dl){
    if(!dl) return;
    var ancien=document.getElementById('sapere-export-html');
    if(ancien) ancien.hidden=true;
    boutons.forEach(function(b){
      b.hidden=false;
      b.addEventListener('click',function(){
        var code=source(), quoi=b.getAttribute('%(marque)s');
        var f=quoi==='page'?NOM+'.html':NOM+'_code-elementor.txt';
        dl.save({filename:f,data:quoi==='page'?page(code):code}).then(function(){
          message('Fichier '+f+' enregistré.');
        },function(e){
          message(e&&e.code==='declined'?'Enregistrement annulé.':'Enregistrement impossible ici ('+(e&&e.code||'erreur')+').');
        });
      });
    });
  });
})();
</script>'''


def equiper(chemin, nom, titre):
    s = open(chemin, encoding='utf-8').read()
    if MARQUE in s:
        return False
    for ancre in ('<button id="apx-copy" type="button">copier html elementor</button>',
                  'id="sapere-copy-html"'):
        i = s.find(ancre)
        if i >= 0:
            break
    else:
        raise SystemExit('Aperçu non reconnu : ni #apx-copy ni #sapere-copy-html dans ' + chemin)
    if ancre.startswith('<button'):
        j = i + len(ancre)
    else:
        j = s.index('</button>', i) + len('</button>')
    s = s[:j] + BOUTONS + s[j:]
    script = SCRIPT % {'nom': json.dumps(nom), 'titre': json.dumps(titre, ensure_ascii=False), 'marque': MARQUE}
    k = s.rfind('</body>')
    s = (s[:k] + script + s[k:]) if k >= 0 else (s + script)
    open(chemin, 'w', encoding='utf-8').write(s)
    return True


if __name__ == '__main__':
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    print('équipé' if equiper(*sys.argv[1:]) else 'déjà équipé')
