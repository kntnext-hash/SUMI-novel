"""Freeze the verified growth overlay and publish a clean runnable review copy."""
import json, shutil, hashlib
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
import numpy as np
import build
O=build.O;E=O/'growth_evidence'
manifest=build.read(O/'growth_manifest.json')
scenario=build.read(O/'scenario.json')
delivery=Path(scenario['colour_growth']['delivery'])
assert 'engine_smoke' not in str(delivery),'Cannot publish smoke-test assets'
assets=scenario['colour_growth']['assets']
assert {(r['tag'],r['kind']) for r in assets if r['kind'] in ('hands','hair')} == {('cg_hands__2','hands'),('cg_hair_wind__3','hair')}, 'Both confirmed onset assets are required'
assert all('engine_smoke' not in row['source'] for row in manifest['files'].values()), 'Cannot publish smoke-test source files'
assert build.sha(delivery)==manifest['delivery_sha256']
assert all(build.sha(Path(row['source']))==row['sha256'] for row in manifest['files'].values())
inputs=build.read(O/'input_manifest.json')
assert all(build.sha(p)==build.sha(O/'runtime_growth/game'/p.relative_to(build.G)) for p in build.G.rglob('*') if p.is_file() and p.suffix!='.rpyc'), 'Test runtime differs from generated overlay'
assert all(build.sha(build.K/n)==sha for n,sha in inputs['files'].items())
assert all(build.sha(build.W/n)==sha for n,sha in build.read(O/'protected.json').items())
results=[json.loads(line) for line in (E/'results.jsonl').read_text(encoding='utf-8').splitlines() if line]
names={r['name'] for r in results}
qa=build.read(E/'expected.json');expected=set(qa['names'])
assert build.sha(O/'runtime_growth/game/zz_qa_growth.rpy')==qa['test_sha256']
assert expected==names and len(results)==len(expected),(expected-names,len(results),len(expected))
assert all(0.2 < r['fraction'] < 0.95 for r in results if r['name'].endswith('_middle') and not r['name'].endswith('_loaded_middle'))
pixel_checks={}
for kind in ('hands','hair'):
 frames={step:np.asarray(Image.open(E/(kind+'_'+step+'.png')).convert('RGB'))[:550] for step in ('rollback_before','seed','start','middle','finish')}
 diffs={a+'_'+b:int(np.count_nonzero(np.any(frames[a]!=frames[b],axis=2))) for a,b in [('rollback_before','seed'),('seed','finish'),('start','middle'),('middle','finish'),('start','finish')]}
 assert min(diffs.values())>100,(kind,diffs)
 pixel_checks[kind]=diffs
build.write(E/'pixel_checks.json',json.dumps(pixel_checks,indent=2))
log=(O/'runtime_growth/log.txt').read_text(encoding='utf-8');assert 'Status: PASSED' in log
shutil.copy2(O/'runtime_growth/log.txt',E/'renpy-test.log')
source=build.W/'builds/kaononaiharu-adv-cg17-r4-win'
overlay_hashes={p.relative_to(build.G).as_posix():build.sha(p) for p in build.G.rglob('*') if p.is_file() and p.suffix!='.rpyc'}
revision=hashlib.sha256(json.dumps(overlay_hashes,sort_keys=True).encode()).hexdigest()[:12]
R=O/('runtime_release_'+revision)
if not R.exists():
 R.mkdir()
 for name in ('lib','renpy','game'):
  shutil.copytree(source/name,R/name,ignore=shutil.ignore_patterns('cache','saves','*.rpyc','qa_*'))
 for name in ('kaononaiharu.exe','kaononaiharu.py'):shutil.copy2(source/name,R/name)
 shutil.copytree(build.G,R/'game',dirs_exist_ok=True)
assert all(build.sha(R/'game'/name)==sha for name,sha in overlay_hashes.items()),'Existing snapshot was changed'
assert not list((R/'game').glob('*qa*.rpy'))
files=[p for p in (R/'game').rglob('*') if p.is_file() and p.suffix!='.rpyc' and 'cache' not in p.parts and 'saves' not in p.parts]
checksums={p.relative_to(R/'game').as_posix():build.sha(p) for p in files}
test_game=O/'runtime_growth/game'
test_checksums={p.relative_to(test_game).as_posix():build.sha(p) for p in test_game.rglob('*') if p.is_file() and p.suffix!='.rpyc' and 'cache' not in p.relative_to(test_game).parts and 'saves' not in p.relative_to(test_game).parts and p.relative_to(test_game).as_posix()!='zz_qa_growth.rpy'}
comparison=dict(status='PASS' if test_checksums==checksums else 'FAIL',tested_game=str(test_game),release_game=str(R/'game'),compared_files=len(checksums),excluded=['zz_qa_growth.rpy','cache/','saves/','*.rpyc'],missing_in_test=sorted(checksums.keys()-test_checksums.keys()),extra_in_test=sorted(test_checksums.keys()-checksums.keys()),changed=sorted(n for n in checksums.keys()&test_checksums.keys() if checksums[n]!=test_checksums[n]))
build.write(E/'release_comparison.json',json.dumps(comparison,ensure_ascii=False,indent=2))
assert test_checksums==checksums,comparison
menu_evidence=O/'menu_restore_qa/evidence/verification.json'
menu_verification=build.read(menu_evidence)
assert menu_verification['status']=='PASS' and menu_verification['screens_sha256']==checksums['screens.rpy']
build.write(O/'growth_release.json',json.dumps(dict(status='REVIEW',runtime=str(R),game=str(R/'game'),overlay=str(build.G),checksums=checksums,delivery_sha256=manifest['delivery_sha256'],captures=len(results),test_release_comparison=comparison,menu_restore_verification=dict(path=str(menu_evidence),sha256=build.sha(menu_evidence),result=menu_verification)),ensure_ascii=False,indent=2))
fs=sorted(E.glob('*.png'));out=Image.new('RGB',(1440,290*((len(fs)+2)//3)),'white');d=ImageDraw.Draw(out)
for i,p in enumerate(fs):
 out.paste(ImageOps.contain(Image.open(p),(480,270)),(i%3*480,i//3*290));d.text((i%3*480,i//3*290+270),p.stem,fill='black')
out.save(E/'contact.jpg')
print('Frozen review game:',R/'kaononaiharu.exe')
print('Files:',len(checksums),'captures:',len(results))
