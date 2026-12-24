#version 430
uniform mat4 M;uniform vec2 R,jit;uniform float T,m,q,app,fdist,cap;uniform int mode;uniform vec3 cpos;out vec3 col;
float h(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h2(uint n){n=(n<<13U)^n;n=n*(n*n*15731U+789221U)+1376312589U;return float(n&0x7fffffffU)/float(0x7fffffff);}
vec3 hs(uint i){return vec3(h2(i*3u+1u),h2(i*3u+77777u),h2(i*3u+1555555u));}
void main(){uint i=uint(gl_VertexID);vec3 r=hs(i),r2=hs(i+900001u);vec3 p;float I,sz=.0055;
 if(mode==0){
  // sarmal
  float y=(r.x-.5)*8.4;float a=y*1.55+T*.28;vec3 A;float k=r.y;vec3 g=(r2-.5);g*=dot(g,g)*2.4;
  if(k<.56){float s=k<.28?0.:2.35;A=vec3(cos(a+s),0,sin(a+s))*.92;A.y=y;A+=g*.34;I=1.;}
  else if(k<.86){float yq=(floor(y/.27)+.5)*.27;float aa=yq*1.55+T*.28;vec3 u=vec3(cos(aa),0,sin(aa))*.92,v=vec3(cos(aa+2.35),0,sin(aa+2.35))*.92;A=mix(u,v,r2.x);A.y=yq;A+=g*.12*r.zxy;I=.75;}
  else{A=vec3((r2.x-.5)*9.,y,(r2.z-.5)*9.);A+=.25*sin(T*.3+r.yzx*20.);I=.35;}
  float tl=.42;A.xy=mat2(cos(tl),-sin(tl),sin(tl),cos(tl))*A.xy;
  // kusursuz izgara: kup kenarlarina dizilir
  float c=.95;vec3 cell=floor((r2-.5)*vec3(14.,8.,14.));int ax=int(r.y*2.999);vec3 e=vec3(0);e[ax]=fract(r.x*991.)-.5;
  vec3 Bp=(cell+e)*c;Bp.y-=.0;I*=.36;I=mix(I,.34,m);
  float dl=length(Bp)/9.;float w=smoothstep(dl*.55,dl*.55+.40,m*1.02+(r.z-.5)*.05);
  vec3 mid=A;float an=w*.6*(1.-w);mid.xz=mat2(cos(an),-sin(an),sin(an),cos(an))*mid.xz;
  p=mix(mid,Bp,w);p+=sin(w*3.14159)*(r2-.5)*.9;
  // merkezdeki tek kor: bosluk, sonra kapanan izgara
  float R0=mix(1.15,.0,q);float lp=length(p);if(w>.5&&lp<R0)I*=.0;
  vec3 warm=mix(vec3(1.,.40,.10),vec3(1.,.80,.55),step(.55,r.z)*.8),cold=vec3(.36,.56,.86);
  col=mix(warm,cold,smoothstep(.1,.9,w));I*=app*step(r.z,app*1.1);I*=1.1+2.2*step(.985,r2.y);
  if(gl_VertexID<700){vec3 g2=normalize(r-.5)*pow(r2.x,2.)*.075;p=g2;I=26.*m*(1.-q)*(.8+.2*sin(T*9.));col=vec3(1.,.46,.13);if(m<.02)I=0.;}
 }else if(mode==2){ // kivilcimdan yukselen korlar
  float sp=.05+.10*r.y,ph=fract(T*sp+r.x);float R0=.10+1.5*r.z*r.z+ph*.9;float a=r2.x*6.283+T*(.25/(R0+.2))+ph*2.;
  p=vec3(cos(a)*R0,.42+(ph-.25)*2.6*(.4+r2.y),sin(a)*R0);p+=.10*sin(T*.7*r.yzx+r2*20.)*(1.+ph);
  if(p.y<.02)p.y=.02;I=app*smoothstep(0.,.12,ph)*smoothstep(1.,.55,ph)*(.4+3.6*pow(r2.z,6.))*(.7+.3*sin(T*7.*r.x+r.y*30.))*2.2;sz=.0032+.003*r2.y;col=mix(vec3(1.,.30,.06),vec3(1.,.66,.34),r2.z);
 }else{
  float n=float(i)+.5;float a=n*2.399963;float rr=.0445*sqrt(n);float st=clamp(m*1.7-h2(i+5u)*.7,0.,1.);st=st*st*(3.-2.*st);
  vec3 D=vec3(.62+rr*cos(a+T*.02),2.0+rr*sin(a+T*.02),0);p=mix(D+vec3((r.x-.5)*9.,(r.y-.5)*7.,3.+r.z*4.),D,st);p.z+=.05*sin(T*.8+n*.05);
  I=5.5*st*(.55+.45*sin(T*1.3+r.x*40.));sz=.0125;col=mix(vec3(1.,.46,.13),vec3(1.,.84,.64),r.y);}
 vec4 P=M*vec4(p,1);gl_Position=P;gl_Position.xy+=-jit/(R*.5)*P.w;
 float z=max(P.w,.05);float s0=sz*R.y*2./z;float coc=cap*abs(z-fdist)/z*R.y*2./fdist*1.0;float s=max(sqrt(s0*s0+coc*coc),1.);
 s=min(s,90.);gl_PointSize=s*1.25;col*=I*.55*(s0*s0)/(s*s)*smoothstep(.2,1.2,z)*exp(-max(z-fdist,0.)*.16);if(mode==0)col*=.75;
}
