import cv2, numpy as np, math
from noise2 import *
O='/home/claude/race/site/'; rng=np.random.default_rng(3)
def wrapblur(i,s): p=int(s*3)+1; return cv2.GaussianBlur(cv2.copyMakeBorder(i,p,p,p,p,cv2.BORDER_WRAP),(0,0),s)[p:-p,p:-p]
def pnoise(N,f,o=4,seed=0):
    # periodic value noise
    s=np.zeros((N,N),np.float32);a=1;t=0; r=np.random.default_rng(seed)
    for k in range(o):
        g=r.random((f*2**k,f*2**k)).astype(np.float32); g=cv2.copyMakeBorder(g,2,2,2,2,cv2.BORDER_WRAP); m=N/(f*2**k); b=cv2.resize(g,None,fx=m,fy=m,interpolation=cv2.INTER_CUBIC); q=int(round(2*m)); s+=a*b[q:q+N,q:q+N]; t+=a;a*=.55
    return s/t
def nrm(h,k):
    dx=(np.roll(h,-1,1)-np.roll(h,1,1))*k; dy=(np.roll(h,-1,0)-np.roll(h,1,0))*k; n=np.dstack([-dx,dy,np.ones_like(h)]); n/=np.linalg.norm(n,axis=2)[...,None]; return ((n*.5+.5)*255).astype(np.uint8)[...,::-1]
def save(n,i,q=88): cv2.imwrite(O+n,np.clip(i,0,255).astype(np.uint8),[1,q])
N=1024
# asphalt: aggregate stones (tile = 3 m)
def stones(N,cnt,rmin,rmax,seed):
    r=np.random.default_rng(seed); h=np.zeros((N,N),np.float32); c=np.zeros((N,N),np.float32)
    P=r.integers(0,N,(cnt,2)); R=r.uniform(rmin,rmax,cnt); V=r.random(cnt); o=np.argsort(R)[::-1]
    for i in o:
        x,y=P[i]; A=(R[i],R[i]*r.uniform(.6,1)); an=r.uniform(0,180)
        for ox in ((0,N) if x<rmax*2 else ((0,-N) if x>N-rmax*2 else (0,))):
            for oy in ((0,N) if y<rmax*2 else ((0,-N) if y>N-rmax*2 else (0,))):
                cv2.ellipse(c,((float(x+ox),float(y+oy)),(float(A[0]*2),float(A[1]*2)),float(an)),float(V[i]*.999+.001),-1,cv2.LINE_AA); cv2.ellipse(h,((float(x+ox),float(y+oy)),(float(A[0]*2),float(A[1]*2)),float(an)),float(.4+.6*V[(i*7)%cnt]),-1,cv2.LINE_AA)
    return h,c
h,c=stones(N,42000,1.2,3.4,1); hb=wrapblur(h,.7); big=pnoise(N,4,5,2)
v=52+(c-.5)*34*(c>0)+ (hb-.5)*22+(big-.5)*16; tint=np.dstack([v*.99,v*1.0,v*1.015]); save('asphalt.jpg',tint); save('asphalt_n.jpg',nrm(hb,1.1),86)
# gravel (tile 3 m)
h,c=stones(N,9000,5,15,5); hh=wrapblur(h,2.2)*.6+h*.4; e=np.clip((h-wrapblur(h,5))*2.4+.75,.25,1.15); v=c*85+105
save('gravel.jpg',np.dstack([v*.70,v*.83,v*.95])*e[...,None]*.92); save('gravel_n.jpg',nrm(hh,2.4),86)
# grass: painted blades (tile 4 m)
def blades(N,cnt,l0,l1,seed,pal,w=(1,2)):
    r=np.random.default_rng(seed); im=np.zeros((N,N,3),np.float32); im[:]=(12,26,20); ht=np.zeros((N,N),np.float32)
    for k in range(cnt):
        t=k/cnt; x,y=r.uniform(0,N,2); a=r.uniform(0,2*math.pi); L=r.uniform(l0,l1); b=r.normal(0,.5); p=[(x,y)]
        for s in range(4): a+=b*.4; p.append((p[-1][0]+math.cos(a)*L/4,p[-1][1]+math.sin(a)*L/4))
        p=np.array(p); col=pal[r.integers(len(pal))]*(.42+.62*t)*r.uniform(.8,1.2)
        for ox in (0,N,-N):
            for oy in (0,N,-N):
                q=p+(ox,oy)
                if q[:,0].max()<0 or q[:,0].min()>N or q[:,1].max()<0 or q[:,1].min()>N: continue
                qi=(q*8).astype(np.int32); cv2.polylines(im,[qi],False,col.tolist(),int(r.integers(w[0],w[1]+1)),cv2.LINE_AA,3); cv2.polylines(ht,[qi],False,float(t),1,cv2.LINE_AA,3)
    return im,ht
pal=np.array([(38,98,82),(34,88,66),(46,112,100),(30,78,58),(60,126,124),(40,104,78),(70,130,140)],np.float32)
im,ht=blades(N,52000,14,34,8,pal); m=pnoise(N,3,4,9)[...,None]; im=im*(.86+.3*m); save('grass.jpg',im); save('grass_n.jpg',nrm(wrapblur(ht,.8),1.5),84)
# grass tuft card (alpha)
def aa(fn,W,H,ss=3):
    i=np.zeros((H*ss,W*ss,4),np.float32); fn(i,ss); return cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA)
