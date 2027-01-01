"""Create the guided route, compact CJK fonts and optimized import settings."""
from pathlib import Path
import json, string
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools import subset
base=Path(__file__).resolve().parents[1]
proj=base/'godot'
ship=False
slug='titanic' if ship else 'daguanyuan'
data=json.loads((base/'src'/'places.json').read_text(encoding='utf-8-sig'))
for p in data:
    assert p['title'] and p['distance']>1 and 'text' in p
(proj/'route.gd').write_text("extends RefCounted\nconst SHIP="+("true" if ship else "false")+"\nconst PLACES="+json.dumps(data,indent=2,ensure_ascii=False)+"\n",encoding="utf8")
text=''.join(p.read_text(encoding="utf-8-sig") for p in proj.rglob("*.gd"))+string.printable+'©·“”—。…、！（）《》² 〈〉，『』 —–｜×'
for source,name,weight in [('Sans','Body',520),('Serif','Title',670)]:
    dest=proj/'art'/(name+'.ttf')
    font=TTFont('C:/Windows/Fonts/Noto'+source+'SC-VF.ttf',recalcTimestamp=False)
    o=subset.Options()
    o.layout_features=[]
    sub=subset.Subsetter(options=o)
    sub.populate(text=text)
    sub.subset(font)
    instantiateVariableFont(font,{'wght':weight},inplace=True)
    font['name'].setName(('Voyage '+name),1,3,1,1033)
    font['name'].setName(('Voyage '+name),4,3,1,1033)
    font['name'].setName(('Voyage'+name),6,3,1,1033)
    font.save(dest)
    print(name, len(text),'chars, subset',dest.stat().st_size)
imp=proj/'art'/(slug+'.glb.import')
for imp in [imp,proj/"art/manors.glb.import"]:
  if not imp.exists():
    imp.write_text("""[remap]
importer="scene"
type="PackedScene"

[params]
meshes/ensure_tangents=false
meshes/generate_lods=false
meshes/create_shadow_meshes=false
meshes/light_baking=0
animation/import=false
""",encoding='utf-8')

