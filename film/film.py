import json,sys,subprocess,math,os,time
import numpy as np, moderngl
from PIL import Image,ImageDraw,ImageFont
from scipy.interpolate import PchipInterpolator as PC
Z=json.load(open("zaman.json",encoding="utf8"));L={o["id"]:o for o in Z["l"]};DUR=Z["sure"];FPS=30
W,H=1920,1080
def t0(i):return L[i]["t0"]
def t1(i):return L[i]["t1"]
def tw(i,k):return L[i]["w"][k][1]
def ss(a,b,x):x=min(max((x-a)/(b-a),0),1);return x*x*(3-2*x)
def lin(a,b,x):return min(max((x-a)/(b-a),0),1)
def K(*kv):
    x=[a for a,_ in kv];y=np.array([b for _,b in kv],float);p=PC(x,y,axis=0)
    return lambda t:p(min(max(t,x[0]),x[-1]))
def fr(x):return x-math.floor(x)
rng=np.random.default_rng(4)
# ---- sahne sinirlari (merkez, erime yarisi)
CUT=[(t0("b1")-1.15,.5),(t0("c1")-.5,.38),(t0("d1")-.45,.25),(t0("e1")-.65,.5),(t0("f1")-.55,.5),(t0("g1")-.6,.6),(t0("h1")-.7,.7)]
g3=t0("g3")
# ---- olcum verisi: METR benchmark_results_1_1.yaml, p50 (dakika)
MET=[(2019.12,.053778),(2020.41,.144057),(2022.20,.599247),(2023.20,3.987),(2024.70,20.33),(2024.93,38.83),(2025.15,60.39),(2025.60,203.0),(2025.90,293.0),(2026.10,718.8)]
_m=PC([a for a,_ in MET],np.log([b for _,b in MET]))
XF=1.55;YF=.78
def cx(y):return (y-2019.12)*XF
def cy(y):return np.exp(_m(y))/60*YF
# ================= kameralar =================
XS=[0,10,16.5,21,24.4]
bk=K((t0("b1")-1.8,-.1),(tw("b1",0)+1.0,.25),(tw("b1",3)+1.0,9.8),(tw("b2",0)+.6,10.25),(tw("b2",1)+.75,16.3),(tw("b3",0)+.55,16.7),(tw("b3",1)+.8,20.85),(tw("b4",0)+.5,21.15),(tw("b4",3)+.2,24.3),(t1("b4"),24.5),(t1("b4")+1.3,24.65))
def camA(t):
    e=ss(0,t1("a3")+1,t);s=ss(0,7,t);d=1.5+3.1*s-1.4*e;an=-.55+.95*lin(0,t1("a3")+2,t);return dict(ro=(d*math.sin(an),.40+.24*s-.12*e,d*math.cos(an)),ta=(0,.44+.50*s-.12*e,0),fov=2.0,ap=.03,fd=d)
def sceneA(t):
    f=ss(.3,2.4,t);end=t1("a3")+.4
    I=f*(1+.12*math.sin(t*7.1)*math.sin(t*3.3))
    return dict(P=[I*(1+3*ss(end,end+.9,t)),.30+.10*ss(0,6,t)-.0*t,I],**camA(t))
def sceneB(t):
    x=float(bk(t));v=float(bk(t+.05)-bk(t-.05))/.1
    push=ss(t1("b4")+.1,t1("b4")+1.2,t)
    d=3.05-.2*math.sin(t*.4)+min(abs(v)*.09,.9)-1.35*push
    ro=(x+.42-.2*push,1.72-.06*push,d);ta=(x+.62*(1-push),1.46+.10*push,0)
    n=[ss(1.0,0,abs(x-a)/6.5) if abs(x-a)<6.5 else 0 for a in XS]
    n[0]=max(n[0],0)*ss(t0("b1")-1.7,t0("b1")-.8,t);n=[a**1.5 for a in n]
    return dict(P=n+[lin(tw("b4",1)-.2,t1("b4")+.9,t)],ro=ro,ta=ta,fov=2.05,ap=.035,fd=d,roll=-.012*max(-3,min(3,v)))
