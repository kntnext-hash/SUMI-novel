from pathlib import Path
import json,shutil,csv
import build
O=build.O;R=O/'runtime_growth';E=O/'growth_evidence';E.mkdir(exist_ok=True)
source=build.W/'builds/kaononaiharu-adv-cg17-r4-win'
R.mkdir(exist_ok=True)
for name in ('lib','renpy','game'):
 if not (R/name).exists():
  shutil.copytree(source/name,R/name,ignore=shutil.ignore_patterns('cache','saves','*.rpyc','qa_*'))
for name in ('kaononaiharu.exe','kaononaiharu.py'):shutil.copy2(source/name,R/name)
shutil.copytree(build.G,R/'game',dirs_exist_ok=True)
# Remove only superseded generated growth assets in the owned test copy.
growth_dir=(R/'game/images/growth').resolve()
assert growth_dir.is_relative_to(O.resolve())
for stale in growth_dir.iterdir():
 if stale.is_file() and not (build.G/'images/growth'/stale.name).exists():
  stale.unlink()
a=build.read(build.K/'色拡張_20261120/anchors.json')
def key(kind,part):
 r=a[kind][part];return (r['source_file'],r['source_line'],r['adv_part_0based'])
code=['init 999 python:', '    config.window_title = "KM hand hair growth QA"', '    config.savedir = config.basedir + "/isolated_saves"', '    config.save_directory = "km-growth-20261120"', '    preferences.text_cps = 0', '    config.skip_delay = 0.03', '    import json as growth_qa_json',
'    def growth_capture(name, kind, low, high):',
'        if not reread and not name.startswith("follow_"):',
'            image_tag = "cg_hands__2" if kind == "hands" else "cg_hair_wind__3"',
'            assert isinstance(renpy.get_registered_image(image_tag), KMGrowth)',
'        value = km_growth_fraction(kind)',
'        assert low <= value <= high, (name, value, km_growth_location, km_growth_snap)',
'        renpy.screenshot('+repr(E.resolve().as_posix())+' + "/" + name + ".png")',
'        record = dict(name=name, fraction=value, location=km_growth_location, phase=km_growth_phase(kind), reread=reread, tags=list(renpy.get_showing_tags(layer="master")))',
'        with open('+repr((E/'results.jsonl').resolve().as_posix())+', "a", encoding="utf-8") as stream: stream.write(growth_qa_json.dumps(record,ensure_ascii=False)+"\\n")', '']
for kind in ('hands','hair'):
 for full in (False,True):
  code+=['label qa_growth_'+kind+('_full' if full else '')+':','    $ reread = '+repr(full),'    jump node_'+a[kind]['discovery']['node'],'']
