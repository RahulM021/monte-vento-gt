# Five original bikes with clearly different shapes: grand prix, eighties endurance, naked triple, supermoto, cruiser
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bike import *
circ=lambda r,n=12:[(r*math.cos(a),r*math.sin(a)) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
def mod(o,**k):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def bev(o,w=.01,n=2,ang=.8):
    md=o.modifiers.new('b','BEVEL'); md.width=w; md.segments=n; md.limit_method='ANGLE'; mod(o); auto(o,ang); return o
def fin(o,P): P.append(o); return o
def pipe(pts,r,m='chrome',n=14,r1=None): return limb(pts,[r,r1 or r],m,n)
def tipped(P,pts,r,m='rim',mouth=None,tip='chrome'):
    P.append(limb(pts,[r*.85,r,r],m,18)); p=np.array(pts[-1],float); d=p-np.array(pts[-2],float); d/=np.linalg.norm(d); mouth=mouth or r*1.02
    for o in (revolve([(mouth,-.05),(mouth,.03),(mouth-.004,.034),(mouth-.009,.03),(mouth-.009,-.05)],24,tip,name='tip'),revolve([(.0001,-.02),(mouth-.006,-.02)],16,'black',closed=False,name='hole')):
        o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,1,0)).rotation_difference(Vector(d)); o.location=tuple(p+d*.03); P.append(o)
def cyl(c,d,r,L,m,n=26,b=.006):
    o=revolve([(.0001,-L/2),(r-b,-L/2),(r,-L/2+b),(r,L/2-b),(r-b,L/2),(.0001,L/2)],n,m,closed=False,name='cyl'); o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,1,0)).rotation_difference(Vector(d).normalized()); o.location=c; return o
def barrel(P,base,d,h,r,fins,m='chrome',sq=1.,wy=None): # finned air-cooled cylinder standing on `base` in direction d
    d=np.array(d,float); d/=np.linalg.norm(d); a=math.atan2(d[0],d[2]); wy=wy or r
    for i in range(fins):
        t=(i+.5)/fins; q=1 if i<fins*.66 else 1.10; o=add_box(tuple(np.array(base)+d*h*t),(r*2*q,wy*2*q,h/fins*.42),m,rot=(0,a,0),bevel=.006); P.append(o)
    P.append(add_box(tuple(np.array(base)+d*h*.5),(r*1.55,wy*1.62,h),'black',rot=(0,a,0),bevel=.01)); P.append(bev(add_box(tuple(np.array(base)+d*(h+.02)),(r*1.7,wy*1.8,.05),m,rot=(0,a,0),bevel=0),.014))