zc=K((t0("c1")-1.2,-3.3),(t0("c2"),-2.55),(tw("c2",5),-1.7),(tw("c3",0)+.4,-.55),(tw("c3",6),1.5),(tw("c4",0),4.6),(tw("c4",2)+.4,9.5),(t1("c4")+.4,15.5),(t1("c4")+1.4,24.))
def sceneC(t):
    z=float(zc(t));a=1-ss(t0("c2")-1.,tw("c3",0)+.6,t);sp=min(float(zc(t+.05)-zc(t-.05))/.1,8)
    az=.75*a+.03*math.sin(t*.5);el=.42*a+.03*math.cos(t*.37);r=3.6
    ro=(r*math.sin(az)*math.cos(el),r*math.sin(el),r*math.cos(az)*math.cos(el))
    boom=ss(t1("c4")+.35,t1("c4")+1.25,t)
    return dict(P=[z,.35+.75*ss(t0("c2"),t0("c3"),t)+.12*sp,0,boom*8],ro=ro,ta=(0,0,0),fov=1.75-.12*sp/2,ap=.02*(1-ss(0,3,sp)),fd=2.9,roll=.10*(t-t0("c1"))*.3)
yk=K((t0("d1")-.6,2019.12),(tw("d3",0),2019.13),(tw("d3",3),2019.35),(tw("d4",0),2022.7),(tw("d4",3)+.1,2023.2),(tw("d5",0)-.35,2023.3),(tw("d5",1)+.3,2024.7),(tw("d5",3),2025.45),(tw("d5",5)+.15,2026.10))
def spD(t):y=float(yk(t));return cx(y),float(cy(y))+.02
def camD(t):
    x,y=spD(t);w=ss(t0("d2")-1.2,t0("d2")+1.6,t)*(1-ss(tw("d3",0)-1.3,tw("d3",0)+.2,t))
    up=ss(tw("d5",3),t1("d5")+.3,t);out=ss(tw("d5",0)-.5,tw("d5",4),t)
    d=3.3+3.6*w+10.2*out
    tx=(x+.55+2.2*w)*(1-out)+6.3*out;ty=(.42+.5*w)*(1-out)+4.25*out
    asc=ss(t1("d5")+.55,t1("d5")+2.4,t)
    return dict(ro=(tx-1.5+.6*out,.75+.5*w+1.6*out+asc*7,d),ta=(tx,ty+asc*22,0),fov=2.0,ap=.05*(1-out),fd=d)
def sceneD(t):
    x,y=spD(t);asc=ss(t1("d5")+.2,t1("d5")+1.9,t)
    return dict(P=[ss(t0("d1")-.5,t0("d1")+.8,t),x,y+asc*asc*26,1.+2.4*ss(tw("d5",4),t1("d5"),t)+6*(1-ss(t0("d1")-.6,t0("d1")+.9,t))],**camD(t))
def sceneE(t):
    a=t0("e1")-1.4;b=t1("e3")+1.2;q=ss(a,t0("e3")+1.5,t);f=ss(tw("e3",6),b,t);f=f*f
    r=27-10.5*q-14.6*f;th=.55+.35*(t-a)/(b-a)*2.0;el=.115+.05*math.sin((t-a)*.16)+.06*q-.05*f
    ro=np.array([r*math.sin(th)*math.cos(el),r*math.sin(el),r*math.cos(th)*math.cos(el)])
    rt=np.array([math.cos(th),0,-math.sin(th)])
    off=-3.4*ss(t0("e2")-1.4,t0("e2")+.8,t)*(1-ss(t0("e3")-.4,t0("e3")+2,t))
    return dict(P=[1.,1.],ro=tuple(ro),ta=tuple(-rt*off*1.),fov=2.1,ap=0,fd=10,roll=.16-.10*q)
