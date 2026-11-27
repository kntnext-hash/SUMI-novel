"""Export and verify author-to-room04 hand/hair colour anchors."""
from pathlib import Path
import ast, json, hashlib, difflib
O=Path(__file__).resolve().parent;K=O.parent;G=K/'generated/game'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
before=read(O/'before/制作/scenario.json');after=read(K/'制作/scenario.json')
mapping=read(K/'制作/段落対応.json');defs={};label=None
for line in (G/'adv_passages.rpy').read_text(encoding='utf-8').splitlines():
    if line.startswith('label '):label=line[6:-1];defs[label]=[]
    elif line.startswith('    "'):defs[label].append(ast.literal_eval(line.strip()))
def anchor(node,paragraph,part,match):
    text=after['nodes'][node]['lines'][paragraph-1];m=mapping[f'{node}:{paragraph}']
    line=(G/m['file']).read_text(encoding='utf-8').splitlines()[m['line']-1]
    pages=defs[line.split()[1]] if line.startswith('    call ') else [ast.literal_eval(line.strip())]
    assert ''.join(pages)==text and match in pages[part],(node,paragraph,part,match,pages)
    return dict(node=node,paragraph_1based=paragraph,adv_part_0based=part,match=match,
                text=text,source_file=m['file'],source_line=m['line'],adv_pages=pages)
contract={
 'schema_version':1,'status':'REVIEW','paragraph_count':2659,
 'indexing':'scenario paragraphs are 1-based; ADV part is 0-based',
 'hands':{
  'before':anchor('C05S06',21,0,'指を入れた。'),
  'discovery':anchor('C05S06',22,0,'透花の指に色があった。'),
  'expansion':anchor('C05S06',23,0,'歩くたび、指の根元から、重ねた手の縁を伝うように色が広がった。'),
  'completion':anchor('C05S06',23,1,'一歩ごとに手と手とのあいだに光が入り、また合わさる。'),
  'cg_clear':anchor('C05S07',1,0,'駅で手を離した。'),
  'scope':'透花の見えている手全体。接触中の手の隠れた領域は塗り出さない。後続の透花の両手にも獲得色を維持。澄の手・透花の前腕・顔・服へは拡張しない。',
  'return_asset':'BG_station__2 / BG_station__FULL',
  'timing':'22で指の局所色。23 part0の表示中に滑らかに手全体へ。part1へ進む時点では全体を完了状態にする。'},
 'hair':{
  'before':anchor('C07S04',38,0,'風が一房だけ、耳のところにかけた髪を持っていった。'),
  'discovery':anchor('C07S04',39,0,'目の前を知らない色が通る。'),
  'name_found':anchor('C07S04',39,0,'それから栗色という言葉を見つけた。'),
  'expansion':anchor('C07S04',39,1,'肩に落ちる束にも、その下の毛先にも、同じ栗色がゆっくり広がっていた。'),
  'completion':anchor('C07S04',40,0,'気づいたらシャッターを押していた。'),
  'persistence':anchor('C07S04',44,0,'日陰になった髪も、根元から毛先まで栗色のままだった。'),
  'cg_clear':anchor('C07S04',50,0,'その夕方、風呂上がりに画面を明るくして確認した。'),
  'scope':'透花の画面に見える髪全体。手と耳の既得色を維持。顔・眉・目・まつ毛・リボン・制服へは拡張しない。',
  'return_asset':'CG_screen_portrait__3 / CG_screen_portrait__FULL',
  'timing':'39 part0では一房の発見。part1で一房から根元・周囲の束・毛先へ拡張。40の撮影に進む時点では全体完了。50のスマホ写真でも全体を維持。'},
 'shared_rules':[
  'CG解除は画像切替のみ。獲得した手・髪の色は解除しない。',
  '再読は常にFULL。初周用の局所状態へ戻すアニメーションを挟まない。',
  '初周は現在のnode/paragraph/ADV partから状態を復元。巻戻しで発見前へ戻ったら局所色も戻す。将来到達済みフラグのみで判定しない。',
  '完了アンカー以降のロード・スキップは完成状態。発見・拡張ページ途中のロードは現在の位相に対応する状態を04室で検証。',
  'matchは照合用文字列。ADVページ内の文字表示イベントがあるとは仮定しない。同じページ内の広がりは表示中の時間遷移として実装する。',
  '本文の小学校回想を一律に彩色しない。現在の透花・現在見ている写真に対する継続規則として適用。'
 ]}
changes=[]
for node,n in before['nodes'].items():
    nn=after['nodes'][node];assert len(n['lines'])==len(nn['lines'])
    assert {k:v for k,v in n.items() if k!='lines'}=={k:v for k,v in nn.items() if k!='lines'}
    for i,(a,b) in enumerate(zip(n['lines'],nn['lines']),1):
        if a!=b:changes.append(dict(node=node,paragraph_1based=i,before=a,after=b))
assert {(c['node'],c['paragraph_1based']) for c in changes}=={('C05S06',23),('C07S04',39),('C07S04',44)}
for k,i in [('C05S06',22),('C07S04',39)]:assert after['nodes'][k]['lines'][i-1].startswith(before['nodes'][k]['lines'][i-1][:30])
assert sum(len(n['lines']) for n in after['nodes'].values())==2659
live=K.parents[3];protected=read(O/'live_before.json')
assert all(sha(live/p)==h for p,h in protected.items()),'Live files changed'
contract['scenario_sha256']=sha(K/'制作/scenario.json')
contract['script_sha256']={p.name:sha(p) for p in [G/'story_ch05.rpy',G/'story_ch07.rpy',G/'adv_passages.rpy']}
for name,data in [('anchors.json',contract),('text_delta.json',changes)]:
    (O/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
diff=''.join(''.join(difflib.unified_diff([c['before']+'\n'],[c['after']+'\n'],fromfile=c['node']+':'+str(c['paragraph_1based'])+'/before',tofile=c['node']+':'+str(c['paragraph_1based'])+'/after')) for c in changes)
(O/'本文差分.diff').write_text(diff,encoding='utf-8')
result={'status':'PASS','changed_paragraphs':3,'paragraph_count':2659,'anchors':sum(isinstance(v,dict) and 'node' in v for group in ['hands','hair'] for v in contract[group].values()),'live_unchanged':len(protected),'scenario_sha256':contract['scenario_sha256']}
(O/'検証.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
files=list((K/'本文').glob('*.md'))+list(G.glob('*.rpy'))+[K/'制作/scenario.json',K/'制作/段落対応.json',K/'制作/画像と演出/Muse_本文キュー.tsv']
(O/'generated_sha256.json').write_text(json.dumps({str(p.relative_to(K)).replace('\\','/'):sha(p) for p in files},ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=False))
