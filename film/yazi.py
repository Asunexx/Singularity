import numpy as np
from PIL import Image,ImageDraw,ImageFont
FD="C:/Windows/Fonts/"
def font(k,s):
    if k in("it","se"):
        f=ImageFont.truetype(FD+("SitkaVF-Italic.ttf" if k=="it" else "SitkaVF.ttf"),s)
        ax=f.get_variation_axes();f.set_variation_by_axes([(400 if b"eight" in a["name"] else min(a["maximum"],27)) for a in ax])
    else:
        f=ImageFont.truetype(FD+"bahnschrift.ttf",s);f.set_variation_by_axes([{"l":330,"m":430,"b":560}[k],100])
    return f
_f={}
def ft(k,s):
    if (k,s) not in _f:_f[k,s]=font(k,s)
    return _f[k,s]
def width(tx,k,s,tr=0):return ft(k,s).getlength(tx)+tr*len(tx)
class TextGL:
    items=None;tex={}
    @classmethod
    def get(c,F,tx,k,s,tr):
        key=(tx,k,s,tr)
        if key not in c.tex:
            f=ft(k,s);w=int(width(tx,k,s,tr))+40;h=int(s*2);im=Image.new("L",(w,h));d=ImageDraw.Draw(im)
            if tr:
                x=20
                for ch in tx:d.text((x,s*1.35),ch,255,f,anchor="ls");x+=f.getlength(ch)+tr
            else:d.text((20,s*1.35),tx,255,f,anchor="ls")
            t=F.ctx.texture((w,h),1,im.transpose(Image.FLIP_TOP_BOTTOM).tobytes(),alignment=1);t.filter=(9729,9729);t.repeat_x=t.repeat_y=False;c.tex[key]=t
        return c.tex[key]
    @classmethod
    def draw(c,F,t,B):
        if c.items is None:c.items=texts(F)
        for it in c.items:
            a,b=it["t"];fi=it.get("fi",.55);fo=it.get("fo",.6)
            if t<a or t>b:continue
            op=F.ss(a,a+fi,t)*(1-F.ss(b-fo,b,t))*it.get("op",1.)
            if op<.004:continue
            x,y=it["pos"](t) if callable(it["pos"]) else it["pos"];bl=(1-F.ss(a,a+fi*1.1,t))*2.2+F.ss(b-fo,b,t)*1.5
            if it.get("bar"):
                w,h=it["bar"];tx=c.bar(F);x0,x1,y0,y1=x,x+w*F.ss(a,a+fi*1.4,t),y-h/2,y+h/2;bl=0
            else:
                tx=c.get(F,it["tx"],it["k"],it["s"],it.get("tr",0));w,h=tx.size;w0=w-40
                x-={"l":20,"c":w/2,"r":w-20}[it.get("al","l")];y0=y-it["s"]*1.35;x0,x1,y1=x,x+w,y0+h
            tx.use(0);F.U(F.TX,r=(x0/F.W*2-1,1-y1/F.H*2,x1/F.W*2-1,1-y0/F.H*2),c=tuple(v*it.get("em",1.) for v in it.get("c",(.92,.86,.76))),op=op,bl=bl,px=(1/tx.width,1/tx.height));F.tvao.render(5)
    _b=None
    @classmethod
    def bar(c,F):
        if not c._b:c._b=F.ctx.texture((1,1),1,b"\xff",alignment=1)
        return c._b
IV=(.92,.86,.76);AM=(1.,.50,.17);DM=(.50,.47,.43)
def flow(F,rows,k,s,y,lh,times,cx,T1,**kw):
    """satirlari ortala, her kelimeyi kendi aninda getir"""
    o=[];n=0;sp=ft(k,s).getlength(" ")
    for r,row in enumerate(rows):
        ws=[width(w,k,s) for w in row];x=cx-(sum(ws)+sp*(len(row)-1))/2
        for w,l in zip(row,ws):
            tt=times[n] if isinstance(times,(list,tuple)) else times;o.append(dict(tx=w,k=k,s=s,pos=(x,y+r*lh),t=(tt-.08,T1),**kw));x+=l+sp;n+=1
    return o
