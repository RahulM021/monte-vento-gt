import sys,os; sys.path.insert(0,'/home/claude/race/blender')
from carlib import *; from noise2 import *; import track as TR, json
from scipy.spatial import cKDTree
reset(); MATS.clear(); rng=np.random.default_rng(7)
for n,c,mt,r in (('road',(.1,.1,.1),0,.9),('verge',(.1,.15,.05),0,1),('kerb',(.8,.1,.1),0,.6),('terrain',(.1,.15,.05),0,1),('armco',(.5,.52,.54),.85,.42),('vc',(1,1,1),0,.62),('vcm',(1,1,1),.8,.4),('glassb',(.03,.05,.07),.4,.06),('banner',(1,1,1),0,.55),('fence',(1,1,1),0,.6),('water',(.02,.05,.06),0,.05),('lamp',(1,1,1),0,.4),('paddock',(.1,.1,.1),0,.9)): mat(n,c,mt,r)
T=TR.build(); n=T['n']; c=T['c'];N=T['N'];Tn=T['T'];hw=T['hw'];wl=T['wl'];wr=T['wr']; S=np.arange(n)*T['ds']
tree=cKDTree(c[:,:2])
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
LAKE=(-150,70,88)
PADS=[(-60,-185,150,0),(480,-262,45,.5),(452,478,45,20)]
def hills(x,y):
    r=np.hypot(x+25,y-110); h=fbm(x/330+4,y/330+9,4,21)*46-20+fbm(x/90,y/90,3,5)*7
    h+=ss(430,980,r)*(35+75*fbm(x/420+1,y/420+2,3,8)); return h
def terr(x,y,k=24):
    x=np.asarray(x,float);y=np.asarray(y,float); sh=x.shape; p=np.c_[x.ravel(),y.ravel()]
    d,i=tree.query(p,k=k); w=1/(d+.5)**5; near=(c[i,2]*w).sum(1)/w.sum(1)
    d0,i0=d[:,0],i[:,0]; lat=((p-c[i0,:2])*N[i0]).sum(1); edge=np.where(lat>0,wl[i0],wr[i0])
    base=near-.35-.02*np.clip(d0-edge,0,40)
    h=hills(p[:,0],p[:,1]); far=ss(2,95,d0-edge-9); z=base+(np.maximum(h,near-22)-base)*far
    dl=np.hypot(p[:,0]-LAKE[0],p[:,1]-LAKE[1])+18*(fbm(p[:,0]/60,p[:,1]/60,3,44)-.5)*2; z=np.where(dl<LAKE[2]+60, z*ss(LAKE[2]-22,LAKE[2]+60,dl)+(-9.5)*(1-ss(LAKE[2]-22,LAKE[2]+60,dl)),z)
    z0=z.copy()
    # paddock flat
    dp=np.maximum(np.maximum(-310-p[:,0],p[:,0]-240),np.maximum(-226-p[:,1],p[:,1]+148)); f=1-ss(0,45,dp); f=np.where(d0<edge+1,0,f); z=z*(1-f)+(-.6)*f
    return z.reshape(sh),d0.reshape(sh),edge.reshape(sh),lat.reshape(sh)
def setcol(o,cols):
    a=o.data.color_attributes.new('Color','FLOAT_COLOR','POINT'); q=np.ones((len(o.data.vertices),4),np.float32); q[:,:3]=cols; a.data.foreach_set('color',q.ravel()); o.data.color_attributes.active_color=a
def setuv(o,uv):
    l=o.data.uv_layers.new(name='UVMap'); vi=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',np.asarray(uv,float)[vi].ravel())
def grid(V,m,name,col=None,uv=None,wrap=False,flip=False):
    a,b=V.shape[:2]; I=np.arange(a*b).reshape(a,b); F=np.stack([I[:-1,:-1],I[:-1,1:],I[1:,1:],I[1:,:-1]],-1).reshape(-1,4)
    if flip: F=F[:,::-1]
    o=obj_from(V.reshape(-1,3),F,name,[m],smooth=True)
    if col is not None: setcol(o,col.reshape(-1,3))
    if uv is not None: setuv(o,uv.reshape(-1,2))
    return o
CH=19; cuts=np.linspace(0,n,CH+1).astype(int)
def P3(i,d,z=None,dz=0):
    i=np.asarray(i)%n; d=np.asarray(d,float); zz=TR.road_z(T,i,d) if z is None else z
    return np.stack([c[i,0]+N[i,0]*d,c[i,1]+N[i,1]*d,zz+dz],-1)
