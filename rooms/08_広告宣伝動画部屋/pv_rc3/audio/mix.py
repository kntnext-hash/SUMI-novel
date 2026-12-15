"""Mix the RC3 PV only from verified retail candidate material.
Run python mix.py [path_to_RC3_game] using numpy and imageio_ffmpeg.
No source audio files are changed.
"""
from pathlib import Path
import hashlib, json, re, subprocess, sys, wave, tempfile
OUT=Path(__file__).resolve().parent
ROOM=OUT.parents[1]
WORK=ROOM.parents[2]
sys.path.insert(0,str(ROOM/'python_lib'))
import imageio_ffmpeg
import numpy as np
FF=imageio_ffmpeg.get_ffmpeg_exe()
game=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else WORK/'builds/spring-1.0-rc3/kaononaiharu-1.0-rc3/game'
manifest=game.parent/'build_manifest.json'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(manifest)=='e1463de83c55b719ee1e6adc46cbd9c816e318670eedce5d2efaecf2909ce056'
files=json.loads(manifest.read_text(encoding='utf8'))['game_sources']
SR=48000
N=SR*45
main=np.zeros((N,2))
sfx=np.zeros_like(main)
timeline=[]
sources={}
cache={}
def wav(name):
    if name in cache:return cache[name]
    rel='audio/'+name+'.wav'
    p=game/rel
    assert sha(p)==files[rel]
    sources[rel]=files[rel]
    raw=subprocess.check_output([FF,'-v','error','-i',str(p),'-ar',str(SR),'-ac','2','-f','f32le','pipe:1'])
    x=np.frombuffer(raw,dtype='<f4').reshape(-1,2).astype(float)
    cache[name]=x
    return x

def clip(bus, name, position, start, duration, level, fadein, fadeout, pan=0., reverse=False):
    src=wav(name)
    off=round(position*SR); i=round(start*SR); j=i+round(duration*SR)
    block=src[i:j].copy()
    assert 0<=off and off+len(block)<=N and abs(len(block)-(j-i))<5,(name,i,j,len(block))
    if reverse:block=block[::-1].copy()
    t=np.arange(len(block))/SR
    if isinstance(level,list):level_array=np.interp(t,*np.array(level).T)
    else:level_array=np.full(len(t),level)
    if isinstance(pan,list):movement=np.interp(t,*np.array(pan).T)
    else:movement=np.full(len(t),pan)
    angle=(movement+1)*np.pi/4
    block*=np.column_stack([np.cos(angle),np.sin(angle)])*np.sqrt(2)
    env=np.sin(np.minimum(1,t/max(fadein,.0001))*np.pi/2)**2
    env*=np.sin(np.minimum(1,(t[-1]-t)/max(fadeout,.0001))*np.pi/2)**2
    block*=(env*10**(level_array/20))[:,None]
    bus[off:off+len(block)]+=block
    timeline.append(dict(source=name,at=position,trim=start,length=duration,level_db=level,fadein=fadein,fadeout=fadeout,stereo_pan=pan,reversed=reverse))

# D major / B minor. Leave space after the opening notes.
clip(main,'score_paper',0.22,0,9.57,[(0,-1),(3.7,-2),(5.5,-3.0),(8.4,-4)],.055,.98)
# A reversed fragment of the same glass instrument leads into the first patch of sky.
clip(main,'score_blue',9.02,19.00,.98,-9,.88,.065,reverse=True)
# Six 3/4 bars, beginning on bar 9 at the blue-sky reveal, with just the
# attack of the resolution on bar 15 under the dissolve to the new texture.
clip(main,'score_blue',9.935,18.880,15.54,[(0,-2),(2.6,-.7),(6,-1.8),(10,-1.35),(13,.2)],.066,.94)
# The last eight bars have their own full cadence and a spacious held bass.
clip(main,'score_answer',24.86,39.86,20.14,[(0,-1.3),(2.4,-.9),(3.1,.25),(6.3,1.3),(9.6,1.7),(12,.45),(13.5,-.15),(15,.8),(17,.4),(20,-1)],.15,1.19)

