import bpy, bmesh, numpy as np, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

MATS = {}
def mat(name, color=(0.5,0.5,0.5), metal=0.0, rough=0.5, coat=0.0, emit=None, estr=1.0):
    if name in MATS and MATS[name].name in bpy.data.materials: return MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*color,1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value=0.03
    if emit: b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=estr
    MATS[name]=m; return m

def std_mats():
    MATS.clear()
    mat('paint',(0.55,0.02,0.02),0.35,0.32,1.0)
    mat('glass',(0.008,0.01,0.012),0.0,0.04)
    mat('black',(0.012,0.012,0.013),0.0,0.6)
    mat('carbon',(0.02,0.021,0.023),0.1,0.35,0.6)
    mat('chrome',(0.75,0.76,0.78),1.0,0.18)
    mat('lampglass',(0.03,0.032,0.036),0.3,0.08)
    mat('led',(0.9,0.95,1.0),0,0.3,emit=(0.9,0.95,1.0),estr=4)
    mat('tail',(0.35,0.0,0.005),0,0.25,emit=(1.0,0.02,0.01),estr=2)
    mat('rubber',(0.018,0.018,0.019),0,0.82)
    mat('tyremark',(0.75,0.6,0.05),0,0.7)
    mat('rim',(0.055,0.057,0.062),0.9,0.32)
    mat('disc',(0.35,0.34,0.33),0.9,0.42)
    mat('caliper',(0.7,0.03,0.02),0.2,0.35)

def obj_from(verts, faces, name='o', mats=None, midx=None, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float,v)) for v in verts],[],[tuple(int(i) for i in f) for f in faces]); me.update()
    for m in (mats or []): me.materials.append(MATS[m])
    if midx is not None: me.polygons.foreach_set('material_index', midx)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o

def fix_normals(o):
    bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()

def boolean(a,b,op='DIFFERENCE',solver='MANIFOLD',drop=True):
    n0=len(a.data.polygons)
    m=a.modifiers.new('b','BOOLEAN'); m.object=b; m.operation=op; m.solver=solver
    try: m.material_mode='TRANSFER'
    except Exception: pass
    dg=bpy.context.evaluated_depsgraph_get(); ev=a.evaluated_get(dg)
    me=bpy.data.meshes.new_from_object(ev)
    if (len(me.polygons)==0 or len(me.polygons)==n0) and solver=='MANIFOLD':
        m.solver='EXACT'; 
        try: m.material_mode='TRANSFER'
        except Exception: pass
        dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(a.evaluated_get(dg)); print('  exact fallback',b.name,n0,len(me.polygons))
    a.modifiers.clear(); old=a.data; a.data=me; bpy.data.meshes.remove(old)
    if drop: bpy.data.objects.remove(b,do_unlink=True)
    return a

def prism(poly, axis, lo, hi, matname='black', mirror=False):
    """poly: list of 2D pts. axis 'y': (x,z); 'z': (x,y); 'x': (y,z). mirror across y=0"""
    n=len(poly); V=[]; F=[]
    def P(a,b,h):
        return (a,h,b) if axis=='y' else ((a,b,h) if axis=='z' else (h,a,b))
    for h in (lo,hi):
        V+=[P(a,b,h) for a,b in poly]
    F.append(tuple(range(n))); F.append(tuple(range(2*n-1,n-1,-1)))
    for i in range(n):
        j=(i+1)%n; F.append((i,i+n,j+n,j))
    if mirror:
        k=len(V); V+=[(x,-y,z) for x,y,z in V]; F+=[tuple(i+k for i in reversed(f)) for f in F]
    o=obj_from(V,F,'prism',[matname]); fix_normals(o); return o

def ringprism(poly, axis, lo, hi, w=0.007, mirror=False, closed=True, matname='black'):
    """Thin band following a polyline (panel gap)."""
    P=np.array(poly,float); n=len(P)
    if closed: t=np.roll(P,-1,0)-np.roll(P,1,0)
    else: t=np.gradient(P,axis=0)
    t/=np.linalg.norm(t,axis=1)[:,None]+1e-9; nn=np.c_[-t[:,1],t[:,0]]
    A=P+nn*w/2; B=P-nn*w/2; V=[];F=[]
    def Q(p,h): a,b=p; return (a,h,b) if axis=='y' else ((a,b,h) if axis=='z' else (h,a,b))
    for i in range(n): V+=[Q(A[i],lo),Q(B[i],lo),Q(B[i],hi),Q(A[i],hi)]
    m=n if closed else n-1
    for i in range(m):
        a=4*i; b=4*((i+1)%n)
        for k in range(4): F.append((a+k,a+(k+1)%4,b+(k+1)%4,b+k))
    if not closed: F.append((3,2,1,0)); e=4*(n-1); F.append((e,e+1,e+2,e+3))
    if mirror:
        k=len(V); V+=[(x,-y,z) for x,y,z in V]; F+=[tuple(i+k for i in reversed(f)) for f in F]
    o=obj_from(V,F,'ring',[matname]); fix_normals(o); return o

