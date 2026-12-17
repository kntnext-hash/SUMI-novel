"""Mux and verify the 30-second film. Inputs are local production assets."""
from pathlib import Path
import os, subprocess as sp,json,sys,hashlib,wave,re,shutil
import numpy as np
import imageio_ffmpeg
A=Path(__file__).resolve().parent
G=Path(os.environ.get('HARU_GAME',A.parent/'rc5/game')).resolve()
S=Path(os.environ.get('BELL_AUDIO',A.parent/'bell_score')).resolve()
O=Path(os.environ.get('BELL_OUT',A.parents[1]/'builds/spring-pv-30s-bells')).resolve()
O.mkdir(exist_ok=True,parents=True)
ff=imageio_ffmpeg.get_ffmpeg_exe()
probe=os.environ.get('FFPROBE') or next((A.parents[1]/'SUMI-novel').glob('rooms/08_*/project/node_modules/@remotion/compositor-*/ffprobe.exe'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def run(*args):
 x=sp.run([str(a) for a in args],capture_output=True,creationflags=0x08000000 if os.name=='nt' else 0)
 if x.returncode:raise RuntimeError(x.stderr.decode('utf8','replace')[-1300:])
 return x
def ffm(*args):return run(ff,'-hide_banner','-v','error','-xerror','-y',*args)
def info(f):return json.loads(run(probe,'-v','error','-show_streams','-show_format','-of','json',f).stdout)
def table():
 script=(A/'film.cjs').read_text('utf8')
 assets={'ui/kurokagi_games.png','fonts/NotoSerifJP-Regular.otf'}
 assets.update('images/'+n+'.webp' for n in re.findall(r"'((?:CG|BG)_[a-z_]+__\w+)'",script))
 sources={n:sha(G/n) for n in sorted(assets)}
 assert sources['ui/kurokagi_games.png']=='b600b44a2c80767280f8b5b952a3e6c7409c31cbe9b6e9f379171bb3ca58e0cc'
 quotes=[]
 for chapter,quote in [('01','「また会ったね」'),('01','空が青かった。'),('03','「私、今朝、名乗ってない」'),('03','「知ってる。声でわかった」'),('10','わたしは、この子が好きだ。')]:
  p=G/('story_ch'+chapter+'.rpy')
  lines=p.read_text('utf-8-sig').splitlines()
  row=next(i+1 for i,v in enumerate(lines) if quote in v)
  quotes.append([p.name,row,quote])
 return dict(sources=sources,extracts=quotes,copy='誰の顔も、見えない。')
def build():
 audit=table()
 sound=S/'mix.wav';assert sha(sound)==json.loads((S/'qa.json').read_text())['sha256']['mix.wav']
 src=A/'picture.mp4'
 v=info(src)['streams'][0]
 assert int(v['nb_frames'])==900,(v['nb_frames'])
 name='顔のない春_PV30_鈴と声.mp4'
 out=O/name
 master=A/'mux-review.mp4'
 ffm('-i',src,'-i',sound,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-ar','48000','-ac','2','-b:a','320k','-map_metadata','-1','-metadata','title=顔のない春　――きみの色が見えるまで。｜鈴と声','-metadata','artist=KURO KAGI games.','-metadata','comment=本編原画と独自の合成音響を用いたプロモーション映像。制作に生成AIを使用しています。','-movflags','+faststart','-t','30',master)
 j=info(master);v,a=j['streams']
 assert v['codec_name']=='h264' and v['width']==1920 and v['height']==1080 and v['pix_fmt']=='yuv420p'
 assert v['avg_frame_rate']=='30/1' and int(v['nb_frames'])==900 and v['color_space']=='bt709'
 assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2
 assert all(float(st['start_time'])==0 and abs(float(st['duration'])-30)<.001 for st in (v,a)),(v,a)
 data=master.read_bytes()
 assert data.find(b'moov')<data.find(b'mdat')
 del data
 samples=np.frombuffer(ffm('-i',master,'-vn','-ac','2','-ar','48000','-f','f32le','-').stdout,'<f4').reshape(-1,2)
 assert 1440000<=len(samples)<1441024
 samples=samples[:1440000]
 with wave.open(str(sound),'rb') as f:
  ref=np.frombuffer(f.readframes(1440000),'<i2').reshape(-1,2)/32768
 def rms(x):return round(float(20*np.log10(max(1.e-10,float(np.mean(x*x))**.5))),2)
 corr=float(np.corrcoef(ref.ravel(),samples.ravel())[0,1])
 silence=rms(samples[round(19.64*48000):round(19.96*48000)])
 assert corr>.98 and np.max(np.abs(samples))<1 and silence< -65
 loud=run(ff,'-hide_banner','-nostats','-i',master,'-vn','-af','ebur128=peak=true','-f','null','-').stderr.decode(errors='replace').split('Summary:')[-1]
 lu,pk=[float(re.search(k+r':\s+([-+.\d]+)',loud).group(1)) for k in ['I','Peak']]
 assert pk<=-1.0,pk
 listen=ffm('-i',master,'-vn','-ac','1','-ar','24000','-t','30','-f','s16le','-').stdout
 with wave.open(str(A/'final_listen.wav'),'wb') as wf:
  wf.setparams((1,2,24000,0,'NONE',''));wf.writeframes(listen)
 # Decode every video frame for cut, duplicate and exposure checks. The quiet rests are intentional.
 raw=ffm('-i',master,'-an','-vf','scale=192:108:flags=area,format=gray','-f','rawvideo','-').stdout
 grey=np.frombuffer(raw,'uint8').reshape(900,108,192).astype('float32')
 delta=np.mean(abs(np.diff(grey,axis=0)),axis=(1,2))
 mean=grey.mean((1,2));std=grey.std((1,2))
 dim=np.where(mean<22)[0].tolist(); white=np.where(mean>248)[0].tolist()
 assert not any(57<i<583 or 615<i<720 or 769<i<880 for i in dim)
 assert not any(95<i<720 or 780<i<880 for i in white),white
 assert np.max(mean[595:598])<21,mean[595:600]
 frames=[7,21,47,82,92,128,175,228,298,338,375,465,506,529,552,575,597,641,687,742,783,863,894,899]
 grab=lambda fs:'select='+'+'.join('eq(n\\,'+str(n)+')' for n in fs)
 ffm('-i',master,'-an','-vf',grab(frames)+',scale=448:252:flags=lanczos,tile=3x8:margin=2:padding=2:color=black','-frames:v','1','-q:v','2',A/'overview.jpg')
 for f,n in [(129,'フック'),(836,'タイトル'),(47,'制作ロゴ')]:
  ffm('-i',master,'-an','-vf',grab([f]),'-frames:v','1','-q:v','1',A/(n+'.jpg'))
 ffm('-i',master,'-an','-vf',grab([44,131,300,467,684,822])+',scale=640:360:flags=lanczos,tile=2x3:padding=3:color=black','-frames:v','1','-q:v','2',A/'preview.jpg')
 audit.update(file=name,sha256=sha(master),bytes=master.stat().st_size,video={'size':[1920,1080],'codec':'h264','frames':900,'fps':30,'pixel_format':v['pix_fmt'],'color':v['color_space'],'seconds':float(v['duration']),'fast_start':True,'all_frames_decoded':True,'duplicate_frame_indices':(np.where(delta==0)[0]+1).tolist(),'white_fade_frames':white,'black_fade_frames':dim},audio={'format':'AAC stereo','rate':48000,'seconds':float(a['duration']),'stereo_pcm_match_correlation':round(corr,5),'pause_dBFS':silence,'loudness_LUFS':lu,'peak_dBTP':pk,'mix_sha256':sha(sound)})
 print(name,master.stat().st_size,sha(master),audit['audio'],dim,white,audit['video']['duplicate_frame_indices'][:30],flush=True)
 assert not out.exists() or sha(out)==sha(master)
 if not out.exists():shutil.copy2(master,out)
 assert sha(out)==sha(master)
 for n in ('フック.jpg','タイトル.jpg','preview.jpg'):shutil.copy2(A/n,O/n)
 (O/'QA.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':build()
