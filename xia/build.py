"""Reads voices/, writes timeline.js, subtitles.srt and audio.mp3 (voices + sounds of the place, no music)."""
import os,json,wave,subprocess,re,numpy as np
from script import SC
H=os.path.dirname(os.path.abspath(__file__));R=44100;rng=np.random.default_rng(5)
def load(id):
    f=next(f"{H}/voices/{id}{e}" for e in(".wav",".mp3",".m4a") if os.path.exists(f"{H}/voices/{id}{e}"))
    return np.frombuffer(subprocess.check_output(["ffmpeg","-loglevel","error","-i",f,"-ac","1","-ar",str(R),"-f","f32le","-"]),np.float32).astype(float)
def chunks(s):
    if len(s)<=50:return[s]
    ps=re.findall(r"[^,.!?…]+[,.!?…]*\s*",s);out=[""];tgt=len(s)/np.ceil(len(s)/50)
    for q in ps:
        if out[-1] and len(out[-1]+q)>52:out.append(q)
        else:out[-1]+=q
    r=[]
    for q in out:
        q=q.strip()
        if len(q)>56:
            w=q.split();k=min(range(1,len(w)),key=lambda k:abs(len(" ".join(w[:k]))-len(q)/2));r+=[" ".join(w[:k])," ".join(w[k:])]
        else:r.append(q)
    return r
scenes=[];cues=[];V=[];t=0
for i,(id,title,lead,tail,lines) in enumerate(SC):
    u=lead;L=[]
    for j,(who,mood,sub,_,gap) in enumerate(lines):
        x=load(f"{i+1:02d}-{id}-{j+1}");u+=gap;a=u;n=len(x)/R;u+=n;L.append([round(a,3),round(u,3)]);V.append((t+a,x))
        fr=R//24;e=np.array([np.sqrt((x[k*fr:(k+1)*fr]**2).mean()) for k in range(len(x)//fr)]);m=np.percentile(e,92);c=chunks(sub);tot=sum(map(len,c));pos=0;tm=[]
        for q in c[:-1]:
            pos+=len(q)/tot;k0=int(pos*len(e));lo,hi=max(1,k0-14),min(len(e)-2,k0+14);tm.append((lo+int(np.argmin(np.convolve(e,np.ones(3)/3,"same")[lo:hi])))/24)
        b=[0]+tm+[n];cues.append(dict(w=who,a=round(t+a,3),b=round(t+u,3),e="".join(str(int(min(9,9*z/m))) for z in e),s=[[q,round(t+a+b[k],3),round(t+a+b[k+1],3)] for k,q in enumerate(c)]))
    u+=tail;scenes.append(dict(id=id,title=title,a=round(t,3),d=round(u,3),L=L));t+=u
D=t;open(H+"/timeline.js","w").write("const SCENES="+json.dumps(scenes,ensure_ascii=False)+";\nconst CUES="+json.dumps(cues,ensure_ascii=False)+f";\nconst DUR={D:.3f};\nif(typeof module!='undefined')module.exports={{DUR}};\n")
ts=lambda s:f"{int(s//3600):02d}:{int(s//60%60):02d}:{int(s%60):02d},{int(s*1000%1000):03d}"
S=[q for c in cues for q in c["s"]];open(H+"/subtitles.srt","w").write("\n".join(f"{i+1}\n{ts(a)} --> {ts(b+.2)}\n{q}\n" for i,(q,a,b) in enumerate(S)))
N=int(D*R)+1;A=np.zeros(N);F=np.zeros(N)
def add(x,at,v=1,B=None):
    B=F if B is None else B;i=int(at*R)
    if i<0:x=x[-i:];i=0
    x=x[:max(0,N-i)];B[i:i+len(x)]+=x*v
tm=lambda d:np.arange(int(d*R))/R
def noise(d,lo,hi):
    n=max(8,int(d*R));X=np.fft.rfft(rng.normal(size=n));f=np.fft.rfftfreq(n,1/R);X*=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4);y=np.fft.irfft(X,n);return y/np.sqrt((y**2).mean())
def env(d,a=.6,b=.6):x=tm(d);return np.clip(np.minimum(x/a,(d-x)/b),0,1)
def amb(d,lo,hi,v,mod=0,mr=.3):y=noise(d,lo,hi)*env(d);x=tm(d)[:len(y)];return y[:len(x)]*(1+mod*np.sin(2*np.pi*mr*x+1))*v
def bird(at,v=.03):
    f=rng.uniform(2400,3900)
    for k in range(rng.integers(2,5)):x=tm(.11);add(np.sin(2*np.pi*(f*x+rng.choice([-1,1])*3200*x*x))*np.sin(np.pi*x/.11),at+k*.16,v)
def birds(a,d,every=2.2):
    q=a+.4
    while q<a+d-.8:bird(q);q+=rng.uniform(.6,1.4)*every