kk=gaussian_filter1d(T['K'],4,mode='wrap')
gr_r=ss(4,9,wr-12.5)*(1-T['pit']); gr_l=ss(4,9,wl-12.5)*(1-T['pit'])
line=T['line']
for q in range(CH):
    ii=np.arange(cuts[q],cuts[q+1]+1); I=ii%n; s=ii*T['ds']
    dd=np.linspace(-hw,hw,15); D,_=np.meshgrid(dd,ii); IM=np.repeat(I[:,None],15,1); SM=np.repeat(s[:,None],15,1)
    rub=np.exp(-((D-line[IM])/1.5)**2)*(.55+.45*np.clip(np.abs(kk[IM])*60,0,1)); 
    grid(P3(IM,D),'road',f'road_{q}',np.stack([rub,D/hw*.5+.5,np.zeros_like(D)],-1),np.stack([D,SM],-1),flip=True)
    for side in (1,-1):
        w=(wl if side>0 else wr)[I]; g=(gr_l if side>0 else gr_r)[I]; pit=T['pit'][I] if side>0 else np.zeros(len(I)); pr=T['pit'][I] if side<0 else np.zeros(len(I))
        fr=[0,.12,.3,.5,.72,1,1.35,2]; rows=[]
        ds_=np.stack([np.full(len(I),hw-.02),np.full(len(I),hw+1.3),hw+1.3+(w-hw-1.3)*.33,hw+1.3+(w-hw-1.3)*.66,w,w+3,w+7,w+12],1)
        IM=np.repeat(I[:,None],8,1); V=P3(IM,ds_*side); tz=terr(V[...,0],V[...,1])[0]
        V[:,5,2]=V[:,5,2]*.5+tz[:,5]*.5+.05; V[:,6,2]=tz[:,6]+.12; V[:,7,2]=tz[:,7]-.5
        if side>0:
            pm=pit[:,None]; zf=P3(IM,ds_*side)[...,2]; V[:,5:,2]=V[:,5:,2]*(1-pm)+(zf[:,5:]-.06)*pm
        ga=np.zeros_like(ds_); ga[:,2]=g*.9; ga[:,3]=g; ga[:,4]=g; ga[:,5]=g*.1
        asp=np.zeros_like(ds_); asp[:,0]=.25; asp[:,:]=np.maximum(asp,np.maximum(pit,0)[:,None]); asp[:,:5]=np.maximum(asp[:,:5],pr[:,None])
        uv=V[...,:2].copy()
        grid(V,'verge',f'verge_{q}_{side}',np.stack([ga,asp,np.zeros_like(ga)],-1),uv,flip=side>0)
# kerbs
def runs(mask):
    out=[];i=0; start=np.argmin(mask); idx=(np.arange(n)+start)%n; cur=[]
    for k,j in enumerate(idx):
        if mask[j]: cur.append(start+k)
        elif cur: out.append(cur); cur=[]
    if cur: out.append(cur)
    return [r for r in out if len(r)>9]
from scipy.ndimage import binary_dilation
KERB={1:np.zeros(n,bool),-1:np.zeros(n,bool)}
for side in (1,-1):
    ins=binary_dilation(np.pad(kk*side>.0065,30,mode='wrap'),iterations=5)[30:-30]
    o_=kk*side<-.0075; out=np.roll(o_,14)|np.roll(o_,20); 
    KERB[side]=ins|(out&~np.roll(o_,-2)&~(kk*side<-.012))
    for r in runs(KERB[side]):
        I=np.array(r); t=np.minimum(np.arange(len(r)),np.arange(len(r))[::-1])/5.; t=np.clip(t,0.02,1)
        pr=[(-.06,-.02),(.0,.012),(.35,.045),(.75,.055),(1.15,.05),(1.3,-.05)]
        d=np.array([[hw+a*tt if a>0 else hw+a for a,b in pr] for tt in t]); z=np.array([[b*(tt if b>0 else 1) for a,b in pr] for tt in t]); IM=np.repeat((I%n)[:,None],6,1)
        V=P3(IM,d*side); V[...,2]+=z; grid(V,'kerb','kerb',None,np.stack([np.repeat(np.arange(6)[None]/5.,len(r),0),np.repeat((I*T['ds'])[:,None],6,1)],-1),flip=side>0)
# ---- barriers
COLS=[];
def vbox(lo,hi,col,m='vc',rot=0,org=(0,0,0),bev=0):
    x0,y0,z0=lo;x1,y1,z1=hi; V=np.array([(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)],float)
    ca,sa=math.cos(rot),math.sin(rot); V=np.c_[V[:,0]*ca-V[:,1]*sa+org[0],V[:,0]*sa+V[:,1]*ca+org[1],V[:,2]+org[2]]
    acc(V,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],col,m)
