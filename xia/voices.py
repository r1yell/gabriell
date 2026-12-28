"""Draft voices for Xia with Meta's free MMS Tagalog model. python voices.py SHARD N. Needs the model folder (WORK)."""
import sys,os,json,wave;W=os.environ["WORK"];H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[W,H]
import torch;torch.set_num_threads(2)
import mms,pyworld as pw,numpy as np
from scipy.signal import butter,sosfilt
from script import SC
exec(open(W+"/hearlib.py").read());R=16000
# pitch x, vocal tract x, liveliness, rate, breath
V={"x":(1.76,1.17,1.15,.88,0),"l":(1.42,1.09,1.2,.76,.03),"m":(1.6,1.12,1.15,.84,0),"a":(2.25,1.23,1.1,.78,.05),"h":(.92,.98,1.1,.82,0)};V["n"]=V["x"]
# mood: pitch, liveliness, rate, breath, tremor, loudness
MO=dict(calm=(1,1,1,0,0,1),warm=(1,1.1,.95,.02,0,.95),happy=(1.07,1.35,1.04,0,0,1.1),hope=(1.04,1.2,1,0,0,1),sad=(.95,.85,.9,.06,.004,.88),cry=(1.03,1.25,.84,.09,.022,.95),worry=(1.06,1.25,1.02,0,.004,1),weak=(.96,.8,.86,.12,.014,.8),soft=(1,1,.95,.08,0,.85))
def trim(x):
    e=np.convolve(np.abs(x),np.ones(320)/320,"same");i=np.where(e>.012)[0];return x[max(0,i[0]-300):i[-1]+500]
def conv(x,w,mood,q):
    p,tr,li,_,br=V[w];a,b,_,c,tre,_=MO[mood];p*=a;li*=b;br+=c
    f,t=pw.harvest(x,R,f0_floor=65,f0_ceil=320);f=pw.stonemask(x,f,t,R);sp=pw.cheaptrick(x,f,t,R);ap=pw.d4c(x,f,t,R)
    v=f>0;g=f.copy();g[v]=118*(f[v]/np.median(f[v]))**li*p
    if q:n=np.where(v)[0];k=n[int(len(n)*.72):];g[k]*=1+.26*np.linspace(0,1,len(k))
    if w=="l":tre+=.012
    if tre:g[v]*=1+tre*np.sin(2*np.pi*5.6*t[v]+np.sin(t[v]*3))
    if mood=="cry":g[v]*=np.linspace(1.04,.93,v.sum())
    n=sp.shape[1];src=np.arange(n)/tr;Q=lambda M:np.stack([np.interp(src,np.arange(n),r) for r in M]);sp2=np.exp(Q(np.log(sp)));ap2=np.clip(Q(ap),1e-3,1)
    if p>1.2:sp2*=10**((np.clip((np.linspace(0,R/2,n)-1500)/6500,0,1)*2)/10)
    if tre:sp2*=(1+tre*6*np.sin(2*np.pi*5.6*t+1))[:,None]**2
    ap2=np.clip(ap2+br*np.linspace(0,1,n),1e-3,1)
    C=np.ascontiguousarray;return sosfilt(butter(2,70 if w=="h" else 120,"hp",fs=R,output="sos"),pw.synthesize(C(g),C(sp2),C(ap2),R))
def main(k,N):
    J=[(f"{i+1:02d}-{s[0]}-{j+1}",l) for i,s in enumerate(SC) for j,l in enumerate(s[4])];J.sort(key=lambda q:-len(q[1][3]))
    for id,(w,mood,sub,sp,_) in J[k::N]:
        if os.path.exists(f"{H}/voices/{id}.wav") and "force" not in sys.argv:continue
        parts=[];log=[];ph=sp.split("|");rt=V[w][3]*MO[mood][2]
        for j,s in enumerate(ph):
            best=(99,)
            for sd in range(10):
                try:c=conv(trim(mms.say(s,seed=sd,rate=rt*(1-.04*(sd%3)),noise=(.5,.62)[sd%2],dur=.55)),w,mood,sub.rstrip().endswith("?") and j==len(ph)-1)
                except Exception:continue
                h=hear(c);e=ed(s.replace(" ",""),h)/max(4,len(s))
                if e<best[0]:best=(e,c,h)
                if e<=.04:break
            parts+=[best[1]]+([np.zeros(int((.3 if mood in("sad","cry","weak") else .2)*R))] if j<len(ph)-1 else []);log.append(f"{best[0]:.2f} {s} -> {best[2]}")
        y=np.concatenate(parts);y=y/np.sqrt((y[np.abs(y)>.02]**2).mean())*.13*MO[mood][5];y=np.tanh(y*1.2)/1.2
        with wave.open(f"{H}/voices/{id}.wav","wb") as f:f.setnchannels(1);f.setsampwidth(2);f.setframerate(R);f.writeframes((np.clip(y,-1,1)*32767).astype("<i2").tobytes())
        print(id,w,f"{len(y)/R:.1f}s"," / ".join(log),flush=True)
if __name__=="__main__":main(int(sys.argv[1]),int(sys.argv[2]))