def smooth_poly(pts, per=8, closed=True, tight=0.5):
    """Catmull-Rom"""
    P=np.array(pts,float); n=len(P); out=[]
    rng=range(n) if closed else range(n-1)
    for i in rng:
        g=(lambda k:P[k%n]) if closed else (lambda k:P[min(max(k,0),n-1)])
        p0,p1,p2,p3=g(i-1),g(i),g(i+1),g(i+2)
        m1=(p2-p0)*tight; m2=(p3-p1)*tight
        for t in np.linspace(0,1,per,endpoint=False):
            t2,t3=t*t,t**3
            out.append((2*t3-3*t2+1)*p1+(t3-2*t2+t)*m1+(-2*t3+3*t2)*p2+(t3-t2)*m2)
    if not closed: out.append(P[-1])
    return [tuple(p) for p in out]

def round_poly(pts, r=0.03, seg=4):
    P=np.array(pts,float); n=len(P); out=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]
        u=(a-b);v=(c-b);lu=np.linalg.norm(u);lv=np.linalg.norm(v);k=min(r,lu*.45,lv*.45)
        p=b+u/lu*k;q=b+v/lv*k
        for t in np.linspace(0,1,seg+1): out.append((1-t)**2*p+2*t*(1-t)*b+t*t*q)
    return [tuple(p) for p in out]

def bspline_closed(C, m):
    n=len(C); t=np.linspace(0,n,m,endpoint=False); i=t.astype(int); f=(t-i)[:,None]
    g=lambda k:C[(i+k)%n]
    return ((1-f)**3*g(-1)+(3*f**3-6*f**2+4)*g(0)+(-3*f**3+3*f**2+3*f+1)*g(1)+f**3*g(2))/6

def loft_body(K, nu=150, nv=128):
    xs=np.array(K['x'],float); o=np.argsort(xs); X=xs[o]
    u=np.linspace(0,1,nu); x=X[0]+(X[-1]-X[0])*(0.5-0.5*np.cos(np.pi*(0.08+0.84*u)))/1
    x=(x-x[0])/(x[-1]-x[0])*(X[-1]-X[0])+X[0]
    fine=np.linspace(X[0],X[-1],900)
    def f(key,sig=26):
        v=PchipInterpolator(X,np.array(K[key],float)[o])(fine)
        v=gaussian_filter1d(v,sig,mode='nearest',truncate=3)
        return np.interp(x,fine,v)
    W=f('W');z0=f('z0');y2=f('y2');z2=f('z2');y3=f('y3');z3=f('z3');zs=f('zs');zb=f('zb');sc=f('scoop')
    rows=[]
    for i in range(nu):
        w=W[i]; h=zs[i]-zb[i]
        cr=K.get('crease',.018)
        half=[(0,z0[i]),(y2[i]*.55,z0[i]-(z0[i]-z2[i])*.20),(y2[i]*.93,z2[i]+.010),(y2[i],z2[i]-.004),(y2[i]+(y3[i]-y2[i])*.55,z2[i]+(z3[i]-z2[i])*.55),(y3[i]-.01,z3[i]+.012),(y3[i]+.015,z3[i]-.002),
              (.83*w,zs[i]+.012),(.925*w,zs[i]+.004),(.95*w,zs[i]-cr),(.985*w,zs[i]-.16*h),(1.012*w,zs[i]-.33*h),(1.012*w,zs[i]-.36*h),((1.0-sc[i]*.75)*w,zs[i]-.50*h),((1.0-sc[i])*w,zs[i]-.66*h),((1.0-sc[i]*.5)*w,zb[i]+.17*h),((1.0-sc[i]*.35)*w,zb[i]+.13*h),
              (.985*w,zb[i]+.035),(.95*w,zb[i]),(.55*w,zb[i])]
        full=half+[(0,zb[i])]+[(-a,b) for a,b in half[:0:-1]]
        P=bspline_closed(np.array(full),nv); rows.append(P)
    R=np.array(rows)            # nu,nv,2
    # rounded ends: pull sections toward their centre near nose & tail
    V=np.zeros((nu,nv,3)); L=X[-1];T=X[0]
    for i in range(nu):
        P=R[i].copy(); cz=(P[:,1].max()+P[:,1].min())/2
        kf=np.clip((x[i]-(L-K['rn']))/K['rn'],0,1); kr=np.clip(((T+K['rt'])-x[i])/K['rt'],0,1)
        s=min(1-K['sn']*(1-math.sqrt(max(0,1-kf*kf))),1-K['st']*(1-math.sqrt(max(0,1-kr*kr))))
        P[:,1]=cz+(P[:,1]-cz)*s; P[:,0]*=(1-(1-s)*.35)
        ay=np.abs(P[:,0])
        g=np.clip((x[i]-1.45)/(L-1.45),0,1); g=g*g*(3-2*g)
        q=np.clip((-1.6-x[i])/(-1.6-T),0,1); q=q*q*(3-2*q)
        rise=np.clip((P[:,1]-.3)/.5,0,1)
        V[i,:,0]=x[i]-g*K['wrapF']*ay**2.4-g*K['rake']*rise*rise+q*K['wrapR']*ay**3-q*K['tailrake']*(P[:,1]-.6)
        V[i,:,1]=P[:,0]; V[i,:,2]=P[:,1]
    verts=V.reshape(-1,3); F=[]
    for i in range(nu-1):
        for j in range(nv):
            a=i*nv+j;b=i*nv+(j+1)%nv;F.append((a,b,b+nv,a+nv))
    # caps with inner rings for clean shading
    vv=[verts]; base=len(verts)
    for end,sgn in ((0,-1),(nu-1,1)):
        ring=V[end]; c=ring.mean(0); prev=[end*nv+j for j in range(nv)]
        for k,s in enumerate((.93,.8,.6,.35,.12)):
            r=c+(ring-c)*s; r[:,0]=ring[:,0]*s+c[0]*(1-s)+sgn*.018*(1-s*s)
            vv.append(r); cur=[base+j for j in range(nv)]; base+=nv
            for j in range(nv): F.append((prev[j],prev[(j+1)%nv],cur[(j+1)%nv],cur[j]))
            prev=cur
        F.append(tuple(prev))
    o=obj_from(np.vstack(vv),F,'body',['paint'],smooth=True); fix_normals(o); return o