code+=['testcase growth:', '    advance until screen "main_menu" timeout 120']
for kind in ('hands','hair'):
 code+=['    run Start("qa_growth_'+kind+'")','    advance until eval km_growth_location == '+repr(key(kind,'discovery'))+' timeout 60','    pause 0.1','    $ growth_capture("'+kind+'_seed", "'+kind+'", 0, 0)',
'    advance until eval km_growth_location == '+repr(key(kind,'expansion'))+' timeout 60','    pause 0.05','    $ growth_capture("'+kind+'_start", "'+kind+'", 0, 0.4)',
'    pause 3.8','    $ growth_capture("'+kind+'_finish", "'+kind+'", 1, 1)',
'    advance until eval km_growth_location == '+repr(key(kind,'completion'))+' timeout 30','    pause 0.1','    $ growth_capture("'+kind+'_next", "'+kind+'", 1, 1)',
'    run MainMenu(confirm=False)','    advance until screen "main_menu" timeout 30','    run Start("qa_growth_'+kind+'")',
'    advance until eval km_growth_location == '+repr(key(kind,'expansion'))+' timeout 60','    pause 1.3','    $ growth_capture("'+kind+'_middle", "'+kind+'", 0.2, 0.95)',
'    run MainMenu(confirm=False)','    advance until screen "main_menu" timeout 30','    run Start("qa_growth_'+kind+'")',
'    advance until eval km_growth_location == '+repr(key(kind,'expansion'))+' timeout 60','    pause 0.15','    $ assert 0 < km_growth_fraction("'+kind+'") < 1','    $ renpy.save("growth_'+kind+'")',
'    advance until eval km_growth_location == '+repr(key(kind,'completion'))+' timeout 30',
'    $ renpy.load("growth_'+kind+'")','    pause 0.4','    $ assert km_growth_location == '+repr(key(kind,'expansion')),'    $ growth_capture("'+kind+'_loaded_middle", "'+kind+'", 1, 1)',
'    advance until eval km_growth_location == '+repr(key(kind,'completion'))+' timeout 30','    run Rollback()','    pause 0.3','    $ assert km_growth_location == '+repr(key(kind,'expansion')),'    $ growth_capture("'+kind+'_rollback", "'+kind+'", 1, 1)',
'    run Rollback()','    pause 0.3','    $ assert km_growth_location == '+repr(key(kind,'discovery')),'    $ growth_capture("'+kind+'_rollback_seed", "'+kind+'", 0, 0)',
'    run Rollback()','    pause 0.3','    $ assert km_growth_location == '+repr(key(kind,'before')),'    $ growth_capture("'+kind+'_rollback_before", "'+kind+'", 0, 0)',
'    run MainMenu(confirm=False)','    advance until screen "main_menu" timeout 30',
'    run Start("qa_growth_'+kind+'_full")','    advance until eval km_growth_location == '+repr(key(kind,'expansion'))+' timeout 60','    pause 0.1','    $ assert reread','    $ growth_capture("'+kind+'_full", "'+kind+'", 1, 1)',
'    run MainMenu(confirm=False)','    advance until screen "main_menu" timeout 30']
# Actual skip input is exercised after the scene has been marked read above.
for kind in ('hands','hair'):
 code+=['    run Start("qa_growth_'+kind+'")','    advance until eval km_growth_location == '+repr(key(kind,'discovery'))+' timeout 60','    $ preferences.skip_unseen = False','    $ config.skip_delay = 0.3','    run Skip()','    pause 0.65','    $ growth_capture("'+kind+'_skip", "'+kind+'", 1, 1)','    $ config.skipping = None','    $ config.skip_delay = 0.03','    run MainMenu(confirm=False)','    advance until screen "main_menu" timeout 30']
# Supplement the onset tests with every delivered later stage at its real cue.
sc=build.read(O/'scenario.json');mapping=build.read(build.K/'制作/段落対応.json')
rows=list(csv.DictReader((build.K/'制作/画像と演出/Muse_本文キュー.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
followups=[]
tags={r['tag'] for r in sc.get('colour_growth',{}).get('assets',[]) if r['kind'] not in ('hands','hair')}
tags.update('cg_'+name+'__'+stage for stage,names in [('2','table_drink ear_blush wet_shoes sleeve_find hair_wind'),('3','screen_portrait bath_print lattice can_pause can_reply garden_plan garden_joined gift glove bento_jan bridge_ask'),('4','first_face choco solo')] for name in names.split())
for tag in sorted(tags):
 base=tag.split('__')[0]
 matches=[r for r in rows if r['素材ID'].lower()==base and Path(r['初周表示']).stem.lower()==tag]
 if matches:
  row=matches[0];node=row['ノード'];n=int(row['本文行_1始まり'])
 else:
  windows=[w for w in sc['art_windows'] if w['asset'].lower()==base]
  assert len(windows)==1,('No followup cue',tag)
  node=windows[0]['node'];n=windows[0]['start_line']
 r=mapping[node+':'+str(n)]
 location=(r['file'],r['line'],0);name='follow_'+tag
 code+=['    run Start("qa_'+name+'")','    advance until eval km_growth_location == '+repr(location)+' timeout 60','    pause 0.2','    $ assert list(renpy.get_showing_tags(layer="master")) == ['+repr(tag)+']','    $ growth_capture('+repr(name)+', "hands", 1, 1)','    run MainMenu(confirm=False)','    advance until screen "main_menu" timeout 30']
 followups+=['label qa_'+name+':','    $ reread = False','    jump node_'+node,'']
code+=['']+followups
build.write(R/'game/zz_qa_growth.rpy','\n'.join(code)+'\n');build.write(O/'qa_growth.rpy','\n'.join(code)+'\n')
build.write(E/'results.jsonl','')
expected=[k+'_'+s for k in ('hands','hair') for s in ('seed','start','middle','finish','next','loaded_middle','rollback','rollback_seed','rollback_before','full','skip')]+['follow_'+tag for tag in sorted(tags)]
build.write(E/'expected.json',json.dumps(dict(names=expected,test_sha256=build.sha(R/'game/zz_qa_growth.rpy')),indent=2))
print('Growth QA ready:',R)
