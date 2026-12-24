// Ortak baslik: tum sahneler bu dosyadan SCENE tanimiyla derlenir
#version 430
out vec4 o;
uniform vec2 R; uniform float T,u,ap,fd,seed; // T: film sn, u: sahne sn
uniform vec2 jit,lens; uniform vec3 ro,ta; uniform float fov,roll;
uniform float P[16];
#define PI 3.14159265
#define sat(x) clamp(x,0.,1.)
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
vec3 h33(vec3 p){p=fract(p*vec3(.1031,.1030,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx);}
float n3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
 mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+1.),f.x),f.y),f.z);}
float fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*n3(p);p=p*2.03+7.1;a*=.5;}return s;}
float sdBox(vec3 p,vec3 b){vec3 q=abs(p)-b;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.);}
float sdCap(vec3 p,vec3 a,vec3 b,float r){vec3 pa=p-a,ba=b-a;return length(pa-ba*sat(dot(pa,ba)/dot(ba,ba)))-r;}
float sdCyl(vec3 p,float h,float r){vec2 d=abs(vec2(length(p.xz),p.y))-vec2(r,h);return min(max(d.x,d.y),0.)+length(max(d,0.));}
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float frameBox(vec3 p,vec3 b,float e){p=abs(p)-b;vec3 q=abs(p+e)-e;
 return min(min(length(max(vec3(p.x,q.y,q.z),0.))+min(max(p.x,max(q.y,q.z)),0.),
 length(max(vec3(q.x,p.y,q.z),0.))+min(max(q.x,max(p.y,q.z)),0.)),
 length(max(vec3(q.x,q.y,p.z),0.))+min(max(q.x,max(q.y,p.z)),0.));}
void cam(out vec3 O,out vec3 D){
 vec2 p=(2.*(gl_FragCoord.xy+jit)-R)/R.y;
 vec3 f=normalize(ta-ro),r=normalize(cross(f,vec3(sin(roll),cos(roll),0))),U=cross(r,f);
 D=normalize(p.x*r+p.y*U+fov*f);
 vec3 F=ro+D*(fd/dot(D,f)); O=ro+ap*(lens.x*r+lens.y*U); D=normalize(F-O);}
const vec3 AMB=vec3(1.,.46,.13), IVO=vec3(1.,.86,.68), STE=vec3(.42,.60,.85);
float ggx(vec3 n,vec3 v,vec3 l,float r){vec3 h=normalize(v+l);float a=r*r,a2=a*a,nh=sat(dot(n,h)),d=nh*nh*(a2-1.)+1.;
 float k=(r+1.)*(r+1.)/8.,nl=sat(dot(n,l)),nv=sat(dot(n,v))+1e-3;
 return a2/(PI*d*d+1e-5)/(4.*(nv*(1.-k)+k)*(nl*(1.-k)+k));}

#if SCENE==0
// ---------- A: kivilcim, islak karanlik zemin ----------
// P0 kivilcim siddeti, P1 yukseklik, P2 sis
vec3 spark(){return vec3(.05*sin(T*.7),P[1]+.03*sin(T*1.3),0.);}
float wave(vec2 p){float w=0.;vec3 s=spark();float d=length(p-s.xz);
 w+=.010*sin(d*9.-T*3.)*exp(-d*.35);w+=.012*fbm(vec3(p*1.2,T*.12));w+=.004*fbm(vec3(p*6.,T*.3));return w;}
vec3 emit(vec3 O,vec3 D,float mx){ // nokta isik etrafinda ince sis: analitik + gurultu
 vec3 s=spark(),c=vec3(0);float b=dot(s-O,D);float d2=dot(s-O,s-O)-b*b;
 float h=sqrt(max(d2,1e-6));float I=(atan((mx-b)/h)+atan(b/h))/h;
 c+=AMB*I*.012*P[2];
 if(b>0.&&b<mx){c+=mix(AMB,IVO,.5)*P[0]*(.00010/(d2+.00002)+.0012/(d2+.004));}
 // toz
 for(int i=0;i<26;i++){float t=mix(.4,min(mx,9.),(float(i)+h21(gl_FragCoord.xy+seed*7.))/26.);vec3 q=O+D*t;
  float l=1./(1.+9.*dot(q-s,q-s));c+=AMB*l*.05*P[2]*pow(fbm(q*1.6+vec3(0,-T*.10,T*.05)),2.5)*min(mx,9.)/6.;}
 return c;}
vec3 render(vec3 O,vec3 D){
 float t=D.y<0.?-O.y/D.y:1e3;vec3 c=vec3(0);
 if(t<60.){vec3 q=O+D*t;vec2 e=vec2(.004,0);float w=wave(q.xz);
  vec3 n=normalize(vec3(-(wave(q.xz+e.xy)-w)/e.x,1.,-(wave(q.xz+e.yx)-w)/e.x));
  vec3 r=reflect(D,n);r.y=abs(r.y);float F=.04+.96*pow(1.-sat(-dot(D,n)),5.);
  vec3 s=spark(),L=s-q;float d=length(L);L/=d;
  c+=emit(q,r,30.)*F*1.6;
  c+=AMB*P[0]*.05*sat(dot(n,L))/(d*d+.1)*(.03+.12*fbm(vec3(q.xz*5.,3.)));
  c*=exp(-t*.05);}
 return c+emit(O,D,min(t,30.));}

