"""30 s / 48 kHz • Spring PV. All sound is generated from scratch.
Run in a fresh process for identical deterministic random state.
"""
from instruments import *
import imageio_ffmpeg

bfx=empty()
wood=empty()
score=empty()
keys=empty()
winds=empty()
FX=empty()
metal=empty()
bell=rod()
bfx[:len(bell)]+=bell*.89
bfx[round(24.28*S):round(24.28*S)+len(bell)]+=bell[:,::-1]*.64

def key(at,n,lev=.40,hold=1.2,p=None,tone=.85):
    """Felted, slightly stretched unison set, short hammer & hollow body."""
    f=hz(n)
    t=time(hold+.65)
    if p is None:p=.35*np.clip((n-61)/24,-1,1)
    y=np.zeros(len(t))
    unison=.0016*(390/f)**.45
    for i,w in enumerate([.87,.51,.27,.16,.115,.077,.064,.026,.015,.012,.007],1):
        if i*f>14000:break
        if n<46 and i==1:w*=.68
        det=.00006+.000027*(f/270)**1.6+.00004*(180/f)
        phi=phase()
        arg=f*i*(1+det*(i*i-1))*t
        u=sin(arg+phi)*.48+sin(arg*(1+unison)+phi)*.32+sin(arg*(1-unison*.7)+phi)*.20
        env=np.exp(-t*(.72*(f/413)**.42+.48*(i-1)))
        y+=w*(tone**((i-1)*.70))*env*u
    noise=nrm(band(white(t),500,5400))
    y+=(.087*noise+.21*sin(t*176)+.13*sin(t*80)+.04*sin(t*950))*np.exp(-t*53)
    # Finite damping pressure, escapement impact.
    y*=window(t,.0031 if n>=54 else .0069,.65)
    put(keys,at,y,lev,p)

def stroke(at,n,len_,v=.14,p=0,attack=.55):
    """Subdued string desks. Independent bow speeds, pressure & intonation."""
    f=hz(n)
    t=time(len_+.41)
    for k in range(3):
        pitch=f*(1+jitter(.0034))
        speed=4.45+jitter(.72)
        sway=sin(t*.69+phase())
        arg=pitch*(t+.0025/TAU/speed*sin(speed*t+phase()+.058*sway)+.00019*sway)
        r=phase()
        y=np.zeros(len(t))
        for j,w in enumerate([1,.56,.33,.21,.143,.132,.102,.065,.052,.045,.024,.023,.011],1):
            y+=w*sin(arg*j+r)*(.75+.25*sin(.38*t+phase()))
        y+=.035*nrm(band(white(t),1200,3600,2))
        y*=window(t,attack,.42)*(.89+.11*sin(.51*t+phase()))
        put(score,at+jitter(.014),y,v/1.58,p+jitter(.19))

def rise(end,d,level,f=1250):
    for p in [-.7,.63]:
        t=time(d)
        y=nrm(band(white(t),100,f))
        y*=np.exp((t-d)*4/d)*window(t,d*.38,.047)
        put(FX,end-d,y,level,p)

def impact(at,n,v=1,low=1):
    # Low drum with a detuned skin, wood transient, and a grained air tail.
    t=time(1.53)
    pitch=hz(n)
    theta=pitch*t+.95*(1-np.exp(-t*48))
    y=(sin(theta)*low+.57*sin(2*theta+.11)+.26*sin(2.71*theta)+.23*sin(4.23*theta))
    y*=np.exp(-t*5.6)*window(t,.004,.117)
    y+=nrm(band(white(t),65,460))*.46*np.exp(-t*16)*window(t,.001,.1)
    put(wood,at,y,v,0)
    for pan in [-.52,.5]:
        q=nrm(band(white(t),60,1480,3))*.42*np.exp(-t*5.8)*window(t,.004,.23)
        put(wood,at,q,v*.54,pan)

def wash(at,d,v,f=1000):
    t=time(d)
    for p in [-.8,.8]:
        y=nrm(band(white(t),135,f))
        put(winds,at,y*window(t,d*.21,d*.50),v,p)

def chord(at,tones,span,v,attack=.52):
    for i,n in enumerate(tones):
        level=v*(1.03 if i==0 else (.73 if n>65 else .92))
        stroke(at+.011*i,n,span-.009*i,level,[-.28,.28,-.5,.12,.49,.07][i],attack)

def ripple(at,step,seq,level):
    for i,n in enumerate(seq):
        if n is None:continue
        lev=level*[.97,.72,.84,.72,.98,.75,.87,.72][i%8]*(1+jitter(.078))
        key(at+i*step+jitter(.011),n,lev,step*2.6,-.24+jitter(.14),.77)

def line(notes,bright=.84):
    for at,n,v,d in notes:key(at,n,v,d,.14,bright)