ACC={}; GROUP='misc'
def acc(V,F,col,m='vc',uv=None):
    a=ACC.setdefault((GROUP,m),[[],[],[],[],0]); a[0].append(np.asarray(V,float)); a[1]+=[tuple(int(k)+a[4] for k in f) for f in F]; a[2].append(np.broadcast_to(np.asarray(col,float),(len(V),3)).copy()); a[3].append(np.zeros((len(V),2)) if uv is None else np.asarray(uv,float)); a[4]+=len(V)
def flat(o): 
    return o
def flush():
    for (g,m),(V,F,C_,U,_) in ACC.items():
        o=obj_from(np.vstack(V),F,f'{g}_{m}',[m]); setcol(o,np.vstack(C_)); (setuv(o,np.vstack(U)) if m in ('banner','fence') else None)
    ACC.clear()
def strip(I,d,prof,side,m,col,name):
    """extrude (offset,height) profile along the barrier line"""
    k=len(prof); V=np.zeros((len(I),k,3)); 
    for j,(a,b) in enumerate(prof):
        V[:,j]=P3(I,(d+a)*side); V[:,j,2]=TR.road_z(T,I,d*side)+b
    a,b=V.shape[:2]; X=np.arange(a*b).reshape(a,b); F=np.stack([X[:-1,:-1],X[:-1,1:],X[1:,1:],X[1:,:-1]],-1).reshape(-1,4); F=F if side<0 else F[:,::-1]
    acc(V.reshape(-1,3),F,col,m)
wbeam=[(.06,.0),(.0,.03),(.0,.09),(.05,.12),(.05,.16),(.0,.19),(.0,.25),(.06,.28)]
FENCE={1:np.zeros(n,bool),-1:np.zeros(n,bool)}
FENCE[-1][T['pit']>.5]=True
for side,w in ((1,wl),(-1,wr)):
    FENCE[side]|=binary_dilation(np.pad((w>17),20,mode='wrap'),iterations=6)[20:-20]
FENCE[1][T['pit']>.02]=False
for q in range(CH):
    GROUP=f'bar{q}'; ii=np.arange(cuts[q],cuts[q+1]+1); I=ii%n
    for side,w in ((1,wl),(-1,wr)):
        pm=T['pit'][I]>.5
        for seg,conc in ((~pm,False),(pm,True)):
            idx=np.where(seg)[0]
            if len(idx)<2: continue
            for gg in np.split(idx,np.where(np.diff(idx)>1)[0]+1):
                if gg[-1]<len(I)-1: gg=np.r_[gg,gg[-1]+1]
                if len(gg)<2: continue
                J=I[gg]; d=w[J]
                if conc:
                    strip(J,d,[(-.02,-.2),(.02,.25),(.10,.95),(.28,.95),(.36,.25),(.40,-.2)],side,'vc',(.62,.62,.60),'')
                    strip(J,d,[(.095,.80),(.085,.955),(.295,.955)],side,'vc',(.75,.05,.04),'')
                else:
                    for h in (.12,.46,.80): strip(J,d,[(a,b+h) for a,b in wbeam],side,'armco',(.62,.64,.66),'')
                    for j in J[::2]:
                        p=P3([j],[(d[0]*0+w[j]+.12)*side])[0]; z=TR.road_z(T,np.array([j]),np.array([w[j]*side]))[0]
                        vbox((-.05,-.05,-.5),(.05,.05,1.1),(.35,.36,.37),'vc',T['h'][j],(p[0],p[1],z))
        fi=np.where(FENCE[side][I])[0]
        if len(fi)>2:
            for gg in np.split(fi,np.where(np.diff(fi)>1)[0]+1):
                if gg[-1]<len(I)-1: gg=np.r_[gg,gg[-1]+1]
                J=I[gg]
                if len(J)<2: continue
                V=[];U=[]
                for a_,j in enumerate(J):
                    z=TR.road_z(T,np.array([j]),np.array([w[j]*side]))[0]
                    for h,o_ in ((.9,.35),(3.1,.35),(3.7,-.15)):
                        p=P3([j],[(w[j]+o_)*side])[0]; V.append((p[0],p[1],z+h)); U.append((ii[gg[a_]]*T['ds'],h))
                    if j%2==0:
                        p=P3([j],[(w[j]+.42)*side])[0]; vbox((-.04,-.04,-.4),(.04,.04,3.15),(.42,.44,.45),'vc',T['h'][j],(p[0],p[1],z))
                k=len(J); X=np.arange(k*3).reshape(k,3); F=np.stack([X[:-1,:-1],X[:-1,1:],X[1:,1:],X[1:,:-1]],-1).reshape(-1,4); acc(V,F,(1,1,1),'fence',U)