#elif SCENE==1
// ---------- B: icatlar koridoru ----------
// P0..P4 nesne isiklari, P5 daktilo/ekran satir ilerlemesi
const float XS[5]=float[5](0.,10.,16.5,21.,24.4);
int mat;
float glyphs(vec2 p,float s){vec2 g=floor(p*s),f=fract(p*s);float r=h21(g+.7);
 float a=r*3.;float w=smoothstep(.20,.12,abs((f.x-.5)*cos(a)+(f.y-.5)*sin(a)))*step(.18,r)*step(length(f-.5),.40);
 float k=smoothstep(.22,.1,length(f-vec2(.35,.6)))*step(.4,r);return max(w,k);}
float letterA(vec2 p){p.x=abs(p.x);float d=abs(dot(p-vec2(.0,.42),normalize(vec2(.84,.30))))-.055;
 d=max(d,abs(p.y)-.36);float b=max(abs(p.y+.10)-.04,p.x-.2);float s=max(abs(p.y+.34)-.035,abs(p.x-.29)-.13);return min(min(d,b),s);}
vec2 U(vec2 a,vec2 b){return a.x<b.x?a:b;}
vec2 map(vec3 p){
 vec2 r=vec2(p.y+.0,0.);
 // kaideler
 float dk=1e3;int k=0;for(int i=0;i<5;i++){float d=abs(p.x-XS[i]);if(d<dk){dk=d;k=i;}}
 vec3 q=p-vec3(XS[k],0,0);
 r=U(r,vec2(sdBox(q-vec3(0,.45,0),vec3(.62,.45,.62)-.015)-.015,1.));
 q.y-=.9;
 if(k==0){ // odunlar
  for(int i=0;i<5;i++){float a=float(i)*2.*PI/5.+.3;vec3 b=vec3(cos(a),0,sin(a));
   vec3 w=q;float n=.02*n3(w*vec3(14.));
   r=U(r,vec2((sdCap(w,b*.42+vec3(0,.05,0),-b*.05+vec3(0,.34,0),.055)-n)*.8,2.));}
  for(int i=0;i<9;i++){float a=float(i)*2.*PI/9.;r=U(r,vec2((length((q-vec3(cos(a)*.48,.04,sin(a)*.48))*vec3(1,1.3,1))-.075-.03*n3(q*9.))*.7,3.));}
 }else if(k==1){ // kil tablet
  vec3 w=q-vec3(0,.52,0);w.yz=rot(-.20)*w.yz;w.xz=rot(.12*sin(T*.2))*w.xz;
  float d=sdBox(w,vec3(.36,.46,.07))-.05;d+=.010*(fbm(w*7.)-.5);
  float ln=fract(w.y*9.);float g=glyphs(vec2(w.x*1.0,w.y)+3.,13.)*step(abs(w.x),.35)*step(abs(w.y),.44);
  if(abs(w.z)>.08)d+=.022*g;
  r=U(r,vec2(d*.6,4.));
 }else if(k==2){ // hurufat blogu
  vec3 w=q-vec3(0,.02,0);w.xz=rot(.45+.1*sin(T*.15))*w.xz;
  float d=sdBox(w-vec3(0,.30,0),vec3(.30,.30,.30))-.012;
  d=max(d,-(length(vec2(w.y-.16,w.z-.32))-.05));
  vec2 lp=vec2(w.x,w.y-.30);float fa=max(letterA(lp/.62)*.62,abs(w.z-.33)-.035);
  r=U(r,vec2(d,5.));r=U(r,vec2(fa*.8,6.));
  vec3 z=w-vec3(.62*sign(w.x),0,0);
 }else if(k==3){ // vakum tupu
  vec3 w=q;r=U(r,vec2(min(sdCyl(w-vec3(0,.06,0),.06,.25)-.01,sdCyl(w-vec3(0,.21,0),.11,.185)-.008),7.));
  float gl=smin(sdCap(w,vec3(0,.3,0),vec3(0,.82,0),.21),length(w-vec3(0,1.02,0))-.05,.12);
  r=U(r,vec2(abs(gl)+.004+step(0.,-gl)*.0,8.));
  float a=atan(w.z,w.x);
  float pl=max(abs(length(w.xz)-.115)-.006,abs(w.y-.55)-.20);pl=max(pl,-(abs(w.x)-.035));r=U(r,vec2(pl,7.));
  float fl=length(vec2(length(w.xz)-.035,mod(w.y,.035)-.0175))-.006;fl=max(fl,abs(w.y-.55)-.19);r=U(r,vec2(fl*.8,9.));
  r=U(r,vec2(max(length(w.xz)-.17,abs(w.y-.78)-.008),7.));r=U(r,vec2(max(length(w.xz)-.17,abs(w.y-.32)-.008),7.));
 }else{ // konusan makine: ince monolit, isikli satirlar
  vec3 w=q-vec3(0,.66,0);w.xz=rot(.10*sin(T*.25))*w.xz;
  r=U(r,vec2(sdBox(w,vec3(.36,.62,.03))-.012,10.));
 }
 return r;}
