"""Verify exact text, branches, cue anchors, isolation and adopted constraints."""
from pathlib import Path
import json, ast, csv, re, hashlib
import rewrite

R=rewrite.ROOT;G=R/'generated/game';B=R/'baseline';live=R.parents[3]
d=json.loads((R/'制作/scenario.json').read_text(encoding='utf-8'))
base=rewrite.old; nodes=d['nodes'];checks=[]
def check(name,condition,detail=''):
    checks.append(dict(check=name,pass_=bool(condition),detail=detail))
    assert condition,(name,detail)
adv={};lab=None;physical={}
for i,l in enumerate((G/'adv_passages.rpy').read_text(encoding='utf-8').splitlines(),1):
    if l.startswith('label '):lab=l[6:-1];adv[lab]=[]
    elif l.startswith('    "'):
        t=ast.literal_eval(l.strip());adv[lab].append(t);physical[i]=(lab,t)
locations={}
for l in (G/'adv_passages.rpy').read_text(encoding='utf-8').splitlines():
    if re.match(r"        \(\d+, 'story_",l):
        start,f,source,count=ast.literal_eval(l.strip().rstrip(','))
        for part in range(count):locations[start+part]=(f,source,part,count)
check('All ADV pages have a source mapping',set(physical)==set(locations),len(physical))
seen={};story_pages={};call_locations={};control={}
for p in sorted(G.glob('story_*.rpy')):
    k=None;control[p.name]=[]
    for i,l in enumerate(p.read_text(encoding='utf-8').splitlines(),1):
        if l.startswith('label node_'):k=l[11:-1];seen[k]=[]
        if k and (l.startswith('    "') or l.startswith('    call adv_split_')):
            parts=[ast.literal_eval(l.strip())] if l.startswith('    "') else adv[l.split()[1]]
            t=''.join(parts);story_pages[(p.name,i)]=parts
            if t!='―― 終 ――':seen[k].append(t)
            if l.startswith('    call '):call_locations[l.split()[1]]=(p.name,i)
        if re.match(r'\s*(jump |menu:|\$ persistent|return$)',l):control[p.name].append(l)
    oldcontrol=[l for l in (B/'game'/p.name).read_text(encoding='utf-8').splitlines() if re.match(r'\s*(jump |menu:|\$ persistent|return$)',l)]
    check('Control retained: '+p.name,oldcontrol==control[p.name])
check('99 node sets match',set(seen)==set(nodes) and len(seen)==99)
for k,n in nodes.items():check('Text matches scenario: '+k,seen[k]==n['lines'])
for line,(label,t) in physical.items():
    f,num,part,count=locations[line]
    check('ADV source: '+str(line),call_locations[label]==(f,num) and story_pages[(f,num)][part]==t)
for k,n in nodes.items():
    check('Branches unchanged: '+k,{x:v for x,v in n.items() if x not in ('lines','visual_cues')}=={x:v for x,v in base['nodes'][k].items() if x not in ('lines','visual_cues')})

# Markdown content is exact; title and branch comments are non-playable metadata.
mdnodes={}
for p in (R/'本文').glob('*.md'):
    current=None
    for l in p.read_text(encoding='utf-8').splitlines():
        m=re.match(r'<!-- (\w+) / POV:',l)
        if m:current=m[1];mdnodes[current]=[]
        elif current and l and not l.startswith(('#','<!--')):mdnodes[current].append(l)
check('Markdown equals scenario',mdnodes=={k:n['lines'] for k,n in nodes.items()})
for k in ['C02S04','C04S06','C09S07']:
    check('Protected complete scene: '+k,nodes[k]['lines']==base['nodes'][k]['lines'])
text='\n'.join(t for n in nodes.values() for t in n['lines'])
check('K4 occurs once',text.count('それ、私には見せてくれないの')==1)
check('K5 direct bare name once',sum(t=='「澄」' for n in nodes.values() for t in n['lines'])==1 and '「澄」' in nodes['EDS01']['lines'])
check('K6 exact left hand request','「左手、貸して」' in nodes['EDS01']['lines'])
check('T1–5 do not recur',not any(t in text for t in ['「昨日、名簿見た？」。','音楽苦手じゃん」。','「新学期、現在の年齢でお願いします」。','出る前丁寧に','五月に透花さんが机で写真を見せてくれた']))
check('T6 both pencil responses on one ADV page',any('「ありました」「またありました」' in t for t in adv['adv_split_C01S04_6']))
check('K1 unopened bottle maintained','開けずに指を離しても' in '\n'.join(nodes['C06S03']['lines']))
check('M2 each ending reaches a publication choice',all(any(term in t for t in nodes[k]['lines']) for k,term in [('EAS01','載せないままでいい'),('EBS01','学校に残すほうも入れない'),('ECS04','この一枚なら載せていい'),('EDS02','この一枚だけなら')]))
prep_old=sum(map(len,base['nodes']['C07S01']['lines'][6:]));prep_new=sum(map(len,nodes['C07S01']['lines'][6:]));reduction=1-prep_new/prep_old
check('M6 sports preparation approximately halved',0.40<=reduction<=0.65,dict(before=prep_old,after=prep_new,reduction=round(reduction,4)))
check('25 reflective endings one third',len(rewrite.tail_changed)==18 and len(rewrite.reflective)==54)

