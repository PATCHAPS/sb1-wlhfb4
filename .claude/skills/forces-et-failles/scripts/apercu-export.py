#!/usr/bin/env python3
"""Construire l'aperçu local et son export exact du fragment PUBLIC Elementor."""
import argparse
import base64
from html import escape
import json
from pathlib import Path


def construire(public: Path, sortie: Path, titre: str) -> None:
    if public.resolve() == sortie.resolve():
        raise ValueError("L’aperçu doit être distinct du fragment PUBLIC.")
    payload = public.read_bytes()
    fragment = payload.decode('utf-8')
    encoded = base64.b64encode(payload).decode('ascii')
    filename = json.dumps(public.name, ensure_ascii=True).replace('<', '\\u003c')
    header = '''<!doctype html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>''' + escape(titre) + ''' | SAPERE</title>
<style>
body{margin:0;background:#e8e4dc}
#sapere-export-bar{box-sizing:border-box;background:#fff;border-bottom:1px solid #d8d2c8;padding:16px 24px;font-family:Inter;color:#222}
#sapere-export-bar .export-inner{max-width:1080px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}
#sapere-export-bar .export-title{font-size:13px;font-weight:700;line-height:1.5}
#sapere-export-bar .export-help{display:block;font-size:12px;font-weight:400;color:#666}
#sapere-export-html,#sapere-copy-html{appearance:none;display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:46px;border:1px solid #8b1a1a;border-radius:6px;background:#8b1a1a;color:#fff;font:700 14px/1.3 Inter;padding:12px 18px;cursor:pointer}
#sapere-export-html:hover,#sapere-copy-html:hover{background:#641313;border-color:#641313}
#sapere-export-html:focus-visible,#sapere-copy-html:focus-visible{outline:3px solid #1e5c99;outline-offset:3px}
#sapere-export-html svg{width:18px;height:18px;flex:none}
#sapere-export-status{max-width:1080px;margin:8px auto 0;font-size:12px;line-height:1.5;color:#444}
#sapere-export-status:empty{display:none}
@media(max-width:540px){#sapere-export-bar{padding:12px 16px}#sapere-export-html,#sapere-copy-html{width:100%}}
#sapere-export-bar .export-actions{display:flex;gap:10px;flex-wrap:wrap}
#sapere-copy-html{background:#222;border-color:#222}
#sapere-export-code{box-sizing:border-box;width:100%;height:200px;margin-top:12px;font:12px/1.5 monospace}
@media print{#sapere-export-bar{display:none!important}}
</style></head><body>
<header id="sapere-export-bar" aria-label="Export Elementor">
<div class="export-inner"><div class="export-title">SAPERE · Aperçu ''' + escape(titre) + '''<span class="export-help">Copiez le code, puis collez-le dans le widget HTML d’Elementor.</span></div>
<div class="export-actions"><button id="sapere-copy-html" type="button">copier html elementor</button><button id="sapere-export-html" type="button"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M12 3v12m-5-5 5 5 5-5M5 16v5h14v-5" stroke-linecap="round" stroke-linejoin="round"/></svg><span>exporter html elementor</span></button></div></div>
<p id="sapere-export-status" role="status" aria-live="polite"></p>
<textarea id="sapere-export-code" aria-label="Code HTML Elementor à copier" readonly hidden></textarea>
</header>
'''
    # La source originale reste distincte du DOM de l'aperçu, qui peut être modifié
    # par les accordéons, l'impression ou le navigateur. Aucune requête file://.
    footer = '\n<script type="application/octet-stream" id="sapere-elementor-source">' + encoded + '</script>\n'
    footer += '''<script>
(function(){
  const button=document.getElementById('sapere-export-html');
  const status=document.getElementById('sapere-export-status');
  function sourceBytes(){
    const source=atob(document.getElementById('sapere-elementor-source').textContent.trim());
    return Uint8Array.from(source,c=>c.charCodeAt(0));
  }
  document.getElementById('sapere-copy-html').addEventListener('click',async function(){
    const text=new TextDecoder('utf-8',{fatal:true}).decode(sourceBytes());
    const field=document.getElementById('sapere-export-code');
    try {
      if(!navigator.clipboard || !navigator.clipboard.writeText)throw new Error('Clipboard unavailable');
      await navigator.clipboard.writeText(text);
      field.hidden=true;
      status.textContent='Code HTML copié. Collez-le dans le widget HTML d’Elementor.';
    } catch(error) {
      field.value=text;field.hidden=false;field.focus();field.select();
      let copied=false;try{copied=document.execCommand('copy');}catch(e){}
      status.textContent=copied?'Code HTML copié. Collez-le dans le widget HTML d’Elementor.':'Le navigateur bloque la copie automatique. Le code est sélectionné ci-dessous : utilisez ⌘C ou Ctrl+C, puis collez-le dans Elementor.';
      if(copied)field.hidden=true;
    }
  });
  button.addEventListener('click',function(){
    try {
      const bytes=sourceBytes();
      const url=URL.createObjectURL(new Blob([bytes],{type:'text/html;charset=utf-8'}));
      const link=document.createElement('a');
      link.href=url;
      link.download=''' + filename + ''';
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(()=>URL.revokeObjectURL(url),60000);
      status.textContent='Téléchargement du fichier HTML lancé.';
    } catch(error) {
      status.textContent='L’export a échoué. Rechargez l’aperçu puis réessayez.';
    }
  });
})();
</script></body></html>'''
    sortie.parent.mkdir(parents=True, exist_ok=True)
    sortie.write_text(header + fragment + footer, encoding='utf-8')


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--public', type=Path, required=True)
    parser.add_argument('--sortie', type=Path, required=True)
    parser.add_argument('--titre', required=True)
    args = parser.parse_args()
    construire(args.public, args.sortie, args.titre)
    print(f'Aperçu avec export Elementor : {args.sortie}')


if __name__ == '__main__':
    main()