FM=lambda t:ss(tw("f2",1)-.2,tw("f3",3)+.3,t)
def sceneF(t):
    m=FM(t);a=.25*(t-t0("f1"))
    d=5.4+1.4*m;return dict(P=[m],ro=(d*math.sin(a*.6*(1-.5*m)),.5+.9*m,d*math.cos(a*.6*(1-.5*m))),ta=(-1.0*(1-m)*math.cos(a*.6),0,1.0*(1-m)*math.sin(a*.6)),fov=2.0,ap=.10,fd=d)
def sceneG(t):
    s=ss(g3-.9,g3-.1,t);d=8.3-.4*lin(t0("g1"),g3,t)
    return dict(P=[1-s,-50,0,0],ro=(3.1,2.15,d),ta=(3.5,1.95,0),fov=2.0,ap=0,fd=d)
def sceneH(t):
    a=t0("h1")-1.4;q=lin(a,DUR,t);q=ss(0,1,q);e=ss(t0("h4"),t1("h4")+1.5,t);fin=1-ss(DUR-1.6,DUR-.1,t)
    d=4.4+7.2*q
    return dict(P=[(.62+.25*e)*ss(a,a+2.5,t)*fin,12.5,(.35+2.4*e)*fin,(.05+1.0*e)*fin],ro=(.9-3.0*q,.62+.55*q,d),ta=(-.10,1.95+1.5*q,0),fov=1.75,ap=.045,fd=d)
SC=[sceneA,sceneB,sceneC,sceneD,sceneE,sceneF,sceneG,sceneH];SH=[0,1,2,3,4,5,3,6];SUB=[8,10,8,8,6,14,8,10]
# ================= GL =================
ctx=moderngl.create_standalone_context(require=430)
VS="#version 430\nin vec2 p;void main(){gl_Position=vec4(p,0,1);}"
quad=ctx.buffer(np.array([-1,-1,3,-1,-1,3],"f4"))
src=open("sahne.glsl",encoding="utf8").read()
def full(fs):p=ctx.program(vertex_shader=VS,fragment_shader=fs);return p,ctx.vertex_array(p,[(quad,"2f","p")])
_pr={}
def sprog(i):
    if i not in _pr:_pr[i]=full(src.replace("#version 430",f"#version 430\n#define SCENE {i}",1))
    return _pr[i]
def U(p,**k):
    for n,v in k.items():
        if n in p:
            u=p[n]
            if n=="P": v=(list(map(float,v))+[0]*16)[:u.array_length]
            u.value=tuple(map(float,v)) if isinstance(v,(tuple,list,np.ndarray)) else v