vec3 nor(vec3 p){vec2 e=vec2(.0012,-.0012);return normalize(e.xyy*map(p+e.xyy).x+e.yyx*map(p+e.yyx).x+e.yxy*map(p+e.yxy).x+e.xxx*map(p+e.xxx).x);}
vec2 march(vec3 O,vec3 D,float mx,int n,bool glass){float t=.02;for(int i=0;i<n;i++){vec2 h=map(O+D*t);
  if(!glass&&h.y==8.){t+=max(h.x,.03);continue;}
  if(h.x<.0008*(1.+t*.3))return vec2(t,h.y);t+=h.x*.9;if(t>mx)break;}return vec2(-1);}
float shadow(vec3 p,vec3 l,float mx){float t=.03,s=1.;for(int i=0;i<28;i++){vec2 q=map(p+l*t);if(q.y==8.){t+=.05;continue;}float h=q.x;s=min(s,9.*h/t);t+=clamp(h,.03,.35);if(s<.01||t>mx)break;}return sat(s);}
float ao(vec3 p,vec3 n){float a=0.,s=1.;for(int i=1;i<5;i++){float h=.05*float(i);a+=(h-map(p+n*h).x)*s;s*=.7;}return sat(1.-2.2*a);}
vec3 screen(vec2 p){ // monolit yuzundeki satirlar
 float y=(.52-p.y)/.085;float i=floor(y),f=fract(y);if(i<0.||i>11.)return vec3(0);
 float len=.24+.30*h11(i+3.);if(mod(i,4.)==3.)len*=.45;float pr=sat(P[5]*12.-i);
 float x=(p.x+.29);float on=step(0.,x)*step(x,len*pr)*step(abs(f-.5),.17);
 float cur=step(abs(x-len*pr-.012),.012)*step(abs(f-.5),.3)*step(0.001,pr)*step(pr,.999);
 float wd=step(.16,fract(x*9.+h11(i)*5.+.3*sin(x*40.)));
 return (mod(i,8.)<4.?IVO:AMB)*(on*wd*1.6+cur*5.);}
vec3 flame(vec3 O,vec3 D,float mx){vec3 c=vec3(0),b=vec3(XS[0],1.08,0);float tb=dot(b+vec3(0,.4,0)-O,D);if(P[0]<.01||length(O+D*tb-b-vec3(0,.4,0))>1.2)return c;
 float t0=max(tb-.7,0.),dt=1.4/44.;t0+=dt*h21(gl_FragCoord.xy+seed*3.);
 for(int i=0;i<44;i++){float t=t0+dt*float(i);if(t>mx)break;vec3 q=O+D*t-b;float y=q.y;
  vec3 n=vec3(q.x*3.4,q.y*1.9-T*2.4,q.z*3.4);float f=fbm(n);float f2=fbm(n*2.1+4.);
  float rr=length(q.xz+(vec2(f,f2)-.48)*.5*sat(y+.1));float rad=.25*sat(1.-y*.85)*smoothstep(-.12,.12,y);
  float d=sat((rad-rr)*7.+(f-.5)*1.2)*step(-.1,y)*step(y,1.25)*sat(1.3-y);
  c+=mix(vec3(1.,.20,.03),vec3(1.,.62,.24),sat(d*1.3-y*.25))*d*d*dt*26.;}
 return c*P[0];}
