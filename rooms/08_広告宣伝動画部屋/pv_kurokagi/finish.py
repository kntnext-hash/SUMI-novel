"""Replace only the final closed GOP. Verify all original AAC packets and picture up to frame 1127."""
from pathlib import Path
import hashlib, json, subprocess, sys, shutil
here = Path(__file__).resolve().parent
ad = here.parent
project = ad/'project'
qa = here/'qa'
original = ad/'pv_rc3'
source = original/'顔のない春_PV_45s.mp4'
logo = project/'public/kuro_kagi_games.png'
sys.path.insert(0,str(ad/'python_lib'))
import imageio_ffmpeg
ff = imageio_ffmpeg.get_ffmpeg_exe()
probe = next((project/'node_modules/@remotion').glob('compositor-*/ffprobe.exe'))
sha = lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
base_check = json.loads((original/'qa.json').read_text(encoding='utf8'))
assert sha(source) == base_check['sha256'] == 'da6687406060de340ccc24bb545bccf023e4e4dc8fee93c39e1a1959bcf6d831'
assert sha(logo) == 'b600b44a2c80767280f8b5b952a3e6c7409c31cbe9b6e9f379171bb3ca58e0cc'
def run(*args):
    r = subprocess.run([str(p) for p in args],capture_output=True,cwd=qa)
    if r.returncode:
        raise RuntimeError(r.stderr.decode('utf8','replace')[-1800:])
    return r
def packet_check(path):
    x=json.loads(run(probe,'-v','error','-show_entries',
        'packet=stream_index,pts_time,dts_time,flags,data_hash:stream=extradata_hash,codec_name,codec_type,time_base,width,height,duration,nb_frames,avg_frame_rate,channels,sample_rate,start_time,color_space,pix_fmt',
        '-show_data_hash','sha256','-of','json',path).stdout)
    return (x['streams'],[p for p in x['packets'] if p['stream_index']==0],[p for p in x['packets'] if p['stream_index']==1])
base, story, soundtrack = packet_check(source)
tail, last, _ = packet_check(qa/'tail.mp4')
assert len(last)==222 and 'K' in story[1128]['flags'] and 'K' in last[0]['flags']
assert base[0]['extradata_hash']==tail[0]['extradata_hash'] and base[0]['time_base']==tail[0]['time_base']
film = here/'顔のない春_PV_45s_KURO_KAGI.mp4'
run(ff,'-v','error','-y','-i',source,'-map','0:v:0','-frames:v','1128','-c:v','copy','prefix.mp4')
(qa/'concat.txt').write_text("file 'prefix.mp4'\nduration 37.600000\nfile 'tail.mp4'\n",encoding='utf8')
run(ff,'-v','error','-y','-f','concat','-auto_convert','0','-i','concat.txt','-i',source,
    '-map','0:v:0','-map','1:a:0','-c','copy','-movflags','+faststart',film)
streams,video,audio = packet_check(film)
assert len(video)==1350 and len(audio)==2111 and video[:1128]==story[:1128] and audio==soundtrack
assert [p['data_hash'] for p in video[1128:]]==[p['data_hash'] for p in last]
assert all(abs(float(p['pts_time'])-i/30)<0.000001 for i,p in enumerate(sorted(video,key=lambda p:float(p['pts_time']))))
assert all(float(s['start_time'])==0 and float(s['duration'])==45 for s in streams)
assert b'moov' in film.read_bytes()[:2048]
print('Original picture prefix (1128 packets), new tail (222 packets), full AAC (2111 packets) and all timestamps verified.',flush=True)
run(ff,'-v','error','-y','-ss','43.5','-i',film,'-frames:v','1',here/'cover.png')
run(ff,'-v','error','-y','-ss','37.4','-i',film,'-vf','fps=2,scale=360:202,tile=3x5','-frames:v','1','-q:v','2','end.jpg')
check = run(ff,'-v','info','-xerror','-i',film,'-map','0:v:0','-map','0:a:0',
    '-vf','blackdetect=d=0.12:pic_th=0.97,freezedetect=n=-55dB:d=0.7',
    '-af','loudnorm=I=-16:TP=-1:LRA=11:print_format=json','-f','null','-')
log=check.stderr.decode('utf8','replace')
(qa/'decode.log').write_text(log,encoding='utf8')
level=json.loads(log[log.rindex('{'):log.rindex('}')+1])
anomalies=[s.split('] ')[-1] for s in log.splitlines() if 'freeze_start:' in s or 'black_start:' in s]
assert not anomalies and float(level['input_tp']) < -1
credits = (original/'credits.txt').read_text(encoding='utf8').replace('制作　SUMI','制作　KURO KAGI games.')
assert '制作　KURO KAGI games.' in credits
(here/'credits.txt').write_text(credits,encoding='utf8')
result=dict(file=film.name,bytes=film.stat().st_size,sha256=sha(film),streams=streams,
    source_sha256=sha(source),logo_sha256=sha(logo),original_picture_packets=1128,
    identical_timed_audio_packets=len(audio),new_picture_packets=222,full_decode=True,
    faststart=True,black_120ms_or_freeze_700ms=anomalies,
    aac_lufs=float(level['input_i']),aac_dbtp=float(level['input_tp']),aac_lra=float(level['input_lra']))
(here/'qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
dist=ad.parents[2]/'builds/spring-pv-45s-kurokagi'
dist.mkdir(exist_ok=True)
for name in (film.name,'cover.png','credits.txt','qa.json'):
    shutil.copyfile(here/name,dist/name)
    assert sha(here/name)==sha(dist/name)
print(dist,sha(film),flush=True)
