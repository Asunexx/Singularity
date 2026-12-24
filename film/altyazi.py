import json
z=json.load(open('zaman.json',encoding='utf8'))
def f(t):h,m=int(t//3600),int(t//60)%60;return f"{h:02}:{m:02}:{int(t%60):02},{int(t%1*1000):03}"
def bol(a,h):
    ws=a.split();b=min(range(1,len(ws)),key=lambda i:abs(len(' '.join(ws[:i]))-len(a)/2)-(h if ws[i-1][-1] in ',.:?' else 0));return ' '.join(ws[:b]),' '.join(ws[b:])
o=[]
for l in z['l']:
    a=l['alt'];t=l['t0'];e=l['t1']+.25;ps=bol(a,12) if len(a)>84 else [a];n=sum(map(len,ps))
    for p in ps:
        d=(e-t if p is ps[-1] else (e-l['t0'])*len(p)/n);o.append((t,t+d,'\n'.join(bol(p,6)) if len(p)>42 else p));t+=d
open('../Tekillik.srt','w',encoding='utf-8').write('\n'.join(f"{i+1}\n{f(a)} --> {f(b)}\n{q}\n" for i,(a,b,q) in enumerate(o)))