# cizgi: ekran uzayinda genisleyen seritler
LINE=ctx.program(vertex_shader="""#version 430
in vec3 a;in vec3 b;in vec4 c;in float w;uniform mat4 M;uniform vec2 R,jit;out vec4 vc;out float s;out float ww;
void main(){vec2 k=vec2(gl_VertexID&1,(gl_VertexID>>1)&1);vec4 A=M*vec4(a,1),B=M*vec4(b,1);
 if(A.w<.05||B.w<.05){gl_Position=vec4(9,9,9,1);return;}
 vec2 pa=A.xy/A.w*R*.5,pb=B.xy/B.w*R*.5,d=pb-pa;float l=length(d);d=l>1e-4?d/l:vec2(1,0);vec2 n=vec2(-d.y,d.x);
 float px=w*R.y/1080.;ww=max(px,.8);float e=ww*3.;vec2 q=mix(pa,pb,k.x)+n*(k.y*2.-1.)*e;
 s=(k.y*2.-1.)*3.;vc=c*(px/ww);gl_Position=vec4((q-jit)/(R*.5),0,1);}""",
fragment_shader="#version 430\nin vec4 vc;in float s;in float ww;out vec4 o;void main(){o=vec4(vc.rgb*vc.a*exp(-s*s*1.6),1);}")
lbuf=ctx.buffer(reserve=11*4*20000);lvao=ctx.vertex_array(LINE,[(lbuf,"3f 3f 4f 1f/i","a","b","c","w")])
PART=ctx.program(vertex_shader=open("parca.glsl",encoding="utf8").read(),
fragment_shader="#version 430\nin vec3 col;out vec4 o;void main(){vec2 q=gl_PointCoord*2.-1.;float d=dot(q,q);if(d>1.)discard;o=vec4(col*(1.-d*d)*1.5,1);}")
pvao=ctx.vertex_array(PART,[])
TX=ctx.program(vertex_shader="""#version 430
in vec2 p;uniform vec4 r;out vec2 uv;void main(){uv=p;gl_Position=vec4(mix(r.xy,r.zw,p),0,1);}""",
fragment_shader="""#version 430
in vec2 uv;out vec4 o;uniform sampler2D t;uniform vec3 c;uniform float op,bl;uniform vec2 px;
void main(){float a=0.,w=0.;for(int i=-3;i<=3;i++)for(int j=-3;j<=3;j++){float k=exp(-float(i*i+j*j)*.22);a+=k*texture(t,uv+vec2(i,j)*px*bl).r;w+=k;}
 a=bl<.02?texture(t,uv).r:a/w;o=vec4(c,a*op);}""")
tq=ctx.buffer(np.array([0,0,1,0,0,1,1,1],"f4"));tvao=ctx.vertex_array(TX,[(tq,"2f","p")])
DOWN,dv=full("""#version 430
uniform sampler2D t;uniform vec2 px;uniform int first;out vec4 o;void main(){vec2 u=gl_FragCoord.xy*px;vec2 h=px*.5;vec3 c=vec3(0);float W=0.;
for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++){vec3 s=texture(t,u+vec2(i,j)*h*1.5).rgb;float w=(2.-abs(i))*(2.-abs(j));if(first==1)w/=1.+max(s.r,max(s.g,s.b))*.25;c+=s*w;W+=w;}o=vec4(c/W,1);}""")
UP,uv_=full("""#version 430
uniform sampler2D t,b;uniform vec2 px;uniform float k;out vec4 o;void main(){vec2 u=gl_FragCoord.xy*px;vec3 c=vec3(0);vec2 q=1./vec2(textureSize(t,0));
for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)c+=texture(t,u+vec2(i,j)*q).rgb*(2.-abs(i))*(2.-abs(j))/16.;o=vec4(texture(b,u).rgb+c*k,1);}""")
FIN,fv=full("""#version 430
uniform sampler2D t,b;uniform vec2 R;uniform float seed,ex,ca,fade;out vec4 o;
float h(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
vec3 aces(vec3 v){v=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777)*v;vec3 a=v*(v+.0245786)-.000090537,b=v*(.983729*v+.4329510)+.238081;
 return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*(a/b),0.,1.);}
void main(){vec2 u=gl_FragCoord.xy/R,c=u-.5;float r2=dot(c*vec2(R.x/R.y,1.),c*vec2(R.x/R.y,1.));vec2 k=c*r2*ca;
 vec3 x=vec3(texture(t,u+k).r,texture(t,u).g,texture(t,u-k).b);x=x*.90+texture(b,u).rgb*.040;
 x*=ex*mix(1.,.50,smoothstep(.12,1.05,r2));x=aces(x*1.75);
 x=x*vec3(1.0,.985,.965)+vec3(.0002,.0003,.0006);x=pow(x,vec3(1./2.2));
 float l=dot(x,vec3(.3,.6,.1));vec2 g=gl_FragCoord.xy;float n=(h(g+seed*91.7)+h(g*1.31+seed*37.1)-1.);x+=n*.030*(1.-.6*l);
 o=vec4(x*fade,1);}""")
