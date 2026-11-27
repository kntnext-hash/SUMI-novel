from pathlib import Path
import json,csv,shutil
import build
O=build.O;K=build.K;R=O/'runtime';E=O/'evidence';E.mkdir(exist_ok=True)
build.main()
release=build.W/'builds/kaononaiharu-adv-cg17-r4-win'
R.mkdir(exist_ok=True)
for n in ('lib','renpy'):shutil.copytree(release/n,R/n,dirs_exist_ok=True)
for n in ('kaononaiharu.exe','kaononaiharu.py'):shutil.copy2(release/n,R/n)
shutil.copytree(release/'game',R/'game',dirs_exist_ok=True,ignore=shutil.ignore_patterns('cache','saves','*.rpyc','qa_*'))
shutil.copytree(build.G,R/'game',dirs_exist_ok=True)
mapping=build.read(K/'制作/段落対応.json');sc=build.read(O/'scenario.json')
def loc(node,n):
 r=mapping[node+':'+str(n)];return (r['file'],r['line'])
assets={c['id']:c['asset'].lower() for c in sc['art_windows']}
cases=[]
for mode in (False,True):
 suffix='full' if mode else 'first';stage='full' if mode else '2'
 cases.append(('k1_'+suffix,'C06S03',mode,[('before',loc('C06S03',24),'cg_table_drink__'+stage),('start',loc('C06S03',25),assets['K1']+'__'+stage),('last',loc('C06S03',36),assets['K1']+'__'+stage),('clear',loc('C06S04',1),'bg_cafe__'+stage)]))
 cases.append(('m1_'+suffix,'C07S04',mode,[('call_before_reply',loc('C07S04',9),'bg_field__'+stage),('reply',loc('C07S04',10),'bg_field__'+stage),('start',loc('C07S04',11),assets['M1']+'__'+stage),('last',loc('C07S04',14),assets['M1']+'__'+stage),('clear',loc('C07S04',15),'bg_field__'+stage)]))
 for row in csv.DictReader((K/'制作/画像と演出/Muse_本文キュー.tsv').open(encoding='utf-8-sig'),delimiter='\t'):
  if row['素材ID'] in ('CG_train_shoulder','CG_rabbit'):
   asset=row['素材ID'].lower();original_stage=Path(row['初周表示']).stem.split('__')[1].lower()
   cases.append((asset+'_'+suffix,row['ノード'],mode,[('show',loc(row['ノード'],int(row['本文行_1始まり'])),asset+'__'+('full' if mode else original_stage))]))
 # Chapter01: recognition-gated portrait and no portrait during seat CG.
 cases.append(('portrait_'+suffix,'C01S02',mode,[('before',loc('C01S02',3),'bg_room_apr__'+('full' if mode else '0')),('recognition',loc('C01S02',6),'bg_room_apr__'+('full' if mode else '0')),('cg',loc('C01S02',8),'cg_seat_intro__'+('full' if mode else '0'))]))
code=['init 999 python:', '    config.window_title = "KM next integration04 QA"','    config.savedir = config.basedir + "/isolated_saves"','    config.save_directory = "km-next-integration04-20261120"','    preferences.text_cps = 0','    config.skip_delay = 0','    import json as km_qa_json','    km_qa_results = []',
'    def km_qa_capture(name, expected):',
'        tags = list(renpy.get_showing_tags(layer="master"))',
'        assert tags == [expected], (name, tags, expected)',
'        path = '+repr(E.resolve().as_posix())+' + "/" + name + ".png"',
'        renpy.screenshot(path)',
'        km_qa_results.append(dict(name=name, expected=expected, tags=tags, location=km_art_location, reread=reread))',
'        with open('+repr((E/'results.json').resolve().as_posix())+', "w", encoding="utf-8") as stream: km_qa_json.dump(km_qa_results, stream, ensure_ascii=False, indent=2)','']
for name,node,mode,steps in cases:
 code+=['label qa_'+name+':','    $ reread = '+repr(mode),'    jump node_'+node,'']
code+=['testcase km_art:','    advance until screen "main_menu" timeout 120']
for name,node,mode,steps in cases:
 code+=['    run Start("qa_'+name+'")']
 for tag,key,expected in steps:
  code+=['    advance until eval km_art_location == '+repr(key)+' timeout 60','    pause 0.5','    $ km_qa_capture('+repr(name+'_'+tag)+', '+repr(expected)+')']
 code+=['    run MainMenu(confirm=False)','    advance until screen "main_menu" timeout 30']
code+=['    $ assert len(km_qa_results) == '+str(sum(len(c[3]) for c in cases))]
build.write(R/'game/zz_qa_km_art.rpy','\n'.join(code)+'\n');build.write(O/'qa_km_art.rpy','\n'.join(code)+'\n')
build.write(O/'qa_cases.json',json.dumps(cases,ensure_ascii=False,indent=2))
print('QA ready:',sum(len(c[3]) for c in cases),'captures')
