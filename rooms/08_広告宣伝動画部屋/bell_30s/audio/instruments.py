"""Studio voices. 48 kHz stereo, entirely analytic oscillators and noise.
All internal note timings in seconds. No ROM samples or external instruments.
"""
from pathlib import Path
import numpy as np
import wave, hashlib, subprocess, re, json

HERE = Path(__file__).resolve().parent
S = 48000
TAU = np.pi * 2
N = 30 * S
rng = np.random.default_rng(17122026)
def time(d): return np.arange(round(S*d)) / S
def sin(x): return np.sin(TAU*x)
def hz(p): return 440 * 2**((p-69)/12)
def fade(x): return np.sin(np.pi*.5*np.clip(x,0,1))**2
def window(t,a,r): return fade(t/a)*fade((t[-1]-t)/r)
def white(t): return rng.standard_normal(t.shape)
def phase(): return rng.uniform(-.5,.5)
def jitter(n): return rng.uniform(-n,n)
def band(y,f1,f2,power=2):
    f=np.fft.rfftfreq(len(y),1/S)
    gain=(1/(1+(f/f2)**(power*2)))**.5
    if f1>0: gain*=(1/(1+(f1/(f+1e-6))**(power*2)))**.5
    return np.fft.irfft(np.fft.rfft(y)*gain,n=len(y))
def nrm(y):return y/(np.sqrt(np.mean(y*y))+1e-12)
def peak(y):return y/(np.amax(abs(y))+1e-12)
def npad(y,n):return np.pad(y,(0,n-len(y))) if n>len(y) else y[:n]
def empty(): return np.zeros((N,2))
def put(buf,start,y,v=1,p=0):
    start=round(start*S)
    a=max(0,start)
    b=min(start+len(y),len(buf))
    if b<=a:return
    theta=(1+p)*np.pi*.25
    q=y[a-start:b-start]*v
    buf[a:b,0]+=q*np.cos(theta)
    buf[a:b,1]+=q*np.sin(theta)

def impulse(rt,rng,lowpass):
    """Short asymmetrical early field plus diffuse, damped room modes."""
    t=time(rt*1.10)
    t0=rng.uniform(.018,.035)
    noise=rng.standard_normal(len(t))
    h=band(noise,188,lowpass)*np.exp(-6.4*t/rt)
    h+=band(rng.standard_normal(len(t)),174,900)*np.exp(-5.3*t/rt)
    h+=band(rng.standard_normal(len(t)),3500,12500)*np.exp(-10.2*t/rt)*.75
    h*=fade((t-t0)/.058)
    h/=np.linalg.norm(h)
    for sec,gain in [(.013,.31),(.023,.37),(.033,.36),(.054,.25),(.081,.21),(.132,.14),(.187,.15)]:
        h[round((sec+rng.uniform(-.003,.003))*S)]+=gain
    return h/np.linalg.norm(h)

def space(x,wet=.35,rt=2.8,seed=112,lowpass=5100):
    r=np.random.default_rng(seed)
    n=len(x)
    result=x.copy()
    for c in (0,1):
        h=impulse(rt,r,lowpass)
        q=2**(int(n+len(h)-1).bit_length())
        sig=x[:,c]*.78+x[:,1-c]*.22
        result[:,c]+=wet*np.fft.irfft(np.fft.rfft(sig,q)*np.fft.rfft(h,q),n=q)[:n]
    return result

def save(name,y,rate=S):
    path=HERE/(name+'.wav')
    out=np.rint(np.clip(y,-1,1)*32767).astype('<i2')
    with wave.open(str(path),'wb') as z:
        z.setparams((out.shape[1] if out.ndim>1 else 1,2,rate,len(out),'NONE',''))
        z.writeframes(out.tobytes())
    return path

def audition(name,x):
    q=band(x.mean(axis=1),18,10500,8)[::2]
    return save(name+'_listen',q,24000)

