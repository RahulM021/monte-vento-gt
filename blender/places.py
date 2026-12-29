# finds level, unobstructed spots beside each track for the Indian props
import sys,os,json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from carlib import *
A=os.path.join(HERE,'..','..','monte-vento-gt','public','assets') if not os.path.exists(os.path.join(HERE,'..','public')) else os.path.join(HERE,'..','public','assets')
FILES={'monte':('world','track'),'mesa':('world_mesa','mesa_track'),'porto':('world_porto','porto_track'),'fjell':('world_fjell','fjell_track'),'isla':('world_isla','isla_track'),'kaede':('world_kaede','kaede_track'),'ring':('world_ring','ring_track')}
if len(sys.argv)>1: FILES={k:FILES[k] for k in sys.argv[1].split(',')}
A='/home/claude/race/tracks'
#            half length, half depth, height, max slope across footprint, gap from the wall
KIND={'lorry':(4.4,1.5,3.9,.9,1.6),'auto':(1.5,.85,2,.45,1.4),'stall':(3.0,1.9,3.1,.6,1.6),'cow':(1.3,.6,1.9,.5,1.5),'camel':(1.7,.7,2.8,.6,1.8),'pole':(.4,.4,9.3,.5,1.0),'stupa':(3.4,3.4,7,1.3,2.0)}
WANT={'monte':dict(gate=3,palace=1,lorry=9,stall=9,auto=13,cow=14,pole=16),'mesa':dict(gate=3,palace=2,lorry=8,stall=9,auto=10,camel=18,cow=5,pole=16),'porto':dict(gate=2,lorry=7,stall=8,auto=22,cow=4,pole=14),'fjell':dict(gate=2,stupa=9,lorry=9,stall=6,auto=3,cow=7,pole=14),'isla':dict(gate=2,lorry=7,stall=11,auto=14,cow=10,pole=16),'kaede':dict(gate=2,lorry=7,stall=9,auto=6,cow=12,pole=14),'ring':dict(gate=3,palace=1,lorry=10,stall=12,auto=12,pole=22)}
OUT={}
for m,(wf,tf) in FILES.items():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,wf+'.blend')); J=json.load(open(os.path.join(A,tf+'.json'))); n=J['n']; X,Y,Z=(np.array(J[k]) for k in 'xyz'); wl,wr=np.array(J['wl']),np.array(J['wr']); T=np.c_[np.roll(X,-1)-np.roll(X,1),np.roll(Y,-1)-np.roll(Y,1)]; T/=np.linalg.norm(T,axis=1)[:,None]; N=np.c_[-T[:,1],T[:,0]]
    G=([],[]); O=([],[])
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        mt=o.material_slots[0].name if o.material_slots else ''; t=G if mt in('terrain','verge','paddock','road') else None if mt in('kerb','water') else O
        if t is None: 
            if mt=='water': WZ=[(o.matrix_world@v.co) for v in o.data.vertices]
            continue
        b=len(t[0]); M=o.matrix_world; t[0].extend(M@v.co for v in o.data.vertices); t[1].extend(tuple(b+i for i in p.vertices) for p in o.data.polygons)
    g=BVHTree.FromPolygons(*G); ob=BVHTree.FromPolygons(*O); water=J.get('water'); 
    wz=max(v.z for v in WZ) if 'WZ' in dir() and WZ else -99; wc=np.array([[v.x,v.y] for v in WZ]) if WZ else None; wr_=(wc.min(0),wc.max(0)); trees=np.array([[t[0],t[1]] for t in J['trees']]); used=[]; P={}; rng=np.random.default_rng(7)
    def ground(x,y):
        h=g.ray_cast(Vector((x,y,400)),Vector((0,0,-1))); return h[0].z if h[0] else None
    def corners(x,y,a,hl,hd): c,s=math.cos(a),math.sin(a); return [(x+u*hl*c-v*hd*s,y+u*hl*s+v*hd*c) for u in(-1,0,1) for v in(-1,0,1)]
    def okspot(x,y,a,hl,hd,h,sl,clear,tr=1.6):
        zs=[ground(*p) for p in corners(x,y,a,hl,hd)]
        if any(z is None for z in zs) or max(zs)-min(zs)>sl: return None
        z=float(np.mean(zs)) if sl<1 else min(zs)+.25*(max(zs)-min(zs))
        if wc is not None and z<wz+.4 and (wr_[0]<=(x,y)).all() and (wr_[1]>=(x,y)).all(): return None
        if len(trees) and np.min(np.hypot(trees[:,0]-x,trees[:,1]-y))<max(hl,hd)*.8+tr: return None
        if min(np.min(np.hypot(X-p[0],Y-p[1])) for p in corners(x,y,a,hl,hd))<clear: return None
        cs=corners(x,y,a,hl+.25,hd+.25); q=[cs[0],cs[2],cs[8],cs[6]]; V=[Vector((*p,z+.45)) for p in q]+[Vector((*p,z+h)) for p in q]; bx=BVHTree.FromPolygons(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
        if bx.overlap(ob): return None
        if ob.ray_cast(Vector((x,y,z+.3)),Vector((0,0,1)),h+1)[0]: return None
        r=max(hl,hd)
        if any(math.hypot(x-u[0],y-u[1])<r+u[2]+.6 for u in used): return None
        used.append((x,y,r)); return z
    for k,cnt in WANT[m].items():
        R=[]
        if k=='gate': # spans the road from wall to wall
            cand=[i for i in range(n) if abs(((i-J['sf']+n//2)%n)-n//2)>70]; rng.shuffle(cand); last=[]
            for i in cand:
                w=(wl[i]+wr[i])/2+.3; 
                if w>13.4 or any(min(abs(i-q),n-abs(i-q))<n/ (cnt+1.6) for q in last): continue
                j=(i+4)%n; bend=abs(T[i][0]*T[j][1]-T[i][1]*T[j][0]) 
                if bend>.05: continue
                off=(wl[i]-wr[i])/2; cx,cy=X[i]+N[i][0]*off,Y[i]+N[i][1]*off; a=math.atan2(T[i][1],T[i][0])-math.pi/2; bad=0
                for s in (-1,1):
                    tx,ty=cx+N[i][0]*s*15.1,cy+N[i][1]*s*15.1; cs=corners(tx,ty,a,1.75,1.75); zs=[ground(*p) for p in cs]
                    if any(z is None for z in zs) or max(zs)-Z[i]>2.2 or min(zs)-Z[i]<-2.6 or min(np.min(np.hypot(X-p[0],Y-p[1])) for p in cs)<9: bad=1; break
                    q=[cs[0],cs[2],cs[8],cs[6]]; V=[Vector((*p,Z[i]+.6)) for p in q]+[Vector((*p,Z[i]+13)) for p in q]; bx=BVHTree.FromPolygons(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
                    if bx.overlap(ob) or np.min(np.hypot(trees[:,0]-tx,trees[:,1]-ty))<3.2: bad=1; break
                if bad: continue
                cs=[(cx+N[i][0]*u+T[i][0]*v,cy+N[i][1]*u+T[i][1]*v) for u,v in((-13.5,-1.3),(13.5,-1.3),(13.5,1.3),(-13.5,1.3))]; V=[Vector((*p,Z[i]+5.6)) for p in cs]+[Vector((*p,Z[i]+13)) for p in cs]
                if BVHTree.FromPolygons(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]).overlap(ob): continue
                last.append(i); used+= [(cx+N[i][0]*s*15.1,cy+N[i][1]*s*15.1,2.4) for s in(-1,1)]; R.append([cx,cy,float(Z[i]),a,int(i)])
                if len(R)>=cnt: break
        elif k=='palace':
            best=[]
            for _ in range(9000):
                i=rng.integers(n); s=rng.choice((-1,1)); d=rng.uniform(75,190); x,y=X[i]+N[i][0]*s*d,Y[i]+N[i][1]*s*d
                if np.min(np.hypot(X-x,Y-y))<62: continue
                a=math.atan2(N[i][1]*s,N[i][0]*s)-math.pi/2; zs=[ground(*p) for p in corners(x,y,a,38,16)]
                if any(z is None for z in zs) or max(zs)-min(zs)>15: continue
                if wc is not None and min(zs)<wz+.5 and (wr_[0]-40<=(x,y)).all() and (wr_[1]+40>=(x,y)).all(): continue
                z=max(zs)-1.0; vis=0
                for q in range(0,n,12):
                    v=Vector((x-X[q],y-Y[q],z+18-Z[q]-1.5)); L=v.length
                    if L<420 and not g.ray_cast(Vector((X[q],Y[q],Z[q]+1.5)),v.normalized(),L-45)[0]: vis+=1
                cs=corners(x,y,a,39,17); V=[Vector((*p,z-3)) for p in (cs[0],cs[2],cs[8],cs[6])]+[Vector((*p,z+30)) for p in (cs[0],cs[2],cs[8],cs[6])]
                if vis<12 or BVHTree.FromPolygons(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]).overlap(ob): continue
                best.append((vis-(max(zs)-min(zs))*1.2,x,y,z,a))
            for b_ in sorted(best,reverse=True):
                if all(math.hypot(b_[1]-r[0],b_[2]-r[1])>260 for r in R): R.append([*b_[1:]]); used.append((b_[1],b_[2],40))
                if len(R)>=cnt: break
        else:
            hl,hd,h,sl,gap=KIND[k]; tries=0; per=np.linspace(0,n,cnt,endpoint=False)
            while tries<9000 and len(R)<cnt:
                tries+=1; i=int(per[len(R)]+rng.uniform(0,n/cnt)*(1+tries/1500))%n; s=int(rng.choice((-1,1))); w=(wl if s>0 else wr)[i]; d=w+gap+hd+rng.uniform(0,2.5+tries/900); x,y=X[i]+N[i][0]*s*d,Y[i]+N[i][1]*s*d; t=math.atan2(T[i][1],T[i][0]); 
                a=t+(math.pi if rng.random()<.5 else 0)+rng.normal(0,.10)
                if k=='stall': a=t+(0 if s>0 else math.pi) # its counter faces the road
                if k in('cow','camel'): a=t+rng.uniform(-.6,.6)+(math.pi if rng.random()<.5 else 0)
                z=okspot(x,y,a,hl,hd,h,sl,w+.9)
                if z is not None: R.append([x,y,z,a])
        P[k]=[[round(float(v),2) for v in r] for r in R]
    # places where strings can hang over the road
    S=[]; gi=[r[4] for r in P['gate']]
    for i in range(0,n,3):
        k=[(i+j*5)%n for j in range(4)]; bad=0
        if any(min(abs(i+8-q),n-abs(i+8-q))<26 for q in gi+[J['sf']]) or any(min(abs(i-q),n-abs(i-q))<n//9 for q in S): continue
        for j in k:
            a,b=N[j]*(wl[j]+.5),-N[j]*(wr[j]+.5); V=[Vector((X[j]+q[0]+T[j][0]*e,Y[j]+q[1]+T[j][1]*e,Z[j]+h)) for h in (4.9,8.4) for q,e in ((a,-7),(b,-7),(b,7),(a,7))]
            if BVHTree.FromPolygons(V,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]).overlap(ob): bad=1; break
            for q in (a,b):
                h=ground(X[j]+q[0],Y[j]+q[1])
                if h is None or abs(h-Z[j])>2.0 or np.min(np.hypot(trees[:,0]-X[j]-q[0],trees[:,1]-Y[j]-q[1]))<2.5 or np.sum(np.hypot(X-X[j]-q[0],Y-Y[j]-q[1])<8)>0: bad=1
        if not bad: S.append(i)
    P['span']=[[v] for v in S]
    if 'palace' in P: P['cut']=[[r[0],r[1],r[3]] for r in P['palace']]
    OUT[m]=P; print(m,{k:len(v) for k,v in P.items()},'water',round(wz,1)); WZ=[]
_o=os.path.join(A,'india_places.json'); OUT={**json.load(open(_o)),**OUT}
json.dump(OUT,open(os.path.join(A,'india_places.json'),'w'),separators=(',',':'))