vec3 shade(vec3 p,vec3 D,float m,vec3 n){
 vec3 al=vec3(.03);float ro=.5,me=0.;vec3 em=vec3(0);
 int k=0;float dk=1e3;for(int i=0;i<5;i++){float d=abs(p.x-XS[i]);if(d<dk){dk=d;k=i;}}
 if(m==0.){float g=fbm(vec3(p.xz*1.3,1.));al=vec3(.028,.026,.025)*(.6+.8*g);ro=.18+.25*g;
  // yil cizgileri
  float x=p.x;float w=smoothstep(.012,.004,abs(fract(x*2.+.5)-.5)*.5)*step(1.15,p.z)*step(p.z,1.32+.22*step(abs(fract(x*.4+.05)-.05),.03));em+=mix(IVO,AMB,.4)*w*.30;}
 if(m==1.){al=vec3(.034,.032,.031)*(.55+.9*fbm(p*5.)*fbm(p*vec3(2.,9.,2.))*2.);ro=.42;}
 if(m==2.){float b=fbm(p*vec3(11.));al=mix(vec3(.03,.018,.012),vec3(.16,.09,.05),b);ro=.9;em+=vec3(1.,.22,.04)*pow(sat(n3(p*13.+T*.4)-.45),2.)*7.*P[0]*smoothstep(1.35,1.0,p.y);}
 if(m==3.){al=vec3(.12,.115,.11)*(.5+n3(p*17.));ro=.85;}
 if(m==4.){al=vec3(.20,.105,.055)*(.55+.7*fbm(p*8.));ro=.8;}
 if(m==5.||m==6.){float s=fbm(p*vec3(3.,30.,3.));al=m==5.?vec3(.30,.29,.28)*(.6+.6*s):vec3(.75,.72,.68);ro=m==5.?.38:.22;me=1.;}
 if(m==7.){al=vec3(.35,.33,.31);ro=.3;me=1.;}
 if(m==9.){em=vec3(1.,.38,.09)*9.*P[3]*(.85+.15*sin(T*31.));al=vec3(0);}
 if(m==10.){al=vec3(.012);ro=.12;vec3 w=p-vec3(XS[4],1.56,0);w.xz=rot(.10*sin(T*.25))*w.xz;if(w.z>.03)em=screen(w.xy)*P[4];}
 vec3 c=em;float A=ao(p,n);
 vec3 f0=mix(vec3(.04),al,me);vec3 df=al*(1.-me);
 for(int i=max(k-1,0);i<=min(k+1,4);i++){if(P[i]<.004)continue;
  // tepeden dar spot + nesnenin kendi isigi
  vec3 lp=vec3(XS[i]-.9,4.6,1.9);vec3 L=lp-p;float d=length(L);L/=d;
  vec3 ax=normalize(vec3(XS[i],.9,0)-lp);float sp=smoothstep(.955,.985,dot(-L,ax));
  float nl=sat(dot(n,L));if(nl*sp>0.){float s=shadow(p+n*.004,L,d);
   c+=(df/PI+f0*ggx(n,-D,L,ro))*nl*sp*s*IVO*330./(d*d)*P[i];}
  vec3 lq=vec3(XS[i],i==0?1.5+.05*sin(T*9.)+.03*sin(T*23.):1.45,i==4?.35:(i==3?.0:.9));float g=i==0?5.:(i==3?1.6:(i==4?1.0:0.));
  if(g>0.&&m!=10.){L=lq-p;d=length(L);L/=d;nl=sat(dot(n,L));float s=i==0?shadow(p+n*.004,L,max(d-.3,.05)):1.;c+=(df/PI+f0*ggx(n,-D,L,max(ro,.3)))*nl*s*(i==4?IVO:AMB)*g*P[i]/(d*d+.05)*(i==0?.9+.1*sin(T*17.)*sin(T*7.3):1.);}
  // arkadan soguk kenar isigi
  vec3 rl=normalize(vec3(.5,.35,-1.));float rn=pow(1.-sat(dot(n,-D)),3.)*sat(dot(n,rl)+.2);if(m!=0.)c+=STE*rn*1.1*P[i]*(i==k?1.:0.)*(al+.05)*4.;
 }
 c+=(df+f0*.3)*vec3(.35,.45,.6)*.16*A;
 return c*mix(A,1.,.3);}
vec3 beam(vec3 O,vec3 D,float mx){vec3 c=vec3(0);float j=h21(gl_FragCoord.xy+seed);mx=min(mx,16.);
 for(int i=0;i<22;i++){float t=mx*(float(i)+j)/22.;vec3 q=O+D*t;
  for(int k=0;k<5;k++){if(P[k]<.01||abs(q.x-XS[k])>3.)continue;vec3 lp=vec3(XS[k]-.9,4.6,1.9),L=lp-q;float d=length(L);
   float s=smoothstep(.955,.99,dot(-L/d,normalize(vec3(XS[k],.9,0)-lp)));c+=IVO*s*P[k]*(.35+.9*fbm(q*1.3+vec3(T*.06,-T*.03,0)))/(d*d+.4)*mx/22.*.24;}}
 return c;}
vec3 render(vec3 O,vec3 D){
 vec3 c=vec3(0);vec2 g=march(O,D,30.,150,true);float mxx=g.x<0.?30.:g.x;vec3 add=vec3(0);
 if(g.y==8.){vec3 p=O+D*g.x,n=nor(p);float F=.04+.96*pow(1.-abs(dot(n,D)),2.5);vec3 lp=normalize(vec3(-.9,3.,1.9));
  add+=IVO*P[3]*(pow(sat(dot(reflect(D,n),lp)),90.)*5.+F*.05)+STE*F*.30*P[3];g=march(p+D*.03,D,30.,110,false);if(g.x>0.)g.x+=mxx+.03;mxx=g.x<0.?30.:g.x;}
 if(g.x>0.){vec3 p=O+D*g.x,n=g.y==0.?vec3(0,1,0):nor(p);
  if(g.y==0.){n=normalize(n+.012*vec3(n3(p*vec3(9,1,9))-.5,0,n3(p*vec3(9,1,9)+9.)-.5));}
  c=shade(p,D,g.y,n);
  if(g.y==0.||g.y==10.||g.y==1.){vec3 r=reflect(D,n);r=normalize(r+(.045*(h33(vec3(gl_FragCoord.xy,seed*13.))-.5)));float F=.045+.95*pow(1.-sat(-dot(D,n)),5.);
   vec2 h=march(p+n*.01,r,14.,70,false);vec3 rc=vec3(0);if(h.x>0.){vec3 q=p+r*h.x;rc=shade(q,r,h.y,h.y==0.?vec3(0,1,0):nor(q));}
   rc+=flame(p,r,h.x<0.?20.:h.x);c+=rc*F*1.3;}
  c*=exp(-g.x*.045);}
 c+=add+flame(O,D,mxx)+beam(O,D,mxx);return c;}

