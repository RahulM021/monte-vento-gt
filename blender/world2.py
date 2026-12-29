import sys,os; sys.path.insert(0,'/home/claude/race/blender')
from carlib import *; from noise2 import *; import track as TR, json
from scipy.spatial import cKDTree
MAP=sys.argv[1]; TR.MAP=MAP; CITY=MAP=='porto'; MESA=MAP=='mesa'; SNOW=MAP=='fjell'; ISLA=MAP=='isla'; KAEDE=MAP=='kaede'; RING=MAP=='ring'; OUT=f'/home/claude/race/site/{MAP}'; os.makedirs(OUT,exist_ok=True)
reset(); MATS.clear(); rng=np.random.default_rng(7)
for n,c,mt,r in (('road',(.1,.1,.1),0,.9),('verge',(.1,.15,.05),0,1),('kerb',(.8,.1,.1),0,.6),('terrain',(.1,.15,.05),0,1),('armco',(.5,.52,.54),.85,.42),('vc',(1,1,1),0,.62),('vcm',(1,1,1),.8,.4),('glassb',(.03,.05,.07),.4,.06),('banner',(1,1,1),0,.55),('fence',(1,1,1),0,.6),('water',(.02,.05,.06),0,.05),('lamp',(1,1,1),0,.4),('paddock',(.1,.1,.1),0,.9),('bld',(.2,.21,.2),0,.5),('neon',(1,1,.9),0,.5),('rock',(.4,.2,.1),0,.95)): mat(n,c,mt,r)
import pickle; _pk=f'/home/claude/race/tracks/{MAP}.pkl'
if os.path.exists(_pk): T=pickle.load(open(_pk,'rb'))
else: T=TR.build(); pickle.dump(T,open(_pk,'wb'))
n=T['n']; c=T['c'];N=T['N'];Tn=T['T'];hw=T['hw'];wl=T['wl'];wr=T['wr']; S=np.arange(n)*T['ds']
tree=cKDTree(c[:,:2])
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
PADL=[]
LAKE={'mesa':(215,40,62),'fjell':(-190,30,92),'porto':None,'isla':None,'kaede':(190,15,60),'ring':(330,-25,46)}[MAP]
PADS=[(-60,-185,150,0),(480,-262,45,.5),(452,478,45,20)]
def hills(x,y):
    r=np.hypot(x+25,y-110)
    if CITY: return np.where(y<-284,-9.0,.15+0*x)
    if ISLA: # hills in the middle, beaches all round
        e=((np.abs(x)/660)**4+(np.abs(y-85)/np.where(y>85,440.,372.))**4)**.25+.16*(fbm(x/210+4,y/210+9,3,27)-.5); return (fbm(x/230+7,y/230+2,4,17)*66-8)*(1-ss(.50,.90,e))+3.*(1-ss(.84,.94,e))-13*ss(.90,1.10,e)
    if RING: return fbm(x/380+4,y/380+8,3,51)*11-3+26*ss(650,1000,r)*fbm(x/300+1,y/300+6,3,12)
    if KAEDE: h=fbm(x/280+21,y/280+6,4,71)*82-32+fbm(x/64,y/64,3,15)*8; return h+ss(420,980,r)*(40+90*fbm(x/400+5,y/400+1,3,18))
    if MESA:
        n=fbm(x/310+2.3,y/310+5.1,4,61)+.10*ss(560,900,r); m=fbm(x/34,y/34,3,13); q=n+.018*(m-.5); return fbm(x/120,y/120,4,9)*13-6+ss(.560,.585,q)*30+ss(.60,.622,q)*26+ss(.645,.672,q)*34+ss(.56,.7,n)*8*m
    h=fbm(x/300+14,y/300+3,4,91)*74-30+fbm(x/70,y/70,3,5)*9; return h+ss(400,980,r)*(55+110*fbm(x/420+1,y/420+2,3,8))
def terr_lake():
    i=np.argsort(((c[:,:2]-np.array(LAKE[:2]))**2).sum(1))[:60]; return c[i,2].min()-5.5
def terr(x,y,k=24):
    x=np.asarray(x,float);y=np.asarray(y,float); sh=x.shape; p=np.c_[x.ravel(),y.ravel()]
    d,i=tree.query(p,k=k); w=1/(d+.5)**5; near=(c[i,2]*w).sum(1)/w.sum(1)
    d0,i0=d[:,0],i[:,0]; lat=((p-c[i0,:2])*N[i0]).sum(1); edge=np.where(lat>0,wl[i0],wr[i0])
    base=near-.35-.02*np.clip(d0-edge,0,40)*(0 if CITY else 1)
    h=hills(p[:,0],p[:,1]); far=ss(2,{'mesa':52,'porto':40,'fjell':85,'isla':62,'kaede':74,'ring':95}[MAP],d0-edge-(6 if MESA else 9)); z=base+(np.maximum(h,near-(40 if CITY else 34 if ISLA else 22))-base)*far
    if LAKE is not None: dl=np.hypot(p[:,0]-LAKE[0],p[:,1]-LAKE[1])+18*(fbm(p[:,0]/60,p[:,1]/60,3,44)-.5)*2; zl=float(terr_lake()); z=np.where(dl<LAKE[2]+60, z*ss(LAKE[2]-22,LAKE[2]+60,dl)+(zl-2.4)*(1-ss(LAKE[2]-22,LAKE[2]+60,dl)),z)
    for a_,b_,h_ in PADL: g_=1-ss(33,62,np.hypot(p[:,0]-a_,p[:,1]-b_)); g_=np.where(d0<edge+1,0,g_); z=z*(1-g_)+h_*g_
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
v=np.minimum(np.sqrt(16/np.abs(T['kl']).clip(1e-5)),82)
for _ in range(3):
    for i in range(n): v[i]=min(v[i],np.sqrt(v[i-1]**2+2*T['ds']*min(9,300/v[i-1])))
    for i in range(n-1,-1,-1): v[i]=min(v[i],np.sqrt(v[(i+1)%n]**2+2*T['ds']*17))