R1=[["“İlk","ultra","zeki","makine,"],["insanlığın","yapması","gereken","son","icattır,"]]
R2=[["yeter","ki","makine,","onu","nasıl","kontrol","altında"],["tutacağımızı","bize","söyleyecek","kadar","uysal","olsun.”"]]
def texts(F):
    o=[];tw,t0,t1=F.tw,F.t0,F.t1;Q=58;LH=84;Y=300
    ea=F.CUT[0][0]-.30
    # A
    o.append(dict(tx="1965",k="se",s=120,al="c",pos=(960,360),t=(t0("a1")+.1,tw("a1",5)+.4),fi=.9))
    o.append(dict(tx="Irving John Good",k="it",s=66,al="c",pos=(960,340),t=(tw("a1",5)+.3,t0("a2")-.35)))
    o.append(dict(tx="matematikçi",k="m",s=27,tr=2,al="c",pos=(960,396),t=(tw("a1",5)+.6,t0("a2")-.35),c=DM))
    ts=[w[1] for w in F.L["a2"]["w"]][:9]
    o+=flow(F,R1,"it",Q,Y,LH,ts,960,ea)
    tb=tw("a3",len(F.L["a3"]["w"])-2)
    def bars(T,T1,op,step=.05):
        r=[];n=0;sp=ft("it",Q).getlength(" ")
        for i,row in enumerate(R2):
            ws=[width(w,"it",Q) for w in row];x=960-(sum(ws)+sp*(len(row)-1))/2
            for l in ws:r.append(dict(bar=(l,30),pos=(x,Y+(2+i)*LH-17),t=(T+n*step,T1[n] if isinstance(T1,list) else T1),fi=.35,fo=.25 if isinstance(T1,list) else .6,op=op,c=(.34,.17,.07)));x+=l+sp;n+=1
        return r
    o+=bars(tb-.1,ea,1.)
    # B
    lab=[("yaklaşık 400.000 yıl önce","Ateş",0,t0("b1")-.95,tw("b1",2)+.15),("MÖ 3200","Yazı",1,tw("b1",1)+.35,tw("b2",1)+.15),("1450","Matbaa",2,tw("b2",1)+.45,tw("b3",1)+.15),("1945","Bilgisayar",3,tw("b3",1)+.4,tw("b4",1)+.1),("2022","Konuşan makine",4,tw("b4",1)+.5,t1("b4")+.35)]
    for yr,nm,i,a,b in lab:
        p=lambda t,i=i,dy=0:(lambda q:(q[0],q[1]+dy))(F.proj(F.sceneB(t),(F.XS[i]+.95,1.62,0)))
        o.append(dict(tx=nm,k="se",s=92,pos=p,t=(a,b),fi=.4,fo=.35));o.append(dict(tx=yr,k="m",s=32,tr=1,pos=lambda t,p=p:(p(t)[0]+4,p(t)[1]+58),t=(a+.12,b),fi=.4,fo=.35,c=AM))
    # C
    o.append(dict(tx="zekâ patlaması",k="it",s=128,al="c",pos=(960,560),t=(tw("c4",2)-.05,t1("c4")+.95),fi=.35,fo=.5,em=1.3))
    # D
    def P(yr,h,dx,dy):return lambda t:(lambda q:(q[0]+dx,q[1]+dy))(F.proj(F.camD(t),(F.cx(yr),h,0)))
    e=t1("d5")+1.25
    o.append(dict(tx="Yapay zekânın iki denemeden birinde başardığı yazılım işleri",k="m",s=36,pos=(120,150),t=(t0("d2")+.3,e)))
    o.append(dict(tx="Aynı işin bir uzmandan aldığı süre",k="l",s=30,pos=(120,196),t=(tw("d2",8),e),c=DM))
    o.append(dict(tx="Kaynak: METR, Time Horizons",k="l",s=23,pos=(120,1010),t=(t0("d2")+.8,t1("d5")+.65),c=DM))
    for yr,mn,big,a,b,dx,dy in((2019.12,.05,"3 saniye",tw("d3",3)-.1,tw("d4",0)+.7,26,-112),(2023.2,3.99,"4 dakika",tw("d4",3)-.1,tw("d5",0)+.5,-150,-130)):
        o.append(dict(tx=str(int(yr)),k="m",s=34,pos=P(yr,mn/60*F.YF,dx+4,dy-86),t=(a-1.0,b),c=AM,fo=.4));o.append(dict(tx=big,k="se",s=88,pos=P(yr,mn/60*F.YF,dx,dy),t=(a,b),fi=.35,fo=.4))
    q=P(2026.1,12*F.YF,-60,30);o.append(dict(tx="12 saat",k="se",s=150,pos=lambda t:(q(t)[0]+110,q(t)[1]+60),t=(tw("d5",5)-.05,e),fi=.35));o.append(dict(tx="Şubat 2026",k="m",s=36,pos=lambda t:(q(t)[0]+116,q(t)[1]-72),t=(tw("d5",3),e),c=AM))
    for yr in(2020,2021,2022,2023,2024):o.append(dict(tx=str(yr),k="m",s=25,al="c",pos=P(yr,0,0,40),t=(t0("d2")+.4+(yr-2019)*.38,tw("d3",0)-.3),c=DM))
    for yr in(2019,2021,2023,2025):
        o.append(dict(tx=str(yr),k="m",s=25,al="c",pos=P(yr+(.12 if yr==2019 else 0),0,0,44),t=(tw("d5",1),e),c=DM))
    for hh in(3,6,9):o.append(dict(tx=f"{hh} saat",k="l",s=24,al="r",pos=P(2019.12,hh*F.YF,-60,8),t=(tw("d5",3),e),c=DM))
    # E
    k=[w[0] for w in F.L["e2"]["w"]].index("Olay") if "Olay" in [w[0] for w in F.L["e2"]["w"]] else 5
    O=lambda t:(lambda q:(q[0]-2,q[1]-8))(F.proj(F.sceneE(t),(0,0,0)))
    o.append(dict(tx="olay ufku",k="it",s=62,al="c",pos=O,t=(tw("e2",k)-.05,t1("e2")+.3),em=1.2))
    # G
    v=F.g3-.2
    for w,tx,xx in((0,"enerji",4.45),(2,"veri",5.35),(4,"yeni fikir",6.5)):
        from cizgi import S_
        o.append(dict(tx=tx,k="se",s=46,al="c",pos=lambda t,xx=xx:(lambda q:(q[0],q[1]-22))(F.proj(F.sceneG(t),(xx,S_(xx)+.50,0))),t=(tw("g2",w)+.05,v)))
    o.append(dict(tx="Temsilî eğri",k="l",s=23,pos=(120,1010),t=(t0("g1")+1.4,v),c=DM))
    e=F.CUT[6][0]-.10
    GP=lambda x,y,dx=0,dy=0:(lambda t:(lambda q:(q[0]+dx,q[1]+dy))(F.proj(F.sceneG(t),(x,y,0))))
    X=lambda yr:3.2+(yr-2025)*.128
    o.append(dict(tx="1.580",k="se",s=110,pos=GP(3.2,3.95),t=(tw("g3",0)+1.5,e),fi=.6));o.append(dict(tx="yapay zekâ araştırmacısı",k="m",s=34,pos=GP(3.2,3.95,4,54),t=(tw("g3",0)+1.9,e),c=IV))
    o.append(dict(tx="Makinelerin her işi insandan daha iyi ve daha ucuza yapması",k="l",s=30,pos=GP(3.2,3.95,4,112),t=(tw("g4",1),e),c=(.66,.62,.56)))
    o.append(dict(tx="%50 ihtimal",k="m",s=34,pos=GP(3.2,.85,4,-172),t=(tw("g5",0),e),c=AM))
    o.append(dict(tx="2042",k="se",s=190,pos=GP(3.2,.85,-6,0),t=(tw("g5",5)-.05,e),fi=.45,em=1.15))
    for yr in(2025,2035,2045,2055):o.append(dict(tx=str(yr),k="m",s=24,al="c",pos=GP(X(yr),.15,0,38),t=(tw("g5",0)+.3,e),c=DM))
    o.append(dict(tx="önceki ankette 2047",k="m",s=28,pos=GP(X(2047),.15,16,-52),t=(tw("g6",4)-.05,e),c=IV))
    o.append(dict(tx="Kaynak: AI Impacts uzman anketi, Aralık 2024",k="l",s=23,pos=(120,1010),t=(tw("g3",0)+1,e),c=DM))
    # H
    d=t0("h3")-.35;hs=[w[1] for w in F.L["h2"]["w"]]
    o+=flow(F,R1,"it",Q,Y-140,LH,t0("h1")+.2,960,d,c=IV,op=.5,fi=1.2,fo=.9)
    old=Y;hb=bars(t0("h1")+1.6,[x+.05 for x in hs],1.)
    for b in hb:b["pos"]=(b["pos"][0],b["pos"][1]-140);b["op"]=.7
    o+=hb
    o+=flow(F,R2,"it",Q,Y-140+2*LH,LH,hs,960,d,c=(1.,.74,.45),em=1.15,fo=.9)
    z=t1("h4")+1.1
    o.append(dict(tx="TEKİLLİK",k="se",s=118,tr=34,al="c",pos=(977,250),t=(z,F.DUR+1),fi=1.6))
    return o