#elif SCENE==2
// ---------- C: ic ice makineler, sonsuz yakinlasma ----------
// P0 zoom (seviye), P1 cekirdek isik, P2 acilma, P3 patlama
const float S=2.35;
float lvl;
float shell(vec3 p,float id){ // tek makine kabugu, yaricapi 1
 float d=frameBox(p,vec3(1.),.055)-.008;
 vec3 a=abs(p);if(a.y>a.x)a.xy=a.yx;if(a.z>a.x)a.xz=a.zx; // a.x en buyuk eksen
 vec2 f=a.yz;float r=length(f);
 // yuzey paneli: ortasi yuvarlak acik
 float pl=max(abs(a.x-.93)-.018,max(f.x,f.y)-.94);
 float hole=.60;pl=max(pl,hole-r);
 float ang=atan(f.y,f.x);
 // panel girinti deseni
 vec2 g=abs(fract(f*5.+.5)-.5);pl+=.010*smoothstep(.44,.48,max(g.x,g.y));
 d=min(d,pl);
 // halka ve kollar
 float rg=length(vec2(r-.60,a.x-.95))-.030;d=min(d,rg);
 float rg2=max(abs(r-.70)-.012,abs(a.x-.965)-.02);d=min(d,rg2);
 float an=(fract(ang/(PI/2.)*4.+.5)-.5)*(PI/2.)/4.;vec2 pq=r*vec2(cos(an),sin(an));
 float bolt=length(vec3(pq-vec2(.77,0.),a.x-.955)*vec3(1,1,1))-.022;d=min(d,bolt);
 // ice uzanan kirisler
 float st=max(max(abs(pq.x-.60)-.012,abs(pq.y)-.02),abs(a.x-.80)-.15);d=min(d,st);
 return d;}
vec2 map(vec3 p){
 float z=fract(P[0]);float base=floor(P[0]);
 float s=pow(S,z);p/=s; // s buyudukce kabuk disari cikar
 float d=1e3,sc=s,m=0.;
 p*=1./(S*S);sc*=S*S; 
 for(int i=0;i<8;i++){float id=base+float(i);float a=.34*id;
  vec3 q=p;if(id<-.5){p*=S;sc/=S;continue;}q.xy=rot(a+T*.07*(mod(id,2.)*2.-1.))*q.xy;
  if(length(p)<2.2){float e=shell(q,id)*sc;if(e<d){d=e;m=id;}}else{float e=(length(p)-1.75)*sc;if(e<d){d=e;m=id;}}
  p*=S;sc/=S;}
 return vec2(d,m);}
