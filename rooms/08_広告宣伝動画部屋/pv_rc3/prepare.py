"""Collect only the selected RC3 layers. Keep original game and v3 cut untouched."""
from pathlib import Path
import sys, subprocess, json, hashlib, shutil
HERE = Path(__file__).resolve().parent
AD = HERE.parent
sys.path.insert(0, str(AD/'python_lib'))
import imageio_ffmpeg
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
game = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else AD.parents[2]/'release_work/rc3/game'
public = AD/'project/public'
out = public/'rc3'
out.mkdir(exist_ok=True)
(HERE/'qa').mkdir(exist_ok=True)
log = {}
def sha(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()
manifest = game.parent/'build_manifest.json'
assert sha(manifest) == 'e1463de83c55b719ee1e6adc46cbd9c816e318670eedce5d2efaecf2909ce056'
rc3 = json.loads(manifest.read_text(encoding='utf8'))['game_sources']
v3 = {a['asset']:a['sha256'] for a in json.loads((AD/'v3/asset_manifest.json').read_text(encoding='utf8'))}
def record(src, dst, category):
    log[dst.name] = dict(source=category+'/'+src.name, input_sha256=sha(src), sha256=sha(dst))
for stem in ['bridge_hello__0','seat_intro__0','wire__0','wire__1A','river_view__1B','rabbit__1A','bird_candy__1C']:
    path = game/'images'/('CG_'+stem+'.webp')
    assert rc3[path.relative_to(game).as_posix()] == sha(path)
    dst = out/(stem+'.webp')
    shutil.copyfile(path, dst)
    record(path, dst, 'game/images')
for stem, key in [('hands__before','hands0'),('hands__seed','hands1'),('hands__final','hands2'),
                  ('hair_wind_base2','hair0'),('hair_wind_seed','hair1'),('hair_wind_final','hair2')]:
    path, = (game/'images/growth').glob('*_CG_'+stem+'.webp')
    assert rc3[path.relative_to(game).as_posix()] == sha(path)
    dst = out/(key+'.webp')
    shutil.copyfile(path, dst)
    record(path,dst,'game/images/growth')
for clip in ['bridge_ink','umbrella','train','bridge']:
    path = public/'v3'/(clip+'.mp4')
    assert sha(path) == v3[path.name]
    dst = out/path.name
    subprocess.run([ffmpeg,'-loglevel','error','-y','-i',str(path),'-map','0:v:0','-an','-c:v','libx264',
                    '-preset','veryfast','-crf','13','-g','24','-pix_fmt','yuv420p','-movflags','+faststart',str(dst)],check=True)
    record(path,dst,'project/public/v3')
assert sha(HERE/'audio/mix.wav') == json.loads((HERE/'audio/mix.json').read_text(encoding='utf8'))['output_sha256']
shutil.copyfile(HERE/'audio/mix.wav',out/'mix.wav')
record(HERE/'audio/mix.wav',out/'mix.wav','pv_rc3/audio')
record(public/'NotoSerifJP-Regular.otf',public/'NotoSerifJP-Regular.otf','project/public')
(HERE/'sources.json').write_text(json.dumps(log,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
