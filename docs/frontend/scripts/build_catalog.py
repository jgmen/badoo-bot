"""Gera catálogo Markdown e prancha SVG a partir das evidências locais."""
import json,re,hashlib,html
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
icons=json.loads((ROOT/'assets/icons-observed.json').read_text())
# Usa apenas SVGs com geometria inline; símbolos de banners ficam no arquivo bruto.
icons=[s for s in icons if 'viewBox=' in s and '<path' in s]
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="800" height="%d" viewBox="0 0 800 %d">'%(((len(icons)+7)//8)*90+70,((len(icons)+7)//8)*90+70),'<rect width="100%" height="100%" fill="#fff"/><text x="20" y="32" font-family="sans-serif" font-size="20">Badoo — SVGs observados (índice em icons-observed.json)</text>']
for i,s in enumerate(icons):
 original=json.loads((ROOT/'assets/icons-observed.json').read_text()).index(s)
 s=re.sub(r'<svg\b', '<svg x="%d" y="%d" width="32" height="32" color="#121212"'%((i%8)*100+32,(i//8)*90+60),s,count=1)
 svg.extend([s,'<text x="%d" y="%d" font-family="sans-serif" font-size="12" text-anchor="middle">%02d</text>'%((i%8)*100+48,(i//8)*90+112,original)])
svg.append('</svg>');(ROOT/'assets/icons-contact-sheet.svg').write_text('\n'.join(svg))
for p in (ROOT/'evidence').glob('*.json'):
 d=json.loads(p.read_text())
 if isinstance(d,dict) and 'route' in d:
  d['route']=re.sub(r'(/people-nearby)/.+',r'\1/[profile]',d['route']);p.write_text(json.dumps(d,ensure_ascii=False,indent=2))
shots=[]
for p in sorted((ROOT/'screenshots').glob('*.png')):
 if p.stem=='00-initial':continue
 data=p.read_bytes();shots.append({'file':str(p.relative_to(ROOT)),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
(ROOT/'evidence/screenshots-manifest.json').write_text(json.dumps(shots,indent=2))
lines=['# Capturas do Badoo oficial','', 'Coleta em 17/11/2026, Chromium autenticado. Os PNGs são locais e ignorados pelo Git por conterem perfis reais. As medidas em CSS estão nos JSONs de `evidence/`; o tamanho físico dos PNGs pode diferir devido à escala do Chromium no host.','']
for s in shots:
 label=Path(s['file']).stem
 lines.extend(['## '+label,'','![Captura '+label+']('+s['file']+')','','[Medidas do DOM](evidence/'+label+'.json)','',''])
(ROOT/'capturas.md').write_text('\n'.join(lines))
print(len(shots),'capturas catalogadas;',len(icons),'SVGs na prancha')