class Car:
    def __init__(s,K):
        s.K=K; s.body=loft_body(K); s.ref=s.body.copy(); s.ref.data=s.body.data.copy(); s.ref.name='ref'
        bpy.context.scene.collection.objects.link(s.ref); s.ref.hide_render=True
        me=s.ref.data; s.V=np.array([v.co for v in me.vertices]); s.N=np.array([v.normal for v in me.vertices])
        s.bvh=BVHTree.FromPolygons([tuple(v) for v in s.V],[tuple(p.vertices) for p in me.polygons]); s.parts=[]
    def inset(s,d,floor):
        o=s.ref.copy(); o.data=s.ref.data.copy(); o.hide_render=False; bpy.context.scene.collection.objects.link(o)
        o.data.vertices.foreach_set('co',(s.V-s.N*d).ravel()); o.data.materials.clear(); o.data.materials.append(MATS[floor]); o.data.update(); return o
    def recess(s,cutter,d,floor):
        boolean(cutter,s.inset(d,floor)); boolean(s.body,cutter)
    def cast(s,o,d):
        h=s.bvh.ray_cast(Vector(o),Vector(d)); return h[0],h[1]
    def finish(s):
        me=s.body.data; names=[m.name for m in me.materials]
        nl=len(me.loops); normals=np.zeros((nl,3)); uv=np.zeros((nl,2)); co=np.array([v.co for v in me.vertices])
        polys=s.ref.data.polygons; cache={}
        rv=s.V; rn=s.N
        def sn(vi):
            if vi in cache: return cache[vi]
            loc,nor,fi,dist=s.bvh.find_nearest(Vector(co[vi])); ids=list(polys[fi].vertices)
            if len(ids)>6: n=np.array(nor)
            else:
                w=1/(np.linalg.norm(rv[ids]-np.array(loc),axis=1)+1e-5)**2; n=(rn[ids]*w[:,None]).sum(0); n/=np.linalg.norm(n)
            cache[vi]=n; return n
        for p in me.polygons:
            fn=np.array(p.normal); pm=names[p.material_index]
            c=np.array(p.center); top=abs(fn[2])>.62 or abs(fn[0])>.8
            for li in p.loop_indices:
                vi=me.loops[li].vertex_index; n=sn(vi)
                normals[li]= n if fn@n>.72 else fn
                x,y,z=co[vi]; U=(x+2.5)/5
                uv[li]=(U,.5+.5*(y+1.1)/2.2) if top else (U,(0 if fn[1]>0 else .25)+.25*z/1.35)
        l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',uv.ravel())
        me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        me.normals_split_custom_set([tuple(n) for n in normals]); me.update()
        return s.body