def T(w,h,d="f2",c=4):
    x=ctx.texture((w,h),c,dtype=d);x.filter=(moderngl.LINEAR,moderngl.LINEAR);x.repeat_x=x.repeat_y=False;return x,ctx.framebuffer([x])
class Buf:
    def __init__(s,w,h):
        s.w,s.h=w,h;s.acc=T(w,h,"f4");s.mix=T(w,h,"f2");s.sub=T(w,h,"f2");s.out=T(w,h,"f1",3)
        s.d=[T(max(2,w>>(i+1)),max(2,h>>(i+1))) for i in range(7)];s.u=[T(max(2,w>>(i+1)),max(2,h>>(i+1))) for i in range(7)]
COPY,cv_=full("#version 430\nuniform sampler2D t;uniform vec2 px;uniform float k;out vec4 o;void main(){o=vec4(texture(t,gl_FragCoord.xy*px).rgb*k,1);}")
def mvp(c,asp):
    ro,ta=np.array(c["ro"],float),np.array(c["ta"],float);f=ta-ro;f/=np.linalg.norm(f);rl=c.get("roll",0)
    r=np.cross(f,[math.sin(rl),math.cos(rl),0]);r/=np.linalg.norm(r);u=np.cross(r,f);F=c["fov"];V=np.eye(4);V[0,:3],V[1,:3],V[2,:3]=r,u,-f;V[:3,3]=-V[:3,:3]@ro
    n,fa=.05,200;P=np.array([[F/asp,0,0,0],[0,F,0,0],[0,0,(fa+n)/(n-fa),2*fa*n/(n-fa)],[0,0,-1,0]]);return P@V
def proj(c,p,):
    q=mvp(c,W/H)@np.array([*p,1.]);return ((q[0]/q[3]*.5+.5)*W,(.5-q[1]/q[3]*.5)*H) if q[3]>.05 else (-9999,-9999)
