import asyncio,edge_tts,json,subprocess,os,numpy as np
from scipy.io import wavfile
from metin import M
import edge_tts.communicate as ec
_o=ec.mkssml
ec.mkssml=lambda *a,**k:_o(*a,**k).replace("xml:lang='en-US'","xml:lang='tr-TR'")
V="en-US-BrianMultilingualNeural";SR=48000;sem=asyncio.Semaphore(4)
async def one(i,t):
    async with sem:
        for k in range(6):
            try:
                b=b"";w=[]
                async for c in edge_tts.Communicate(t,V,rate="-3%",pitch="-2Hz",boundary="WordBoundary").stream():
                    if c["type"]=="audio": b+=c["data"]
                    elif c["type"]=="WordBoundary": w.append([c["text"],c["offset"]/1e7,(c["offset"]+c["duration"])/1e7])
                if b and w: break
            except Exception as e: await asyncio.sleep(1.5+k)
        else: raise SystemExit("olmadi "+i)
        open(f"ses/{i}.mp3","wb").write(b); return i,w
async def main(): return dict(await asyncio.gather(*[one(m[0],m[3]) for m in M]))
W=asyncio.run(main())
t=1.6;out=[];segs=[]
for i,sc,gap,txt,alt in M:
    raw=subprocess.run(["ffmpeg","-v","error","-i",f"ses/{i}.mp3","-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout
    x=np.frombuffer(raw,np.float32).copy()
    on=np.where(np.abs(x)>.006)[0];s=max(0,on[0]-int(.03*SR));e=min(len(x),on[-1]+int(.10*SR));x=x[s:e]
    f=int(.012*SR);x[:f]*=np.linspace(0,1,f);x[-f:]*=np.linspace(1,0,f)
    segs.append((t,x));o=s/SR
    out.append(dict(id=i,s=sc,t0=t,t1=t+len(x)/SR,alt=alt,w=[[a,round(float(t+b-o),3),round(float(t+c-o),3)] for a,b,c in W[i]]))
    t+=len(x)/SR+gap
mix=np.zeros(int(t*SR)+SR,np.float32)
for a,x in segs: n=int(a*SR);mix[n:n+len(x)]+=x
wavfile.write("ses/anlatim_ham.wav",SR,mix)
json.dump(dict(sure=t,l=out),open("zaman.json","w",encoding="utf8"),ensure_ascii=False,indent=0)
for o in out: print(o["id"],round(o["t0"],2),round(o["t1"],2),o["w"][:1],len(o["w"]))
print("toplam",t)