def crick(d,v=.012):x=tm(d);return np.sin(2*np.pi*4300*x)*(np.sin(2*np.pi*15*x)>0)*(np.sin(2*np.pi*.9*x)>-.2)*env(d)*v
def crowd(d,v):return sum(noise(d,f,f*1.6)*np.clip(np.interp(tm(d),np.arange(0,d+1,.17),rng.uniform(0,1,len(np.arange(0,d+1,.17)))),0,1)**2 for f in(300,520,800,1300))[:len(tm(d))]*env(d)*v
def clap(at,d,v):
    for q in rng.uniform(0,d,int(d*42)):n=noise(.03,900,5200)*np.exp(-tm(.03)*110);add(n,at+q,v*rng.uniform(.3,1)*min(1,(d-q)/1.2,q/.3+.2))
def thud(at,v,f=60,k=14):x=tm(.5);add(np.sin(2*np.pi*f*x*np.exp(-x*2))*np.exp(-x*k),at,v)
def step(at,v=.05):add(noise(.09,120,1600)*np.exp(-tm(.09)*45),at,v)
def cough(at,v=.16):
    for k,(o,l) in enumerate([(0,.24),(.38,.2),(.72,.3)]):
        x=tm(l);en=np.minimum(1,x/.012)*np.exp(-x*(13-2*k));vo=np.sign(np.sin(2*np.pi*(185-60*x)*x))*.35;y=noise(l,450,2600)[:len(x)]+vo;add(y*en,at+o,v*(1,.75,.9)[k])
def sob(at,v=.05):
    for k in range(3):
        x=tm(.2);f=430-40*k;add((np.sin(2*np.pi*(f*x-260*x*x))*.7+np.sin(4*np.pi*(f*x-260*x*x))*.25+noise(.2,900,4200)[:len(x)]*.35)*np.sin(np.pi*x/.2)**1.5,at+k*.27,v*(1,.8,.6)[k])
    x=tm(.55);add(noise(.55,1100,5200)[:len(x)]*np.sin(np.pi*x/.55)**2,at+.95,v*.5)
def ring(at,v=.06):
    for k,f in enumerate([1319,1568,1319,1568,1760,1568]):x=tm(.13);add((np.sin(2*np.pi*f*x)+.3*np.sin(4*np.pi*f*x))*np.exp(-x*9),at+k*.15,v)
    x=tm(.9);add(np.sign(np.sin(2*np.pi*155*x))*noise(.9,80,700)[:len(x)]*.5*env(.9,.03,.05),at,v*.5)
