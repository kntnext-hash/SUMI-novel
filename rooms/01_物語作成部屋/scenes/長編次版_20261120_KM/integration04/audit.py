from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageOps,ImageDraw
import build
O=build.O
report={}
for key,asset,mask in [('K1','CG_ear_blush','fingers_ear_color_mask.png'),('M1','CG_sleeve_find','masks/skin_color_mask.png')]:
 p=build.ART/key
 im=Image.open(p/(asset+'__2.webp')).convert('RGB')
 m=Image.open(p/mask).convert('L')
 assert m.size==im.size,(key,m.size,im.size)
 a=np.asarray(im).astype(int);allowed=np.asarray(m)>0
 chroma=a.max(2)-a.min(2)
 n=int(np.count_nonzero((chroma>0)&~allowed))
 report[key]={'chromatic_pixels_outside_mask':n,'dimensions':im.size}
 assert n==0,report[key]
manifest=build.read(O/'input_manifest.json')
assert all(build.sha(build.K/n)==h for n,h in manifest['files'].items())
assert all(build.sha(build.P/a['source'])==a['sha256'] for a in manifest['assets'].values())
assert all(build.sha(build.W/n)==h for n,h in build.read(O/'protected.json').items())
rows=build.read(O/'evidence/results.json');assert len(rows)==28
assert all(r['tags']==[r['expected']] for r in rows)
report.update(captures=len(rows),inputs_unchanged=True,production_and_r4_unchanged=True)
build.write(O/'evidence/audit.json',json.dumps(report,ensure_ascii=False,indent=2))
fs=sorted((O/'evidence').glob('*.png'));out=Image.new('RGB',(1280,210*7),'white');d=ImageDraw.Draw(out)
for i,f in enumerate(fs):
 out.paste(ImageOps.contain(Image.open(f),(320,180)),((i%4)*320,(i//4)*210));d.text(((i%4)*320,(i//4)*210+182),f.stem,fill='black')
out.save(O/'evidence/contact.jpg')
print(json.dumps(report))