flush()
# tyre stacks & ad boards
tyres=[]; 
for side,w in ((1,wl),(-1,wr)):
    m=(w>18.5)&(T['pit']<.05)
    for r in runs(m):
        L=0
        for a_ in np.arange(r[0],r[-1],.36):
            j=int(a_)%n; f=a_-int(a_); j2=(j+1)%n
            for k,off in ((0,-.38),):
                p=P3([j],[(w[j]+off)*side])[0]*(1-f)+P3([j2],[(w[j2]+off)*side])[0]*f; tyres.append([round(float(p[0]),2),round(float(p[1]),2),round(float(p[2])-.02,2),int((a_//4)%2)])
def cell(k): # atlas 2 cols x 8 rows
    cx,cy=k%2,k//2; return cx*.5,1-(cy+1)/8,(cx+1)*.5,1-cy/8
def quad(a,b,h0,h1,k,m='banner',back=True,uvr=None):
    u0,v0,u1,v1=uvr or cell(k); a=np.array(a,float);b=np.array(b,float); V=[a+(0,0,h0),b+(0,0,h0),b+(0,0,h1),a+(0,0,h1)]; UV=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
    acc(V,[(0,1,2,3)],(1,1,1),m,UV)
    if back:
        d=b-a; nn=np.array([d[1],-d[0],0]); nn/=np.linalg.norm(nn); V2=[v-nn*.06 for v in V]; acc(V2,[(3,2,1,0)],(.12,.12,.13),'vc')
GROUP='ads'; kb=0
for side,w in ((1,wl),(-1,wr)):
    for i in range(0,n-6,6):
        j=i; pitz=T['pit'][j]>.3 or T['pit'][(j+4)%n]>.3
        if side>0 and T['pit'][j]>.3 and not (0<=j<200): continue
        use = (fbm(np.array([i/40.]),np.array([side*3.]),2,3)[0]>.50) or (T['pit'][j]>.5)
        if not use: continue
        off=-.06 if not pitz else -.04
        if w[j]>18.5 and not pitz: off=.30; h0,h1=1.18,2.2
        else: h0,h1=.12,1.02
        a=P3([j],[(w[j]+off)*side])[0]; b=P3([(j+4)%n],[(w[(j+4)%n]+off)*side])[0]
        if side<0: a,b=b,a
        # face must look at the track: text reads left->right from track
        quad(a,b,h0,h1,kb%12); kb+=1 if (i//6)%3==2 else 0
flush()
# ---- buildings
W_=(.82,.82,.80);DK=(.035,.036,.04);GY=(.38,.39,.40);RD=(.62,.03,.03);BL=(.05,.12,.30)
y0=-225
def bx(x0,x1,ya,yb,z0,z1,col,m='vc'): vbox((x0,ya,z0),(x1,yb,z1),col,m)
GROUP='pit'
px0,px1=-196,-68; f=y0+25; gb=8.0
bx(px0,px1,f+9,f+16,-1,4.4,GY)      # back
bx(px0-.6,px1+.6,f-.6,f+16,4.4,5.0,W_)
for k in range(17):
    x=px0+k*gb; bx(x-.35,x+.35,f,f+9,-1,4.4,W_)
    if k<16:
        col=[RD,BL,(.05,.25,.12),(.7,.35,.02),(.25,.03,.3),(.03,.3,.32)][k%6]
        bx(x+.35,x+gb-.35,f+.1,f+.35,3.3,4.4,col); bx(x+.35,x+gb-.35,f+8.6,f+8.95,-.2,3.2,tuple(.5*c_+.05 for c_ in col))
        for u in (2.,4,6): bx(x+u-.12,x+u+.12,f+1,f+8,3.95,4.05,(1,1,1),'lamp')
        bx(x+.6,x+1.5,f+6.8,f+8.4,-.3,1.1,col); bx(x+gb-1.7,x+gb-.6,f+6.5,f+8.4,-.3,.95,DK)
bx(px0,px1,f+.35,f+9,-.4,-.10,(.22,.22,.23))
bx(px0,px1,f+2.4,f+16,5.0,8.6,(1,1,1),'glassb')
for x in np.arange(px0,px1+.1,2.0): bx(x-.05,x+.05,f+2.28,f+2.42,5,8.6,(.7,.7,.7),'vcm')
bx(px0-.6,px1+.6,f+2.2,f+2.45,6.7,6.85,(.7,.7,.7),'vcm')
for x in np.arange(px0,px1+.1,2.0): bx(x-.03,x+.03,f-.5,f-.44,5,6.1,(.6,.6,.6),'vcm')
bx(px0-.6,px1+.6,f-.52,f-.42,6.05,6.12,(.6,.6,.6),'vcm'); bx(px0-1.5,px1+1.5,f-1.6,f+17,8.6,9.15,W_); bx(px0-1.5,px1+1.5,f-1.75,f-1.55,8.45,9.3,RD)
for k in range(5): quad((px0+8+k*26,f-1.78,0),(px0+20+k*26,f-1.78,0),9.4,10.9,[12,2,5,12,7][k])
# tower
tx=-54
bx(tx,tx+10,f+1,f+13,-1,17,W_); 
for z in (1,4.6,8.2,11.8): bx(tx-.12,tx+10.12,f+.88,f+12,z,z+2.6,(1,1,1),'glassb')
bx(tx-1.6,tx+11.6,f-1.2,f+14,17,21,(1,1,1),'glassb'); bx(tx-2.2,tx+12.2,f-1.8,f+14.6,21,21.6,W_); bx(tx-1.8,tx+11.8,f-1.4,f+14.2,16.6,17,RD); bx(tx+4.9,tx+5.1,f+7,f+7.2,21,29,GY)
quad((tx+.4,f+.8,0),(tx+9.6,f+.8,0),15.0,16.3,12)
# pit wall stands (timing gantries)
for x in range(-180,-70,16):
    bx(x,x+5,y0+10.6,y0+12.6,-.2,.5,GY); bx(x,x+5,y0+10.6,y0+12.8,2.7,2.82,RD); bx(x+.05,x+.15,y0+12.5,y0+12.6,.5,2.7,DK); bx(x+4.85,x+4.95,y0+12.5,y0+12.6,.5,2.7,DK); bx(x+.4,x+4.6,y0+11.0,y0+11.1,1.3,2.1,(.02,.03,.05),'glassb')
# trucks
tc=[RD,BL,W_,(.7,.35,.02),(.05,.25,.12),(.10,.10,.11)]
for k in range(14):
    x=-190+k*13.; yb=-172+ (k%2)*1.5; col=tc[k%6]
    vbox((-1.3,-7,1.0),(1.3,7,4.1),col,'vc',0,(x,yb,-.5)); vbox((-1.31,-6.9,1.9),(1.31,6.9,2.2),W_,'vc',0,(x,yb,-.5)); vbox((-1.25,7.4,.6),(1.25,9.8,3.5),col,'vc',0,(x,yb,-.5)); vbox((-1.15,9.0,2.0),(1.15,9.84,3.2),(1,1,1),'glassb',0,(x,yb,-.5)); 
    for yy in (-5.6,-4.4,8.6): vbox((-1.32,yy-.5,.0),(1.32,yy+.5,1.0),DK,'vc',0,(x,yb,-.5))
def tent(x,y,s,z=-.6,col=W_):
    V=[(x-s,y-s,z+2.6),(x+s,y-s,z+2.6),(x+s,y+s,z+2.6),(x-s,y+s,z+2.6),(x,y,z+5.2)]; acc(V,[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(3,2,1,0)],col)
    for a in (-1,1):
        for b in (-1,1): bx(x+a*s-.05,x+a*s+.05,y+b*s-.05,y+b*s+.05,z,z+2.6,GY)
for k in range(9): tent(20+k*11,-178,4.6,col=[W_,W_,RD][k%3])
for k in range(7): tent(20+k*14,-160,5.6)
flush()
# paddock ground
xs=np.linspace(-300,235,60); ys=np.array([y0+19.0,y0+30,y0+50,y0+74]); I=[int(tree.query((x,y0))[1]) for x in xs]
V=np.array([[(x,y,c[i,2]-.075-(.012*(y-y0-19) if y>y0+19 else 0)) for y in ys] for x,i in zip(xs,I)]); grid(V,'paddock','paddock',None,V[...,:2],flip=True)
# grandstands
crowd=[]
def stand(o,rot,L,rows=15,roof=True,name='st',seat=(RD,W_),z0=0.):
    global GROUP; GROUP=name; ca,sa=math.cos(rot),math.sin(rot); org=(o[0],o[1],o[2])
    B=lambda lo,hi,col,m='vc': vbox(lo,hi,col,m,rot,org)      # local: x along, y back (away from track)
    dp,rs=.85,.45; b0=1.6; D=rows*dp; H=b0+rows*rs
    B((-L/2,-.2,-4),(L/2,0,b0+.9),GY); B((-L/2,-.24,b0-.1),(L/2,-.2,b0+.9),RD)
    for r in range(rows):
        B((-L/2,r*dp,-4 if r%5==0 else b0+r*rs-.5),(L/2,(r+1)*dp,b0+r*rs),(.42,.42,.41))
        sec=int(L//9); 
        for k in range(sec):
            xa=-L/2+k*L/sec+.6; xb=-L/2+(k+1)*L/sec-.6; col=seat[(k+(r>8))%2]
            B((xa,r*dp+.35,b0+r*rs+.32),(xb,r*dp+.75,b0+r*rs+.40),col); B((xa,r*dp+.72,b0+r*rs+.40),(xb,r*dp+.78,b0+r*rs+.78),col)
            m_=int((xb-xa)/.62)
            for u in range(m_):
                if rng.random()<.62:
                    X=xa+.3+u*.62; Y=r*dp+.52; crowd.append([round(o[0]+X*ca-Y*sa,2),round(o[1]+X*sa+Y*ca,2),round(o[2]+b0+r*rs+.40,2),round(rot,3)])
    B((-L/2-.2,-.2,-4),(-L/2,D+.2,H*.55),GY); B((L/2,-.2,-4),(L/2+.2,D+.2,H*.55),GY); B((-L/2,D,-4),(L/2,D+.25,H+1.2),W_)
    if roof:
        hz=H+4.6; m_=int(L//12)
        for k in range(m_+1):
            x=-L/2+k*L/m_; B((x-.18,D+.3,-4),(x+.18,D+.75,hz+1),W_)
            V=np.array([(x-.12,D+.5,hz+1.0),(x+.12,D+.5,hz+1.0),(x+.12,-2.2,hz+2.0),(x-.12,-2.2,hz+2.0),(x-.12,D+.5,hz-.1),(x+.12,D+.5,hz-.1),(x+.12,-2.2,hz+1.7),(x-.12,-2.2,hz+1.7)]); V=np.c_[V[:,0]*ca-V[:,1]*sa+o[0],V[:,0]*sa+V[:,1]*ca+o[1],V[:,2]+o[2]]
            acc(V,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],W_)
        V=np.array([(-L/2-1,D+1,hz+1.02),(L/2+1,D+1,hz+1.02),(L/2+1,-3,hz+2.05),(-L/2-1,-3,hz+2.05)]); V=np.vstack([V,V+(0,0,.22)]); V=np.c_[V[:,0]*ca-V[:,1]*sa+o[0],V[:,0]*sa+V[:,1]*ca+o[1],V[:,2]+o[2]]
        acc(V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],(.80,.81,.82))
        for k in range(int(L//22)):
            a=(-L/2+6+k*22,-3.05); b=(-L/2+18+k*22,-3.05); f_=lambda p:(o[0]+p[0]*ca-p[1]*sa,o[1]+p[0]*sa+p[1]*ca,o[2]); quad(f_(a),f_(b),hz+2.35,hz+3.85,(k*3+1)%12)
    flush()
stand((-105,y0-17,-.1),math.pi,150,16,True,'stA'); stand((62,y0-17,0),math.pi,120,14,True,'stB',(BL,W_)); 
def onside(i,side,off,L,rows,nm,roof,seat):
    w=(wl if side>0 else wr)[i%n]; p=P3([i%n],[(w+off)*side])[0]; h=T['h'][i%n]; rot=h if side>0 else h+math.pi; stand((p[0],p[1],p[2]-.2),rot,L,rows,roof,nm,seat)
i1=int(tree.query((432,-190))[1])+4; onside(i1,-1,8,64,14,'stC',True,(RD,W_))
i5=int(tree.query((396,418))[1]); onside(i5,-1,9,54,12,'stD',False,(BL,W_))
i12=int(tree.query((-388,325))[1]); onside(i12,-1,9,50,12,'stE',False,((.7,.35,.02),W_))
# gantry
SF=62; GROUP='gantry'
def gant(i,H=6.6,cellk=12,lights=False,depth=.9):
    a=P3([i],[wl[i]+1.2])[0]; b=P3([i],[-(wr[i]+1.2)])[0]; h=T['h'][i]; z=c[i,2]; mid=(a+b)/2; L=np.linalg.norm((a-b)[:2])/2
    B=lambda lo,hi,col,m='vc': vbox(lo,hi,col,m,h+math.pi/2,(mid[0],mid[1],z))
    for s in (-1,1): B((s*L-.35,-depth/2,-2),(s*L+.35,depth/2,H+1.9),(.16,.165,.175))
    B((-L,-depth/2,H),(L,depth/2,H+.25),(.16,.165,.175)); B((-L,-depth/2,H+1.7),(L,depth/2,H+1.95),(.16,.165,.175)); B((-L,-.2,H+.2),(L,.2,H+1.75),DK)
    t=np.r_[T['T'][i],0]; nr=np.r_[-T['N'][i],0]; 
    for sg in (-1,1):
        m0=np.array([mid[0],mid[1],z])+t*sg*(depth/2+.03); q=nr if sg<0 else -nr
        for k,off in ((cellk,0),(3,-14.),(9,14.)): quad(m0+q*(off-6.6),m0+q*(off+6.6),H+.18,H+1.82,k,back=False)
gant(SF)
gant(1150,cellk=4); gant(1500,cellk=8)
flush()
# footbridge
GROUP='bridge'; i=430; h=T['h'][i]; p=c[i]
B=lambda lo,hi,col,m='vc': vbox(lo,hi,col,m,h+math.pi/2,(p[0],p[1],p[2]))
B((-24,-1.8,6.6),(24,1.8,7.1),GY); 
for s in (-1,1): B((s*24-1.5,-2.2,-6),(s*24+1.5,2.2,7.1),W_); B((-24,s*1.75-.06,7.1),(24,s*1.75+.06,8.3),RD)
t=np.r_[T['T'][i],0];nr=np.r_[-T['N'][i],0]
for sg in (-1,1):
    q=nr if sg<0 else -nr
    for k,o_ in ((12,0),(6,-14.5),(1,14.5)): quad(p+t*sg*1.9+q*(o_-6.4),p+t*sg*1.9+q*(o_+6.4),6.9,8.5,k,back=False)
flush()
# boards, marshal posts, lamps
GROUP='props'
brake=[(int(tree.query(q)[1]),s) for q,s in (((410,-225),-1),((420,390),-1),((-370,358),-1),((-499,-170),-1),((285,240),1),((8,395),-1))]
for bi,s in brake:
    for k,m_ in enumerate((150,100,50)):
        i=(bi-int((m_+6)/T['ds']))%n; w=hw+3.2; p=P3([i],[w*s])[0]; nr=np.r_[T['N'][i],0]*s; a=p-nr*.55; b=p+nr*.55
        if s>0: a,b=b,a
        # faces oncoming traffic (-T)
        a,b=(p+np.r_[T['N'][i],0]*.6,p-np.r_[T['N'][i],0]*.6); u0=k*.25/2+.0; quad(a,b,.55,1.75,0,uvr=(k*.125,0,(k+1)*.125,.125))
        for v in (a,b): vbox((-.03,-.03,-.3),(.03,.03,.6),GY,'vc',0,tuple(v))
for i in range(40,n,95):
    s=1 if (i//95)%2 else -1; w=(wl if s>0 else wr)[i]
    if T['pit'][i]>.2: continue
    p=P3([i],[(w+2.2)*s])[0]; h=T['h'][i]; B=lambda lo,hi,col,m='vc': vbox(lo,hi,col,m,h,tuple(p))
    B((-1.1,-.9,-.6),(1.1,.9,1.0),GY); B((-1.1,-.9,3.0),(1.1,.9,3.15),(.85,.32,.02))
    for a in (-1.05,1.05):
        for b in (-.85,.85): B((a-.05,b-.05,1),(a+.05,b+.05,3),(.85,.32,.02))
    B((-1.12,-.92,1.0),(1.12,.92,1.75),(.85,.32,.02))
for x in range(-290,250,45):
    for yy,s in ((y0+20.5,1),(y0-13.6,-1)):
        bx(x-.12,x+.12,yy-.12,yy+.12,-2,15,GY); bx(x-1.1,x+1.1,yy-.3,yy+.3,15,15.35,DK); bx(x-1.0,x+1.0,yy-.25,yy+.25,14.94,15,(1,1,1),'lamp')
flush()
# ---- terrain
xs=np.arange(-1035,990,8.0); ys=np.arange(-880,1100,8.0); XX,YY=np.meshgrid(xs,ys); ZZ,D0,EE,LL=terr(XX,YY); low=(D0<EE+8.5); ZZ=np.where(low,ZZ-1.6,ZZ)
pdm=(XX>-296)&(XX<231)&(YY>-226)&(YY<-155); ZZ=np.where(pdm,ZZ-1.0,ZZ)
dens=fbm(XX/150+3,YY/150+1,4,33); forest=ss(.47,.56,dens)*ss(14,40,D0-EE)
nx=11; ny=10; xi=np.linspace(0,len(xs)-1,nx+1).astype(int); yi=np.linspace(0,len(ys)-1,ny+1).astype(int); gy,gx=np.gradient(ZZ,8.0); slope=np.hypot(gx,gy)
COLT=np.stack([forest,np.clip(slope*1.2,0,1),fbm(XX/60,YY/60,3,9)],-1)
for a in range(nx):
    for b in range(ny):
        sl=(slice(yi[b],yi[b+1]+1),slice(xi[a],xi[a+1]+1)); V=np.stack([XX[sl],YY[sl],ZZ[sl]],-1); o=grid(V,'terrain',f'ter_{a}_{b}',COLT[sl],V[...,:2])
        nrm=np.stack([-gx[sl],-gy[sl],np.ones_like(gx[sl])],-1).reshape(-1,3); nrm/=np.linalg.norm(nrm,axis=1)[:,None]; o.data.normals_split_custom_set_from_vertices(nrm.tolist())
# lake
a=np.linspace(0,2*math.pi,64,endpoint=False); obj_from([(LAKE[0]+130*math.cos(t),LAKE[1]+130*math.sin(t),-7.2) for t in a],[tuple(range(64))],'lake',['water'])
# ---- trees
def blocked(x,y):
    if -315<x<245 and -300<y<-140: return True
    for (sx,sy,r) in STX:
        if math.hypot(x-sx,y-sy)<r: return True
    return False
STX=[(P3([k%n],[-(wr[k%n]+14)])[0][0],P3([k%n],[-(wr[k%n]+14)])[0][1],44) for k in (i1,i5,i12)]+[(c[430,0],c[430,1],30)]
pts=[];
cand=np.c_[rng.uniform(-1010,960,30000),rng.uniform(-850,1070,30000)]; tz,td,te,tl=terr(cand[:,0],cand[:,1]); dn=fbm(cand[:,0]/150+3,cand[:,1]/150+1,4,33)
cell_={}
for (x,y),z,d,e,dd_ in zip(cand,tz,td,te,dn):
    m_=d-e
    if m_<9 or z<-5.4 or blocked(x,y): continue
    pr=1.0 if dd_>.50 else (.035 if m_>14 else .06)
    if m_>260: pr*=.42
    if rng.random()>pr: continue
    k=(int(x//5.5),int(y//5.5)); sp_=5.2 if m_<150 else 8.5
    if any((x-a)**2+(y-b)**2<sp_**2 for u in (-2,-1,0,1,2) for v in (-2,-1,0,1,2) for a,b in cell_.get((k[0]+u,k[1]+v),())): continue
    cell_.setdefault(k,[]).append((x,y)); con=fbm(np.array([x/200+9]),np.array([y/200+2]),2,71)[0]+.0035*(z-8); ty=0 if con+rng.normal(0,.05)>.5 else 1
    pts.append([round(float(x),1),round(float(y),1),round(float(z)-.25,1),ty,round(float(rng.uniform(.72,1.25)),2),round(float(rng.uniform(0,6.28)),2),int(m_)])
print('trees',len(pts),'near',sum(p[6]<75 for p in pts),'crowd',len(crowd),'tyres',len(tyres))
turb=[]
for k in range(9):
    x,y=-760+k*60+rng.uniform(-20,20),900+rng.uniform(-60,60) ; z=float(terr(np.array([x]),np.array([y]))[0][0]); turb.append([round(x,1),round(y,1),round(z,1)])
R=lambda a,k=3:[round(float(v),k) for v in a]
J=dict(n=n,ds=T['ds'],L=T['L'],hw=hw,sf=SF,x=R(c[:,0]),y=R(c[:,1]),z=R(c[:,2]),bank=R(T['bank'],4),wl=R(wl,2),wr=R(wr,2),line=R(line,2),kl=R(T['kl'],5),gl=R(gr_l,2),gr=R(gr_r,2),pit=R(T['pit'],2),kerbL=''.join('1' if v else '0' for v in KERB[1]),kerbR=''.join('1' if v else '0' for v in KERB[-1]),trees=pts,tyres=tyres,crowd=crowd,turb=turb,lights=R(c[SF]),sun=[math.cos(math.radians(31))*math.cos(math.radians(145)),math.cos(math.radians(31))*math.sin(math.radians(145)),math.sin(math.radians(31))])
json.dump(J,open('/home/claude/race/site/track.json','w'),separators=(',',':'))
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/race/blender/world.blend')
bpy.ops.export_scene.gltf(filepath='/home/claude/race/site/world.glb',export_format='GLB',export_yup=True,export_apply=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_animations=False,export_extras=False)
print('glb',os.path.getsize('/home/claude/race/site/world.glb')/1e6,'json',os.path.getsize('/home/claude/race/site/track.json')/1e6, 'tris',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects if o.type=='MESH'),len(bpy.data.objects))