def whoosh(at,d,v,lo=200,hi=1800):add(noise(d,lo,hi)[:len(tm(d))]*np.sin(np.pi*tm(d)/d)**2,at,v)
Z={s["id"]:s for s in scenes}
for s in scenes:
    a,d,L,k=s["a"],s["d"],s["L"],s["id"]
    if k in("bahay","bus"):add(amb(d,200,900,.006,.5),a);birds(a,d,1.5)
    if k=="bahay":
        for o in(.7,1.0):x=tm(.5);add(np.sin(2*np.pi*(620*x+np.sin(x*30)*6+500*x*x))*env(.5,.05,.2)*np.exp(-x),a+o*1.4,.018)
    if k=="iniwan":
        add(amb(d,150,700,.013,.6),a)
        for q in np.arange(.5,6,.45):step(a+q,.035*(1-q/7));step(a+q+.2,.03*(1-q/7))
    if k=="palengke":
        add(crowd(d,.016),a)
        for q in np.arange(1,d-1,1.7):add(noise(.07,900,6000)*np.exp(-tm(.07)*50),a+q,.035)
        add(noise(.3,2500,9000)*np.exp(-tm(.3)*14),a+L[1][0]-.4,.03)
    if k in("hapunan","plano"):add(crick(d),a);add(amb(d,150,600,.004),a)
    if k=="hapunan":
        for q in(.5,2.9,d-1.1):x=tm(.4);add(np.sin(2*np.pi*2630*x)*np.exp(-x*16),a+q,.03)
    if k in("grad1","grad2"):add(crowd(d,.007),a);clap(a,3,.05)
    if k=="grad2":clap(a+L[1][1]-.2,3.4,.06)
    if k=="pangarap":whoosh(a,6,.05,100,900);add(amb(d,200,900,.005),a)
    if k=="bus":
        x=tm(d);go=L[1][0]-1.2;f=42+26*np.clip((x-go)/2.5,0,1);w=np.sign(np.sin(2*np.pi*np.cumsum(f)/R))*.4+noise(d,60,420)[:len(x)]*.6;add(w*env(d)*np.where(x<go,1,np.clip(1.5-(x-go)*.22,.15,1.5)),a,.03)
        for o in(0,.28):x=tm(.2);add((np.sin(2*np.pi*392*x)+np.sin(2*np.pi*494*x))*env(.2,.01,.03),a+go-.7+o,.035)
        sob(a+L[0][1]+.1,.025)
    if k=="maynila":
        add(amb(d,80,600,.016,.4,.2),a);add(crowd(d,.006),a)
        for q in(1.1,5.2):x=tm(.16);add((np.sin(2*np.pi*440*x)+np.sin(2*np.pi*554*x))*env(.16,.01,.03),a+q,.018)
        birds(a,d,3)
        for q in np.arange(.2,2.5,.4):step(a+q,.04)
    if k=="trabaho":
        add(crowd(d,.008),a);whoosh(a+.8,1.8,.022,2500,8000)
        for q in(.4,3.4,d-1):x=tm(.4);add(np.sin(2*np.pi*3100*x)*np.exp(-x*18),a+q,.028)
        x=tm(.5);add((np.sin(2*np.pi*988*x)+np.sin(2*np.pi*1319*x)*(x>.12))*np.exp(-x*7),a+L[1][0]+.2,.03)
    if k=="tawag":ring(a+.1,.045);add(crick(d,.006),a);cough(a+L[0][1]+.45,.13);cough(a+L[3][1]+.12,.075)
    if k=="apply":
        add(crowd(d,.008),a)
        for n in range(3):thud(a+L[1][0]+n*.8,.22,95,22)
    if k in("kwarto","ring"):add(crick(d,.005),a);add(amb(d,60,300,.006),a)
    if k=="kwarto":
        for q in(.2,L[0][1]+.15,L[1][1]-.0):sob(a+q,.05)
    if k=="ring":
        for q in np.arange(.25,d-1.0,1.55):ring(a+q,.05 if q<1.7 or q>L[0][1] else .03)
    if k=="balita":
        for q in np.arange(L[0][1]+.4,L[1][0]-.2,.85):thud(a+q,.26,52,16);thud(a+q+.24,.17,48,18)
        for q in np.arange(L[2][1]+.3,L[3][0],.7):thud(a+q,.26,52,16);thud(a+q+.22,.17,48,18)
        sob(a+L[3][1]-.05,.03);add(amb(d,60,260,.006),a)
    if k=="guho":
        thud(a+1.0,.5,44,5);add(noise(.5,1500,9000)*np.exp(-tm(.5)*12),a+1.0,.07)
        for q in rng.uniform(1.1,3,14):add(noise(.06,1800,9000)*np.exp(-tm(.06)*60),a+q,.05)
        add(amb(d,50,220,.02,.5,.2),a);sob(a+L[0][1]+.1,.055);sob(a+L[1][1]-.1,.035);sob(a+L[2][1]+.1,.05)
    if k=="burol":
        c=L[1][0]-.3;sob(a+.1,.04);sob(a+c-1.0,.03);add(noise(d-c,900,9000)[:len(tm(d-c))]*env(d-c,.3,.5),a+c,.028);add(noise(d-c,90,400)[:len(tm(d-c))]*env(d-c,.3,.5),a+c,.012);sob(a+L[1][1]+.3,.04)
    if k in("sementeryo","lapida","luhod"):add(amb(d,180,800,.009,.6,.17),a);birds(a,d,2.6)
    if k=="sementeryo":
        for q in np.arange(.6,3.1,.42):step(a+q,.035)
    if k=="lapida":whoosh(a+.8,.9,.02,900,5000)
    if k=="luhod":
        sob(a+.35,.045);sob(a+L[0][1]-.05,.035);sob(a+L[1][1]-.05,.03);whoosh(a+L[2][0]+.2,L[2][1]-L[2][0],.022,90,700)
    if k=="wakas":add(amb(d,150,900,.012,.6,.15),a);whoosh(a+.3,d-.4,.045,90,800);birds(a,3,1.5)
G=np.ones(N)
for s in scenes:G[int(s["a"]*R):int((s["a"]+s["d"])*R)]=dict(guho=1,balita=1.2,tawag=1.4,ring=1.4,wakas=1.4,apply=3,trabaho=2.3,hapunan=2.2,plano=2.2).get(s["id"],1.8)
F=np.tanh(F*np.convolve(G,np.ones(R//5)/(R//5),"same")*1.2)/1.2
for (at,x),c in zip(V,cues):add(x,at,1.3 if c["w"]=="a" else 1,A)
e=np.convolve(np.abs(A),np.ones(R//4)/(R//4),"same");M=A+F*(1-.68*np.minimum(1,e/.03));M*=np.clip((D-np.arange(N)/R)/1.5,0,1);M=np.tanh(M*1.25);M*=.9/np.abs(M).max()
wave_=np.repeat((M*32767).astype("<i2")[:,None],2,1)
with wave.open("/tmp/xia.wav","wb") as w:w.setnchannels(2);w.setsampwidth(2);w.setframerate(R);w.writeframes(wave_.tobytes())
subprocess.check_call(["ffmpeg","-loglevel","error","-y","-i","/tmp/xia.wav","-b:a","192k",H+"/audio.mp3"])
print(f"length {D:.1f}s");print(" ".join(f"{s['id']}@{s['a']:.0f}" for s in scenes))