def spokewheel(R,W,rim,name,discs,style='five',hubm='rim',rimm='rim',wall=None):
    if style=='five': return bikewheel(R,W,rim,name,discs)
    w=W/2; P=[]; A=np.linspace(-1,1,15); crown=[(R-w*.62*(1-math.sqrt(1-(.985*a)**2)),w*a) for a in A]
    mats=['rubber',wall or 'rubber']; prof=[(rim-.004,-w*.72),(rim+.02,-w*.90)]+crown+[(rim+.02,w*.90),(rim-.004,w*.72)]; k=len(prof)
    P.append(revolve(prof,60,'rubber',name='tyre',sharp=.9)); 
    if wall: [P.append(revolve([(rim+.012,s*w*.905),(rim+.05,s*w*1.0),(rim+.052,s*w*.97),(rim+.012,s*w*.88)],60,wall,name='wall')) for s in (1,-1)]
    r=rim; P.append(revolve([(r,-w*.72),(r+.006,-w*.76),(r-.012,-w*.72),(r-.022,-w*.3),(r-.022,w*.3),(r-.012,w*.72),(r+.006,w*.76),(r,w*.72)],60,rimm,name='rimr'))
    if style=='wire':
        for i in range(28):
            a0=2*math.pi*i/28; s=1 if i%2 else -1; a1=a0+(.42 if (i//2)%2 else -.42); p0=(.034*math.cos(a1),s*w*.42,.034*math.sin(a1)); p1=((r-.02)*math.cos(a0),s*w*.10,(r-.02)*math.sin(a0)); P.append(sweep([p0,p1],circ(.0024,5),'chrome'))
        P.append(revolve([(.0001,-w*.62),(.022,-w*.62),(.044,-w*.5),(.044,-w*.40),(.026,-w*.34),(.026,w*.34),(.044,w*.40),(.044,w*.5),(.022,w*.62),(.0001,w*.62)],24,hubm,closed=False,name='hub'))
    else:
        ns={'three':3,'y':5,'solid':0}[style]
        if style=='solid': P.append(revolve([(.0001,-w*.5),(r-.02,-w*.62),(r-.02,w*.62),(.0001,w*.5)],48,rimm,closed=False,name='cover'))
        for i in range(ns):
            a=2*math.pi*i/ns
            def arm(a0,a1,h0,h1,r0,r1):
                V=[];n=6
                for k_ in range(n):
                    t=k_/(n-1); rr=r0+(r1-r0)*t; q=a0+(a1-a0)*t; h=h0+(h1-h0)*t; er=np.array([math.cos(q),0,math.sin(q)]); et=np.array([-math.sin(q),0,math.cos(q)]); th=.020-.006*t
                    for u,v in ((-1,-1),(-1,1),(1,1),(1,-1)): V.append(er*rr+et*h*u+np.array([0,th*v,0]))
                F_=[(b*4+j,b*4+(j+1)%4,b*4+4+(j+1)%4,b*4+4+j) for b in range(n-1) for j in range(4)]; o=obj_from(V,F_,'arm',[rimm]); fix_normals(o); P.append(bev(o,.005,2))
            if style=='three': arm(a,a+.12,.050,.036,.03,r-.016)
            else: arm(a,a,.026,.020,.03,r*.55); arm(a,a+.20,.017,.014,r*.52,r-.016); arm(a,a-.20,.017,.014,r*.52,r-.016)
        if ns: P.append(revolve([(.0001,-w*.75),(.022,-w*.75),(.045,-w*.45),(.045,w*.45),(.022,w*.75),(.0001,w*.75)],24,hubm,closed=False,name='hub'))
    big=len(discs)>1
    for y in discs: q=.155 if big else .12; P.append(revolve([(q-.05,y-.0025),(q,y-.0025),(q,y+.0025),(q-.05,y+.0025)],44,'disc',name='disc')); P.append(revolve([(.03,y-.003),(q-.048,y-.003),(q-.048,y+.003),(.03,y+.003)],9,'black',name='bell',sharp=.3))
    return join(P,name)
# ---------- rider: limbs melted into one body, coloured by the nearest part
def tidy(o,it=10): # smooth the lines where two colours meet
    bm=bmesh.new(); bm.from_mesh(o.data); E={}
    for e in bm.edges:
        if len(e.link_faces)==2 and e.link_faces[0].material_index!=e.link_faces[1].material_index:
            for v,w in ((e.verts[0],e.verts[1]),(e.verts[1],e.verts[0])): E.setdefault(v,[]).append(w)
    for _ in range(it):
        N={v:(v.co*.4+sum((w.co for w in L),Vector())/len(L)*.6) for v,L in E.items() if len(L)==2}
        for v,c in N.items(): v.co=c
    for _ in range(3):
        N={}
        for v in E:
            for e in v.link_edges:
                w=e.other_vert(v)
                if w not in E: N[w]=w.co*.5+sum((q.other_vert(w).co for q in w.link_edges),Vector())/len(w.link_edges)*.5
        for v,c in N.items(): v.co=c
    bm.to_mesh(o.data); bm.free(); auto(o,1.3)
def paintby(o,f): # clean up single stray faces, then colour
    me=o.data; idx=[f(p.center) for p in me.polygons]; ek={}
    for p in me.polygons:
        for k in p.edge_keys: ek.setdefault(k,[]).append(p.index)
    nb=[[] for _ in idx]
    for L in ek.values():
        if len(L)==2: nb[L[0]].append(L[1]); nb[L[1]].append(L[0])
    for _ in range(4):
        new=list(idx)
        for i,L in enumerate(nb):
            q=[idx[j] for j in L]; m=max(set(q),key=q.count) if q else idx[i]
            if m!=idx[i] and q.count(m)>=3: new[i]=m
        idx=new
    me.polygons.foreach_set('material_index',idx); tidy(o)
def melt(caps,vox=.0125,name='suit',keep=None,sm=5,extra=None):
    vox=vox*1.30; obs=[limb([p0,p1],[r0,r1],'black',16) for p0,p1,r0,r1,m in caps]
    for o in obs: mod(o)
    o=join(obs,name); md=o.modifiers.new('r','REMESH'); md.mode='VOXEL'; md.voxel_size=vox; md=o.modifiers.new('s','SMOOTH'); md.factor=.6; md.iterations=sm; mod(o)
    mats=[]; [mats.append(c[4]) for c in caps if c[4] not in mats]; [mats.append(m) for m in (extra[0] if extra else ()) if m not in mats]; o.data.materials.clear(); [o.data.materials.append(MATS[m]) for m in mats]
    A=np.array([c[0] for c in caps],float); B=np.array([c[1] for c in caps],float); D=B-A; LL=(D**2).sum(1); R0=np.array([c[2] for c in caps]); R1=np.array([c[3] for c in caps]); mi=[mats.index(c[4]) for c in caps]
    def f(c):
        c=np.array(c); q=extra[1](c) if extra else None
        if q: return mats.index(q)
        t=np.clip(((c-A)*D).sum(1)/LL,0,1); return mi[int(np.argmin(np.linalg.norm(c-A-D*t[:,None],axis=1)-R0-(R1-R0)*t))]
    paintby(o,f); return o
def helmet(c,pitch,kit,P):
    x,z=c; ca,sa=math.cos(pitch),math.sin(pitch); W=lambda a,b,h:(x+a*ca+h*sa,b,z-a*sa+h*ca)
    if kit in('race','road','moto'):
        caps=[(W(-.018,0,.012),W(.014,0,.018),.128,.126,'suitb'),(W(.03,.02,-.07),W(.075,0,-.075),.072,.060,'suitb'),(W(.03,-.02,-.07),W(.075,0,-.075),.072,.060,'suitb'),(W(-.05,0,-.06),W(0,0,-.07),.085,.085,'suitb')]
        if kit=='race': caps.append((W(-.10,0,.075),W(-.165,0,.05),.045,.016,'suita'))
        if kit=='moto': caps+=[(W(.10,0,-.085),W(.145,0,-.088),.050,.038,'suita')]
        def vis(c):
            q=c-np.array((x,0,z)); a=q[0]*ca-q[2]*sa; h=q[0]*sa+q[2]*ca; b=q[1]
            if a>.030 and -.030<h+.10*abs(b)<.052: return 'lampglass'
            if abs(b)<.030 and h>.05 and kit!='moto': return 'suita'
        o=melt(caps,.0095,'helmet',.42,4,(('lampglass','suita'),vis))
        P.append(o)
        if kit=='moto': # sun peak and goggles strap
            V=[W(a,b,h) for a,b,h in ((.03,-.10,.095),(.03,.10,.095),(.235,.075,.115),(.235,-.075,.115),(.03,-.10,.112),(.03,.10,.112),(.235,.075,.122),(.235,-.075,.122))]; o=obj_from(V,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'peak',['suita']); fix_normals(o); P.append(bev(o,.006,2))
    else: # open-face helmet, goggles and a scarf
        P.append(melt([(W(-.02,0,.02),W(.0,0,.03),.128,.126,'black'),(W(-.05,0,-.03),W(-.03,0,-.04),.10,.10,'black')],.011,'lid',.4)); P.append(melt([(W(.030,0,-.01),W(.036,0,-.05),.092,.070,'skin'),(W(.115,0,-.022),W(.120,0,-.030),.016,.018,'skin')],.010,'face',.4)); P.append(melt([(W(.082,.036,.012),W(.082,.046,.012),.040,.036,'lampglass'),(W(.082,-.036,.012),W(.082,-.046,.012),.040,.036,'lampglass')],.009,'gog',.5)); P.append(limb([W(-.04,0,-.13),W(.04,0,-.10)],[.075,.07],'caliper',16))
def rider2(q,kit,up=1.):
    D=[]; hx,hz=q['hip']; sx,sz=q['sh']; a_,b_=('suita','suitb') if kit in('race','road','moto') else ('black','denim'); caps=[]; C=lambda *c:caps.append(c)
    mx,mz=(hx+sx)/2-.02*(1 if kit!='cruise' else -1),(hz+sz)/2+.03
    back=np.array([sx-hx,0,sz-hz]); back/=np.linalg.norm(back)
    for s in (1,-1):
        C((hx,.055*s,hz),(mx,.055*s,mz),.108,.098,a_); C((mx,.055*s,mz),(sx-.02,.085*s,sz-.03),.100,.092,a_); C((sx-.01,.07*s,sz),(sx,.170*s,sz-.005),.072,.066,b_ if kit!='cruise' else a_)
        el=q['el']; ha=q['ha']; C((sx,.175*s,sz-.01),(el[0],el[1]*s,el[2]),.062,.050,a_); C((el[0],el[1]*s,el[2]),(ha[0]-.05,ha[1]*s*1.02,ha[2]+.012),.049,.034,b_ if kit!='cruise' else a_)
        kn=q['kn']; fo=q['fo']; C((hx+.02,.085*s,hz-.03),(kn[0],kn[1]*s,kn[2]),.094,.062,a_ if kit!='cruise' else b_); C((kn[0],kn[1]*s,kn[2]),(fo[0]-.01,fo[1]*s,fo[2]+.12),.060,.042,b_); C((kn[0]+.022,kn[1]*s*1.03,kn[2]+.01),(kn[0]+.022,kn[1]*s*1.03,kn[2]-.04),.046,.040,'black' if kit!='cruise' else b_)
    if kit=='race': C((mx+.02,0,mz+.085),(sx-.05,0,sz+.075),.050,.062,b_)
    C((sx,0,sz+.0),(q['hd'][0]-.03,0,q['hd'][1]-.09),.062,.056,'black'); D.append(melt(caps,.0125,'suit',.30))
    for s in (1,-1): # gloves and boots
        kn=q['kn']; ha=q['ha']; D.append(melt([((ha[0]-.055,ha[1]*s*1.02,ha[2]+.014),(ha[0]-.005,ha[1]*s,ha[2]+.012),.038,.036,'black'),((ha[0]+.012,(ha[1]-.035)*s,ha[2]+.004),(ha[0]+.012,(ha[1]+.030)*s,ha[2]+.002),.030,.028,'black')],.0095,'glove',.4))
        fo=q['fo']; t=q.get('toe',-.05); bm='black'; sh_=np.array((kn[0]-fo[0],(kn[1]-fo[1])*s,kn[2]-fo[2])); sh_=sh_/np.linalg.norm(sh_); s_=.17; D.append(melt([(tuple(np.array((fo[0]-.01,fo[1]*s,fo[2]+.05))+sh_*s_),(fo[0]-.01,fo[1]*s,fo[2]+.05),.054,.044,bm),((fo[0]-.045,fo[1]*s,fo[2]+.018),(fo[0]+.03,fo[1]*s,fo[2]+.022),.040,.040,'black'),((fo[0]+.03,fo[1]*s,fo[2]+.020),(fo[0]+.145,(fo[1]+.008)*s,fo[2]+.012+t),.038,.030,'black')],.0105,'boot',.4)); D.append(bev(add_box((fo[0]+.035,fo[1]*s,fo[2]-.024+t*.4),(.20,.070,.016),'rubber',rot=(0,-t*4.2,0),bevel=0),.006))
    helmet(q['hd'],q.get('pt',0),kit,D); return D
def forklegs(K,ax,rf,top,r=.026,w=.105,upper='chrome',lower='black',split=.5,usd=False):
    t=np.array(top,float); b=np.array((ax+.012,0,rf+.0)); m=t+(b-t)*split
    for s in (1,-1):
        o=np.array((0,w*s,0)); K.append(pipe([t+o,m+o+(b-t)*.05],r*(1.22 if usd else .86),upper if not usd else upper,14)); K.append(pipe([m+o,b+o],r*(.84 if usd else 1.16),lower,14)); K.append(bev(add_box(tuple(b+o),(.062,.034,.075),'rim',bevel=0),.008))
    for f in (.02,.22): K.append(bev(add_box(tuple(t+(b-t)*f),(.075,w*2+.062,.026),'rim',rot=(0,math.atan2(-(b-t)[0],-(b-t)[2])*-1+0,0),bevel=0),.008))
def bars(K,pts,r=.0125,m='black',grip=.13):
    for s in (1,-1):
        Q=[(a,b*s,c) for a,b,c in pts]; K.append(limb(Q,[r,r],m,10)); p,q=np.array(Q[-1]),np.array(Q[-2]); d=(p-q)/np.linalg.norm(p-q); K.append(limb([p-d*grip,p],[r*1.45,r*1.5],'rubber',12)); K.append(limb([p-d*(grip+.02)+(.03,0,.004),p-d*.02+(.062,0,-.004)],[.006,.0045],'chrome',7))
def lampround(P,c,r,m='chrome',dirx=1):
    a=-math.pi/2*dirx; o=revolve([(.0001,-r*.95),(r*.55,-r*.85),(r*.92,-r*.40),(r*1.0,0),(r*1.03,.012),(r*.95,.02)],30,m,closed=False,name='bucket'); o.rotation_euler=(0,0,a); o.location=c; P.append(o); o=revolve([(.0001,.022),(r*.5,.018),(r*.93,.008)],28,'led' if dirx>0 else 'tail',closed=False,name='lens'); o.rotation_euler=(0,0,a); o.location=c; P.append(o)
def guard(K,ax,rf,w,a0,a1,gap=.02,m='paint',drop=.055,n=30,lip=0.):
    h=w/2; pr=[(-1,-1),(-.96,-.42),(-.80,-.12),(-.45,.02),(0,.07),(.45,.02),(.80,-.12),(.96,-.42),(1,-1)]; k=len(pr); V=[]
    for q in range(n):
        u=q/(n-1); e=min(1,math.sqrt(max(0,1-(1-min(1,u*7))**2))*.62+.38,math.sqrt(max(0,1-(1-min(1,(1-u)*9))**2))*.55+.45); a=a0+(a1-a0)*u; R=rf+gap+lip*max(0,1-u*8)**2
        for off in (0,-.006):
            for y,z in pr: rr=R+off+z*drop*(.35+.65*e); V.append((ax+rr*math.cos(a),y*(h+off)*e,rf+rr*math.sin(a)))
    F_=[]
    for q in range(n-1):
        for j in range(k-1): b=q*2*k; F_.append((b+j,b+j+1,b+2*k+j+1,b+2*k+j)); F_.append((b+k+j,b+3*k+j,b+3*k+j+1,b+k+j+1))
        for j in (0,k-1): b=q*2*k+j; F_.append((b,b+k,b+3*k,b+2*k))
    for b in (0,(n-1)*2*k): F_+=[(b+j,b+j+1,b+k+j+1,b+k+j) for j in range(k-1)]
    o=obj_from(V,F_,'guard',[m],smooth=True); fix_normals(o); auto(o,.9); K.append(o)
def swing(P,ax,rr,piv,w=.125,m='rim',h=(.055,.04)):
    for s in (1,-1): P.append(bev(sweep(smooth_poly([(piv[0],.09*s,piv[1]),((piv[0]-ax)/2,w*s,(piv[1]+rr)/2+.02),(-ax-.03,w*s,rr)],6,False),[(-.016,-h[0]),(.016,-h[0]),(.016,h[1]),(-.016,h[1])],m),.006)); P.append(bev(add_box((-ax,w*1.08*s,rr),(.10,.026,.055),'black',bevel=0),.006))
def springs(P,a,b,r=.026,m='caliper',turns=7):
    a,b=np.array(a,float),np.array(b,float); d=b-a; L=np.linalg.norm(d); d/=L; u=np.cross(d,(0,1,0)); u/=np.linalg.norm(u); v=np.cross(d,u); P.append(pipe([a,b],r*.45,'chrome',10)); P.append(sweep([a+d*L*(.12+.72*t)+(u*math.cos(t*turns*6.283)+v*math.sin(t*turns*6.283))*r for t in np.linspace(0,1,turns*12)],circ(.0055,6),m)); P.append(pipe([a+d*L*.02,a+d*L*.13],r*1.1,'rim',14)); P.append(pipe([a+d*L*.84,b],r*.9,'rim',14))
def case(P,c,s,m='rim',cov=(.09,.075)): # crankcase with round covers
    P.append(bev(add_box(c,s,m,bevel=0),.045,4)); 
    for sg in (1,-1):
        for dx,dz,r in ((.02,.0,cov[0]),(-s[0]*.33,.02,cov[1])): o=revolve([(.0001,.034),(r*.62,.032),(r*.80,.024),(r*.95,.016),(r,.0),(r,-.03),(.0001,-.03)],28,m,closed=False,name='cov'); o.location=(c[0]+dx,c[1]+(s[1]/2+.004)*sg,c[2]+dz); o.rotation_euler=(0,0,0 if sg>0 else math.pi); P.append(o)
def loft(st,**k): return tube(st,**k)
# ==================================================== 1 grand prix prototype
def gp():
    ax,rf,rr=.72,.30,.325; P=[];K=[]
    st=[(.90,.030,.835,.775,2.1,0),(.86,.085,.885,.715,2.2,0),(.79,.140,.945,.675,2.5,0),(.68,.185,1.02,.655,2.8,0),(.57,.212,1.075,.645,3.0,0),(.47,.225,1.10,.60,3.0,0),(.415,.232,1.09,.44,3.2,0),(.37,.238,1.05,.22,3.6,0),(.28,.246,.98,.135,3.9,0),(.08,.240,.885,.115,3.8,0),(-.14,.205,.735,.125,3.2,0),(-.30,.150,.56,.155,2.8,0),(-.43,.085,.42,.20,2.3,0)]
    c=Shell(tube(st,nu=96,nv=64,name='fairing')); 
    c.recess(prism(round_poly([(.30,.83),(.245,.56),(.04,.49),(-.13,.62),(-.02,.77)],.05),'y',.05,.6,'black',True),.05,'black'); c.recess(prism(round_poly([(.33,.42),(.29,.24),(-.12,.21),(-.22,.33),(-.10,.41)],.05),'y',.05,.6,'black',True),.028,'carbon')
    for i in range(4): x=.40-.04*i; c.recess(prism([(x,.60),(x-.035,.47),(x-.055,.47),(x-.020,.60)],'y',.05,.6,'black',True),.018,'black')
    c.recess(prism(round_poly(sym([(.73,0),(.70,.07),(.50,.150),(.44,.13),(.43,0)]),.03),'z',.90,1.4,'black'),.006,'glass'); c.recess(prism(round_poly(symx([(0,.735),(.075,.745),(.085,.80),(.04,.82),(0,.822)]),.012),'x',.70,1.2,'black'),.06,'black')
    gap(c,[(.44,.90),(.14,.86),(-.06,.76),(-.20,.62)],'y',.06,.6,True,False); gap(c,[(.44,.60),(.20,.45),(-.30,.44)],'y',.06,.6,True,False); P.append(c.finish())
    P.append(tube([(.34,.09,1.0,.80,2.6,0),(.24,.165,1.05,.78,2.7,0),(.04,.180,1.055,.74,2.8,0),(-.16,.135,.985,.72,2.5,0),(-.28,.08,.875,.70,2.4,0),(-.33,.06,.84,.70,2.3,0)],nu=36,nv=36,name='tank')); P.append(plate([(.22,1.05),(.02,1.058),(-.08,1.035),(-.08,1.02),(.22,1.03)],'y',0,.12,'black','pad'))
    P.append(tube([(-.24,.07,.80,.70,2.4,0),(-.42,.125,.82,.72,3.0,0),(-.56,.130,.90,.76,3.2,0),(-.70,.118,1.03,.84,3.2,0),(-.86,.085,1.085,.95,2.9,0),(-1.0,.040,1.09,1.03,2.4,0)],nu=40,nv=36,name='tail')); P.append(plate(round_poly([(-.28,.83),(-.55,.868),(-.60,.93),(-.62,.90),(-.56,.845),(-.28,.80)],.008,2),'y',0,.20,'black','seat'))
    for s in (1,-1): # wings: biplane at the nose, blades on the seat, scoop panels low down
        for x,z,sp,ch,dr,y0 in ((.80,.875,.170,.135,.055,.10),(.77,.765,.150,.120,-.020,.13)):
            q=[(x,y0*s,z),(x-ch,y0*s,z+.034),(x-ch-.03,(y0+sp)*s,z+.034-dr),(x-.05,(y0+sp)*s,z-dr)]; V=q+[(a,b,h-.011) for a,b,h in q]; o=obj_from(V,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'aw',['carbon']); fix_normals(o); P.append(bev(o,.003,2))
        P.append(plate(round_poly([(.76,.835),(.64,.862),(.60,.80),(.62,.735),(.74,.745)],.02),'y',.276*s,.010,'paint','ep'))
        for k in range(2): P.append(plate(round_poly([(-.80-.09*k,1.05+.01*k),(-.92-.09*k,1.07+.01*k),(-.97-.09*k,1.19),(-.91-.09*k,1.185)],.01),'y',(.085-.022*k)*s,.007,'carbon','blade'))
        P.append(plate(round_poly([(.34,.47),(.05,.43),(-.16,.30),(-.12,.17),(.20,.14),(.33,.22)],.05),'y',.262*s,.012,'paint','duct')); P.append(add_box((.10,.25*s,.30),(.10,.03,.012),'carbon'))
        P.append(plate(round_poly([(-.50,.33),(-.80,.38),(-.83,.33),(-.62,.27)],.02),'y',.145*s,.010,'carbon','sw'))
    case(P,(.0,0,.46),(.44,.36,.34),'rim'); swing(P,ax,rr,(-.20,.44),.128,'carbon',(.065,.075)); springs(P,(-.27,0,.36),(-.22,0,.68),.03)
    tipped(P,[(-.28,-.05,.72),(-.55,-.045,.80),(-.93,-.04,.945)],.033); tipped(P,[(-.10,-.10,.22),(-.33,-.165,.24),(-.50,-.175,.29)],.040); P.append(add_box((-1.02,0,1.055),(.02,.035,.02),'tail')); 
    for s in (1,-1): P.append(pipe([(-.27,.13*s,.43),(-.27,.225*s,.43)],.012,'chrome',8)); P.append(bev(plate(round_poly([(-.18,.52),(-.32,.54),(-.34,.40),(-.24,.38)],.02),'y',.15*s,.012,'carbon','heel'),.003))
    forklegs(K,ax,rf,(.545,0,.93),.026,.108,'tyremark','black',.50,True); bars(K,[(.53,.10,.905),(.47,.20,.895),(.415,.335,.875)]); guard(K,ax,rf,.150,.95,2.75,.014,'paint',.085); 
    for s in (1,-1): K.append(bev(add_box((.615,.092*s,.335),(.075,.045,.12),'caliper',rot=(0,.45,0),bevel=0),.012)); K.append(plate(circ_(ax,rf,.125),'y',.098*s,.006,'carbon','dc'))
    q=dict(hip=(-.44,.99),sh=(.02,1.235),hd=(.235,1.335),pt=.28,el=(.225,.365,.985),ha=(.445,.285,.885),kn=(.03,.315,.79),fo=(-.29,.225,.42)); return P,K,rider2(q,'race'),spokewheel(rf,.125,.215,'wheelF',(.075,-.075)),rear_cover(spokewheel(rr,.20,.215,'wheelR',(.10,))),dict(ax=ax,rf=rf,rr=rr)
circ_=lambda x,z,r,n=30:[(x+r*math.cos(a),z+r*math.sin(a)) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
def rear_cover(o): c=revolve([(.03,.062),(.10,.070),(.195,.066),(.195,.058),(.10,.060),(.03,.054)],40,'carbon',name='cov'); return join([o,c],'wheelR')
# ==================================================== 2 eighties endurance racer
def endur():
    ax,rf,rr=.745,.315,.32; P=[];K=[]
    # square half fairing with two round lamps
    st=[(.80,.150,.955,.66,5.0,0),(.76,.205,1.02,.615,5.0,0),(.66,.245,1.08,.585,5.0,0),(.52,.262,1.13,.575,5.0,0),(.38,.262,1.10,.565,5.0,0),(.24,.250,1.0,.60,4.6,0),(.12,.225,.92,.68,4.0,0)]
    c=Shell(tube(st,nu=60,nv=72,name='fair')); 
    for y in (.088,-.088): c.recess(prism(circ_(y,.80,.072),'x',.5,1.2,'black'),.050,'black')
    c.recess(prism(round_poly(symx([(0,.70),(.16,.70),(.15,.645),(0,.645)]),.012),'x',.5,1.2,'black'),.05,'black'); c.recess(prism(round_poly(sym([(.70,0),(.68,.12),(.42,.21),(.36,.19),(.35,0)]),.03),'z',.95,1.5,'black'),.006,'glass')
    c.recess(prism(round_poly([(.44,.72),(.24,.76),(.20,.70),(.40,.655)],.02),'y',.05,.6,'black',True),.03,'black'); P.append(c.finish())
    for y in (.088,-.088): lampround(P,(.775,y,.80),.064)
    # slab tank, long seat with a hump
    P.append(bev(tube([(.30,.14,.97,.74,5,0),(.22,.185,1.02,.72,6,0),(-.02,.190,1.02,.715,6,0),(-.18,.150,.97,.715,5,0),(-.24,.12,.90,.72,4,0)],nu=26,nv=48,name='tank'),.004)); cap=revolve([(.0001,.02),(.038,.018),(.044,.0),(.044,-.02),(.0001,-.02)],24,'chrome',closed=False); cap.rotation_euler=(math.pi/2,0,0); cap.location=(.10,0,1.025); P.append(cap)
    P.append(bev(tube([(-.22,.12,.84,.74,3.5,0),(-.45,.145,.85,.76,4,0),(-.58,.15,.86,.77,4,0),(-.62,.15,.965,.77,4,0),(-.82,.135,.97,.80,4,0),(-.95,.09,.93,.84,3.5,0)],nu=44,nv=40,name='seatu'),.003)); P.append(bev(plate(round_poly([(-.22,.86),(-.57,.875),(-.605,.955),(-.625,.95),(-.60,.86),(-.22,.835)],.008,2),'y',0,.24,'black','seat'),.008)); lampround(P,(-.955,0,.885),.035,'black',-1)
    # exposed air-cooled four with a fan of header pipes
    case(P,(.02,0,.40),(.46,.44,.23),'rim',(.095,.08)); barrel(P,(.10,0,.49),(.30,0,1),.23,.105,9,'chrome',1,.225); 
    for y in (-.155,-.052,.052,.155): P.append(limb([(.21,y,.64),(.33,y*1.02,.60),(.36,y*.9,.40),(.26,y*.55,.215),(.02,y*.35-.03,.185)],[.022,.022],'chrome',12)); P.append(cyl((.17+.02,y,.735),(.3,0,1),.012,.05,'black',10)); P.append(pipe([(.02,y,.66),(-.10,y,.69)],.026,'black',12)); o=cyl((-.115,y,.692),(1,0,-.2),.032,.05,'chrome',16); P.append(o)
    tipped(P,[(.04,-.04,.185),(-.20,-.13,.20),(-.50,-.19,.27),(-.86,-.20,.36)],.046,'black',.048)
    # tube frame, twin shocks, box swingarm
    for s in (1,-1):
        P.append(limb([(.47,.03*s,.92),(.34,.12*s,.62),(.27,.13*s,.27),(.0,.14*s,.235),(-.22,.14*s,.32),(-.27,.13*s,.62),(-.50,.125*s,.76),(-.86,.10*s,.84)],[.016,.016],'caliper',10)); P.append(limb([(.45,.03*s,.96),(.10,.12*s,.76),(-.27,.13*s,.70)],[.016,.016],'caliper',10)); springs(P,(-.62,.165*s,.40),(-.50,.165*s,.75),.026,'tyremark'); P.append(pipe([(-.22,.14*s,.35),(-.22,.25*s,.35)],.011,'chrome',8))
    swing(P,ax,rr,(-.24,.38),.125,'chrome',(.028,.028)); P.append(plate([(-.60,.34),(-.95,.52),(-.60,.60)] if False else round_poly([(-.10,.52),(-.26,.64),(-.40,.66),(-.40,.50),(-.24,.44)],.03),'y',.165,.012,'paint','sp',False)); P.append(plate(round_poly([(-.10,.52),(-.26,.64),(-.40,.66),(-.40,.50),(-.24,.44)],.03),'y',-.165,.012,'paint','sp'))
    guard(P,-ax,rr,.17,.75,1.75,.03,'black',.05)
    forklegs(K,ax,rf,(.565,0,.965),.0235,.10,'chrome','rim',.55); bars(K,[(.54,.10,.93),(.49,.20,.95),(.42,.36,.93)]); guard(K,ax,rf,.135,.98,2.62,.018,'paint',.060)
    for s in (1,-1): K.append(bev(add_box((.635,.085*s,.36),(.07,.04,.11),'rim',rot=(0,.45,0),bevel=0),.01)); K.append(pipe([(ax-.02,.11*s,rf+.08),(ax-.10,.11*s,rf+.30)],.006,'black',6))
    q=dict(hip=(-.43,.985),sh=(-.03,1.29),hd=(.165,1.42),pt=.18,el=(.17,.375,1.07),ha=(.45,.305,.935),kn=(.06,.265,.80),fo=(-.24,.215,.345)); return P,K,rider2(q,'race'),spokewheel(rf,.105,.222,'wheelF',(.070,-.070),'three','tyremark','tyremark'),spokewheel(rr,.145,.222,'wheelR',(.085,),'three','tyremark','tyremark'),dict(ax=ax,rf=rf,rr=rr)
# ==================================================== 3 naked triple
def naked():
    ax,rf,rr=.70,.30,.32; P=[];K=[]
    P.append(tube([(.32,.07,.96,.86,2.6,0),(.26,.165,1.03,.76,3.2,0),(.10,.205,1.085,.74,3.0,0),(-.06,.170,1.03,.72,2.8,0),(-.20,.105,.92,.72,2.6,0),(-.27,.07,.86,.73,2.4,0)],nu=40,nv=44,name='tank')); 
    for s in (1,-1): P.append(bev(plate(round_poly([(.40,.90),(.30,.99),(.08,.90),(.02,.74),(.20,.62),(.34,.66)],.03),'y',.19*s,.030,'paint','shroud'),.010,3)); P.append(plate(round_poly([(.35,.86),(.28,.91),(.16,.85),(.20,.72),(.31,.72)],.02),'y',.207*s,.008,'black','sv'))
    P.append(tube([(-.20,.07,.86,.75,2.6,0),(-.38,.13,.85,.76,3,0),(-.52,.135,.90,.80,3,0),(-.66,.10,1.0,.88,2.6,0),(-.78,.05,1.045,.97,2.3,0),(-.83,.02,1.05,1.01,2.1,0)],nu=36,nv=32,name='tail')); P.append(bev(plate(round_poly([(-.18,.89),(-.36,.865),(-.50,.90),(-.64,1.0),(-.67,.985),(-.52,.875),(-.36,.835),(-.18,.86)],.008,2),'y',0,.20,'black','seat'),.008)); P.append(bev(add_box((-.80,0,1.0),(.03,.09,.018),'tail',bevel=0),.005))
    # red trellis of straight tubes
    A=[(.42,.045,.93),(.26,.145,.80),(.10,.165,.70),(-.08,.165,.68),(-.22,.14,.60)]; B=[(.43,.045,.80),(.27,.135,.62),(.10,.16,.56),(-.08,.16,.53),(-.22,.14,.44)]
    for s in (1,-1):
        f=lambda p:(p[0],p[1]*s,p[2]); [P.append(pipe([f(a),f(b)],.0135,'caliper',10)) for L_ in (A,B) for a,b in zip(L_,L_[1:])]; [P.append(pipe([f(a),f(b)],.0115,'caliper',10)) for a,b in ((A[0],B[1]),(B[1],A[1]),(A[1],B[2]),(B[2],A[2]),(A[2],B[3]),(B[3],A[3]),(A[3],B[4]))]; P.append(pipe([(-.18,.10*s,.68),(-.60,.07*s,.86)],.012,'caliper',10)); P.append(pipe([(-.20,.12*s,.40),(-.20,.24*s,.40)],.012,'chrome',8))
    case(P,(.0,0,.42),(.44,.38,.24),'rim'); P.append(bev(add_box((.12,0,.60),(.20,.34,.24),'rim',rot=(0,.35,0),bevel=0),.03,3)); P.append(bev(add_box((.17,0,.73),(.17,.35,.05),'black',rot=(0,.35,0),bevel=0),.015)); P.append(bev(add_box((.345,0,.56),(.045,.34,.30),'black',rot=(0,-.15,0),bevel=0),.01))
    for i in range(9): P.append(add_box((.372+.006*0,0,.43+.031*i),(.012,.30,.006),'chrome',rot=(0,-.15,0),bevel=0))
    for y in (-.10,0,.10): P.append(limb([(.24,y,.60),(.33,y,.50),(.31,y*.8,.30),(.14,y*.45-.02,.20),(-.02,-.05,.195)],[.021,.021],'tyremark',12))
    P.append(bev(tube([(.10,.10,.265,.145,3.5,-.02),(-.02,.135,.28,.14,3.5,-.03),(-.18,.13,.285,.15,3.5,-.05),(-.26,.09,.28,.17,3,-.07)],m='rim',nu=20,nv=28,name='box'),.004)); tipped(P,[(-.20,-.12,.23),(-.30,-.165,.25),(-.42,-.185,.30)],.044,'black',.046); P.append(tube([(.32,.12,.36,.20,3,0),(.24,.18,.34,.155,3.2,0),(.08,.17,.25,.135,3,0),(-.04,.11,.20,.13,2.6,0)],nu=18,nv=28,name='belly'))
    # single-sided swingarm, fat rear
    P.append(bev(sweep(smooth_poly([(-.20,.06,.42),(-.40,.145,.47),(-.58,.16,.42),(-.70,.155,.32)],6,False),[(-.03,-.05),(.03,-.05),(.03,.05),(-.03,.05)],'rim'),.012,3)); P.append(cyl((-.70,.135,.32),(0,1,0),.062,.07,'rim')); springs(P,(-.33,.03,.45),(-.20,.03,.70),.03,'tyremark')
    P.append(pipe([(-.55,-.02,.80),(-.86,-.02,.62)],.008,'black',8)); P.append(bev(add_box((-.88,0,.60),(.012,.17,.10),'white',rot=(0,.45,0),bevel=0),.004)); guard(P,-ax,rr,.20,1.0,2.0,.022,'black',.03)
    forklegs(K,ax,rf,(.535,0,.94),.0265,.105,'tyremark','black',.48,True); bars(K,[(.50,.035,1.0),(.485,.15,1.06),(.40,.395,1.055)],.0125,'black',.12); guard(K,ax,rf,.140,1.0,2.45,.016,'paint',.075)
    for s in (1,-1): K.append(bev(add_box((.60,.09*s,.34),(.07,.042,.12),'caliper',rot=(0,.45,0),bevel=0),.012)); K.append(ball((.665,.052*s,.86),(.050,.042,.036),'led',18)); K.append(limb([(.45,.30*s,1.08),(.43,.36*s,1.19)],[.006,.006],'black',8)); K.append(ball((.425,.385*s,1.205),(.012,.055,.030),'black',14))
    K.append(tube([(.735,.03,.88,.83,2.4,0),(.69,.10,.915,.795,2.6,0),(.61,.125,.96,.79,2.8,0),(.56,.11,1.0,.80,2.6,0)],m='black',nu=18,nv=26,name='mask')); K.append(plate(round_poly([(.70,.915),(.57,1.05),(.555,1.045),(.665,.905)],.008,2),'y',0,.17,'glass','fly')); K.append(bev(add_box((.515,0,1.035),(.02,.13,.075),'black',rot=(0,-.5,0),bevel=0),.008))
    q=dict(hip=(-.34,1.0),sh=(-.06,1.39),hd=(.075,1.60),pt=.06,el=(.13,.44,1.19),ha=(.415,.36,1.055),kn=(.09,.225,.80),fo=(-.20,.185,.395)); return P,K,rider2(q,'road'),spokewheel(rf,.12,.215,'wheelF',(.072,-.072),'y'),spokewheel(rr,.20,.215,'wheelR',(.02,),'y'),dict(ax=ax,rf=rf,rr=rr)
# ==================================================== 4 supermoto
def moto():
    ax,rf,rr=.735,.30,.305; P=[];K=[]
    P.append(tube([(.30,.045,1.0,.92,2.6,0),(.18,.085,1.03,.86,2.8,0),(-.02,.095,1.03,.84,2.8,0),(-.16,.08,1.02,.86,2.6,0)],nu=20,nv=26,name='tank')); P.append(bev(tube([(.10,.058,1.075,.98,3,0),(-.10,.075,1.06,.96,3.4,0),(-.38,.085,1.055,.95,3.6,0),(-.62,.080,1.075,.97,3.4,0),(-.74,.055,1.085,1.0,3,0)],m='black',nu=30,nv=26,name='seat'),.004))
    for s in (1,-1):
        P.append(bev(plate(round_poly([(.40,.76),(.36,1.0),(.14,1.045),(-.06,.98),(-.02,.90),(.16,.84),(.22,.66)],.025),'y',.135*s,.026,'paint','shroud'),.009,3)); P.append(bev(plate(round_poly([(-.10,.97),(-.50,.985),(-.80,1.045),(-.80,.985),(-.60,.86),(-.34,.80),(-.20,.84)],.03),'y',.098*s,.020,'paint','side'),.008,3)); P.append(bev(add_box((.325,.115*s,.80),(.05,.085,.30),'black',rot=(0,-.25,0),bevel=0),.008)); [P.append(add_box((.352+.0035*i*0,.115*s,.70+.026*i),(.012,.075,.005),'chrome',rot=(0,-.25,0),bevel=0)) for i in range(8)]
        P.append(limb([(.42,.03*s,.98),(.16,.095*s,.86),(-.16,.10*s,.70),(-.22,.09*s,.42)],[.020,.022,.024],'chrome',12)); P.append(pipe([(-.14,.085*s,.76),(-.62,.06*s,.97)],.011,'chrome',10)); P.append(limb([(.42,.02*s,.90),(.33,.05*s,.60),(.22,.08*s,.32),(-.16,.08*s,.30)],[.014,.014],'chrome',10)); P.append(bev(add_box((-.17,.20*s,.36),(.055,.12,.016),'rim',bevel=0),.004))
    P.append(tube([(-.60,.07,1.04,1.02,2.6,0),(-.80,.075,1.075,1.05,2.8,0),(-1.02,.05,1.135,1.12,2.4,0)],nu=16,nv=20,name='rg')); case(P,(.0,0,.43),(.36,.27,.24),'black',(.082,.066)); barrel(P,(.05,0,.52),(.12,0,1),.20,.075,7,'chrome',1,.082); P.append(bev(add_box((.08,0,.755),(.15,.16,.07),'rim',rot=(0,.12,0),bevel=0),.018))
    P.append(limb([(.13,-.02,.70),(.27,-.06,.66),(.28,-.13,.52),(.10,-.155,.52),(-.12,-.135,.66),(-.32,-.125,.80)],[.021,.023],'tyremark',14)); tipped(P,[(-.30,-.125,.79),(-.50,-.135,.86),(-.80,-.135,.955)],.050,'chrome',.040,'black')
    swing(P,ax,rr,(-.20,.42),.105,'chrome',(.038,.030)); springs(P,(-.30,0,.42),(-.16,0,.82),.034,'suitb'); P.append(plate(round_poly([(.24,.30),(.22,.36),(-.16,.33),(-.16,.28),(.16,.25)],.02),'y',0,.22,'black','bash'))
    forklegs(K,ax,rf,(.50,0,1.05),.0275,.100,'tyremark','black',.42,True); bars(K,[(.47,.04,1.09),(.45,.16,1.155),(.385,.405,1.165)],.0135,'tyremark',.12); K.append(cyl((.455,0,1.15),(0,1,0),.026,.18,'suita',18))
    K.append(bev(tube([(1.06,.030,.785,.770,2.6,0),(.95,.062,.818,.797,2.8,0),(.78,.080,.850,.826,3,0),(.62,.075,.858,.835,3,0),(.48,.045,.845,.825,2.6,0)],nu=26,nv=24,name='beak'),.002)); K.append(bev(plate(round_poly(symx([(0,1.12),(.10,1.11),(.115,1.0),(.075,.88),(0,.865)]),.02),'x',.575,.018,'paint','np'),.006))
    for s in (1,-1): K.append(bev(plate(round_poly([(.665,.60),(.625,.60),(.70,.27),(.745,.27)],.015),'y',.128*s,.012,'paint','fg'),.004)); K.append(bev(add_box((.405,.40*s,1.185),(.02,.16,.075),'paint',rot=(0,-.3,.25*s),bevel=0),.01))
    K.append(bev(add_box((.615,.085,.345),(.07,.045,.12),'caliper',rot=(0,.45,0),bevel=0),.012))
    q=dict(hip=(-.24,1.15),sh=(-.13,1.60),hd=(-.03,1.85),pt=.05,el=(.10,.47,1.39),ha=(.40,.375,1.165),kn=(.13,.185,.92),fo=(-.15,.215,.385)); return P,K,rider2(q,'moto'),spokewheel(rf,.115,.215,'wheelF',(.066,),'wire','black','suita'),spokewheel(rr,.155,.215,'wheelR',(-.085,),'wire','black','suita'),dict(ax=ax,rf=rf,rr=rr)
# ==================================================== 5 cruiser
def cruiser():
    ax,rf,rr=.86,.34,.335; P=[];K=[]
    P.append(tube([(.30,.04,.86,.76,2.2,0),(.24,.115,.905,.70,2.3,0),(.08,.165,.92,.665,2.3,0),(-.10,.130,.855,.66,2.2,0),(-.24,.055,.775,.67,2.1,0),(-.28,.02,.75,.69,2.0,0)],nu=40,nv=40,name='tank')); P.append(bev(tube([(.12,.030,.935,.90,3,0),(.02,.038,.935,.88,3,0),(-.14,.028,.845,.80,3,0)],m='chrome',nu=16,nv=18,name='console'),.002))
    P.append(tube([(-.20,.09,.70,.62,2.8,0),(-.32,.165,.665,.575,2.8,0),(-.46,.185,.665,.565,2.8,0),(-.56,.150,.735,.60,2.7,0),(-.60,.10,.765,.66,2.4,0)],m='tan',nu=30,nv=32,name='seat')); P.append(tube([(-.60,.08,.725,.665,2.8,0),(-.72,.10,.755,.69,3,0),(-.90,.095,.745,.70,3,0),(-.98,.07,.725,.70,2.6,0)],m='tan',nu=20,nv=26,name='pill'))
    guard(P,-ax,rr,.240,.35,2.95,.030,'paint',.13,34,0)
    # V-twin
    case(P,(.0,0,.335),(.42,.30,.22),'chrome',(.10,.088)); barrel(P,(.06,0,.41),(.42,0,1),.25,.072,9,'chrome',1,.080); barrel(P,(-.06,0,.41),(-.42,0,1),.25,.072,9,'chrome',1,.080); o=cyl((.0,-.135,.62),(0,1,0),.072,.055,'chrome',30,.012); P.append(o); o=cyl((.0,-.165,.62),(0,1,0),.048,.014,'black',26); P.append(o)
    for a,b in ((.15,-.10),(-.13,-.12)): P.append(limb([(a,b*.6,.60),(a+.06,-.17,.56),(a+.02,-.195,.40),(a-.18,-.20,.27)],[.024,.024],'chrome',14))
    tipped(P,[(-.02,-.198,.265),(-.35,-.205,.245),(-1.08,-.205,.285)],.044,'chrome',.046); tipped(P,[(-.28,-.20,.36),(-.55,-.205,.350),(-1.02,-.205,.392)],.044,'chrome',.046)
    for s in (1,-1): P.append(limb([(.40,.025*s,.88),(.36,.07*s,.52),(.30,.10*s,.225),(-.05,.12*s,.20),(-.38,.12*s,.24),(-.46,.12*s,.52),(-.62,.13*s,.60),(-.98,.135*s,.56)],[.019,.019],'black',12)); springs(P,(-.80,.165*s,.36),(-.66,.165*s,.64),.028,'chrome'); P.append(pipe([(.36,.06*s,.34),(.42,.27*s,.34)],.013,'chrome',10)); P.append(bev(add_box((.44,.255*s,.345),(.11,.09,.018),'black',rot=(0,-.4,0),bevel=0),.005)); P.append(limb([(-.94,.13*s,.60),(-.94,.20*s,.64)],[.010,.010],'chrome',8)); P.append(ball((-.95,.215*s,.645),(.032,.026,.026),'caliper',14))
    P.append(limb([(.40,0,.88),(.06,0,.70),(-.30,0,.60)],[.028,.022],'black',12)); swing(P,ax,rr,(-.40,.30),.125,'black',(.026,.024)); lampround(P,(-1.13,0,.66),.036,'chrome',-1); P.append(bev(add_box((-1.18,0,.52),(.012,.18,.11),'white',rot=(0,.30,0),bevel=0),.004)); P.append(bev(plate(round_poly([(-.56,.56),(-.90,.60),(-.93,.40),(-.70,.36),(-.56,.42)],.05),'y',.20,.11,'tan','bag'),.02,3)); P.append(add_box((-.74,.262,.50),(.03,.012,.12),'chrome'))
    # raked fork, tall bars, big lamp
    forklegs(K,ax,rf,(.49,0,.96),.030,.110,'chrome','chrome',.55); bars(K,[(.47,.09,1.0),(.45,.17,1.20),(.36,.30,1.27),(.22,.41,1.235)],.0150,'chrome',.13); lampround(K,(.65,0,.875),.100); K.append(limb([(.60,0,.875),(.52,0,.90)],[.03,.03],'chrome',12)); [lampround(K,(.655,.175*s,.80),.044) for s in (1,-1)]; K.append(pipe([(.62,.17,.80),(.62,-.17,.80)],.011,'chrome',8)); guard(K,ax,rf,.170,.62,3.05,.026,'paint',.12,34,.03)
    K.append(bev(add_box((.78,.095,.42),(.07,.04,.11),'chrome',rot=(0,.6,0),bevel=0),.01)); o=cyl((.475,0,1.045),(-.5,0,1),.050,.035,'chrome',24); K.append(o)
    for s in (1,-1): K.append(limb([(.30,.34*s,1.27),(.28,.37*s,1.36)],[.006,.006],'chrome',8)); K.append(ball((.27,.385*s,1.385),(.012,.055,.036),'chrome',16))
    q=dict(hip=(-.40,.745),sh=(-.46,1.26),hd=(-.40,1.51),pt=-.04,el=(-.13,.44,1.13),ha=(.25,.375,1.245),kn=(.12,.255,.80),fo=(.40,.265,.40),toe=.055); return P,K,rider2(q,'cruise'),spokewheel(rf,.120,.255,'wheelF',(.070,),'wire','chrome','chrome','white'),spokewheel(rr,.215,.225,'wheelR',(.125,),'solid','chrome','chrome','white'),dict(ax=ax,rf=rf,rr=rr)
FORMS={'tempesta':gp,'kaze':endur,'mistral':naked,'zanzara':moto,'baron':cruiser}; BGEO={}
def buv2(o):
    me=o.data; [me.uv_layers.remove(l) for l in list(me.uv_layers)]; l=me.uv_layers.new(name='UVMap'); uv=[]
    for p in me.polygons:
        b=0 if p.center.y>=0 else .5
        for li in p.loop_indices: x,y,z=me.vertices[me.loops[li].vertex_index].co; uv+=(min(max((x+1.2)/2.4,.002),.998),b+.5*min(max(z,.004),1.196)/1.2)
    l.data.foreach_set('uv',uv)
def make_bike2(k):
    bmats(); mat('denim',(.05,.08,.16),0,.8); mat('tan',(.30,.15,.06),0,.6); mat('skin',(.50,.30,.20),0,.6); P,K,D,wf,wr,g=FORMS[k](); BGEO[k]=g; out=[]
    for nm,L in (('body',P),('fork',K),('rider',D)):
        for o in L: mod(o); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        o=join(L,nm); buv2(o); out.append(o)
    for r in [o for o in bpy.data.objects if o.name.startswith('ref')]: bpy.data.objects.remove(r,do_unlink=True)
    return out+[wf,wr]
if __name__=='__main__':
    import traceback
    for k in (sys.argv[1].split(',') if len(sys.argv)>1 else FORMS):
        try:
            reset(); MATS.clear(); r=make_bike2(k); g=BGEO[k]; print(k,g,[(o.name,sum(len(p.vertices)-2 for p in o.data.polygons)) for o in r]); r[3].location=(g['ax'],0,g['rf']); r[4].location=(-g['ax'],0,g['rr'])
            studio(f'/home/claude/race/shots/{k}_a.png',res=(900,620),spp=14,cam=(2.6,3.6,1.3),tgt=(0,0,.80),lens=62); studio(f'/home/claude/race/shots/{k}_b.png',res=(900,620),spp=14,cam=(-2.9,-3.3,1.5),tgt=(0,0,.80),lens=62)
        except Exception: traceback.print_exc()