vec3 nor(vec3 p,float e0){vec2 e=vec2(e0,-e0);return normalize(e.xyy*map(p+e.xyy).x+e.yyx*map(p+e.yyx).x+e.yxy*map(p+e.yxy).x+e.xxx*map(p+e.xxx).x);}
vec3 render(vec3 O,vec3 D){
 float t=.01+.03*h21(gl_FragCoord.xy+seed),gl=0.;vec2 h;bool hit=false;
 for(int i=0;i<150;i++){vec3 p=O+D*t;h=map(p);if(h.x<.0007*t+.00004){hit=true;break;}t+=h.x*.75;if(t>40.)break;}
 vec3 c=vec3(0);float core=length(cross(O,D));float b=-dot(O,D);
 if(hit){vec3 p=O+D*t;float r=length(p);vec3 n=nor(p,.0006*t+.00003);
  vec3 L=-p/r;float ns=n3(p/r*24.+h.y*7.);float tn=h11(h.y*1.7);
  vec3 al=mix(vec3(.30,.28,.26),vec3(.20,.22,.25),tn);float ro=.28+.22*ns;
  float occ=1.;for(int i=1;i<5;i++){float e=.06*float(i)*r;occ-=max(0.,e-map(p+n*e).x)/r*1.7;}occ=sat(occ);
  float sh=1.;float st=.03*r;for(int i=0;i<26;i++){float q=map(p+n*.003*r+L*st).x;sh=min(sh,12.*q/st);st+=max(q,.02*r);if(sh<.02||st>r*.97)break;}sh=sat(sh);
  float at=1./(1.+.35*r*r);
  c+=(al*.25/PI+al*ggx(n,-D,L,ro))*sat(dot(n,L))*sh*mix(AMB,IVO,.35)*46.*P[1]*at;
  vec3 K=normalize(vec3(.5,.8,.4));c+=(al*.2+al*ggx(n,-D,K,ro+.1))*sat(dot(n,K))*STE*2.0*occ;
  vec3 K2=normalize(vec3(-.8,-.1,.6));c+=al*ggx(n,-D,K2,ro)*sat(dot(n,K2))*vec3(1.,.8,.6)*1.3*occ;
  vec3 rf=reflect(D,n);c+=al*mix(vec3(.02,.025,.035),AMB*.5*P[1],pow(sat(dot(rf,L)),3.))*occ;
  c*=mix(.25,1.,occ);c*=exp(-t*.10);}
 // cekirdek
 float vis=hit&&t<b?0.:1.;float R0=.035;
 c+=mix(AMB,IVO,.45)*P[1]*(vis*.0016/(core*core+.00006)*.5+.012/(core+.05));
 // hacimsel isik: kabuk bosluklarindan
 float v=0.;float mx=min(t,7.);for(int i=0;i<18;i++){float q=mx*(float(i)+h21(gl_FragCoord.xy+seed*5.))/18.;vec3 p=O+D*q;float r=length(p);
  float s=1.;float st=.06*r;for(int j=0;j<7;j++){float e=map(p*(1.-st/r)).x;s=min(s,14.*e/r);st+=max(e*1.5,.09*r);if(st>r*.95)break;}v+=sat(s)/(r*r+.12)*mx/18.;}
 c+=AMB*v*(hit?.065:.02)*P[1];
 c+=vec3(1.,.8,.6)*P[3]*(.05+.6*exp(-core*1.6));
 return c;}

#elif SCENE==3
// ---------- D/G: grafik zemini (cizgiler ayrica eklenir) ----------
// P0 zemin, P1 kivilcim x, P2 kivilcim y, P3 siddet
vec3 render(vec3 O,vec3 D){vec3 c=vec3(.0035,.004,.0055)*(.6+.8*sat(D.y+.3));vec3 s=vec3(P[1],P[2],0);
 float t=D.y<0.?-(O.y+.02)/D.y:1e3;float mx=min(t,60.);
 if(t<80.){vec3 q=O+D*t;float n=fbm(vec3(q.xz*2.,0.));vec3 L=s-q;float d2=dot(L,L);
  float fx=max(fwidth(q.x),.001);float gx=smoothstep(.006+t*.0012,.0,abs(fract(q.x+.5)-.5))*exp(-abs(q.z)*.35);
  float gz=smoothstep(.006+t*.0012,.0,abs(fract(q.z+.5)-.5))*exp(-abs(q.z)*.35);
  c+=(vec3(.10,.115,.14)*max(gx,gz)*.35+vec3(.010)*n)*P[0]*exp(-t*.055);
  c+=AMB*P[3]*.12*(.12+.5*n)/(d2+.35)*exp(-t*.03);
  vec3 r=vec3(D.x,-D.y,D.z);float b=dot(s-q,r);float dd=dot(s-q,s-q)-b*b;if(b>0.)c+=AMB*P[3]*.0022/(dd+.004)*(.08+.9*pow(1.-sat(-D.y),4.));}
 float b=dot(s-O,D),dd=dot(s-O,s-O)-b*b;float h=sqrt(max(dd,1e-6));
 c+=AMB*P[3]*.010*(atan((mx-b)/h)+atan(b/h))/h*(.6+.8*fbm(O+D*b));
 if(b>0.&&b<t+.1)c+=mix(AMB,IVO,.6)*P[3]*.0009/(dd+.00012);
 return c;}

#elif SCENE==4
// ---------- E: kara delik (Schwarzschild, rs=1) ----------
// P0 disk parlakligi, P1 yildiz, P2 soguma
vec3 stars(vec3 d){vec3 c=vec3(0);for(int k=0;k<3;k++){float s=90.+float(k)*110.;vec3 q=d*s,i=floor(q);vec3 r=h33(i+float(k)*31.);
  float m=step(.988-.004*float(k),r.x);vec3 f=fract(q)-.5-(r-.5)*.5;float z=exp(-dot(f,f)*38.);c+=m*z*mix(vec3(.6,.75,1.),vec3(1.,.8,.55),r.y)*(.3+3.*r.z*r.z*r.z);}
 float mw=exp(-pow(dot(d,normalize(vec3(.35,.86,.36)))*3.1,2.));float f=fbm(d*3.6+2.);float g=fbm(d*9.);
 c+=mw*(vec3(.030,.026,.030)*pow(f*1.6,3.)+vec3(.05,.028,.014)*pow(g*1.5,5.))*(1.-.75*smoothstep(.46,.68,fbm(d*5.+9.)));return c*P[1];}
