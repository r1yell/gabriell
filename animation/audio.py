"""Builds part-1-audio.mp3: original soft music + small sound effects + any voices found in voices/<id>.wav|mp3."""
import numpy as np, subprocess, json, os, wave, glob
MUSIC=.2  # background music level (was .5)
H=os.path.dirname(os.path.abspath(__file__)); R=44100; N=60*R; M=np.zeros((N,2)); rng=np.random.default_rng(3)
cues=json.loads(subprocess.check_output(["node","-e","console.log(JSON.stringify(require(process.argv[1]).CUES))",H+"/part-1.js"]))
def add(x,t,v=1,pan=0,buf=None):
    b=M if buf is None else buf; i=int(t*R); x=x[:max(0,N-i)]
    b[i:i+len(x),0]+=x*v*(1-pan)**.5; b[i:i+len(x),1]+=x*v*(1+pan)**.5
def tm(d): return np.arange(int(d*R))/R
def piano(m,d=3):
    f=440*2**((m-69)/12); t=tm(d); x=sum(a*np.sin(2*np.pi*f*k*(1+.0003*k*k)*t)*np.exp(-t*(1.1+.7*k)) for k,a in [(1,1),(2,.42),(3,.16),(4,.09),(5,.04)])
    return x*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.1)
def pad(ms,d):
    t=tm(d); x=sum(np.sin(2*np.pi*440*2**((m-69)/12)*t*k) for m in ms for k in (1,1.004)); return x*np.sin(np.pi*np.minimum(1,t/d))**.6/len(ms)
C={"C":[48,55,60,64],"Am":[45,52,57,60],"F":[41,53,57,60],"G":[43,50,55,59],"Em":[40,52,55,59],"Dm":[50,53,57,62]}
# (scene, chords of 2.5 s each, melody notes per chord, arpeggio pattern, loudness)
SC=[(["Am","F","C","G"],[[76,72],[69,72],[67,64],[62,71]],1,.8),(["F","C","Dm","G"],[[69,72],[67,76],[74,69],[67,62]],1,.8),(["C","F","Am","G"],[[72,76],[77,72],[76,72],[74,71]],2,.8),
(["F","G","C","Am"],[[72,77],[74,79],[76,72],[69,76]],2,.8),(["C","G","F","G"],[[76,79],[74,71],[72,77],[79,83]],2,.85),(["Am","F","C","C"],[[69,72],[69,65],[76,79],[84,79]],2,.95)]
W=np.zeros((N,2))
for s,(ch,mel,den,v) in enumerate(SC):
    for i,c in enumerate(ch):
        t0=s*10+i*2.5; n=C[c]; add(pad([x+12 for x in n[1:]],3.2),t0,.10*v,0,W)
        for j in range(4*den):
            add(piano(n[[0,2,1,3,2,3,1,2][j%8]]+(12 if den==2 and j%4==3 else 0)),t0+j*2.5/(4*den)+rng.normal(0,.006),(.20 if j else .3)*v,-.25,W)
        for j,m in enumerate(mel[i]): add(piano(m,3.5),t0+j*1.25+.01,.34*v,.25,W)
for d,g in [(.031,.25),(.067,.2),(.113,.16),(.19,.1)]:
    k=int(d*R); W[k:]+=W[:-k][:,::-1]*g*.8
# effects
def noise(d,lo,hi):
    x=np.fft.rfft(rng.normal(size=int(d*R))); f=np.fft.rfftfreq(int(d*R),1/R); x[(f<lo)|(f>hi)]=0; x=np.fft.irfft(x,int(d*R)); return x/np.abs(x).max()
F=np.zeros((N,2)); env=lambda d,a,b: np.minimum(1,np.minimum(tm(d)/a,(d-tm(d))/b))
add(noise(5.2,80,500)*env(5.2,.4,.3),0,.05,.4,F)
def chirp(t,f): x=tm(.12); add(np.sin(2*np.pi*(f*x+3000*x*x*np.sign(np.sin(f))))*np.sin(np.pi*x/.12),t,.05,rng.uniform(-.8,.8),F)
for t in [10.4,10.6,12.2,12.4,12.6,16.4,18,30.3,30.5,31.9,35.9,36.1]: chirp(t,rng.uniform(2600,3900))
t=tm(9.8); add(np.sign(np.sin(2*np.pi*27*t))*noise(9.8,60,300)*env(9.8,.5,.5),10.1,.035,-.6,F)
for t0 in [31.9,32.6,33.4]: add(noise(.35,2500,9000)*env(.35,.08,.25),t0,.06,0,F)
add(noise(.05,1500,9000)*np.exp(-tm(.05)*90),44.5,.5,-.3,F)
for i,m in enumerate([88,91,96]): add(piano(m,1.2),44.55+i*.07,.14,0,F)
add(noise(.3,150,900)*env(.3,.03,.25),39.6,.12,-.4,F)
add(noise(9,300,2500)*env(9,1,1)*(1+.4*np.sin(tm(9)*5)),50.2,.02,0,F)
for i,m in enumerate([72,76,79,84,88]): add(piano(m,2),57+i*.09,.16,0,F)
# voices
V=np.zeros((N,2)); got=0
for id,a,b,*_ in cues:
    f=glob.glob(f"{H}/voices/{id}.*")
    if not f: continue
    x=np.frombuffer(subprocess.check_output(["ffmpeg","-loglevel","error","-i",f[0],"-ac","1","-ar",str(R),"-f","f32le","-"]),np.float32).astype(float)
    x=x/np.sqrt((x[np.abs(x)>.02]**2).mean())*.16; add(x,a,1,0,V); got+=1
    print(id,f"voice {len(x)/R:.1f}s, slot {b-a:.1f}s")
e=np.convolve(np.abs(V[:,0]),np.ones(R//3)/(R//3),"same"); duck=1-.6*np.minimum(1,e/.03)
X=W*MUSIC*duck[:,None]+F*duck[:,None]+V; X*=np.minimum(1,(60-np.arange(N)/R)/1.2)[:,None]; X=np.tanh(X*1.0); X*=.89/max(.89,np.abs(X).max())
with wave.open("/tmp/mix.wav","wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((X*32767).astype("<i2").tobytes())
subprocess.check_call(["ffmpeg","-loglevel","error","-y","-i","/tmp/mix.wav","-b:a","192k",H+"/part-1-audio.mp3"]); print("voices used:",got,"peak",np.abs(X).max(),"rms",np.sqrt((X**2).mean()))