mins=[]
for i in range(n):
    w=v[(np.arange(i-22,i+23))%n]
    if v[i]<=w.min()+1e-9 and not any(min(abs(i-j),n-abs(i-j))<25 for j,_,_ in mins):
        pre=v[(np.arange(i-140,i))%n]; k=140-int(np.argmax(pre[::-1]))-1; st_=(i-140+k)%n; mins.append((i,pre.max()-v[i],st_))
mins.sort(key=lambda q:-q[1]); print('corners',[(i,round(d,1)) for i,d,_ in mins])
STIDX=[]
for i,d,_ in mins:
    if len(STIDX)>=(6 if RING else 3): break
    sd=-1 if T['K'][i]>0 else 1; w=(wl if sd>0 else wr)[i]; p=P3([i],[(w+18)*sd])[0]; far_=np.abs((np.arange(n)-i+n//2)%n-n//2)>45
    if np.hypot(c[far_,0]-p[0],c[far_,1]-p[1]).min()<58 or (-360<p[0]<300 and p[1]<-130) or (LAKE and math.hypot(p[0]-LAKE[0],p[1]-LAKE[1])<LAKE[2]+45): continue
    STIDX.append((i,sd)); PADL.append((p[0],p[1],c[i,2]-.5))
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
        asp=np.zeros_like(ds_); asp[:,0]=.25; asp[:]=np.maximum(asp,1.0 if CITY else 0); asp[:,:]=np.maximum(asp,np.maximum(pit,0)[:,None]); asp[:,:5]=np.maximum(asp[:,:5],pr[:,None])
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
        o=obj_from(np.vstack(V),F,f'{g}_{m}',[m]); setcol(o,np.vstack(C_)); (setuv(o,np.vstack(U)) if m in ('banner','fence','bld','neon') else None)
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
PAL={'mesa':((.74,.60,.44),(.70,.17,.04),(.05,.22,.24)),'porto':((.36,.38,.42),(.02,.32,.42),(.45,.03,.25)),'fjell':((.80,.83,.86),(.03,.16,.42),(.62,.05,.04)),'isla':((.86,.84,.78),(.01,.36,.44),(.88,.30,.18)),'kaede':((.80,.74,.64),(.48,.05,.03),(.10,.10,.11)),'ring':((.82,.84,.87),(.02,.10,.50),(.85,.40,.02))}[MAP]
W_=PAL[0];DK=(.035,.036,.04);GY=(.38,.39,.40);RD=PAL[1];BL=PAL[2]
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
for m__,(i,sd) in enumerate(STIDX): onside(i,sd,9,[58,50,46,64,44,56][m__],[14,12,11,15,10,13][m__],'stC'+str(i),not SNOW and (m__==0 or RING),[(RD,W_),(BL,W_),(RD,BL)][m__%3])
print('stands',STIDX)
if False: i1=0; onside(i1,-1,8,64,14,'stC',True,(RD,W_))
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
flat_=gaussian_filter1d((np.abs(kk)<.0022).astype(float),16,mode='wrap')*(T['pit']<.01); SP=[]
for i in np.argsort(-flat_):
    if flat_[i]<.8 or len(SP)>=4: break
    if all(min(abs(i-j),n-abs(i-j))>150 for j in SP) and min(abs(i-SF),n-abs(i-SF))>240: SP.append(int(i))
print('spans',SP)
def arch(i,R=19.,r=6.):
    h=T['h'][i]; nv_,nu_=26,40; t=np.r_[T['T'][i],0.];nn=np.r_[T['N'][i],0.]; V=[]
    for u in np.linspace(-.12*np.pi,1.12*np.pi,nu_):
        for w in np.linspace(0,2*np.pi,nv_,endpoint=False):
            rr=r*(1+.55*abs(np.cos(u))**2); d=np.array([np.cos(u),np.sin(u)]); q=(R+rr*.72*np.cos(w))*d; p_=c[i]+nn*q[0]*1.12+np.array([0,0,q[1]*.82-.5])+t*rr*.9*np.sin(w); V.append(p_)
    V=np.array(V); m_=fbm(V[:,0]/5+V[:,2]/7,V[:,1]/5+V[:,2]/4,4,77)-.5; ctr=np.repeat(V.reshape(nu_,nv_,3).mean(1),nv_,0); V=ctr+(V-ctr)*(1+m_*.55)[:,None]
    ix=np.arange(nu_*nv_).reshape(nu_,nv_); F=np.stack([ix[:-1],np.roll(ix[:-1],-1,1),np.roll(ix[1:],-1,1),ix[1:]],-1).reshape(-1,4); o=obj_from(V,F,f'arch{i}',['rock'],smooth=True); fix_normals(o); setcol(o,np.full((len(V),3),1.))
def timber(i): # painted timber gate over the road
    h=T['h'][i]; p=(c[i,0],c[i,1],c[i,2]); w=max(wl[i],wr[i])+2.4; B=lambda lo,hi,col,m='vc': vbox(lo,hi,col,m,h+math.pi/2,p); R_=(.55,.045,.02); K_=(.03,.03,.032)
    for s in (-1,1):
        for q in range(8): a0=math.pi*q/8; B((s*w-.55*math.cos(a0)-.05,-.55*math.sin(a0)-.05,-3),(s*w+.55*math.cos(a0)+.05,.55*math.sin(a0)+.05,9.2),R_)
        B((s*w-.75,-.75,-3),(s*w+.75,.75,.9),K_); B((s*w-.7,-.7,8.9),(s*w+.7,.7,9.3),K_)
    B((-w-1.6,-.32,6.9),(w+1.6,.32,7.7),R_); B((-.6,-.4,7.7),(.6,.4,9.3),R_); m_=14; ca,sa=math.cos(h+math.pi/2),math.sin(h+math.pi/2)
    for z,th,ov,col in ((9.3,.7,2.6,R_),(10.0,.55,3.3,K_)): # curved top beams
        V=[]; F=[]
        for k in range(m_+1):
            x=(-1+2*k/m_)*(w+ov); u=(abs(x)/(w+ov))**3*1.1
            for y,q in ((-.6,0),(.6,0),(.6,th),(-.6,th)): V.append((p[0]+x*ca-y*sa,p[1]+x*sa+y*ca,p[2]+z+q+u))
        for k in range(m_): a=k*4; F+=[(a+j,a+(j+1)%4,a+4+(j+1)%4,a+4+j) for j in range(4)]
        F+=[(0,3,2,1),(m_*4,m_*4+1,m_*4+2,m_*4+3)]; acc(V,[f[::-1] for f in F],col)
if KAEDE:
    GROUP='torii'
    for i in SP[:3]: timber(i)
    flush(); GROUP='gantry'
elif MESA:
    for i in SP[:3]: arch(i,20+rng.uniform(0,3))
else:
    for q_,i in enumerate(SP[:2]): gant(i,cellk=[4,8][q_])
flush()
# footbridge
if not MESA and not KAEDE:
    GROUP='bridge'; i=SP[-1] if len(SP)>2 else SP[0]+60; h=T['h'][i]; p=c[i]
    B=lambda lo,hi,col,m='vc': vbox(lo,hi,col,m,h+math.pi/2,(p[0],p[1],p[2]))
    B((-24,-1.8,6.6),(24,1.8,7.1),GY); 
    for s in (-1,1): B((s*24-1.5,-2.2,-6),(s*24+1.5,2.2,7.1),W_); B((-24,s*1.75-.06,7.1),(24,s*1.75+.06,8.3),RD)
    t=np.r_[T['T'][i],0];nr=np.r_[-T['N'][i],0]
    for sg in (-1,1):
        q=nr if sg<0 else -nr
        for k,o_ in ((12,0),(6,-14.5),(1,14.5)): quad(p+t*sg*1.9+q*(o_-6.4),p+t*sg*1.9+q*(o_+6.4),6.9,8.5,k,back=False)
flush()
# boards, marshal posts, lamps
GROUP='props'; s=1
brake=[((i-int(26/T['ds']))%n,-1 if T['K'][i]>0 else 1) for i,d,_ in mins if d>17][:7]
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
def busy(x,y,rad): # keep scenery off the track, pits and stands
    d,i=tree.query((x,y)); lat=((np.array((x,y))-c[i,:2])*N[i]).sum(); return d-(wl if lat>0 else wr)[i]<rad or (-325-rad<x<250+rad and -300<y<-138+rad) or any(math.hypot(x-a,y-b)<r_+rad for a,b,r_ in STX)
STX=[(*P3([i],[((wl if sd>0 else wr)[i]+16)*sd])[0][:2],38) for i,sd in STIDX]; flags=[]
if CITY:
    for i in range(0,n,15): # street lamps
        sd=1 if (i//15)%2 else -1
        if T['pit'][i]>.3: sd=-1
        w=(wl if sd>0 else wr)[i]; p=P3([i],[(w+.9)*sd])[0]; z=TR.road_z(T,np.array([i]),np.array([w*sd]))[0]; GROUP=f'lamp{i//170}'; h=T['h'][i]+(0 if sd>0 else math.pi); g_=(p[0],p[1],z)
        if any(math.hypot(p[0]-a,p[1]-b)<30 for a,b,_ in STX): pass
        vbox((-.09,-.09,-1),(.09,.09,9.2),(.10,.11,.12),'vc',h,g_); vbox((-.06,-3.4,9.05),(.06,.1,9.2),(.10,.11,.12),'vc',h,g_); vbox((-.22,-3.6,8.98),(.22,-2.3,9.06),(1,1,1),'lamp',h,g_)
    B4=[(0,-1),(1,0),(0,1),(-1,0)]; nb=0; signs=0
    for gx in np.arange(-930,930,31.):
        for gy in np.arange(-262,960,31.):
            x=gx+rng.uniform(-3,3); y=gy+rng.uniform(-3,3); wx=rng.uniform(8.5,13); wy=rng.uniform(8.5,13); rad=max(wx,wy)*1.2
            if y<-262+rad or busy(x,y,rad+2.5) or rng.random()<.07: continue
            d,i=tree.query((x,y)); tall=rng.random(); H=rng.uniform(11,27) if tall<.70 or d<34 else rng.uniform(34,72) if tall<.92 else rng.uniform(85,165)
            if d>330: H*=1.25
            if d>420 and rng.random()<.35: continue
            GROUP=f'bld{int((x+1000)//330)}_{int((y+400)//330)}'; sd_=rng.random(); st_=rng.random(); tn=rng.random(); zb=-1.
            P_=[(-wx,-wy),(wx,-wy),(wx,wy),(-wx,wy)]; u=0
            for f_ in range(4):
                a_=P_[f_]; b_=P_[(f_+1)%4]; L_=math.hypot(a_[0]-b_[0],a_[1]-b_[1]); acc([(x+a_[0],y+a_[1],zb),(x+b_[0],y+b_[1],zb),(x+b_[0],y+b_[1],H),(x+a_[0],y+a_[1],H)],[(0,1,2,3)],(sd_,st_,tn),'bld',[(u,0),(u+L_,0),(u+L_,H-zb),(u,H-zb)]); u+=L_+7
            acc([(x-wx,y-wy,H),(x+wx,y-wy,H),(x+wx,y+wy,H),(x-wx,y+wy,H)],[(0,1,2,3)],(.05,.055,.065)); 
            if H<75: vbox((x-wx*.4,y-wy*.3,H),(x+wx*.1,y+wy*.3,H+2.4),(.10,.11,.12)); vbox((x+wx*.4,y-wy*.6,H),(x+wx*.7,y-wy*.2,H+1.3),(.16,.17,.18))
            else: vbox((x-.15,y-.15,H),(x+.15,y+.15,H+12),(.2,.2,.2)); vbox((x-.4,y-.4,H+12),(x+.4,y+.4,H+12.8),(1,.05,.03),'neon')
            nb+=1
            if d<62 and signs<70 and rng.random()<.62:
                dx,dy=c[i,0]-x,c[i,1]-y; k_=(1 if dx>0 else 3) if abs(dx)*wy>abs(dy)*wx else (2 if dy>0 else 0); a_=np.array(P_[k_]);b_=np.array(P_[(k_+1)%4]); m_=(a_+b_)/2; t_=(b_-a_)/np.linalg.norm(b_-a_); nn=np.array([t_[1],-t_[0]]); hw_=min(np.linalg.norm(b_-a_)/2-1,8.5); z_=min(H-3,rng.uniform(6.5,13)); q0=np.r_[np.array((x,y))+m_+nn*.35-t_*hw_,0]; q1=np.r_[np.array((x,y))+m_+nn*.35+t_*hw_,0]; quad(q0,q1,z_,z_+hw_*.25,signs%12,'neon'); signs+=1
    print('buildings',nb,'signs',signs); GROUP='quay'; bx(-1000,1000,-289,-286,-9,.9,(.30,.31,.33)); bx(-1000,1000,-286,-284.4,.9,1.05,(.45,.46,.48))
    for x in np.arange(-960,980,40.): bx(x-.08,x+.08,-285.4,-285.24,.9,5.2,(.1,.11,.12)); bx(x-.35,x+.35,-285.6,-285,5.2,5.6,(1,1,1),'lamp')
    for k in range(17): # yachts
        x=-420+k*52+rng.uniform(-8,8); L_=rng.uniform(9,17); yb=-306-rng.uniform(0,16); w_=L_*.15; r_=rng.choice([0,math.pi]); o_=(x,yb,-3.); V=[(-L_/2,-w_,0),(L_*.2,-w_,0),(L_/2,0,.4),(L_*.2,w_,0),(-L_/2,w_,0)]; V=V+[(a*1.05,b*1.25,1.5+(.5 if a>L_*.3 else 0)) for a,b,h in V]; ca=math.cos(r_); V=[(o_[0]+a*ca,o_[1]+b*ca,o_[2]+h) for a,b,h in V]; acc(V,[(0,1,6,5),(1,2,7,6),(2,3,8,7),(3,4,9,8),(4,0,5,9),(9,5,6,7,8)[::-1]],(.80,.82,.85)); vbox((-L_*.3,-w_*.8,1.5),(L_*.12,w_*.8,2.8),(.75,.77,.8),'vc',r_,o_); vbox((-L_*.29,-w_*.82,1.9),(L_*.13,w_*.82,2.4),(1,.8,.5),'lamp' if k%2 else 'glassb',r_,o_); vbox((-.05,-.05,2.8),(.05,.05,L_*.9),(.8,.8,.8),'vc',r_,o_)
    for k in range(4): # harbour cranes
        x=470+k*62; o_=(x,-322,-3); OR=(.75,.22,.03)
        for a in (-9,9):
            for b_ in (-7,7): vbox((a-.6,b_-.6,0),(a+.6,b_+.6,34),OR,'vc',0,o_)
        vbox((-10,-7.6,33),(10,7.6,35),OR,'vc',0,o_); vbox((-1.4,-44,38),(1.4,24,40.4),OR,'vc',0,o_); vbox((-1.2,-2,35),(1.2,2,54),OR,'vc',0,o_); vbox((-3,8,35),(3,14,39),(.7,.7,.7),'vc',0,o_); vbox((-.5,-44.4,40.4),(.5,-43.4,41.2),(1,.05,.03),'neon',0,o_); vbox((-1.2,-30,37.7),(1.2,-28,38),(1,1,1),'lamp',0,o_)
    bx(420,760,-345,-300,-6,-2.6,(.28,.28,.29)); 
    for k in range(60): x=430+(k%15)*13; z=-2.6+2.6*(k//15); bx(x,x+12.2,-318.,-315.5,z,z+2.6,tc[(k*7)%6])
    flush()
if SNOW or KAEDE or ISLA:
    GROUP='cabins'; cab=0; WD={'fjell':(.20,.10,.045),'kaede':(.26,.15,.07),'isla':(.72,.66,.54)}[MAP]; RF={'fjell':(.86,.89,.94),'kaede':(.085,.08,.085),'isla':(.42,.29,.13)}[MAP]
    for _ in range(4000):
        if cab>=16: break
        i=int(rng.integers(0,n)); sd=rng.choice([-1,1]); w=(wl if sd>0 else wr)[i]; p=P3([i],[(w+rng.uniform(17,42))*sd])[0]
        if busy(p[0],p[1],13) or (LAKE and math.hypot(p[0]-LAKE[0],p[1]-LAKE[1])<LAKE[2]+24) or any(math.hypot(p[0]-a,p[1]-b)<40 for a,b,_ in STX): continue
        z=float(terr(np.array([p[0]]),np.array([p[1]]))[0][0])-.6; h=T['h'][i]+rng.uniform(-.4,.4); o_=(p[0],p[1],z); L_=rng.uniform(4.5,7); w_=rng.uniform(3.2,4.4); vbox((-L_,-w_,-2),(L_,w_,3.6),WD,'vc',h,o_); STX.append((p[0],p[1],10))
        for k in range(8): vbox((-L_-.1,-w_-.1,k*.45),(L_+.1,w_+.1,k*.45+.05),(.10,.05,.02),'vc',h,o_)
        ca,sa=math.cos(h),math.sin(h); f_=lambda V:[(o_[0]+a*ca-b*sa,o_[1]+a*sa+b*ca,o_[2]+q) for a,b,q in V]; e_=L_+.9; g_=w_+1.
        for (lift,col,m_) in ((0,(.16,.08,.04),'vc'),(.42,RF,'vc')): V=[(-e_,-g_,3.0+lift),(e_,-g_,3.0+lift),(e_,0,6.6+lift),(-e_,0,6.6+lift),(-e_,g_,3.0+lift),(e_,g_,3.0+lift)]; V+= [(a,b,q-.38) for a,b,q in V]; acc(f_(V),[(0,1,2,3),(3,2,5,4),(6,9,8,7),(9,10,11,8),(0,6,7,1),(4,5,11,10),(0,3,9,6),(3,4,10,9),(1,7,8,2),(2,8,11,5)],col,m_)
        acc(f_([(-L_,-w_,3.5),(-L_,w_,3.5),(-L_,0,6.3)]),[(0,2,1),(0,1,2)],WD); acc(f_([(L_,-w_,3.5),(L_,w_,3.5),(L_,0,6.3)]),[(0,1,2),(0,2,1)],WD)
        for x_ in (-L_*.55,0,L_*.55):
            for y_ in (-w_-.03,w_+.03): vbox((x_-.55,y_-.05,1.2),(x_+.55,y_+.05,2.4),(1,.62,.25),'neon',h,o_)
        vbox((L_*.4,-.5,4.5),(L_*.4+.9,.4,7.9),(.30,.29,.28),'vc',h,o_); vbox((L_*.4-.06,-.56,7.9),(L_*.4+.96,.46,8.2),RF,'vc',h,o_); cab+=1
    print('cabins',cab); flush()
def tower(x,y,z,tiers,W0,wall,roof,hh=5.2,lamp=True): # tapering tiers with upturned roofs
    for t in range(tiers):
        w=W0*(1-.13*t); zb_=z+t*hh; vbox((-w,-w,-3 if t==0 else 0),(w,w,hh-1),wall,'vc',0,(x,y,zb_))
        for a in np.linspace(-w,w,6): [vbox((a-.12,s*w-.08,0),(a+.12,s*w+.08,hh-1),(.42,.04,.02),'vc',0,(x,y,zb_)) for s in (-1,1)]; [vbox((s*w-.08,a-.12,0),(s*w+.08,a+.12,hh-1),(.42,.04,.02),'vc',0,(x,y,zb_)) for s in (-1,1)]
        if lamp: [vbox((-w*.55 if q else s*w-.1,s*w-.1 if q else -w*.55,1.2),(w*.55 if q else s*w+.1,s*w+.1 if q else w*.55,2.9),(1,.7,.35),'neon',0,(x,y,zb_)) for s in (-1,1) for q in (0,1)]
        e=w+2.6; V=[]; m_=6
        for k in range(4):
            for j in range(m_):
                u=-1+2*j/m_; q=(e,e*u) if k==0 else (-e*u,e) if k==1 else (-e,-e*u) if k==2 else (e*u,-e); V.append((x+q[0],y+q[1],zb_+hh-1.3+.9*abs(u)**3))
        n_=len(V); V2=[(x+(a-x)*.42,y+(b-y)*.42,zb_+hh+.5) for a,b,_ in V]; F=[(i,(i+1)%n_,n_+(i+1)%n_,n_+i) for i in range(n_)]; acc(V+V2,F,roof); acc([(a,b,q-.3) for a,b,q in V]+[(x+(a-x)*.42,y+(b-y)*.42,zb_+hh+.1) for a,b,_ in V],[f[::-1] for f in F],(.20,.09,.05)); acc(V2,[tuple(range(n_))],roof)
    vbox((-.12,-.12,0),(.12,.12,6),(.55,.42,.12),'vc',0,(x,y,z+tiers*hh)); 
    for q in range(5): vbox((-.42+.05*q,-.42+.05*q,1.2+q*.8),(.42-.05*q,.42-.05*q,1.4+q*.8),(.55,.42,.12),'vc',0,(x,y,z+tiers*hh))
if KAEDE:
    GROUP='pagoda'; 
    for px_,py_,tn_ in ((70,20,5),(-150,120,3)): z=float(terr(np.array([px_]),np.array([py_]))[0][0])-.4; print('pagoda clear',busy(px_,py_,14)); tower(px_,py_,z,tn_,6.5 if tn_>3 else 4.6,(.80,.76,.68),(.07,.085,.085)); STX.append((px_,py_,17))
    flush()
if ISLA:
    GROUP='coast'; best=None # lighthouse on the shore, boats at anchor
    for a in np.linspace(-.5,.9,60):
        for r_ in range(560,820,8):
            x,y=r_*math.cos(a),r_*math.sin(a); z=float(terr(np.array([x]),np.array([y]))[0][0])
            if z<-1.6:
                if not busy(x,y,20) and (best is None or abs(a+.05)<abs(best[3]+.05)): best=(x,y,z,a)
                break
    x,y,z,_a=best; print('lighthouse',best); STX.append((x,y,14)); vbox((-5,-5,-5),(5,5,2.4),(.50,.48,.45),'vc',0,(x,y,z))
    for q in range(10):
        ra=3.2-.13*q; V=[(x+rr*math.cos(t),y+rr*math.sin(t),z+2.4+zz) for zz,rr in ((q*3,ra),(q*3+3,ra-.13)) for t in np.linspace(0,2*math.pi,18,endpoint=False)]; acc(V,[(i,(i+1)%18,18+(i+1)%18,18+i) for i in range(18)],(.82,.82,.80) if q%2 else (.62,.05,.03))
    vbox((-2.6,-2.6,32.4),(2.6,2.6,32.9),(.1,.1,.1),'vc',0,(x,y,z)); vbox((-1.3,-1.3,32.9),(1.3,1.3,35.4),(1,1,1),'lamp',0,(x,y,z)); acc([(x-1.8,y-1.8,z+35.4),(x+1.8,y-1.8,z+35.4),(x+1.8,y+1.8,z+35.4),(x-1.8,y+1.8,z+35.4),(x,y,z+37.4)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4),(3,2,1,0)],(.62,.05,.03))
    nb=0
    for k in range(400):
        if nb>=26: break
        a=rng.uniform(0,2*math.pi); r_=rng.uniform(600,980); x,y=r_*math.cos(a),r_*math.sin(a)+60
        if float(terr(np.array([x]),np.array([y]))[0][0])>-7: continue
        L_=rng.uniform(8,15); w_=L_*.16; r2=rng.uniform(0,6.28); o_=(x,y,-3.3); ca,sa=math.cos(r2),math.sin(r2); V=[(-L_/2,-w_,0),(L_*.2,-w_,0),(L_/2,0,.4),(L_*.2,w_,0),(-L_/2,w_,0)]; V=V+[(a_*1.05,b*1.25,1.4+(.5 if a_>L_*.3 else 0)) for a_,b,h in V]; hull=[(.82,.84,.86),(.02,.22,.45),(.60,.06,.04),(.78,.50,.10)][nb%4]; W2=lambda V:[(o_[0]+a_*ca-b*sa,o_[1]+a_*sa+b*ca,o_[2]+h) for a_,b,h in V]; acc(W2(V),[(0,1,6,5),(1,2,7,6),(2,3,8,7),(3,4,9,8),(4,0,5,9),(9,8,7,6,5)[::-1]],hull); vbox((-L_*.3,-w_*.7,1.4),(L_*.08,w_*.7,2.5),(.75,.70,.62),'vc',r2,o_); vbox((-.06,-.06,1.4),(.06,.06,L_*1.1),(.5,.4,.3),'vc',r2,o_)
        if nb%2==0: sl=[(-.05,0,2.4),(-L_*.42,0,2.6),(-.05,0,L_*1.05)]; sc=(.86,.84,.78) if nb%4 else (.80,.36,.14); acc(W2(sl),[(0,1,2),(2,1,0)],sc); acc(W2([(.1,0,2.2),(L_*.45,0,1.9),(.1,0,L_*.95)]),[(0,1,2),(2,1,0)],sc)
        nb+=1
    flush()
if RING:
    GROUP='masts' # floodlight masts outside the corners and a big screen on the infield
    for i in range(25,n,58):
        sd=1 if (i//58)%2 else -1; w=(wl if sd>0 else wr)[i]; p=P3([i],[(w+9)*sd])[0]
        if busy(p[0],p[1],5) or T['pit'][i]>.05: continue
        h=T['h'][i]+(0 if sd<0 else math.pi); z=float(terr(np.array([p[0]]),np.array([p[1]]))[0][0]); o_=(p[0],p[1],z); vbox((-.35,-.35,-2),(.35,.35,24),(.50,.52,.55),'vc',h,o_); vbox((-3.2,-.25,23),(3.2,.25,26.6),(.20,.21,.23),'vc',h,o_)
        for a in range(5):
            for b in range(3): vbox((-2.9+a*1.2,.22,23.3+b*1.1),(-1.9+a*1.2,.42,24.1+b*1.1),(1,1,1),'lamp',h,o_)
        STX.append((p[0],p[1],3))
    x,y=60,-60; z=float(terr(np.array([x]),np.array([y]))[0][0]); vbox((-14,-.8,-2),(-13,.8,18),DK,'vc',0,(x,y,z)); vbox((13,-.8,-2),(14,.8,18),DK,'vc',0,(x,y,z)); vbox((-15,-.7,7),(15,.7,19),DK,'vc',0,(x,y,z)); quad((x-14.4,y-.75,z),(x+14.4,y-.75,z),14.4,18.2,12,back=False); quad((x-14.4,y-.75,z),(x+14.4,y-.75,z),10.6,14.0,3,back=False); quad((x-14.4,y-.75,z),(x+14.4,y-.75,z),7.4,10.3,6,back=False); STX.append((x,y,20)); flush()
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
if LAKE: zl=terr_lake(); a=np.linspace(0,2*math.pi,64,endpoint=False); obj_from([(LAKE[0]+(LAKE[2]+42)*math.cos(t),LAKE[1]+(LAKE[2]+42)*math.sin(t),zl) for t in a],[tuple(range(64))],'lake',['water'])
else: obj_from([(-3000,-3200,-3.2),(3000,-3200,-3.2),(3000,3200 if ISLA else -280,-3.2),(-3000,3200 if ISLA else -280,-3.2)],[(0,1,2,3)],'lake',['water'])
# ---- trees
def blocked(x,y):
    if -315<x<245 and -300<y<-140: return True
    for (sx,sy,r) in STX:
        if math.hypot(x-sx,y-sy)<r: return True
    return False
_=[(P3([k%n],[-(wr[k%n]+14)])[0][0],P3([k%n],[-(wr[k%n]+14)])[0][1],44) for k in []]
pts=[];
cand=np.c_[rng.uniform(-1010,960,30000),rng.uniform(-850,1070,30000)]; tz,td,te,tl=terr(cand[:,0],cand[:,1]); dn=fbm(cand[:,0]/150+3,cand[:,1]/150+1,4,33)
cell_={}
rocks=[]
def near_ok(x,y,sp_):
    k=(int(x//5.5),int(y//5.5)); r_=int(sp_//5.5)+1
    if any((x-a)**2+(y-b)**2<sp_**2 for u in range(-r_,r_+1) for v_ in range(-r_,r_+1) for a,b in cell_.get((k[0]+u,k[1]+v_),())): return False
    cell_.setdefault(k,[]).append((x,y)); return True
def addt(x,y,z,ty,s0,s1,m_): pts.append([round(float(x),1),round(float(y),1),round(float(z),1),ty,round(float(rng.uniform(s0,s1)),2),round(float(rng.uniform(0,6.28)),2),int(m_)])
if MESA:
    sx=(terr(cand[:,0]+3,cand[:,1])[0]-tz)/3; sy=(terr(cand[:,0],cand[:,1]+3)[0]-tz)/3; sl=np.hypot(sx,sy)
    for (x,y),z,d,e,dd_,g_ in zip(cand,tz,td,te,dn,sl):
        m_=d-e
        if m_<6 or blocked(x,y): continue
        dl=math.hypot(x-LAKE[0],y-LAKE[1])
        if LAKE[2]-6<dl<LAKE[2]+24:
            if m_>12 and z>terr_lake()+.2 and near_ok(x,y,5.5): addt(x,y,z-.2,2,.7,1.25,m_)
            continue
        if dl<LAKE[2]+20 or g_>.38: continue
        u=rng.random(); f_=1 if m_<160 else .35
        if u<.050*f_ and near_ok(x,y,9): addt(x,y,z-.1,0,.7,1.35,m_)
        elif u<.34*f_ and near_ok(x,y,3.4): addt(x,y,z-.05,1,.55,1.4,m_)
        elif u<.375*f_ and m_>11 and near_ok(x,y,6): rocks.append([round(float(x),1),round(float(y),1),round(float(z)-.3,1),round(float(rng.uniform(.5,2.6)),2),round(float(rng.uniform(0,6.28)),2)])
elif ISLA or KAEDE or RING:
    for (x,y),z,d,e,dd_ in zip(cand,tz,td,te,dn):
        m_=d-e
        if m_<(9 if ISLA else 10) or blocked(x,y) or (LAKE and math.hypot(x-LAKE[0],y-LAKE[1])<LAKE[2]+13): continue
        if ISLA:
            if z<-2.3 or z>60: continue
            shore=z<1.5; u=rng.random()
            if u<(.24 if shore else .15)*(1 if m_<240 else .3) and near_ok(x,y,6.5): addt(x,y,z-.15,0,.8,1.35,m_)
            elif not shore and u<(.42 if dd_>.50 else .17) and near_ok(x,y,6.8 if m_<150 else 10): addt(x,y,z-.25,1,.55,1.1,m_)
            elif u>.80 and m_<120 and near_ok(x,y,3.2): addt(x,y,z-.05,2,.6,1.3,m_)
        elif KAEDE:
            if rng.random()>(.95 if dd_>.44 else .20)*(1 if m_<260 else .5) or not near_ok(x,y,6.4 if m_<150 else 9.5): continue
            addt(x,y,z-.25,1 if rng.random()<.16 else 0,.6,1.2,m_)
        else:
            if rng.random()>(.85 if dd_>.53 else .05)*(1 if m_<260 else .5) or not near_ok(x,y,7 if m_<150 else 10): continue
            addt(x,y,z-.25,1 if rng.random()<.2 else 0,.6,1.15,m_)
elif CITY:
    for i in range(0,n,9):
        for sd in (1,-1):
            w=(wl if sd>0 else wr)[i]; p=P3([i],[(w+3.4)*sd])[0]
            if T['pit'][i]>.02 or busy(p[0],p[1],2.6) or rng.random()<.25 or not near_ok(p[0],p[1],9): continue
            addt(p[0],p[1],.0,0 if rng.random()<.72 else 1,.85,1.2,3) if True else 0
    for x in np.arange(-900,900,17.): addt(x+rng.uniform(-2,2),-280,.0,0,.9,1.25,40)
else:
    for (x,y),z,d,e,dd_ in zip(cand,tz,td,te,dn):
        m_=d-e
        if m_<8 or math.hypot(x-LAKE[0],y-LAKE[1])<LAKE[2]+14 or blocked(x,y): continue
        pr=1.0 if dd_>.46 else (.05 if m_>14 else .08)
        if m_>260: pr*=.45
        if rng.random()>pr or not near_ok(x,y,5.0 if m_<150 else 8.5): continue
        addt(x,y,z-.25,0,.62,1.35,m_)
print('trees',len(pts),'near',sum(p[6]<75 for p in pts),'crowd',len(crowd),'tyres',len(tyres))
turb=[]
for k in range(0):
    x,y=-760+k*60+rng.uniform(-20,20),900+rng.uniform(-60,60) ; z=float(terr(np.array([x]),np.array([y]))[0][0]); turb.append([round(x,1),round(y,1),round(z,1)])
R=lambda a,k=3:[round(float(v),k) for v in a]
J=dict(n=n,ds=T['ds'],L=T['L'],hw=hw,sf=SF,x=R(c[:,0]),y=R(c[:,1]),z=R(c[:,2]),bank=R(T['bank'],4),wl=R(wl,2),wr=R(wr,2),line=R(line,2),kl=R(T['kl'],5),gl=R(gr_l,2),gr=R(gr_r,2),pit=R(T['pit'],2),map=MAP,flora={'mesa':['cactus','shrub','palm'],'porto':['palm','broad'],'fjell':['spruce'],'isla':['palm','broad','shrub'],'kaede':['broad','spruce'],'ring':['broad','spruce']}[MAP],rocks=rocks,water=(None if not LAKE else [LAKE[0],LAKE[1],round(float(terr_lake()),2)]),stands=[[round(float(a),1),round(float(b),1)] for a,b in [(-105,-242),(62,-242)]+[tuple(P3([i],[((wl if sd>0 else wr)[i]+14)*sd])[0][:2]) for i,sd in STIDX]],kerbL=''.join('1' if v else '0' for v in KERB[1]),kerbR=''.join('1' if v else '0' for v in KERB[-1]),trees=pts,tyres=tyres,crowd=crowd,turb=turb,lights=R(c[SF]),sun=(lambda a,e:[math.cos(e)*math.cos(a),math.cos(e)*math.sin(a),math.sin(e)])(*map(math.radians,{'mesa': (168, 13), 'porto': (120, 58), 'fjell': (200, 11), 'isla': (-60, 38), 'kaede': (145, 31), 'ring': (-60, 7)}[MAP])))
json.dump(J,open(OUT+'/track.json','w'),separators=(',',':'))
bpy.ops.wm.save_as_mainfile(filepath=f'/home/claude/race/blender/world_{MAP}.blend')
bpy.ops.export_scene.gltf(filepath=OUT+'/world.glb',export_format='GLB',export_yup=True,export_apply=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_animations=False,export_extras=False)
print('glb',os.path.getsize(OUT+'/world.glb')/1e6,'json',os.path.getsize(OUT+'/track.json')/1e6, 'tris',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in bpy.data.objects if o.type=='MESH'),len(bpy.data.objects))