# ---------- parts
def add_box(c,s,m,rot=(0,0,0),bevel=.004,name='box'):
    bpy.ops.mesh.primitive_cube_add(size=1,location=c,rotation=rot); o=bpy.context.object; o.scale=s
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(MATS[m])
    if bevel: md=o.modifiers.new('b','BEVEL'); md.width=bevel; md.segments=2; bpy.ops.object.modifier_apply(modifier='b')
    bpy.ops.object.shade_auto_smooth(angle=.6) if hasattr(bpy.ops.object,'shade_auto_smooth') else None
    o.name=name; return o

def revolve(profile, n, m, axis='y', closed=True, name='rev', mids=None, mats=None, sharp=.6):
    P=np.array(profile,float); k=len(P); V=[];F=[];MI=[]
    for i in range(n):
        a=2*math.pi*i/n
        for r,h in P: V.append((r*math.cos(a),h,r*math.sin(a)))
    mm=k if closed else k-1
    for i in range(n):
        for j in range(mm):
            a=i*k+j;b=i*k+(j+1)%k;c=((i+1)%n)*k+(j+1)%k;d=((i+1)%n)*k+j
            F.append((a,b,c,d)); MI.append(mids(j,i) if mids else 0)
    o=obj_from(V,F,name,mats or [m],MI,smooth=True); fix_normals(o); auto(o,sharp); return o

def auto(o,ang=.6):
    me=o.data; bm=bmesh.new(); bm.from_mesh(me)
    for e in bm.edges:
        e.smooth = not(len(e.link_faces)==2 and e.calc_face_angle(0)>ang)
    for f in bm.faces: f.smooth=True
    bm.to_mesh(me); bm.free()

def sweep(path, prof, m, closed=False, name='sweep', upv=(0,0,1)):
    P=np.array(path,float); n=len(P); t=np.gradient(P,axis=0) if not closed else np.roll(P,-1,0)-np.roll(P,1,0)
    t/=np.linalg.norm(t,axis=1)[:,None]; up=np.array(upv,float); V=[];F=[];k=len(prof)
    for i in range(n):
        s=np.cross(up,t[i]); s/=np.linalg.norm(s)+1e-9; u=np.cross(t[i],s)
        for a,b in prof: V.append(P[i]+s*a+u*b)
    for i in range(n if closed else n-1):
        for j in range(k):
            a=i*k+j;b=i*k+(j+1)%k;q=((i+1)%n)*k; F.append((a,b,q+(j+1)%k,q+j))
    if not closed: F.append(tuple(range(k))); F.append(tuple(range(n*k-1,n*k-k-1,-1)))
    o=obj_from(V,F,name,[m],smooth=True); fix_normals(o); auto(o); return o

def plate(poly,axis,at,th,m,name='plate',mirror=False,bevel=0):
    o=prism(poly,axis,at-th/2,at+th/2,m,mirror); o.name=name; auto(o,.5); return o

def wing(span,chord,x,z,m,ang=-8,curv=.012,sweepc=.05,name='wing',th=.13,ny=24):
    # airfoil section spanning y (inverted camber)
    s=np.linspace(0,1,14); t=th*(1.4845*np.sqrt(s)-.63*s-1.758*s**2+1.4215*s**3-.5075*s**4); c=-.055*4*s*(1-s)
    up=np.c_[s,c+t/1.0*.5]; lo=np.c_[s,c-t*.5][::-1][1:-1]; pr=np.vstack([up,lo]); pr[:,0]=.35-pr[:,0]
    a=math.radians(ang); R=np.array([[math.cos(a),-math.sin(a)],[math.sin(a),math.cos(a)]]); k=len(pr); V=[];F=[]
    ys=np.linspace(-span/2,span/2,ny)
    for y in ys:
        q=(pr*chord)@R.T; e=(abs(y)/(span/2))
        for px,pz in q: V.append((x+px-sweepc*e*e*0,y,z+pz-curv*e**4*3))
    for i in range(ny-1):
        for j in range(k): F.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    F.append(tuple(range(k)));F.append(tuple(range(ny*k-1,ny*k-k-1,-1)))
    o=obj_from(V,F,name,[m],smooth=True); fix_normals(o); auto(o,.8); return o