# All existing TSV cues point to their same original paragraph and named asset.
cues=list(csv.DictReader((R/'制作/画像と演出/Muse_本文キュー.tsv').open(encoding='utf-8'),delimiter='\t'))
oldcues=list(csv.DictReader((B/'kaononaiharu_long_complete/制作/画像と演出/Muse_本文キュー.tsv').open(encoding='utf-8-sig'),delimiter='\t'))
check('180 visual cues retained',len(cues)==len(oldcues)==180)
for newcue,oldcue in zip(cues,oldcues):
    k=newcue['ノード'];i=int(newcue['本文行_1始まり']);r=rewrite.records[k][i-1]
    asset_ok=newcue['素材ID']==oldcue['素材ID'] or (k=='C06S05_join' and i==1 and newcue['素材ID']=='BG_gate_fall' and oldcue['素材ID']=='BG_cafe_cleanup')
    check('Cue: '+k+':'+str(i),r['old']==int(oldcue['本文行_1始まり']) and nodes[k]['lines'][i-1].startswith(newcue['照合文字列']) and asset_ok)

images_at={}
for p in G.glob('story_*.rpy'):
    active=None
    for i,l in enumerate(p.read_text(encoding='utf-8').splitlines(),1):
        m=re.match(r'        scene (\w+) with',l)
        if m:active=m[1]
        images_at[(p.name,i)]=active
paragraphs=json.loads((R/'制作/段落対応.json').read_text(encoding='utf-8'))
for cue in cues:
    p=paragraphs[cue['ノード']+':'+cue['本文行_1始まり']]
    expected=cue['素材ID'].lower()+'__'+cue['初周段階'].lower()
    check('Rendered image cue: '+cue['ノード']+':'+cue['本文行_1始まり'],images_at[(p['file'],p['line'])]==expected)

# Every keyed audio reference retains its source paragraph/ADV page verbatim.
oldadv={};lab=None
for l in (B/'game/adv_passages.rpy').read_text(encoding='utf-8').splitlines():
    if l.startswith('label '):lab=l[6:-1];oldadv[lab]=[]
    elif l.startswith('    "'):oldadv[lab].append(ast.literal_eval(l.strip()))
def at(f,i):
    l=(B/'game'/f).read_text(encoding='utf-8').splitlines()[i-1]
    return oldadv[l.split()[1]] if l.startswith('    call ') else [ast.literal_eval(l.strip())]
maps=json.loads((R/'制作/物理行対応.json').read_text(encoding='utf-8'))
oldaudio=(B/'game/audio_cues.rpy').read_text(encoding='utf-8');newaudio=(G/'audio_cues.rpy').read_text(encoding='utf-8')
rx=r'\("(story_[^"]+)", (\d+)(?:, (\d+))?\)'
oldkeys=re.findall(rx,oldaudio);newkeys=re.findall(rx,newaudio)
check('Audio key count',len(oldkeys)==len(newkeys),len(oldkeys))
for (f,i,part),(nf,ni,np) in zip(oldkeys,newkeys):
    check('Audio stable: '+f+':'+i,f==nf and part==np and maps[f][i]==int(ni) and at(f,int(i))==story_pages[(nf,int(ni))])
check('Portrait only after identification and outside CG',"not any(tag.startswith('cg_')" in (G/'screens.rpy').read_text(encoding='utf-8'))

paths=[]
def walk(k,trail):
    assert k not in trail
    trail=trail+[k];n=nodes[k]
    edges=[c['target'] for c in n.get('choices',[])] or ([n['next']] if n.get('next') else [])
    if not edges:paths.append(trail)
    for target in edges:walk(target,trail)
walk(d['entry'],[])
check('Eight route paths retained',len(paths)==8 and set(p[-1] for p in paths)=={'EAS04','EBS04','ECS05','EDS05'})
manifest=json.loads((B/'manifest.json').read_text(encoding='utf-8'))
changed=[f for f,h in manifest.items() if hashlib.sha256((live/f).read_bytes()).hexdigest()!=h]
check('52 live source files unchanged',not changed,changed)
check('Baseline manifest intact',all(hashlib.sha256((B/f).read_bytes()).hexdigest()==h for f,h in manifest.items()))
result=dict(status='PASS',checks=len(checks),nodes=len(nodes),paragraphs=sum(len(n['lines']) for n in nodes.values()),routes=len(paths),visual_cues=len(cues),audio_keys=len(oldkeys),unchanged_live_files=len(manifest),preparation_reduction=round(reduction,4),details=checks)
(R/'検証').mkdir(exist_ok=True)
(R/'検証/自動検査.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps({k:v for k,v in result.items() if k!='details'},ensure_ascii=False))