AMB=(1.,.46,.13);IVO=(1.,.86,.68);STE=(.42,.60,.85)
from yazi import texts,TextGL
from cizgi import lines
def render(B,t,final=None,sub=1.):
    n_act=[]
    lo=0
    for i in range(8):
        a=CUT[i-1] if i else (-9,.01);b=CUT[i] if i<7 else (1e9,.01)
        w=ss(a[0]-(0 if i in(2,7) else a[1]),a[0]+a[1],t)*(1-ss(b[0]-b[1],b[0]+(0 if i in(1,6) else b[1]),t))
        if w>.002:n_act.append((i,w))
    B.mix[1].clear();R=(float(B.w),float(B.h))
    for i,wt in n_act:
        N=max(1,int(round(SUB[i]*sub)));B.acc[1].clear();ctx.enable(moderngl.BLEND)
        for k in range(N):
            ts=t+(k+.5)/N*.5/FPS-.25/FPS;c=SC[i](ts)
            g=1.32471795724;j=((.5+(k+1)/g)%1-.5,(.5+(k+1)/g/g)%1-.5);ra=math.sqrt((k+.5)/N);an=k*2.39996+t*3
            ln=(ra*math.cos(an),ra*math.sin(an));seed=fr(ts*7.77+k*.381)
            pr,va=sprog(SH[i]);ctx.blend_func=moderngl.ONE,moderngl.ONE;B.acc[1].use()
            U(pr,R=R,T=ts,seed=seed,jit=j,lens=ln,roll=0.,**{a:b for a,b in c.items() if a!="roll"});U(pr,roll=float(c.get("roll",0)))
            va.render()
            la=c.get("ap",0)
            if i in(3,6):
                a=lines(i,ts,sys.modules[__name__])
                if len(a):
                    a=np.asarray(a,"f4");lbuf.write(a.tobytes());LINE["M"].write(mvp(c,R[0]/R[1]).T.astype("f4").tobytes());U(LINE,R=R,jit=j);lvao.render(moderngl.TRIANGLE_STRIP,vertices=4,instances=len(a))
            if i in(0,5) or(i==6 and ts>g3-.6):
                ctx.enable(moderngl.PROGRAM_POINT_SIZE);U(PART,R=R,T=ts,jit=j,mode={0:2,5:0,6:1}[i],m=float(FM(ts)) if i==5 else ss(g3-.4,t1("g3")+.2,ts),
                  q=ss(tw("f3",3)-.2,t1("f3")+.1,ts),app=ss(t0("f1")-1.,t0("f1")+1.6,ts) if i else ss(.5,4,ts)*(.62-.30*ss(t0("a2")-1,t0("a2")+.5,ts)),fdist=float(c["fd"]),cap=.05 if i==5 else (.02 if i==0 else 0.),cpos=c["ro"])
                PART["M"].write(mvp(c,R[0]/R[1]).T.astype("f4").tobytes());pvao.render(moderngl.POINTS,vertices={0:2600,5:420000,6:1580}[i])
        ctx.blend_func=moderngl.ONE,moderngl.ONE;B.mix[1].use();B.acc[0].use(0);U(COPY,px=(1/R[0],1/R[1]),k=wt/N);cv_.render()
    # yazi
    B.mix[1].use();ctx.enable(moderngl.BLEND);ctx.blend_func=moderngl.SRC_ALPHA,moderngl.ONE_MINUS_SRC_ALPHA
    TextGL.draw(sys.modules[__name__],t,B)
    ctx.disable(moderngl.BLEND);s=B.mix[0]
    for i in range(7):
        B.d[i][1].use();s.use(0);U(DOWN,px=(1/B.d[i][0].width,1/B.d[i][0].height),first=int(i==0));dv.render();s=B.d[i][0]
    s=B.d[6][0]
    for i in range(5,-1,-1):
        B.u[i][1].use();s.use(0);B.d[i][0].use(1);U(UP,t=0,b=1,px=(1/B.u[i][0].width,1/B.u[i][0].height),k=.92);uv_.render();s=B.u[i][0]
    B.out[1].use();B.mix[0].use(0);s.use(1)
    U(FIN,t=0,b=1,R=R,seed=fr(t*3.137),ex=1.,ca=.0016,fade=ss(0,1.2,t)*(1-ss(DUR-.9,DUR-.05,t)));fv.render()
def read(B):return np.frombuffer(B.out[1].read(components=3,alignment=1),np.uint8).reshape(B.h,B.w,3)[::-1]
if __name__=="__main__":
    if sys.argv[1]=="kare":
        s=float(sys.argv[2]);B=Buf(int(W*s),int(H*s));im=[]
        for a in sys.argv[3:]:
            q=time.time();render(B,float(a));x=read(B);print(a,round(time.time()-q,2),flush=True);im.append(Image.fromarray(x));im[-1].save(f"kare/{float(a):07.2f}.png")
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]);out=sys.argv[4];s=float(sys.argv[5]) if len(sys.argv)>5 else 1.;su=float(sys.argv[6]) if len(sys.argv)>6 else 1.
        B=Buf(int(W*s),int(H*s));p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{B.w}x{B.h}","-r",str(FPS),"-i","-","-c:v","h264_nvenc","-preset","p5","-tune","hq","-rc","vbr","-cq","17","-b:v","0","-maxrate","60M","-bufsize","120M","-bf","3","-profile:v","high","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-vf","scale=out_color_matrix=bt709",out],stdin=subprocess.PIPE)
        q=time.time()
        for f in range(a,b):
            render(B,f/FPS,sub=su);p.stdin.write(read(B).tobytes())
            if f%60==0:print(f,round(time.time()-q,1),flush=True)
        p.stdin.close();p.wait();print("bitti",out,round(time.time()-q,1))