vec4 disk(vec3 p,vec3 v){float r=length(p.xz);if(r<2.6||r>13.)return vec4(0);
 float a=atan(p.z,p.x);float w=1.9/pow(r,1.5);
 float s=0.;for(int k=0;k<2;k++){float ph=fract(T*.045+float(k)*.5);float aa=a+w*(ph-.5)*22.;float wt=1.-abs(2.*ph-1.);
  vec2 cs=vec2(cos(aa),sin(aa));float n=fbm(vec3(cs*2.2+float(k)*4.,r*2.6));float n2=fbm(vec3(cs*5.+9.,r*8.5+float(k)*3.));s+=wt*(n*.62+n2*.5);}
 float den=pow(sat(s*1.25-.12),2.2)*smoothstep(2.6,3.5,r)*smoothstep(13.,6.5,r);
 float tp=pow(3.1/r,.80);vec3 vd=normalize(vec3(-p.z,0,p.x));float be=.62*pow(3./r,.5);
 float g=sqrt(max(1.-1.5/r,.02))/(1.+be*dot(vd,v)); // v: isinin kameradan gidis yonu
 float I=pow(g,3.2)*pow(tp,2.6);float x=tp*g;
 vec3 col=mix(vec3(1.,.20,.035),vec3(1.,.50,.17),sat(x*1.6-.35));col=mix(col,vec3(1.,.82,.62),sat(x*1.3-.85));
 return vec4(col*I*8.5*den*P[0],sat(den*1.5));}
vec3 render(vec3 O,vec3 D){
 vec3 p=O,v=D,c=vec3(0);float tr=1.;vec3 L=cross(p,v);float h2=dot(L,L);bool in_=false;
 float dj=.75+.5*h21(gl_FragCoord.xy+seed*11.);
 for(int i=0;i<260;i++){float r2=dot(p,p),r=sqrt(r2);if(r<1.005){in_=true;break;}if(r>34.&&dot(p,v)>0.)break;
  float dt=clamp(.075*r,.025,1.1)*(i==0?dj:1.);if(abs(p.y)<.5&&r>2.5&&r<13.5)dt=min(dt,max(.05,abs(p.y)*.55+.05));
  vec3 a=-1.5*h2*p/(r2*r2*r);v+=a*dt;vec3 q=p+v*dt;
  // kalinligi olan disk
  float H=.045*r;if(abs(p.y)<H*2.5&&r>2.5&&r<13.5){vec4 k=disk(p,normalize(v));float e=exp(-p.y*p.y/(H*H*.5));float al=1.-exp(-k.a*e*dt*3.4/ (H*3.2));c+=tr*k.rgb*al/(k.a+.02)*k.a;tr*=1.-al*.92;}
  p=q;if(tr<.01)break;}
 if(!in_)c+=tr*stars(normalize(v));
 return c;}

#elif SCENE==5
// ---------- F: parcacik arkaplani ----------
vec3 render(vec3 O,vec3 D){float f=fbm(D*2.5+vec3(0,T*.02,0));return mix(vec3(.010,.0055,.003),vec3(.003,.006,.011),P[0])*(.25+1.3*f*f)*(1.1-.7*length(D.xy));}

#elif SCENE==6
// ---------- H: insan ve ufuk ----------
// P0 halka, P1 halka yaricapi, P2 el isigi, P3 safak
float body(vec3 p){ // 1.75 boyunda, sirti donuk
 p.x=p.x;float sw=.015*sin(T*.9);vec3 q=p;q.x-=sw*sat(p.y);
 float d=sdCap(q,vec3(-.10,.06,0),vec3(-.085,.86,0),.072);d=min(d,sdCap(q,vec3(.11,.06,.04),vec3(.085,.86,0),.072));
 d=min(d,sdBox(q-vec3(-.105,.04,-.05),vec3(.04,.03,.11))-.02);d=min(d,sdBox(q-vec3(.115,.04,-.01),vec3(.04,.03,.11))-.02);
 vec3 w=q-vec3(0,1.12,0);w.x/=1.35;float tor=sdCap(w,vec3(0,-.24,0),vec3(0,.27,0),.135);
 float coat=length(vec2(q.x/1.45,q.z))-mix(.20,.135,sat((q.y-.55)/.7));coat=max(coat*.8,abs(q.y-.92)-.40)-.01;tor=smin(tor,coat,.08);
 d=smin(d,tor,.06);
 d=smin(d,sdCap(q,vec3(0,1.40,0),vec3(0,1.52,0),.055),.06);d=smin(d,length((q-vec3(0,1.655,-.01))*vec3(1.12,.92,1.))-.112,.03);
 d=smin(d,sdCap(q,vec3(-.20,1.36,0),vec3(-.265,1.05,.01),.050),.05);d=smin(d,sdCap(q,vec3(-.265,1.05,.01),vec3(-.25,.80,-.04),.042),.03);
 // sag kol: avuc onde, isigi tutuyor
 d=smin(d,sdCap(q,vec3(.20,1.36,0),vec3(.30,1.09,-.02),.050),.05);d=smin(d,sdCap(q,vec3(.30,1.09,-.02),vec3(.40,1.16,-.26),.040),.03);
 return d;}