def stars(notes,life=.51):
    for i,(at,n,v) in enumerate(notes):
        clarity(metal,at,n,v,life,[-.35,.34,-.24,.17][i%4],.94)

# Air pushes up behind the studio chimes.
wash(.01,2.71,.008,2650)
chord(.07,[50,57,64],2.00,.028,.56)
rise(2.762,1.16,.048,2250)
# 2.8 — the bridge. A nearly black entrance, then the game's three-note calling card.
impact(2.802,30,.46)
key(2.804,35,.265,2.4,.04,.71)
chord(2.72,[47,54,62],2.57,.059,1.16)
line([(3.16,66,.39,1.06),(3.856,69,.362,.93),(4.616,64,.29,1.69)])
stars([(3.19,78,.034),(3.89,81,.037)],.66)
wash(3.59,2.24,.011,1750)
# 5.6 — a room, two voices. Close lid noise and one answering line.
key(5.602,43,.258,2.05)
key(5.64,50,.173,1.6)
key(5.716,59,.179,2.06)
line([(5.682,62,.286,1.46),(6.97,59,.324,1.19),(7.70,62,.295,1)])
chord(5.41,[43,50,59,66],2.7,.054,.58)
# 8.4 — luminous glass against the first blue.
rise(8.401,1.10,.037,4820)
chord(8.13,[42,50,57,62,66],2.1,.101,.45)
key(8.403,42,.405,1.8,.04)
ripple(8.4,.30,[50,57,62,66,69,62,64,57],.187)
line([(8.410,74,.346,1.06),(9.284,69,.31,.48),(9.643,71,.346,.68),(10.187,66,.313,.65)])
stars([(8.331,81,.085),(8.401,86,.125),(8.51,90,.109),(8.69,93,.079),(9.34,88,.045)],.81)
# 10.8 — finely scattered droplets over a stretched fabric, produced procedurally.
for p in [-.8,.64]:
    t=time(3.46)
    env=window(t,.48,.46)
    y=nrm(band(white(t),995,7700,2))*.012
    y+=nrm(band(white(t),125,2140,2))*.018
    for i in range(568):
        k=round(rng.uniform(0,3.33)*S)
        q=time(.047)
        freq=rng.uniform(1040,3650)
        alpha=10**rng.uniform(-2.72,-1.12)
        power=rng.uniform(153,611)
        r=(sin((freq*q)*(1+1.2*q))+.55*sin(1.98*freq*q)+.78*white(q))
        y[k:k+len(q)]+=alpha*r*np.exp(-q*power)*window(q,.00048,.015)
    put(winds,10.43,env*y,.74,p)
chord(10.54,[40,47,55,62,66],1.48,.069,.46)
key(10.813,40,.29,1.33)
ripple(10.81,.35,[47,55,62,66],.142)
line([(10.822,67,.29,1.08),(11.87,66,.24,.41),(12.219,64,.272,.86),(12.889,62,.31,.68)])
chord(12.03,[47,54,62,66],1.46,.079,.35)
key(12.221,35,.31,1.15)
ripple(12.214,.35,[47,50,54,57],.15)
# 13.6 — tracks form a quiet pulse. Two-stroke action accents live under bowed strings.
rise(13.573,.73,.036,2760)
wash(13.24,3.18,.027,430)
for i in range(4):
    at=13.619+i*.7
    for d,v in [(0,.114),(.147,.061)]:
        t=time(.22)
        r=nrm(band(white(t),180,1900))+.42*sin(445*t)+.75*sin(213*t)
        put(wood,at+d,r*window(t,.0017,.04)*np.exp(-t*21),v,-.24+.14*i)
chord(13.4,[43,50,54,59,62],1.63,.084,.41)
impact(13.60,31,.26)
ripple(13.611,.232,[43,50,59,62,66,71],.164)
line([(13.63,66,.383,.76),(14.295,69,.332,.75),(14.991,71,.377,.69),(15.692,73,.342,.67)])
chord(14.79,[45,52,57,61,64],1.51,.101,.37)
ripple(15.0,.234,[45,52,57,61,64,69],.189)
stars([(14.996,83,.052),(15.69,85,.048)])
rise(16.406,.94,.044,2520)
# 16.4 — hair, touch, hands. The pulse compresses into four cascading harmonies.
for i,(lower,tones,notes,n,m) in enumerate([
    (43,[43,50,59,62,69],[43,50,59,62],74,71),
    (45,[45,52,57,61,69],[45,52,61,64],76,73),
    (47,[47,54,59,62,66],[47,54,62,66],78,74),
    (42,[42,49,58,61,66],[42,49,58,61],81,80)]):
    at=16.4+.8*i
    chord(at-.101,tones,.807,.107+i*.013,.227)
    impact(at,lower-12,.337+.049*i)
    ripple(at,.2,notes,.209+i*.017)
    line([(at+.016,n,.368,.51),(at+.46,m,.309,.33)])
    stroke(at-.101,n,.706,.091,.36,.299)
    stars([(at+.022,n+12,.042)])
