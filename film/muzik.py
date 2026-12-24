import json,numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,fftconvolve,sosfiltfilt
SR=48000;Z=json.load(open("zaman.json",encoding="utf8"));L={o["id"]:o for o in Z["l"]};D=Z["sure"];N=int(D*SR)
T0=lambda i:L[i]["t0"];T1=lambda i:L[i]["t1"];TW=lambda i,k:L[i]["w"][k][1]
rng=np.random.default_rng(7);dry=np.zeros((N,2));wet=np.zeros((N,2))
f=lambda n:440*2**((n-69)/12)
def lp(x,c,o=2):return sosfilt(butter(o,min(c,SR*.45),"low",fs=SR,output="sos"),x,axis=0)
def hp(x,c,o=2):return sosfilt(butter(o,c,"high",fs=SR,output="sos"),x,axis=0)
def bp(x,a,b):return sosfilt(butter(2,[a,b],"band",fs=SR,output="sos"),x,axis=0)
def add(x,t,g=1,pan=0,w=.4,d=1):
    n=int(t*SR);x=np.asarray(x)
    if x.ndim==1:x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
    if n<0:x=x[-n:];n=0
    x=x[:max(0,N-n)];dry[n:n+len(x)]+=x*g*d;wet[n:n+len(x)]+=x*g*w