def make_wheel(R,W,rimr,style=0,name='wheel'):
    """centre at origin, axis y, outside face +y"""
    parts=[]; w=W/2
    prof=[(rimr-.004,-w*.86),(rimr+.018,-w*.98),(R*.90,-w*1.0),(R*.965,-w*.93),(R*.992,-w*.80),(R,-w*.5),(R,-w*.22),(R-.006,-w*.215),(R-.006,-w*.17),(R,-w*.165),(R,w*.165),(R-.006,w*.17),(R-.006,w*.215),(R,w*.22),(R,w*.5),(R*.992,w*.80),(R*.965,w*.93),(R*.925,w*.985),(R*.885,w*1.004),(R*.845,w*1.0),(rimr+.018,w*.98),(rimr-.004,w*.86)]
    seg=72
    def mids(j,i):
        a=(i%36)/36
        return 1 if j==17 and (a<.62) else 0
    parts.append(revolve(prof,seg,'rubber',mids=mids,mats=['rubber','tyremark'],name='tyre',sharp=.9))
    r=rimr
    barrel=[(r,-w*.86),(r+.004,-w*.90),(r-.014,-w*.86),(r-.03,-w*.4),(r-.032,w*.3),(r-.02,w*.72),(r-.012,w*.84),(r+.002,w*.90),(r+.004,w*.86),(r-.012,w*.5),(r-.02,-w*.4)]
    parts.append(revolve(barrel,seg,'rim',name='barrel'))
    # spokes
    V=[];F=[]; ns={0:10,1:7,2:5}[style]
    face=w*.70
    def spoke(a0,a1,wi,wo,dep=.03):
        base=len(V); st=6
        for k in range(st):
            t=k/(st-1); rr=.045+(r-.012-.045)*t; a=a0+(a1-a0)*t
            hw=wi+(wo-wi)*t; y=face-.045*(1-t)**2+.012*t-.0; er=np.array([math.cos(a),0,math.sin(a)]); et=np.array([-math.sin(a),0,math.cos(a)])
            for tt,yy in ((-1,-dep),(-1,-.006),(-.55,0),(.55,0),(1,-.006),(1,-dep)):
                V.append(er*rr+et*hw*tt+np.array([0,y+yy,0]))
        for k in range(st-1):
            for j in range(6): a=base+k*6+j;b=base+k*6+(j+1)%6;F.append((a,b,b+6,a+6))
        F.append(tuple(base+j for j in range(6)));F.append(tuple(base+(st-1)*6+j for j in range(5,-1,-1)))
    for i in range(ns):
        a=2*math.pi*i/ns
        if style==0: spoke(a,a+.13,.011,.010); spoke(a,a-.13,.011,.010)
        elif style==1: spoke(a,a+.25,.017,.021); spoke(a+.12,a-.12,.010,.009)
        else: spoke(a,a+.0,.030,.036); spoke(a+.25,a+.35,.012,.010); spoke(a-.25,a-.35,.012,.010)
    sp=obj_from(V,F,'spokes',['rim']); fix_normals(sp); auto(sp,.5); parts.append(sp)
    hub=[(0.0001,face-.012),(.028,face-.012),(.032,face-.02),(.034,face-.035),(.066,face-.043),(.072,face-.055),(.072,face-.10),(.0001,face-.10)]
    parts.append(revolve(hub,24,'rim',closed=False,name='hub'))
    nut=[(.0001,face+.012),(.020,face+.012),(.024,face+.004),(.026,face-.02)]
    parts.append(revolve(nut,6,'caliper',closed=False,name='nut',sharp=.3))
    dr=r*.80; disc=[(.07,w*.12),(dr,w*.12),(dr,w*.12-.032),(.07,w*.12-.032)]
    parts.append(revolve(disc,48,'disc',name='disc'))
    # inner blocker so you can't see through
    parts.append(revolve([(.0001,-w*.35),(r-.03,-w*.35),(r-.03,-w*.38),(.0001,-w*.38)],32,'black',closed=False,name='blk'))
    return join(parts,name)

def make_caliper(rimr,W,name='caliper'):
    w=W/2; r0,r1=rimr*.60,rimr*.90; pts=[]
    A=np.linspace(-.42,.42,9); poly=[(r1*math.cos(a),r1*math.sin(a)) for a in A]+[(r0*math.cos(a),r0*math.sin(a)) for a in A[::-1]]
    o=prism(poly,'y',w*.12-.075,w*.12+.045,'caliper'); auto(o,.5); o.name=name; return o

def join(objs,name):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active=objs[0]
    for o in objs:
        if 'UVMap' not in o.data.uv_layers: o.data.uv_layers.new(name='UVMap')
    bpy.ops.object.join(); o=bpy.context.object; o.name=name; o.data.name=name; return o