def bleed(i):
    a=i[...,3:]/255; c=i[...,:3]*1.0; w=a.copy()
    acc=c.copy(); 
    for s in (2,6,18,50):
        cb=cv2.GaussianBlur(c*1.0,(0,0),s); wb=cv2.GaussianBlur(w[...,0],(0,0),s)[...,None]; f=cb/np.maximum(wb,1e-4); acc=np.where((w>.02)|(acc.sum(2,keepdims=True)>1),acc,np.where(wb>.004,f,0))
    c2=np.where(a>.02,c/np.maximum(a,1e-3),acc); return np.dstack([np.clip(c2,0,255),i[...,3]])
def tuft(i,s):
    H,W=i.shape[:2]; r=np.random.default_rng(4)
    for k in range(150):
        x=r.normal(.5,.17)*W; a=-math.pi/2+(x/W-.5)*1.1+r.normal(0,.22); L=r.uniform(.35,.95)*H; b=r.normal(0,.35); p=[(x,H)]
        for q in range(6): a+=b/6; p.append((p[-1][0]+math.cos(a)*L/6,p[-1][1]+math.sin(a)*L/6))
        p=np.array(p); col=pal[r.integers(len(pal))]*r.uniform(.75,1.25); w=r.uniform(2.2,4.2)*s
        for q in range(6):
            cv2.line(i,tuple((p[q]).astype(int).tolist()),tuple(p[q+1].astype(int).tolist()),(*(col*(.55+.12*q)).tolist(),255),max(1,int(w*(1-q/7))),cv2.LINE_AA)
cv2.imwrite(O+'tuft.png',bleed(aa(tuft,256,128)).astype(np.uint8))
# spruce branch card
def spruce(i,s):
    H,W=i.shape[:2]; r=np.random.default_rng(6)
    def needles(p0,p1,L,n,sh):
        d=np.array(p1)-p0; ln=np.linalg.norm(d); d/=ln; nn=np.array([-d[1],d[0]])
        cv2.line(i,tuple(map(int,p0)),tuple(map(int,p1)),(28*sh,40*sh,52*sh,255),int(2.2*s),cv2.LINE_AA)
        for k in range(n):
            t=r.random(); q=p0+d*ln*t; sd=1 if r.random()<.5 else -1; dr=d*r.uniform(.5,1.1)+nn*sd*r.uniform(.5,1); dr/=np.linalg.norm(dr); e=q+dr*L*r.uniform(.6,1.1)*(1-.35*t); g=r.uniform(.55,1.25)*sh
            cv2.line(i,tuple(map(int,q)),tuple(map(int,e)),(44*g,84*g,58*g,255),int(1.5*s),cv2.LINE_AA)
    c0=np.array([W*.5,H*.995]); c1=np.array([W*.5,H*.04])
    for k in range(17):
        t=.02+k/17*.93; q=c0+(c1-c0)*t; L=W*.47*(1-t)**.75*r.uniform(.8,1.05)+W*.04
        for sd in (-1,1):
            a=math.radians(r.uniform(48,62)); e=q+np.array([sd*math.sin(a),-math.cos(a)])*L; needles(q,e,W*.052,int(150*L/(W*.47))+30,r.uniform(.65,1.05))
            for u in (.35,.6,.82):
                q2=q+(e-q)*u
                for s2 in (-1,1): 
                    a2=math.atan2(*(e-q)[::-1])+s2*.7; L2=L*.32*(1.1-u); needles(q2,q2+np.array([math.cos(a2),math.sin(a2)])*L2,W*.045,40,r.uniform(.75,1.15))
    needles(c0,c1,W*.055,260,1.05)
cv2.imwrite(O+'spruce.png',bleed(aa(spruce,512,512,2)).astype(np.uint8))
# leaf cluster
def leaves(i,s):
    H,W=i.shape[:2]; r=np.random.default_rng(12); cen=np.array([W/2,H/2])
    for k in range(26):
        a=r.uniform(0,6.28); e=cen+np.array([math.cos(a),math.sin(a)])*W*r.uniform(.2,.42); cv2.line(i,tuple(map(int,cen)),tuple(map(int,e)),(30,42,55,255),int(2*s),cv2.LINE_AA)
    for k in range(560):
        t=k/560; a=r.uniform(0,6.28); R=W*.44*math.sqrt(r.random()); p=cen+np.array([math.cos(a),math.sin(a)])*R; L=W*r.uniform(.030,.048); th=a+r.normal(0,.9); g=(.45+.7*t)*r.uniform(.8,1.2)
        P=[]; 
        for q in np.linspace(0,2*math.pi,14,endpoint=False): u=math.cos(q);v=math.sin(q)*.48*(1-.25*u); P.append(p+L*np.array([u*math.cos(th)-v*math.sin(th),u*math.sin(th)+v*math.cos(th)]))
        cv2.fillPoly(i,[np.array(P).astype(np.int32)],(34*g,(104+r.uniform(-14,18))*g,(76+r.uniform(-18,26))*g,255),cv2.LINE_AA)
        d=np.array([math.cos(th),math.sin(th)])*L*.9; cv2.line(i,tuple(map(int,p-d)),tuple(map(int,p+d)),(60*g,140*g,115*g,255),max(1,int(.8*s)),cv2.LINE_AA)
cv2.imwrite(O+'leaf.png',bleed(aa(leaves,512,512,2)).astype(np.uint8))
b=pnoise(256,3,5,40); b2=cv2.resize(np.tile(rng.random((1,64)).astype(np.float32),(4,1)),(256,256),interpolation=cv2.INTER_CUBIC); v=60+70*b*b2+20*(b2-.5); save('bark.jpg',np.dstack([v*.75,v*.9,v]))
print('ok')