def rattle(y,at,amp,accent=0,reverse=False):
    """Cluster of five hollow bells on a hand-held stick. Damped impacts.
    Each ball bearing hits its shell off-centre and then rebounds one to
    three times. Rebound delay, metal pitch and stereo position vary."""
    shells=[2350,2747,3199,3805,4619]
    direction=-1 if reverse else 1
    width=.83 if accent else .98
    for i,f in enumerate(shells):
        tr=at+rng.uniform(.000,.035)*width
        volume=amp*rng.uniform(.56,1.00)*(.78 if i>6 else 1)
        degree=rng.uniform(.91,1.09)
        pos=jitter(.36)+direction*accent*.10
        for j in range(3):
            t=time(.26 if j else .51)
            strike=np.zeros(len(t))
            for k,(ratio,b,rt) in enumerate([(1,.81,.077),(1.031,.58,.065),(1.39,.30,.102),(1.76,.38,.054),(2.12,.42,.035),(2.7,.27,.037),(3.1,.24,.022),(3.9,.13,.013)]):
                partial=f*ratio*(1+jitter(.009))
                strike+=b*sin(partial*(t+.0000028*sin(7*t)) +phase())*np.exp(-t/(rt*degree*(.86 if j else 1.03)))
            strike+=band(white(t),3200,13300)*0.72*np.exp(-t/.0042)
            strike+=.28*sin((820+jitter(120))*t)*np.exp(-t/.006)
            strike*=window(t,.00055,.06)
            put(y,tr,strike,volume*(1,.71,.42,.21)[j],pos)
            tr+=rng.uniform(.005,.024)
    # grip and air, with an asymmetric decay
    t=time(.25)
    swish=nrm(band(white(t),560,5200))*np.exp(-((t-.091)/.049)**2)
    put(y,at-.083,swish*window(t,.022,.09),amp*.13,.08*direction)
    t=time(.19)
    grip=(sin(520*t)+.74*sin(807*t)+.7*sin(222*t))*np.exp(-t/.014)
    put(y,at+.003,grip*window(t,.001,.02),amp*.53,-.22*direction)

def clarity(dst,at,midi,level,lifetime,p=0,metal=1):
    t=time(lifetime*5)
    f=hz(midi)
    modes=[(1,.72,1.13),(1.0028,.57,1),(2.01,.16,.71),(2.764,.15,.49),(4.13,.085,.38),(5.47,.042,.21),(7.25,.019,.22)]
    st=np.zeros(len(t))
    for i,(r,b,w) in enumerate(modes):
        if r*f<17000:
            st+=sin(f*r*t+phase())*b*(1 if i<2 else metal)*np.exp(-t/(lifetime*w))
    put(dst,at,st*window(t,.0022,.24),level,p)

def rod():
    y=np.zeros((5*S,2))
    rattle(y,.12,.9,1)
    rattle(y,.222,.46,0,True)
    rattle(y,.333,.24,0,True)
    rattle(y,.657,.2,-1,True)
    rattle(y,.70,.71,-1,True)
    rattle(y,.798,.39,0,False)
    rattle(y,.921,.23,0,True)
    rattle(y,1.032,.109,0,False)
    # Polished analogue glints emerge from the bell's own resonance.
    clarity(y,.128,81,.54,.91,.10)
    clarity(y,.142,74,.32,.79,-.01,.4)
    clarity(y,.179,90,.36,.72,-.25)
    clarity(y,.714,88,.35,.87,.26)
    clarity(y,.743,93,.23,.55,-.38)
    # Shells are fairly bright so reduce the piercing 3kHz band before diffusion.
    for c in (0,1):
        q=y[:,c]
        y[:,c]=band(q,155,11500)-band(q,2500,4050,3)*.28
    y=space(y,.41,2.62,250,8200)
    y*=window(time(5),.002,.45)[:,None]
    return peak(y)
