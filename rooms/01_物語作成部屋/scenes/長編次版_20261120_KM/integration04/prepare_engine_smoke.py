"""Temporary existing-stage inputs for engine tests; never a final art delivery."""
import build,json
from PIL import Image
import numpy as np
p=build.O/'engine_smoke';p.mkdir(exist_ok=True)
ramp=np.tile(np.linspace(255,0,1920,dtype=np.uint8),(1080,1));Image.fromarray(ramp).save(p/'smoke_ramp.png')
rows=[]
for kind,name,base,final in [('hands','CG_hands','1C','2'),('hair','CG_hair_wind','2','3')]:
 root=build.W/'builds/kaononaiharu-adv-cg17-r4-win/game/images'
 rows.append(dict(tag=name.lower()+'__'+final,kind=kind,before=str(root/(name+'__'+base+'.webp')),seed=str(root/(name+'__'+base+'.webp')),final=str(root/(name+'__'+final+'.webp')),ramp=str(p/'smoke_ramp.png')))
build.write(p/'delivery.json',json.dumps(dict(status='ENGINE_SMOKE_NOT_ART_DELIVERY',assets=rows),indent=2))
