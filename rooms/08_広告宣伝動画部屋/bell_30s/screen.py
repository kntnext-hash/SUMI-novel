from master import *
q=json.loads((O/'QA.json').read_text('utf8'))
src=O/q['file']
assert sha(src)==q['sha256']
tmp=A/'screen-test.mp4'
ffm('-i',src,'-map','0:v:0','-map','0:a:0','-c:a','copy','-vf','scale=1280:720:flags=lanczos','-c:v','libx264','-preset','veryfast','-crf','18','-maxrate','4300k','-bufsize','4800k','-threads','4','-pix_fmt','yuv420p','-g','60','-movflags','+faststart',tmp)
streams=info(tmp)['streams']
assert len(streams)==2 and int(streams[0]['nb_frames'])==900 and streams[0]['width']==1280 and streams[0]['height']==720
assert all(float(st['start_time'])==0 and abs(float(st['duration'])-30)<.001 for st in streams)
ffm('-i',tmp,'-f','null','-')
sound=lambda f:hashlib.sha256(ffm('-i',f,'-vn','-c','copy','-f','adts','-').stdout).hexdigest()
assert sound(tmp)==sound(src)
file='顔のない春_PV30_試聴用.mp4'
assert not (O/file).exists() or sha(O/file)==sha(tmp)
shutil.copy2(tmp,O/file)
q['preview']=dict(file=file,sha256=sha(tmp),bytes=tmp.stat().st_size,size=[1280,720],frames=900,all_frames_decoded=True,same_aac_packets=True)
(O/'QA.json').write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding='utf8')
print(q['preview'])
