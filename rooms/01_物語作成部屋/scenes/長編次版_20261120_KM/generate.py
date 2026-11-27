"""Generate a review manuscript and Ren'Py edition without touching live files.

Unchanged text retains its existing ADV pages. All control/scene instructions
are retained. Physical-line consumers are remapped by original paragraph IDs.
"""
from pathlib import Path
import ast, csv, difflib, hashlib, io, json, re, shutil
import rewrite

ROOT, BASE = rewrite.ROOT, rewrite.BASE
SOURCE = rewrite.SOURCE
GAME=ROOT/'generated/game'
def write(p,t):
    p.parent.mkdir(parents=True,exist_ok=True);p.write_text(t,encoding='utf-8')
def quote(t): return json.dumps(t,ensure_ascii=False)

def pages(t):
    # Do not split inside Japanese quotation marks. Keep every character.
    bits=[];start=0;depth=0
    for i,c in enumerate(t):
        if c in '「『':depth+=1
        elif c in '」』':depth-=1
        if depth==0 and (c=='。' or c=='」' and (i+1==len(t) or t[i+1] in '「『')):
            bits.append(t[start:i+1]);start=i+1
    if start<len(t):bits.append(t[start:])
    out=[];buf=''
    for bit in bits:
        if buf and len(buf)+len(bit)>145:out.append(buf);buf=''
        buf+=bit
    if buf:out.append(buf)
    assert ''.join(out)==t and all(out)
    return out

