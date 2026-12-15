"""Mux the 45s film and audit the actual encoded deliverable."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
root = Path(__file__).resolve().parent
project = root.parent/'project'
qa = root/'qa'
sys.path.insert(0,str(root.parent/'python_lib'))
from PIL import Image, ImageDraw
import imageio_ffmpeg
ff = imageio_ffmpeg.get_ffmpeg_exe()
probe = next((project/'node_modules/@remotion').glob('compositor-*/ffprobe.exe'))
def run(*args):
    res = subprocess.run([str(i) for i in args],capture_output=True)
    if res.returncode:
        raise RuntimeError(res.stderr.decode('utf8','replace')[-1800:])
    return res
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
for name,entry in json.loads((root/'sources.json').read_text(encoding='utf8')).items():
    path = project/'public'/('' if name.endswith('.otf') else 'rc3')/name
    assert sha(path)==entry['sha256'],name
mix = root/'audio/mix.wav'
assert sha(mix)==sha(project/'public/rc3/mix.wav')
film = root/'顔のない春_PV_45s.mp4'
run(ff,'-loglevel','error','-y','-i',qa/'visual.mp4','-i',mix,'-map','0:v:0','-map','1:a:0',
    '-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',film)
streams = json.loads(run(probe,'-loglevel','error','-show_entries',
    'stream=codec_type,codec_name,width,height,avg_frame_rate,pix_fmt,color_space,duration,nb_frames,sample_rate,channels,start_time',
    '-of','json',film).stdout)['streams']
video,audio=streams
assert [video[k] for k in ('codec_name','width','height','pix_fmt','avg_frame_rate','nb_frames')]==['h264',1920,1080,'yuv420p','30/1','1350']
assert [audio[k] for k in ('codec_name','channels','sample_rate')]==['aac',2,'48000']
assert all(float(s['start_time'])==0 and abs(float(s['duration'])-45)<0.001 for s in streams)
assert film.read_bytes()[:2048].find(b'moov')>=0
# Decode the whole MP4 with hard error handling, measure post-AAC loudness and create a listening copy.
decode = run(ff,'-hide_banner','-xerror','-y','-i',film,
    '-map','0:v:0','-map','0:a:0','-vf','blackdetect=d=0.12:pic_th=0.97,freezedetect=n=-55dB:d=0.7',
    '-af','loudnorm=I=-16:TP=-1:LRA=11:print_format=json','-f','null','-',
    '-map','0:a:0','-ac','1','-ar','16000','-c:a','pcm_s16le',qa/'listen.wav')
log=decode.stderr.decode('utf8','replace')
(qa/'decode.log').write_text(log,encoding='utf8')
meters=json.loads(log[log.rindex('{'):log.rindex('}')+1])
anomalies=[s.split('] ')[-1] for s in log.splitlines() if 'freeze_start:' in s or 'black_start:' in s]
result=dict(file=film.name,bytes=film.stat().st_size,sha256=sha(film),streams=streams,
    full_decode=True,faststart=True,black_120ms_or_freeze_700ms=anomalies,
    aac_lufs=float(meters['input_i']),aac_dbtp=float(meters['input_tp']),aac_lra=float(meters['input_lra']))
print(json.dumps(result,ensure_ascii=False),flush=True)
assert result['aac_dbtp'] < -1.0
(root/'qa.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
# Contact proof from the muxed file, including both sides of the colour changes.
frames=[22,99,208,261,313,395,470,524,600,665,780,824,920,986,1078,1149,1230,1338]
sheet=Image.new('RGB',(3*480,6*270))
draw=ImageDraw.Draw(sheet)
chain="select='" + '+'.join('eq(n,'+str(f)+')' for f in frames) + "',scale=480:270:flags=lanczos"
raw=run(ff,'-loglevel','error','-i',film,'-vf',chain,'-fps_mode','passthrough','-an','-f','rawvideo','-pix_fmt','rgb24','-').stdout
block=480*270*3
assert len(raw)==len(frames)*block
for i,f in enumerate(frames):
    x,y=(i%3)*480,(i//3)*270
    sheet.paste(Image.frombytes('RGB',(480,270),raw[block*i:block*(i+1)]),(x,y))
    draw.text((x+7,y+5),f'{f/30:.2f}s',fill='white',stroke_width=2,stroke_fill='#12171a')
sheet.save(qa/'timeline.jpg',quality=94,subsampling=0)
run(ff,'-loglevel','error','-y','-ss','43.5','-i',film,'-frames:v','1',root/'cover.png')