vec3 hand(){return vec3(.42+.015*sin(T*.9),1.30+.015*sin(T*1.7),-.32);}
const float ZR=-46.;
vec3 sky(vec3 O,vec3 D){vec3 c=vec3(0);
 if(D.z<0.){vec3 q=O+D*((ZR-O.z)/D.z);vec2 e=q.xy-vec2(0.,P[1]*.42);float r=length(e),a=atan(e.y,e.x);
  float w=.10+.05*fbm(vec3(cos(a)*3.,sin(a)*3.,T*.10));float d=abs(r-P[1]);
  float br=.65+.75*fbm(vec3(cos(a)*2.+T*.05,sin(a)*2.,r*.6));br*=1.+.55*cos(a-2.5);
  c+=mix(AMB,IVO,.55)*P[0]*br*(exp(-d*d/(w*w))*9.+.40/(d*d*3.+.30));
  float out_=r>P[1]?1.:0.;c+=AMB*P[0]*(.35*exp(-max(r-P[1],0.)*.22)*out_+.10*exp(-d*.5));
  float str=fbm(vec3(cos(a)*7.,sin(a)*7.,r*.25-T*.08));c+=AMB*P[0]*out_*pow(str,3.)*1.6*exp(-(r-P[1])*.12);
  // cok ince yildizlar, halkanin disinda
  vec3 g=floor(D*230.);float m=step(.9965,h31(g));c+=out_*m*vec3(.55,.6,.7)*.35*exp(-dot(fract(D*230.)-.5,fract(D*230.)-.5)*9.);
  c+=mix(vec3(.25,.12,.06),vec3(.9,.5,.25),sat(P[3]))*P[3]*.16*exp(-abs(q.y)*.10);
 }return c;}
vec3 render(vec3 O,vec3 D){vec3 c=vec3(0);float tg=D.y<0.?-O.y/D.y:1e3,t=.5;bool hit=false;
 for(int i=0;i<90;i++){float d=body(O+D*t);if(d<.0008){hit=true;break;}t+=d*.9;if(t>min(tg,30.))break;}
 vec3 H=hand();
 if(hit){vec3 p=O+D*t;vec2 e=vec2(.002,-.002);vec3 n=normalize(e.xyy*body(p+e.xyy)+e.yyx*body(p+e.yyx)+e.yxy*body(p+e.yxy)+e.xxx*body(p+e.xxx));
  float rim=pow(1.-sat(-dot(D,n)),3.);c=AMB*rim*.55*P[0]*sat(-n.z*.8+.65)+vec3(.0025);
  vec3 L=H-p;float d2=dot(L,L);c+=AMB*P[2]*.020*sat(dot(n,normalize(L))+.1)/(d2+.02);
 }else if(tg<400.){vec3 q=O+D*tg;float lod=1./(1.+tg*.10);
  vec2 e=vec2(.01,0);
#define W(x) (.030*fbm(vec3((x)*vec2(.9,1.6),T*.16))+.006*fbm(vec3((x)*7.,T*.4))*lod)
  float w=W(q.xz);vec3 n=normalize(vec3(-(W(q.xz+e.xy)-w)/e.x*lod*1.3,1.,-(W(q.xz+e.yx)-w)/e.x*lod*1.3));
  vec3 r=reflect(D,n);r.y=abs(r.y)+.001;float F=.05+.95*pow(1.-sat(-dot(D,n)),5.);vec3 rc=sky(q,r);
  float s=.02;for(int i=0;i<40;i++){float d=body(q+r*s);if(d<.004){rc*=.03;break;}s+=max(d,.01);if(s>6.)break;}
  float b=dot(H-q,r),dd=dot(H-q,H-q)-b*b;if(b>0.)rc+=mix(AMB,IVO,.4)*P[2]*.0012/(dd+.0012);
  c=rc*F*.95+AMB*P[2]*.0016/(dot(H-q,H-q)+.2);
  c=mix(c,AMB*P[0]*.05+vec3(.3,.15,.07)*P[3]*.15,1.-exp(-tg*.010));
 }else c=sky(O,D);
 // ufuk sisi
 c+=AMB*(P[0]*.05+P[3]*.06)*exp(-abs(D.y+.005)*22.)*(hit?0.12:1.);
 float b=dot(H-O,D),dd=dot(H-O,H-O)-b*b;if(!hit||t>b)c+=mix(AMB,IVO,.5)*P[2]*(.00035/(dd+.00006));c+=AMB*P[2]*.004/(dd+.03);
 return c;}
#endif
void main(){vec3 O,D;cam(O,D);vec3 c=render(O,D);o=vec4(any(isnan(c))||any(isinf(c))?vec3(0):min(max(c,0.),vec3(60.)),1);}
