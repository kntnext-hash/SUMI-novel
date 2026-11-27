"""Integrate supplied masks/derivatives into the isolated KM edition."""
from pathlib import Path
import json, shutil, argparse, runpy, hashlib
from PIL import Image
import numpy as np
import build

def main(delivery):
 build.main()
 theme_fix=build.P/'rooms/07_音響部屋/audio/apply_km_theme_fix.py'
 theme_result=runpy.run_path(str(theme_fix))['patch_theme'](build.G)
 build.write(build.O/'growth_theme_fix.json',json.dumps(theme_result,ensure_ascii=False,indent=2))
 # A restored menu may show the empty say screen after the choice screen.
 # The framed say screen paints an opaque full-screen background; keep choices
 # above it independently of the restored insertion order.
 screens=build.G/'screens.rpy'
 screen_text=screens.read_text(encoding='utf-8')
 assert screen_text.count('screen choice(items):')==1
 screen_text=screen_text.replace('screen choice(items):','screen choice(items):\n    zorder 10',1)
 build.write(screens,screen_text)
 delivery=Path(delivery).resolve();data=build.read(delivery)
 tags=[r['tag'] for r in data['assets']]
 assert len(tags)==len(set(tags)),'Duplicate image definitions: merge hand/hair masks into one final image per tag'
 assert all(tag==tag.lower() for tag in tags)
 anchors=build.read(build.K/'色拡張_20261120/anchors.json')
 contract={}
 for kind,seconds in [('hands',3.2),('hair',3.6)]:
  a=anchors[kind];d=a['discovery'];s=a['expansion']
  contract[kind]=dict(source=d['source_file'],discover=[d['source_line'],d['adv_part_0based']],spread=[s['source_line'],s['adv_part_0based']],seconds=seconds)
 code=['init 115 python:', '    km_growth_contract = '+repr(contract)]
 files={};qc=[]
 def copy(path):
  p=Path(path);p=p if p.is_absolute() else delivery.parent/p
  assert p.is_file(),str(p)
  dest=build.G/'images/growth'/(build.sha(p)[:12]+'_'+p.name);dest.parent.mkdir(exist_ok=True)
  if dest.name in files: assert files[dest.name]['sha256']==build.sha(p),'Filename collision'
  files[dest.name]=dict(source=str(p),sha256=build.sha(p));shutil.copy2(p,dest)
  return 'images/growth/'+dest.name
 for row in data['assets']:
  tag=row['tag'];kind=row['kind'];final=copy(row['final'])
  assert Image.open(build.G/final).size==(1920,1080),(tag,'Wrong dimensions')
  if row.get('mask'):
   def arr(k):
    p=Path(row[k]);p=p if p.is_absolute() else delivery.parent/p
    return np.asarray(Image.open(p).convert('RGB'))
   base=arr('base');fin=arr('final');mask=arr('mask').max(2)>0
   assert base.shape==fin.shape and mask.shape==base.shape[:2]
   outside=int(np.count_nonzero(np.any(base!=fin,axis=2)&~mask));assert outside==0,(tag,outside)
   qc.append(dict(tag=tag,changed_outside_mask=outside))
   if kind in contract:
    seed_array=arr('seed')
    seed_outside=int(np.count_nonzero(np.any(seed_array!=fin,axis=2)&~mask))
    assert seed_outside==0,(tag,'seed-to-final outside mask',seed_outside)
    qc[-1]['seed_to_final_outside_mask']=seed_outside
    ramp_array=arr('ramp')
    assert ramp_array.shape==base.shape and int(ramp_array.max())>int(ramp_array.min())
   copy(row['mask'])
  if kind in contract:
   before=copy(row['before']);seed=copy(row['seed']);ramp=copy(row['ramp'])
   code += ['init 600 python:', '    renpy.image('+repr(tag)+', KMGrowth('+', '.join(repr(v) for v in (kind,before,seed,final,ramp))+'))']
  else:
   code += ['init 600 python:', '    renpy.image('+repr(tag)+', '+repr(final)+')']
 build.write(build.G/'km_growth_contract.rpy','\n'.join(code)+'\n')
 shutil.copy2(build.O/'growth_runtime.rpy',build.G/'km_growth.rpy')
 # Keep physical source lines stable. Replace pre-text waits with zero-time
 # equivalents: the visible colour motion now belongs to the dialogue itself.
 for filename,tag in [('story_ch05.rpy','cg_hands'),('story_ch07.rpy','cg_hair_wind')]:
  p=build.G/filename;t=p.read_text(encoding='utf-8');original_lines=len(t.splitlines())
  import re
  pattern=r'(scene '+tag+r'__(?:full|2|3) with )Dissolve\(1\.8\)'
  t,n=re.subn(pattern,r'\1Dissolve(0.0)',t);assert n==2,(filename,n)
  marker='        scene '+tag+('__2' if tag=='cg_hands' else '__3')+' with Dissolve(0.0)'
  start=t.index(marker);prefix=t[:start];tail=t[start:]
  assert '        pause 1.6' in tail
  tail=tail.replace('        pause 1.6','        pause 0.0',1)
  assert len((prefix+tail).splitlines())==original_lines
  build.write(p,prefix+tail)
 # The compatibility table fingerprints whole story files, including timing
 # commands. Bind it after our line-preserving timing replacements.
 build.save_compat.generate(build.G,build.K)
 compat=build.read(build.G/'km_r4_pages.json')
 assert all(hashlib.sha256((build.G/name).read_text(encoding='utf-8').encode()).hexdigest()==digest for name,digest in compat['@sources'].items())
 scenario=build.read(build.O/'scenario.json');scenario['colour_growth']=dict(contract=contract,delivery=str(delivery),assets=data['assets'])
 build.write(build.O/'scenario.json',json.dumps(scenario,ensure_ascii=False,indent=2))
 build.write(build.O/'growth_manifest.json',json.dumps(dict(contract=contract,files=files,qc=qc,delivery_sha256=build.sha(delivery),anchors_sha256=build.sha(build.K/'色拡張_20261120/anchors.json')),ensure_ascii=False,indent=2))
 owned=(build.G/'images/growth').resolve()
 assert owned.is_relative_to(build.O.resolve())
 for stale in owned.iterdir():
  if stale.is_file() and stale.name not in files:
   stale.unlink()
 print('Growth generated:',len(data['assets']),'image definitions;',len(qc),'mask checks')

if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('delivery');main(parser.parse_args().delivery)