def main():
    rewrite.write_outputs()
    original=rewrite.old; revised=rewrite.new; records=rewrite.records
    GAME.mkdir(parents=True,exist_ok=True)
    for p in (BASE/'game').glob('*.rpy'):shutil.copy2(p,GAME/p.name)
    adv_old=(BASE/'game/adv_passages.rpy').read_text(encoding='utf-8')
    adv_defs={};label=None
    for l in adv_old.splitlines():
        if l.startswith('label '):label=l[6:-1];adv_defs[label]=[]
        elif l.startswith('    "'):adv_defs[label].append(ast.literal_eval(l.strip()))
    line_maps={}; paragraph_map={}; generated_adv={}; adv_calls={}; node_files={}
    for p in sorted((BASE/'game').glob('story_*.rpy')):
        oldlines=p.read_text(encoding='utf-8').splitlines();out=[];mapping={}
        def keep(lines,start):
            for offset,l in enumerate(lines):mapping[start+offset+1]=len(out)+1;out.append(l)
        def emit(k,j,r,old_statement=None,old_number=None):
            t=r['text']; use_old=False
            if old_statement:
                if old_statement.startswith('    call '):
                    lab=old_statement.split()[1];old_t=''.join(adv_defs[lab])
                else:old_t=ast.literal_eval(old_statement.strip())
                use_old=(old_t==t)
            if use_old:stmt=old_statement
            elif len(t)>155 or old_statement and old_statement.startswith('    call '):
                lab=old_statement.split()[1] if old_statement and old_statement.startswith('    call ') else f'adv_split_km_{k}_{j}'
                returnlabel=old_statement.split()[-1] if old_statement and old_statement.startswith('    call ') else f'adv_return_km_{k}_{j}'
                stmt=f'    call {lab} from {returnlabel}';generated_adv[lab]=pages(t)
            else:stmt='    '+quote(t)
            pos=len(out)+1
            paragraph_map[(k,j)]={'file':p.name,'line':pos,'old_line':r['old'],'text':t}
            if old_number is not None:mapping[old_number]=pos
            if stmt.startswith('    call '):
                lab=stmt.split()[1];adv_calls[lab]=(p.name,pos)
                if lab not in generated_adv:generated_adv[lab]=adv_defs[lab]
            out.append(stmt)
        starts=[i for i,l in enumerate(oldlines) if l.startswith('label node_')]
        keep(oldlines[:starts[0]],0)
        for b,start in enumerate(starts):
            end=starts[b+1] if b+1<len(starts) else len(oldlines)
            k=oldlines[start][11:-1];node_files[k]=p.name
            slots=[i for i in range(start,end) if oldlines[i].startswith('    "') or oldlines[i].startswith('    call adv_split_')]
            slots=slots[:len(original['nodes'][k]['lines'])]
            assert len(slots)==len(original['nodes'][k]['lines']),(k,len(slots))
            byold={r['old']:(j,r) for j,r in enumerate(records[k],1) if r['old'] is not None}
            before={};after={}
            for j,r in enumerate(records[k],1):
                if r['old'] is None:(before if r['where']=='before' else after).setdefault(r['anchor'],[]).append((j,r))
            cursor=start
            for i,slot in enumerate(slots,1):
                if i==1:keep(oldlines[cursor:slot],cursor)
                for j,r in before.get(i,[]):emit(k,j,r)
                if i!=1:keep(oldlines[cursor:slot],cursor)
                if i in byold:
                    j,r=byold[i];emit(k,j,r,oldlines[slot],slot+1)
                for j,r in after.get(i,[]):emit(k,j,r)
                cursor=slot+1
            keep(oldlines[cursor:end],cursor)
        line_maps[p.name]=mapping
        write(GAME/p.name,'\n'.join(out)+'\n')
    # Build ADV definitions first, then map actual new physical lines.
    adv=['# Generated isolated KM REVIEW edition.',''];rows=[]
    for label,parts in generated_adv.items():
        adv.append('label '+label+':');first=len(adv)+1
        adv.extend('    '+quote(t) for t in parts);adv.extend(['    return',''])
        source,number=adv_calls[label];rows.append((first,source,number,len(parts)))
    adv.extend(['init python:','    import os as adv_os','    adv_passage_locations = {}','    for first, source, original, count in ('])
    adv.extend('        '+repr(row)+',' for row in rows)
    adv.extend(['    ):','        for part in range(count):','            adv_passage_locations[first + part] = (source, original, part, count)','',
                '    def adv_original_location(filename, line):','        name = adv_os.path.basename(filename)',
                "        if name == 'adv_passages.rpy' and line in adv_passage_locations:",
                '            return adv_passage_locations[line]','        return name, line, 0, 1',''])
    write(GAME/'adv_passages.rpy','\n'.join(adv))
    # Remap source line anchors in audio, including ranges and bicycle cues.
    def mp(f,n):return line_maps[f][n]
    p=GAME/'audio_cues.rpy';t=p.read_text(encoding='utf-8')
    t=re.sub(r'(\("(story_[^"]+)", )(\d+)',lambda m:m[1]+str(mp(m[2],int(m[3]))),t)
    for a,b in [(29,mp('story_ch01.rpy',29)),(227,mp('story_ch01.rpy',227))]:
        t=t.replace(f'line == {a}:',f'line == {b}:')
    t=t.replace('original in (34, 229)',f"original in ({mp('story_ch01.rpy',34)}, {mp('story_ch01.rpy',229)})")
    for f,a,b in [('story_ch01.rpy',229,232),('story_end_r.rpy',33,36)]:
        t=t.replace(f'{a} <= original <= {b}',f'{mp(f,a)} <= original <= {mp(f,b)}')
    write(p,t)
    p=GAME/'screens.rpy';t=p.read_text(encoding='utf-8')
    t=t.replace('54 <= portrait_line <= 57',f"{mp('story_ch01.rpy',57)} <= portrait_line <= {mp('story_ch01.rpy',58)} and not any(tag.startswith('cg_') for tag in renpy.get_showing_tags(layer='master'))")
    write(p,t)
    p=GAME/'ending_revisit.rpy';t=p.read_text(encoding='utf-8')
    t=t.replace('第12章の最後の選択に戻ります。','第12章の最後の選択に戻ります。恋人として想いを伝え合う結末へも、ここから読み進められます。')
    t=t.replace('            else:\n                text "[code]　未読"', '            elif code == "D":\n                text "D　恋人として想いを伝える結末　— 未読" color "#777777"\n            else:\n                text "[code]　未読"')
    write(p,t)
    # Exact manuscript per chapter, with non-playable branch links clearly separated.
    textdir=ROOT/'本文';textdir.mkdir(exist_ok=True)
    chapters={}
    for k,n in revised['nodes'].items():
        code=k[1:3] if k.startswith('C') else k[:2]
        chapters.setdefault(code,[]).append((k,n))
    for code,nodes in chapters.items():
        sourcefiles=list((SOURCE/'本文').glob(code+'*.md'))
        assert len(sourcefiles)==1,(code,sourcefiles)
        src=sourcefiles[0];header=src.read_text(encoding='utf-8').splitlines()[0]
        body=[header,'','<!-- KM 次版 REVIEW。ID・分岐案内は制作注記でありゲーム表示しない。 -->','']
        for k,n in nodes:
            body.extend(['### '+n['title'],'',f'<!-- {k} / POV: {n.get("pov","澄")} -->',''])
            for paragraph in n['lines']:body.extend([paragraph,''])
            if n.get('choices'):
                body.extend(['<!-- 選択肢: '+ ' / '.join(c['label']+' → '+c['target'] for c in n['choices'])+' -->',''])
        write(textdir/src.name,'\n'.join(body))
        diff=''.join(difflib.unified_diff(src.read_text(encoding='utf-8').splitlines(True),('\n'.join(body)).splitlines(True),fromfile='baseline/'+src.name,tofile='next/'+src.name))
        write(ROOT/'差分'/ (src.stem+'.diff'),diff)
    # Precise line-level changes, independent of markdown layout changes.
    difftext=[]
    for k,n in revised['nodes'].items():
        difftext.extend(difflib.unified_diff([t+'\n' for t in original['nodes'][k]['lines']],[t+'\n' for t in n['lines']],fromfile=k+'/baseline',tofile=k+'/next'))
    write(ROOT/'差分/本文のみ.diff',''.join(difftext))
    # Cue TSV remaps all 180 original anchors; added art requirements are separate.
    cuepath=SOURCE/'制作/画像と演出/Muse_本文キュー.tsv'
    reader=csv.DictReader(io.StringIO(cuepath.read_text(encoding='utf-8-sig')),delimiter='\t');fields=reader.fieldnames;cue_rows=list(reader)
    for row in cue_rows:
        k=row['ノード'];oi=int(row['本文行_1始まり'])
        ni=rewrite.locate(k,oi)+1;row['本文行_1始まり']=str(ni);row['照合文字列']=revised['nodes'][k]['lines'][ni-1][:40]
        if k=='C06S05_join' and oi==1:
            row.update({'素材ID':'BG_gate_fall','初周表示':'BG_gate_fall__2.png','再読表示':'BG_gate_fall__FULL.png',
                        '演技と切替':'元TSVの喫茶店片付け背景を、本文・既存rpy通りの裏門へ訂正。'})
        if k=='C05S06' and oi==22:
            row['演技と切替']='指の局所色を発見。C05S06:23 part0で透花の手全体へ拡張し、part1で完了。色拡張_20261120/anchors.json参照。'
        if k=='C07S04' and oi==33:
            row['演技と切替']='39 part0で一房に栗色を発見、part1で髪全体へ拡張、40の撮影時に完了。顔・リボンは未解放。色拡張_20261120/anchors.json参照。'
        if k=='C07S04' and oi==44:
            row['演技と切替']='スマホ写真へ切替。獲得した髪全体の栗色を維持し、一房だけへ戻さない。'
    stream=io.StringIO();w=csv.DictWriter(stream,fieldnames=fields,delimiter='\t',lineterminator='\n');w.writeheader();w.writerows(cue_rows)
    write(ROOT/'制作/画像と演出/Muse_本文キュー.tsv',stream.getvalue())
    write(ROOT/'制作/段落対応.json',json.dumps({k+':'+str(i):v for (k,i),v in paragraph_map.items()},ensure_ascii=False,indent=2))
    write(ROOT/'制作/物理行対応.json',json.dumps(line_maps,ensure_ascii=False,indent=2))
    # Read-only reuse of current art/audio for local lint, not a distributable build.
    live=ROOT.parents[3]/'game'
    assert live.is_dir(),live
    write(GAME/'zz_km_review_environment.rpy',
          '# Local REVIEW harness only. Remove this file when integrating.\n'
          'init -999 python:\n    config.searchpath.append('+quote(live.resolve().as_posix())+')\n'
          'init 999 python:\n    config.save_directory = "kaononaiharu-km-review-20261120"\n')
    write(ROOT/'制作/生成集計.json',json.dumps(dict(nodes=len(revised['nodes']),paragraphs=len(paragraph_map),adv_calls=len(rows),cue_rows=len(cue_rows),scripts=len(list(GAME.glob('*.rpy')))),ensure_ascii=False,indent=2))
    windows=[]
    for code,k,first,clear,return_asset in [('K1','C06S03',25,('C06S04',1),'BG_cafe'),('M1','C07S04',11,('C07S04',15),'BG_field')]:
        nk,ni=clear
        windows.append(dict(id=code,status='統括で画像を組込み',node=k,start_line=first,start_text=revised['nodes'][k]['lines'][first-1],
                            clear_node=nk,clear_before_line=ni,clear_text=revised['nodes'][nk]['lines'][ni-1],
                            start_generated=paragraph_map[(k,first)],clear_generated=paragraph_map[(nk,ni)],
                            return_asset=return_asset,first_stage='2',reread_stage='FULL'))
    write(ROOT/'制作/画像と演出/K1_M1_挿入契約.json',json.dumps(windows,ensure_ascii=False,indent=2))
    print('Generated',len(paragraph_map),'paragraphs,',len(rows),'ADV passages,',len(cue_rows),'cues; live source unchanged')

if __name__=='__main__':main()