rise(19.563,1.10,.053,3700)
# A literal 400 ms of silence. The motif returns an octave lower on a minor inflection.
# 20.0 — dry and intimate; silence on the first few frames lets the question settle.
a=empty()
for name,z,wet,rt in [('keys',keys,.37,2.7),('strings',score,.42,3.25),('wood',wood,.28,1.73),('metal',metal,.43,3.16)]:
    a[:20*S]+=space(z[:20*S],wet,rt)
a+=winds+FX
a[round(19.60*S):]=0
a[:round(19.60*S)]*=fade((19.60-time(19.60))/.051)[:,None]
keys[:]=0;score[:]=0;metal[:]=0;winds[:]=0;FX[:]=0;wood[:]=0
key(20.065,47,.223,1.72,-.20,.65)
key(20.114,54,.16,1.22,-.08,.68)
line([(20.122,66,.29,1.25),(20.881,69,.221,1.12),(21.731,64,.271,1.19)],.71)
chord(20.2,[47,50,54],1.92,.049,1.0)
wash(20.11,3.94,.009,1190)
key(22.019,43,.241,1.64,-.19,.72)
key(22.37,55,.122,1.6)
line([(22.473,62,.212,1.18),(23.253,58,.207,1.02)],.68)
chord(21.71,[43,50,58,64],2.19,.064,.88)
rise(24.40,.79,.021,3850)
# 24.4 — answer the question with the tonic. One last answering high D shimmers away.
chord(24.31,[38,45,54,62,64],2.87,.078,.49)
key(24.413,38,.298,2.76)
ripple(24.413,.353,[45,54,57,62,66,69],.124)
line([(24.441,66,.315,1.17),(25.232,69,.24,1.13),(25.962,64,.213,1.31),(26.848,62,.179,1.06)],.81)
stars([(25.306,81,.047),(26.85,86,.063)],1.01)
wash(24.06,4.04,.009,2200)
after=round(19.98*S)
a[after:]+=space((keys+metal+score)[after:],.49,3.09)+winds[after:]+FX[after:]
a+=bfx*.725
# Gentle analogue-style levelling. Preserve the short percussive edge of the rod.
for c in [0,1]:
    a[:,c]=band(a[:,c],27,17400,3)
a[:round(19.6*S)]*=fade((19.6-time(19.6))/.006)[:,None]
a[round(19.6*S):round(20*S)]=0
a*=window(time(30),.027,1.87)[:,None]
assert np.max(abs(a))<4
motion=[0,2.8,5.6,8.4,10.8,13.6,16.4,19.6,20,24.4,30]
def analysis(x):
    report=[]
    for st,en in zip(motion,motion[1:]):
        t=x[round(st*S):round(en*S)]
        rms=np.mean(t**2)**.5
        db=lambda v:round(float(20*np.log10(max(1e-9,v))),1)
        report.append([st,en,db(rms),db(np.max(abs(t))),round(db(np.mean(t.mean(axis=1)**2)**.5)-db(rms),1)])
    return report
def lufs(path):
    t=subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),'-nostats','-hide_banner','-i',str(path),'-af','ebur128=peak=true','-f','null','-'],capture_output=True,check=True)
    q=t.stderr.decode('utf8',errors='replace').split('Summary:')[-1]
    return [float(re.search(key+r':\s+([-+.\d]+)',q).group(1)) for key in ['I','LRA','Peak']]
def report(s):
    print(json.dumps(s,ensure_ascii=False,indent=1))
x=np.tanh(a*.79)*.92
measure=lufs(save('work',x))
adj=min(-15.30-measure[0],-1.8-measure[2])
print('pre',measure,adj,np.max(abs(a)))
x*=10**(adj/20)
assert np.max(abs(x))<.98
save('bell',bell*.79)
save('bell_stem',bfx*.79)
out=save('mix',x)
audition('mix',x)
audition('bell',bell*.79)
rows=analysis(x)
for r in rows:print(r)
f=lufs(out)
print('final',f)
qc=dict(seconds=30,rate=S,frames=len(x),channels=2,bits=16,LUFS=f[0],LRA_LU=f[1],dBTP=f[2],LR_corr=round(float(np.corrcoef(x.T)[0,1]),4),silence_frames=round(.4*S),cue_metrics_start_end_RMS_peak_monoDifference=rows,sha256={n:hashlib.sha256((HERE/n).read_bytes()).hexdigest() for n in ['mix.wav','bell.wav','bell_stem.wav']})
(HERE/'qa.json').write_text(json.dumps(qc,indent=2),encoding='utf8')