def env(n,a,r):
    e=np.ones(n);a=min(int(a*SR),n//2);r=min(int(r*SR),n-a);e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2;e[-r:]*=np.cos(np.linspace(0,np.pi/2,r))**2;return e
def tone(fr,dur,kind="pad",br=6,det=.10):
    n=int(dur*SR);t=np.arange(n)/SR;o=np.zeros((n,2))
    for v in range(5):
        d=(v-2)*det/12*.5;ph=rng.random()*6.28;vib=1+.0012*np.sin(2*np.pi*(.17+.05*v)*t+ph);p=2*np.pi*fr*2**(d/1)*np.cumsum(vib)/SR
        s=sum(np.sin(k*p+ph*k)/k**(1.35 if kind=="pad" else 1.05)*np.exp(-((k*fr)/(br*300))**1.3) for k in range(1,14) if k*fr<9000)
        pan=(v-2)/2.6;o[:,0]+=s*np.cos((pan+1)*np.pi/4);o[:,1]+=s*np.sin((pan+1)*np.pi/4)
    return o/5
def pad(notes,t,dur,g=.1,a=2.,r=2.5,br=5,w=.8):
    for k in notes:
        x=tone(f(k),dur,br=br);add(x*env(len(x),a,r)[:,None],t,g/len(notes)**.6,w=w)
def bell(n,t,g=.06,pan=0,dec=3.,w=1.2):
    m=int(dec*2*SR);x=np.arange(m)/SR;fr=f(n);s=sum(a*np.sin(2*np.pi*fr*r*x)*np.exp(-x*(k+1.)*1.6/dec) for k,(r,a) in enumerate([(1,1),(2.001,.45),(3.01,.22),(4.2,.12),(5.43,.07)]))
    s*=np.minimum(1,x/.004);add(s,t,g,pan,w=w)
def sub(t,g=.5,fr=(75,34),dec=1.6,w=.15):
    m=int(dec*2.2*SR);x=np.arange(m)/SR;q=fr[1]+(fr[0]-fr[1])*np.exp(-x*9);s=np.sin(2*np.pi*np.cumsum(q)/SR)*np.exp(-x*2.6/dec);s=np.tanh(s*1.6)*np.minimum(1,x/.003);add(s,t,g,w=w)
def noise(dur):return rng.standard_normal((int(dur*SR),2))
def sweep(t,dur,a,b,g,shape=2.,w=.5): # yukselen ruzgar
    n=noise(dur);m=len(n);o=np.zeros_like(n);K=24;edges=np.linspace(0,m,K+1).astype(int);win=int(m/K)
    for k in range(K+1):
        c=a*(b/a)**(k/K);s=max(0,(k-1)*win);e=min(m,(k+1)*win)
        if e-s<200:continue
        y=bp(n[s:e],c*.7,min(c*1.4,20000));h=1-np.abs(np.linspace(-1,1,2*win)[:e-s] if k else np.linspace(0,1,e-s));o[s:e]+=y*h[:,None]
    o*=(np.linspace(0,1,m)**shape)[:,None];o[-600:]*=np.linspace(1,0,600)[:,None];add(o,t,g,w=w)
def whoosh(t,g=.12,dur=1.1,c=700):
    n=bp(noise(dur),c*.4,c*2.4);e=np.sin(np.linspace(0,np.pi,len(n)))**2.5;add(n*e[:,None],t-dur/2,g,w=.5)
def tick(t,g=.05,c=3000,pan=0):
    n=noise(.05)[:,0];add(bp(n,c*.7,c*1.5)*np.exp(-np.arange(len(n))/SR*110),t,g,pan,w=.35)
cut=dict(b=T0("b1")-1.15,c=T0("c1")-.5,d=T0("d1")-.45,e=T0("e1")-.65,f=T0("f1")-.55,g=T0("g1")-.6,h=T0("h1")-.7)
# --- surekli zemin: re minor
def drone(t,dur,n,g):
    x=tone(f(n),dur,br=2.2);add(x*env(len(x),3,3)[:,None],t,g,w=.3)
# A
drone(0,cut["b"]+2,26,.22);drone(0,cut["b"]+2,38,.07);pad([62,69],.5,9,.05,a=4);pad([57,62,65],T0("a2")-.3,7.5,.09);pad([58,62,65,69],T0("a3")-.2,7.2,.09)
for t,n in((T0("a1"),81),(TW("a1",6),76),(T0("a2"),74),(TW("a2",7),86),(TW("a3",8),70)):bell(n,t,.035,rng.uniform(-.5,.5))
for k in range(11):tick(TW("a3",8)-.1+k*.05,.05,1900,-.5+k*.1)
sub(T0("a2")-.05,.22);sub(TW("a3",8)-.05,.35)
# B : nabiz, her icatta bir vurus, araliklari kisalir
sweep(cut["b"]-1.6,1.6,200,2200,.05);sub(cut["b"]+.1,.45)
drone(cut["b"],cut["c"]-cut["b"]+1.5,26,.17)
CH=[(T0("b1"),[50,57,62,65]),(T0("b2"),[46,53,58,65]),(T0("b3"),[43,50,58,62]),(T0("b4"),[45,52,57,61,64])]
for i,(t,c) in enumerate(CH):pad(c,t-.3,(CH[i+1][0] if i<3 else cut["c"]+.6)-t+1.6,.12,a=1.,r=1.6,br=6)
ob=[TW("b1",1)+.35,TW("b2",1)+.6,TW("b3",1)+.55,TW("b4",1)+.75]
for k,t in enumerate(ob):whoosh(t-.45,.10,1.2,500+150*k);sub(t,.42,dec=1.1);bell([69,70,74,76][k],t,.06)
# ates citirtisi
for _ in range(60):
    t=rng.uniform(cut["b"]-.3,T0("b2")+.3);tick(t,rng.uniform(.01,.05),rng.uniform(900,3500),rng.uniform(-.6,.1))
fire=lp(noise(5.5),420);add(fire*env(len(fire),1,1.5)[:,None],cut["b"]-.4,.10,w=.1)
for k in range(int((T1("b4")+.9-TW("b4",1))/.075)):tick(TW("b4",1)+k*.075,.016*rng.uniform(.5,1),4200,rng.uniform(-.3,.2))
# C : hizlanan makine nabzi, zoom ile
sub(cut["c"],.4);drone(cut["c"],cut["d"]-cut["c"]+.2,26,.18)
pad([50,57,62],cut["c"],T0("c2")-cut["c"]+1.5,.09);pad([46,53,58,62],T0("c2"),T0("c3")-T0("c2")+1.2,.11);pad([48,55,60,64],T0("c3"),T0("c4")-T0("c3")+1,.12);pad([45,52,57,61,64,69],T0("c4"),cut["d"]-T0("c4")+.2,.13,a=1.4,r=.15,br=9)
t=T0("c2");st=.62;arp=[38,50,45,53,50,57,53,62];k=0
while t<cut["d"]-.05:
    q=(t-T0("c2"))/(cut["d"]-T0("c2"));m=int(.34*SR);x=np.arange(m)/SR;fr=f(arp[k%8]+(12 if q>.72 else 0))
    s=sum(np.sin(2*np.pi*fr*h*x)/h*np.exp(-x*h*(9-5*q)) for h in range(1,9))*np.minimum(1,x/.003);add(s*np.exp(-x*7),t,.045+.075*q,.45*(-1)**k,w=.35)
    if k%4==0:sub(t,.20+.2*q,(68,38),.5)
    tick(t,.02+.05*q,2600+2500*q,-.4*(-1)**k);st=max(.085,st*.953);t+=st;k+=1
sweep(T0("c4")-.4,cut["d"]-T0("c4")+.4,180,7000,.10,3.2);
# D : patlama, sessizlik, veri noktalari
sub(cut["d"],.62,(95,30),1.7);n=lp(noise(2.6),2600);add(n*np.exp(-np.arange(len(n))/SR*3.2)[:,None],cut["d"],.11,w=.5)
drone(cut["d"]+1,cut["e"]-cut["d"],26,.13);pad([62,69],cut["d"]+1.5,T0("d3")-cut["d"],.04,a=3)
p1,p2,p3=TW("d3",3),TW("d4",3),TW("d5",5)
for t,n in((p1,74),(p2,77),(p3,81)):bell(n,t,.085);bell(n-12,t,.05)
sub(p1,.25);sub(p2,.32);pad([50,57,62],T0("d3")-.2,3.6,.07);pad([46,53,58,62],T0("d4")-.2,3.6,.09)
sweep(TW("d5",0),p3-TW("d5",0),250,5200,.13,2.);pad([48,55,60,64,67],T0("d5")-.1,p3-T0("d5")+.6,.13,a=.8,r=.5)
sub(p3,.75,(90,32),2.2);pad([50,57,62,65,69,74],p3-.05,cut["e"]-p3+2.6,.18,a=.08,r=2.6,br=8)
# E : kara delik, en genis ses
drone(cut["e"],cut["f"]-cut["e"]+.4,26,.30);drone(cut["e"],cut["f"]-cut["e"]+.4,14+12,.10)
E1=T0("e1");pad([50,57,62,65,69],E1-.6,T0("e2")-E1+2,.13,a=1.5);pad([46,53,58,62,65,74],T0("e2")-.3,T0("e3")-T0("e2")+1.6,.15,a=1.4);pad([43,50,55,58,62,70],T0("e3")-.3,4.6,.16,a=1.2);pad([45,52,57,61,64,69,73],T0("e3")+3.7,cut["f"]-T0("e3")-3.6,.19,a=1.4,r=.25,br=9)
rum=lp(noise(cut["f"]-cut["e"]),90,4);add(rum*env(len(rum),4,.3)[:,None]*(1+.4*np.sin(np.arange(len(rum))/SR*1.4))[:,None],cut["e"],.55,w=.1)
k=TW("e2",6);sub(k,.5,(80,28),2.0);bell(86,k,.05)
sweep(TW("e3",11),cut["f"]-TW("e3",11),120,3500,.17,2.4);sub(cut["f"],.6,(70,28),2.)
# F : umut (majore kayar), sonra soguk izgara
F1,F2,F3=T0("f1"),T0("f2"),T0("f3")
pad([53,60,65,69,72],cut["f"]+.4,F2-cut["f"]+.6,.14,a=1.6,r=1.8,br=6);drone(cut["f"]+.4,F2-cut["f"]+1,29,.13)
for i,n in enumerate([77,81,84,88,84,89,93,89,96]):bell(n,F1+.35*i+.2,.032,np.sin(i*1.7)*.6)
pad([50,56,62,63],F2,F3-F2+1.5,.10,a=2.4,r=1.5,br=6);drone(F2,cut["g"]-F2+.5,25,.20)
t=TW("f2",2);k=0
while t<cut["g"]-.2:
    tick(t,.03+.05*min(1,k/40),2100 if k%4 else 1300,.35*(-1)**k);
    if k%8==0:sub(t,.22,(60,44),.4)
    t+=.1667;k+=1
pad([49,56,61,68],F3-.2,cut["g"]-F3-.1,.11,a=.8,r=.4,br=8);sub(TW("f3",3),.5,(70,30),2.)
# G : seyrek, olcen
drone(cut["g"],cut["h"]-cut["g"]+1.5,26,.13)
pad([50,57,65],cut["g"]+.3,T0("g2")-cut["g"]+1,.08);pad([46,53,62],T0("g2")-.2,T0("g3")-T0("g2")+1,.09);pad([43,50,58,65],T0("g3")-.3,T0("g4")-T0("g3")+1.2,.10);pad([48,55,60,64],T0("g4")-.2,T0("g5")-T0("g4")+1.,.10);pad([50,57,62,65,69],T0("g5")-.2,T0("g6")-T0("g5")+1.,.12);pad([46,53,58,65],T0("g6")-.2,cut["h"]-T0("g6")+1.6,.10)
for w,n in((0,74),(2,70),(4,67)):bell(n,TW("g2",w),.05);sub(TW("g2",w),.2,dec=.6)
for k in range(70):tick(T0("g3")-.2+3.*rng.random()**.8,rng.uniform(.008,.03),rng.uniform(2500,6000),rng.uniform(-.8,.2))
bell(81,TW("g5",5),.09);bell(69,TW("g5",5),.05);sub(TW("g5",5),.5);bell(77,TW("g6",4),.05);whoosh(TW("g6",4)+1.,.05,.9,1200)
# H : temaya donus, re major cozulme
hw=[w[1] for w in L["h2"]["w"]];h3,h4=T0("h3"),T0("h4")
drone(cut["h"],D-cut["h"],26,.22);pad([57,62,65],cut["h"]+.2,T0("h2")-cut["h"]+.8,.10,a=1.6)
pad([58,62,65,70],T0("h2")-.3,3.6,.13);pad([55,58,62,67],T0("h2")+2.9,h3-T0("h2")-1.6,.14)
for i,t in enumerate(hw):bell([74,77,81,82,81,77,74,79,82,81,79,77,76][i%13],t,.030,(-1)**i*.4)
pad([57,60,65,69],h3-.4,h4-h3+1.2,.14);sub(T0("h2"),.35)
ti=T1("h4")+1.1
pad([43,55,59,62,67],h4-.3,ti-h4+1.2,.17,a=1.);sweep(h4+1.,ti-h4-1.,300,4500,.08,2.2)
pad([38,50,57,62,66,69,74],ti-.1,D-ti,.27,a=.5,r=3.2,br=9);sub(ti,.8,(85,37),3.);bell(86,ti,.07);bell(81,ti+.02,.06);bell(93,ti+.9,.03)
# --- yankı: sentetik salon
m=int(4.2*SR);x=np.arange(m)/SR;ir=rng.standard_normal((m,2));ir=lp(ir,5200)*np.exp(-x*1.55)[:,None]+lp(ir,900)*np.exp(-x*.95)[:,None]*.6;ir[:int(.018*SR)]=0;ir=hp(ir,130);ir/=np.sqrt((ir**2).sum(0))
rev=np.stack([fftconvolve(wet[:,c],ir[:,c])[:N] for c in(0,1)],1)
mus=dry+rev*.62;mus=hp(mus,24)
mus*=np.concatenate([np.linspace(0,1,int(1.2*SR)),np.ones(N-int(1.2*SR)-int(1.8*SR)),np.cos(np.linspace(0,np.pi/2,int(1.8*SR)))])[:,None]
mus=np.tanh(mus/np.percentile(np.abs(mus),99.8)*.85)*.8
# --- anlatim: hafif isleme, muzik onun altinda kisilir
_,v=wavfile.read("ses/anlatim_ham.wav");v=v[:N].astype(float);v=np.pad(v,(0,N-len(v)));v=hp(v,70)
v=v+.22*bp(v,2500,6500)+.18*bp(v,110,220)
e=np.sqrt(lp(v**2,8,1).clip(0));g=np.where(e>.09,(.09/np.maximum(e,1e-6))**.45,1);v*=lp(g,12,1);v/=np.abs(v).max()
ve=np.sqrt(lp(v**2,3,1).clip(0));act=np.clip(ve/.05,0,1);k=np.ones(int(.35*SR))/int(.35*SR);act=fftconvolve(act,k,"same").clip(0,1)
mid=bp(mus,350,4200);mus=mus-mid*(act*.62)[:,None];mus*=(1-.42*act)[:,None]
vr=np.stack([fftconvolve(hp(v,250),ir[:,c])[:N] for c in(0,1)],1)
out=mus*.46+v[:,None]*.80+vr*.045
wavfile.write("ses/karisim_ham.wav",SR,(out/np.abs(out).max()*.95).astype(np.float32));wavfile.write("ses/muzik.wav",SR,(mus*.6).astype(np.float32))
def lufs(x,a,b):
    return
for s,a in cut.items():
    pass
r=lambda x,a,b:20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-9)
for i in ():
    a,b=T0(i),T1(i);print(i,"ses-muzik dB",round(r(v*.8,a,b)-r(mus.mean(1)*.46,a,b),1),end=" | ")