clip(sfx,'park_wind_loop',0,0,6,-4,.25,1.58,-.1)
clip(sfx,'bicycle_bell_single',.16,0,1.4,-7,.02,.45,-.25)
clip(sfx,'bicycle_pass_full',.69,2.47,3.8,-7,.64,1.18,[(0,-.75),(1.3,-.4),(2.3,.5),(3.8,.87)])
clip(sfx,'park_wind_loop',9.54,1.3,4.55,-7,.87,1.32,.31)
clip(sfx,'rain_loop',18.16,0,3.85,-10,.86,.69,.02)
clip(sfx,'firework_single_5',27.10,0,1.394,1.25,.001,.52,.13)
clip(sfx,'park_wind_loop',31.31,0,6,-7,.87,1.2,.26)
clip(sfx,'camera_shutter',32.18,0,.879,-4,.03,.29,-.13)
clip(sfx,'park_wind_loop',37.6,0,6,-8,1.7,2.02,-.09)

def db(x):
    return round(float(20*np.log10(max(1e-9,x))),2)
def write(path,x):
    with wave.open(str(path),'wb') as w:
        w.setparams((2,2,SR,0,'NONE','NONE'))
        w.writeframes(np.round(np.clip(x,-1,1)*32767).astype('<i2').tobytes())
def meter(path):
    proc=subprocess.run([FF,'-hide_banner','-nostats','-i',str(path),'-af','loudnorm=I=-16:LRA=9:TP=-1.8:print_format=json','-f','null','-'],capture_output=True,check=True)
    out=json.loads(re.search(r'\{[^{}]+\}',proc.stderr.decode('utf8'))[0])
    return {k:float(v) for k,v in out.items() if k.startswith('input_')}

mix=main+sfx
gain=1.
with tempfile.TemporaryDirectory(dir=OUT) as tmpdir:
    p=Path(tmpdir)/'pass.wav'
    write(p,mix)
    raw=meter(p)
    gain=10**((-16-raw['input_i'])/20)
    # Transparent soft knee, only on the strongest peaks; no hard clipping.
    def master(x):
        x=x*gain
        k=.66
        limit=.798
        delta=np.maximum(0,np.abs(x)-k)
        return np.sign(x)*(np.minimum(np.abs(x),k)+(limit-k)*np.tanh(delta/(limit-k)))
    write(p,master(mix))
    gain*=10**((-16-meter(p)['input_i'])/20)
y=master(mix)
path=OUT/'mix.wav'
write(path,y)
metric=meter(path)
assert metric['input_tp'] < -1.45 and -17<metric['input_i']< -15,metric
with wave.open(str(path),'rb') as w:
    assert w.getframerate()==SR and w.getnchannels()==2 and w.getsampwidth()==2 and w.getnframes()==N
    data=np.frombuffer(w.readframes(N),'<i2').reshape(-1,2)/32768.
rms=lambda x:db(np.sqrt(np.mean(x**2)))
cuts=[0,5,10,16,22,27,32,37.5,45]
stats=dict(source_manifest=sha(manifest),sources=sources,timeline=timeline,output_sha256=sha(path),frames=N,rate=SR,channels=2,seconds=45,raw=raw,master=metric,gain_db=db(gain),peak_dbfs=db(abs(data).max()),rms_stereo_dbfs=rms(data),rms_folded_dbfs=rms(data.mean(axis=1)),lr_correlation=round(float(np.corrcoef(data.T)[0,1]),4),soft_knee_samples_percent=round(100*float(np.mean(abs(mix*gain)>.66)),5),segments=[])
for a,b in zip(cuts,cuts[1:]):
    part=slice(round(a*SR),round(b*SR))
    stats['segments'].append(dict(start=a,end=b,mix_dbfs=rms(data[part]),music_dbfs=rms(main[part]*gain),fx_dbfs=rms(sfx[part]*gain)))
print(json.dumps({k:v for k,v in stats.items() if k not in ('sources','timeline')},indent=2))
(OUT/'mix.json').write_text(json.dumps(stats,indent=2,ensure_ascii=False)+'\n','utf8')
