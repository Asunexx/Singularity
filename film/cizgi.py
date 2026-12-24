import numpy as np
def seg(a,b,c,al,w):return [*a,*b,*c,al,w]
def lines(i,t,F):
    o=[];A,I,S=F.AMB,F.IVO,F.STE;ss=F.ss
    if i==3:
        y=float(F.yk(t));off=1-ss(F.t1('d5')+1.0,F.t1('d5')+1.6,t);n=260;ys=np.linspace(2019.12,y,n);x=F.cx(ys);h=F.cy(ys)+.02
        for k in range(n-1):
            f=.35+.65*(k/n)**2;c=[A[j]*(1-f*.4)+I[j]*f*.4 for j in range(3)];p,q=(x[k],h[k],0),(x[k+1],h[k+1],0)
            o.append(seg(p,q,c,3.2,2.2));o.append(seg(p,q,A,.10,16))
        for yr,m in F.MET:
            if y>=yr-.005:
                k=ss(yr-.01,yr+.12,y) if yr>2019.2 else ss(F.t0("d2"),F.t0("d2")+.8,t)
                px,py=F.cx(yr),m/60*F.YF+.02;o.append(seg((px,-.02,0),(px,py,0),I,.16*k,1.1))
                for a in np.linspace(0,2*np.pi,17)[:-1]:
                    b=a+2*np.pi/16;r=.052;o.append(seg((px+r*np.cos(a),py+r*np.sin(a),0),(px+r*np.cos(b),py+r*np.sin(b),0),I,1.7*k,1.6))
        ax=ss(F.t0('d2')-.3,F.t0('d2')+2.6,t);o.append(seg((0,0,0),(F.cx(2019.12+7.3*ax),0,0),I,.30*ax,1.2))
        for yr in range(2020,2027):
            if ax>(yr-2019)/7.3:o.append(seg((F.cx(yr),0,0),(F.cx(yr),.13,0),I,.45,1.3))
        g=ss(F.tw("d5",0),F.tw("d5",3),t)
        for hh in(3,6,9):o.append(seg((-.3,hh*F.YF,0),(F.cx(2026.4),hh*F.YF,0),I,.10*g,1.0))
        for v in o:v[9]*=off
    elif i==6:
        v=1-ss(F.g3-.9,F.g3-.1,t);a0=F.t0("g1")-.9
        if v>0:
            pr=ss(a0,F.tw("g1",3)+.5,t);pl=ss(F.tw("g1",4)-.3,F.t1("g1")+.4,t)
            xs=np.linspace(0,7,220);ex=.06*np.exp(xs*1.02);k=.06*np.exp(3.35*1.02)*2;lg=k/(1+np.exp(-(xs-3.35)*1.5))*1.0
            ex2=np.where(xs<3.0,np.minimum(ex,lg+0*ex),ex);lg2=lg
            e=.06*np.exp(xs*1.02)
            for j in range(219):
                if xs[j]<pr*4.75 and j%8<5:o.append(seg((xs[j],e[j],0),(xs[j+1],e[j+1],0),I,.55*v*(1-.55*pl),1.5))
                if xs[j]<pl*7:
                    f=1.;o.append(seg((xs[j],S_(xs[j]),0),(xs[j+1],S_(xs[j+1]),0),A,3.0*v*f,2.2));o.append(seg((xs[j],S_(xs[j]),0),(xs[j+1],S_(xs[j+1]),0),A,.09*v,16))
            o.append(seg((-.2,0,0),(7.3,0,0),I,.20*v,1.1))
            for w,xx in((0,4.45),(2,5.35),(4,6.5)):
                g=ss(F.tw("g2",w)-.05,F.tw("g2",w)+.45,t)*v;yy=S_(xx);o.append(seg((xx,yy+.06,0),(xx,yy+.06+.42*g,0),I,.7*g,1.3))
        z=ss(F.tw("g5",0)-.4,F.tw("g5",0)+.8,t)
        if z>0:
            X=lambda yr:3.2+(yr-2025)*.128;Y=.15
            o.append(seg((X(2025),Y,0),(X(2025)+(X(2055)-X(2025))*z,Y,0),I,.55,1.4))
            for yr in range(2025,2056):
                if (yr-2025)/30<=z:o.append(seg((X(yr),Y,0),(X(yr),Y+(.13 if yr%5==0 else .06),0),I,.45,1.2))
            g=ss(F.tw("g5",5)-.1,F.tw("g5",5)+.7,t)
            o.append(seg((X(2042),Y-.0,0),(X(2042),Y+.42*g,0),A,4.0*g,2.6));o.append(seg((X(2042),Y,0),(X(2042),Y+.42*g,0),A,.14*g,18))
            g=ss(F.tw("g6",4)-.1,F.tw("g6",4)+.5,t);r=ss(F.tw("g6",4)+.5,F.tw("g6",4)+1.5,t)
            o.append(seg((X(2047),Y,0),(X(2047),Y+.30*g,0),I,1.0*g,1.8))
            if r>0:
                a,b=X(2047)-.03,X(2047)-.03-(X(2047)-X(2042)-.09)*r;q=Y+.27;o.append(seg((a,q,0),(b,q,0),I,.9,1.5));o.append(seg((b,q,0),(b+.07,q+.05,0),I,.9,1.5));o.append(seg((b,q,0),(b+.07,q-.05,0),I,.9,1.5))
    return o
def S_(x):
    # ustelle ayni baslayan, sonra duzlesen egri
    e=.06*np.exp(x*1.02);k=3.05;return e/(1+(e/k)**1.6)**(1/1.6)
