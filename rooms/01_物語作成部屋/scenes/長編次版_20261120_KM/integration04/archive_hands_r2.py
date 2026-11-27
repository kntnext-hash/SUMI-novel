import build,json,shutil
from PIL import Image,ImageOps,ImageDraw
import numpy as np
O=build.O;E=O/'growth_evidence';D=O/'confirmed_hands_r2';D.mkdir(exist_ok=True)
pin=build.read(O/'confirmed_onsets.json')['hands']
assert pin['manifest_sha256']=='35c2bd056151449ff84b151146470354caa3c1a729bf274dd27875dfe0b8d642'
rows=[json.loads(s) for s in (E/'results.jsonl').read_text(encoding='utf-8').splitlines() if s]
rows=[r for r in rows if r['name'].startswith('hands_')];assert len(rows)==11
for r in rows:shutil.copy2(E/(r['name']+'.png'),D/(r['name']+'.png'))
frames={s:np.asarray(Image.open(D/('hands_'+s+'.png')).convert('RGB'))[:550] for s in ('start','middle','finish')}
diffs={a+'_'+b:int(np.count_nonzero(np.any(frames[a]!=frames[b],axis=2))) for a,b in [('start','middle'),('middle','finish'),('start','finish')]}
assert min(diffs.values())>100,diffs
shutil.copy2(O/'runtime_growth/log.txt',D/'test.log')
build.write(D/'verification.json',json.dumps(dict(status='REVIEW',scope='Confirmed hands r2 only; hair and followup art not accepted yet',pin=pin,frames=rows,pixel_differences=diffs),ensure_ascii=False,indent=2))
out=Image.new('RGB',(1440,290),'white');d=ImageDraw.Draw(out)
for i,s in enumerate(('start','middle','finish')):
 out.paste(ImageOps.contain(Image.open(D/('hands_'+s+'.png')),(480,270)),(i*480,0));d.text((i*480,270),'hands r2 '+s,fill='black')
out.save(D/'contact.jpg')
print(diffs)
