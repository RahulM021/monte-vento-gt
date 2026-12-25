import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from carlib import *
X=[2.36,2.18,1.85,1.35,1.0,0.75,0.5,0.2,-0.2,-0.6,-1.0,-1.4,-1.8,-2.1,-2.3]
BASE=dict(x=X,
 W =[.86,.93,.975,1.0,.985,.965,.95,.945,.945,.965,1.0,1.02,1.015,.985,.95],
 z0=[.47,.55,.645,.725,.785,.865,.985,1.115,1.185,1.17,1.105,1.02,.95,.915,.885],
 y2=[.40,.44,.48,.51,.535,.55,.54,.51,.495,.49,.48,.47,.47,.47,.47],
 z2=[.465,.54,.635,.715,.765,.815,.915,1.05,1.13,1.115,1.045,.965,.915,.90,.875],
 y3=[.55,.62,.67,.70,.72,.735,.745,.75,.75,.74,.72,.70,.68,.66,.64],
 z3=[.465,.555,.66,.735,.76,.77,.78,.79,.81,.835,.865,.885,.895,.89,.87],
 zs=[.46,.57,.71,.81,.795,.77,.755,.76,.785,.835,.895,.94,.935,.915,.885],
 zb=[.13,.115,.105,.10,.10,.10,.10,.10,.10,.10,.10,.115,.17,.24,.30],
 scoop=[0,0,0,0,.02,.045,.06,.065,.06,.05,.02,0,0,0,0],
 rn=.16,rt=.10,sn=.42,st=.22,wrapF=.42,wrapR=.16,rake=.10,tailrake=.10)
AX=1.36
def build(spec):
    K={**BASE,**spec.get('K',{})}; c=Car(K); B=c.body; g=spec
    fr,rr=.345,.358
    # wheel wells
    for ax,r in ((AX,fr+.05),(-AX,rr+.05)):
        poly=[(ax+r*math.cos(a),r*.985*math.sin(a)+.345) for a in np.linspace(0,2*math.pi,72,endpoint=False)]
        boolean(B,prism(poly,'y',.60,1.4,'black',mirror=True))
    dx=g.get('cab',0)   # cabin shift
    cx=lambda pts:[(x+dx,y) for x,y in pts]
    # glass
    ws=[(.93,0),(.915,.22),(.86,.42),(.74,.60),(.665,.655),(.30,.50),(.215,.42),(.20,.22),(.195,0)]
    ws=cx(ws)+[(x,-y) for x,y in cx(ws)[-2:0:-1]]
    c.recess(prism(round_poly(ws,.03),'z',.55,1.5,'black'),.008,'glass')
    c.recess(prism(round_poly(cx(g.get('sidewin',[(.50,.845),(.20,1.005),(.02,1.062),(-.18,1.085),(-.45,1.08),(-.72,1.045),(-.98,.965),(-1.02,.945),(-.86,.918),(-.55,.888),(0,.858)])),.035),'y',.3,1.3,'black',True),.008,'glass')
    rw=[(-.60,0),(-.62,.36),(-1.22,.345),(-1.26,.30),(-1.27,0)]; rw=cx(rw)+[(x,-y) for x,y in cx(rw)[-2:0:-1]]
    c.recess(prism(round_poly(rw,.03),'z',.8,1.5,'black'),.008,'glass')
    # engine louvres
    for i in range(g.get('louvres',5)):
        x0=-1.36-.085*i
        c.recess(prism(round_poly([(x0,-.33),(x0,.33),(x0-.045,.33),(x0-.045,-.33)],.012,2),'z',.6,1.4,'black'),.03,'black')
    # bonnet vents
    for poly in g.get('vents',[[(1.62,.16),(1.50,.44),(1.36,.44),(1.44,.16)]]):
        c.recess(prism(round_poly(poly,.02),'z',.4,1.1,'black',True),.035,'black')
    for i in range(4):   # fender louvres
        x0=1.47-.07*i; c.recess(prism([(x0,.76),(x0-.02,.90),(x0-.045,.90),(x0-.025,.76)],'z',.5,1.1,'black',True),.02,'black')
    # front intakes
    gr=g.get('grille',[(0,.40),(.40,.395),(.50,.34),(.44,.20),(0,.19)])
    gr=gr+[(-y,z) for y,z in gr[-2:0:-1]]
    c.recess(prism(round_poly(gr,.03),'x',1.6,2.8,'black'),.07,'black')
    c.recess(prism(round_poly(g.get('duct',[(.56,.40),(.82,.44),(.86,.30),(.80,.20),(.52,.20)]),.025),'x',1.4,2.8,'black',True),.06,'black')
    # headlights
    hl=g.get('head',[(2.10,.50),(2.02,.70),(1.86,.86),(1.62,.905),(1.66,.84),(1.84,.72),(1.98,.52)])
    c.recess(prism(round_poly(hl,.02),'z',.35,1.0,'black',True),.012,'lampglass')
    for lp in g.get('led',[[(2.075,.53),(1.995,.70),(1.845,.845),(1.70,.885),(1.70,.870),(1.835,.828),(1.98,.69),(2.055,.53)]]):
        c.recess(prism(lp,'z',.35,1.0,'black',True),.016,'led')
    # side intake
    c.recess(prism(round_poly(g.get('intake',[(-.50,.46),(-.74,.735),(-.90,.76),(-.885,.60),(-.80,.40),(-.62,.36)]),.03),'y',.6,1.3,'black',True),.07,'black')
    # tail
    tl=g.get('tail',[(0,.812),(.55,.808),(.80,.79),(.90,.74),(.86,.69),(.76,.725),(.55,.745),(0,.752)])
    if g.get('tailsep'):
        for q in g['tailsep']: c.recess(prism(round_poly(q,.012,3),'x',-3,-1.95,'black',True),.012,'tail')
    else: c.recess(prism(tl+[(-y,z) for y,z in tl[-1:0:-1] if y>0],'x',-3,-1.95,'black'),.010,'tail')
    c.recess(prism(round_poly([(-.80,.70),(.80,.70),(.74,.50),(.34,.47),(-.34,.47),(-.74,.50)],.03),'x',-3,-1.98,'black'),.05,'black')
    # panel gaps
    W=.0065
    dr=g.get('door',[(.62,.80),(.66,.60),(.62,.24),(.50,.19),(-.36,.19),(-.46,.26),(-.50,.50),(-.62,.80),(-.70,.885),(-.2,.835),(.30,.815)])
    c.recess(ringprism(round_poly(dr,.06,5),'y',.55,1.3,W,True),.012,'black')
    hd=[(1.98,0),(1.95,.36),(1.82,.50),(1.2,.62),(.98,.60),(1.03,.3),(1.06,0)]
    hd=hd+[(x,-y) for x,y in hd[-2:0:-1]]
    c.recess(ringprism(round_poly(hd,.05,4),'z',.4,1.0,W),.012,'black')
    c.recess(ringprism([(1.70,.62),(1.76,.50),(1.80,.36),(1.79,.12)],'y',.62,1.3,W,True,False),.012,'black')
    c.recess(ringprism([(-1.86,.75),(-1.92,.60),(-1.90,.40),(-1.86,.22)],'y',.62,1.3,W,True,False),.012,'black')
    ck=[(-1.0+.075*math.cos(a),.80+.075*math.sin(a)) for a in np.linspace(0,2*math.pi,28,endpoint=False)]
    c.recess(ringprism(ck,'y',.6,1.3,.006),.01,'black')
    body=c.finish()
    P=[body]
    # --- aero
    Lx=K['x'][0]
    sp=[]; 
    for y in np.linspace(-.93,.93,33): sp.append((Lx+.075-K['wrapF']*abs(y)**2.4-.02,y))
    P.append(plate(sp+[(1.72,.93),(1.72,-.93)],'z',.092,.018,'carbon','splitter'))
    P.append(plate([(.93,.93),(-.93,.93),(-.93,1.015),(-.80,1.035),(.75,1.0),(.93,.96)],'z',.098,.02,'carbon','skirt',True))
    P.append(plate([(-.93,.10),(-.93,.235),(-.84,.18),(.70,.105),(.70,.10)],'y',1.015,.012,'carbon','skirtfin',True))
    for s in (1,-1):   # canards
        for z,xx in ((.46,1.98),(.33,2.04)):
            V=[(xx,.86*s,z-.035),(xx-.30,.985*s,z+.045),(xx-.30,1.06*s,z+.055),(xx-.10,1.0*s,z)]
            o=obj_from(V+[(a,b,h-.009) for a,b,h in V],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'canard',['carbon']); fix_normals(o); P.append(o)
    for y in (-.62,-.37,-.125,.125,.37,.62):
        P.append(plate([(-1.72,.13),(-2.36,.13),(-2.38,.24),(-2.30,.40),(-1.95,.34)],'y',y,.012,'carbon','fin'))
    V=[];ny=12
    for y in np.linspace(-.84,.84,ny): V+=[(-1.70,y,.118),(-2.0,y,.19),(-2.26,y,.33),(-2.26,y,.345),(-2.0,y,.205),(-1.70,y,.13)]
    F=[(i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j) for i in range(ny-1) for j in range(6)]
    o=obj_from(V,F,'diff',['carbon']); fix_normals(o); P.append(o)
    wg=g.get('wing','gt')
    if wg=='gt':
        wx,wz=-2.12,1.20
        P.append(wing(1.84,.34,wx,wz,'carbon',-9)); 
        P.append(plate(round_poly([(wx+.20,wz+.06),(wx-.29,wz+.12),(wx-.30,wz-.15),(wx+.13,wz-.10)],.03),'y',.925,.012,'paint','endplate',True))
        for s in (1,-1):
            path=smooth_poly([(-1.70,.34*s,.90),(-1.80,.34*s,1.06),(-1.93,.34*s,1.22),(-2.05,.34*s,1.265),(-2.12,.34*s,1.205)],6,False)
            P.append(sweep(path,[(-.008,-.035),(.008,-.035),(.008,.035),(-.008,.035)],'carbon',upv=(0,1,0) ) if False else plate([(-1.62,.90),(-1.86,.90),(-2.0,1.13),(-2.20,1.185),(-2.20,1.225),(-2.02,1.275),(-1.88,1.21),(-1.74,1.05)],'y',.34*s,.014,'carbon','pylon'))
    elif wg=='duck':
        P.append(wing(1.52,.30,-2.13,.985,'carbon',-14))
        P.append(plate([(-1.98,.86),(-2.22,.86),(-2.27,1.03),(-2.04,.99)],'y',.755,.014,'paint','dp',True))
        P.append(plate([(-1.96,.86),(-2.14,.86),(-2.20,.98),(-2.04,.98)],'y',.30,.014,'carbon','dp2',True))
    elif wg=='low':
        P.append(wing(1.70,.30,-2.16,1.085,'carbon',-10))
        P.append(plate(round_poly([(-1.98,1.13),(-2.42,1.17),(-2.42,.98),(-2.02,1.02)],.025),'y',.855,.012,'paint','endplate',True))
        for s in (1,-1): P.append(plate([(-1.90,.88),(-2.10,.88),(-2.24,1.07),(-2.08,1.08)],'y',.40*s,.014,'carbon','pyl'))
    # mirrors
    mx=.60+dx
    for s in (1,-1):
        m=obj_from(*uvsphere(.105,.115,.068,20,12),'mirror',['paint'],smooth=True); 
        for v in m.data.vertices:
            if v.co.x<-.03: v.co.x=-.03
        m.data.update(); mz_=g.get('mirz',.935); dz=mz_-.935; m.location=(mx,.93*s,mz_); auto(m,.7); P.append(m)
        P.append(plate([(mx-.028,.895),(mx+.05,.90),(mx+.05,1.0),(mx-.028,1.0)],'y',1.0*s,.0,'black') if False else obj_from([(mx-.033,.85*s,.885+dz),(mx-.033,1.012*s,.885+dz),(mx-.033,1.012*s,.985+dz),(mx-.033,.85*s,.985+dz)],[(0,1,2,3) if s<0 else (3,2,1,0)],'mg',['chrome']))
        P.append(sweep([(mx+.03,.70*s,g.get('mz',.77)),(mx+.02,.78*s,.86+dz),(mx+.01,.90*s,.915+dz)],[(-.02,-.007),(.02,-.007),(.02,.007),(-.02,.007)],'carbon'))
    # exhausts
    for y in g.get('exh',(-.10,.10)):
        e=revolve([(.052,0),(.058,-.005),(.058,.18),(.05,.18),(.05,.02)],28,'chrome',name='exh'); e.rotation_euler=(0,0,-math.pi/2); e.location=(-2.33,y,g.get('ez',.585)); P.append(e)
        e=revolve([(.0001,.10),(.05,.10)],20,'black',closed=False); e.rotation_euler=(0,0,-math.pi/2); e.location=(-2.33,y,g.get('ez',.585)); P.append(e)
    # roof scoop / antenna / wiper / tow hook / rain light
    if g.get('scoop'):
        x0=-.18+dx
        V=[(x0,-.13,1.16),(x0,.13,1.16),(x0+.02,.11,1.275),(x0+.02,-.11,1.275),(x0-.75,-.07,1.09),(x0-.75,.07,1.09),(x0-.72,.05,1.115),(x0-.72,-.05,1.115)]
        o=obj_from(V,[(0,3,2,1),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],'scoop',['paint','black'],[1,0,0,0,0]); 
        md=o.modifiers.new('b','BEVEL'); md.width=.02; md.segments=3; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='b'); auto(o,.8); P.append(o)
    P.append(sweep([(-.45+dx,.12,1.16),(-.50+dx,.12,1.34)],[(.004,0),(0,.004),(-.004,0),(0,-.004)],'black'))
    P.append(sweep([(.90+dx,.05,.86),(.72+dx,.16,.945),(.42+dx,.18,1.06)],[(-.008,-.004),(.008,-.004),(.008,.006),(-.008,.006)],'black'))
    P.append(add_box((-2.31,0,.44),(.03,.10,.05),'tail'))
    P.append(add_box((Lx-.0,.30,.44),(.09,.025,.045),'caliper'))
    for o in P[1:]:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        add_uv(o)
    car=join(P,'body')
    wf=make_wheel(fr,.30,.245,g.get('rim',0),'wheelF'); wr=make_wheel(rr,.33,.250,g.get('rim',0),'wheelR'); cal=make_caliper(.245,.30)
    bpy.data.objects.remove(c.ref,do_unlink=True)
    return car,wf,wr,cal

def uvsphere(a,b,c,n,m):
    V=[];F=[]
    for i in range(1,m):
        p=math.pi*i/m
        for j in range(n): t=2*math.pi*j/n; V.append((a*math.sin(p)*math.cos(t),b*math.sin(p)*math.sin(t),c*math.cos(p)))
    k=len(V);V+=[(0,0,c),(0,0,-c)]
    for i in range(m-2):
        for j in range(n): F.append((i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n))
    for j in range(n): F.append((k,j,(j+1)%n)); F.append((k+1,(m-2)*n+(j+1)%n,(m-2)*n+j))
    return V,F
def add_uv(o):
    me=o.data
    if 'UVMap' in me.uv_layers: return
    l=me.uv_layers.new(name='UVMap'); uv=[]
    for p in me.polygons:
        top=abs(p.normal.z)>.62 or abs(p.normal.x)>.8
        for li in p.loop_indices:
            x,y,z=me.vertices[me.loops[li].vertex_index].co; U=(x+2.5)/5
            uv+= (U,.5+.5*(y+1.1)/2.2) if top else (U,(0 if p.normal.y>0 else .25)+.25*min(z,1.34)/1.35)
    l.data.foreach_set('uv',uv)

def place(wf,wr,cal):
    out=[]
    for ax,w in ((AX,wf),(-AX,wr)):
        for s in (1,-1):
            for src in (w,cal):
                o=src.copy(); bpy.context.scene.collection.objects.link(o); R=.345 if ax>0 else .358
                o.location=(ax,.845*s if ax>0 else .84*s,R); o.rotation_euler=(0,0,0 if s>0 else math.pi)
                out.append(o)
    wf.hide_render=wr.hide_render=cal.hide_render=True
    return out

def studio(path,cam=(5.2,4.2,1.9),tgt=(0,0,.5),lens=50,res=(960,540),spp=40):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.device='CPU'
    sc.render.resolution_x,sc.render.resolution_y=res; sc.view_settings.view_transform='AgX'
    if 'cam' not in bpy.data.objects:
        cd=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cd); sc.collection.objects.link(co); sc.camera=co
        bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(mat('floor',(.12,.12,.125),0,.45)); bpy.context.object.name='floor'
        w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.32,.38,.48,1); bg.inputs[1].default_value=.6
        for loc,sz,e in (((0,0,5),(6,2.0),420),((5,6,3),(4,1.2),420),((-6,-5,3),(4,1.2),300),((6,-5,2.5),(3,1),200)):
            ld=bpy.data.lights.new('a','AREA'); ld.shape='RECTANGLE'; ld.size,ld.size_y=sz; ld.energy=e; lo=bpy.data.objects.new('a',ld); sc.collection.objects.link(lo); lo.location=loc; lo.rotation_euler=(Vector((0,0,.5))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    co=sc.camera; co.data.lens=lens; co.location=cam; co.rotation_euler=(Vector(tgt)-Vector(cam)).to_track_quat('-Z','Y').to_euler()
    sc.render.filepath=path; bpy.ops.render.render(write_still=True)

SPECS={
'falcata':dict(wing='gt',scoop=True,rim=0),
'brannock':dict(wing='low',scoop=False,rim=1,cab=-.36,louvres=0,exh=(-.62,-.50,.50,.62),ez=.40,
  K=dict(z0=[.60,.67,.745,.80,.835,.855,.885,.985,1.135,1.20,1.165,1.06,.965,.93,.905],
   y2=[.40,.44,.48,.51,.53,.545,.555,.55,.525,.51,.50,.485,.475,.47,.47],
   z2=[.595,.665,.74,.795,.825,.84,.855,.925,1.07,1.145,1.105,1.0,.925,.905,.885],
   z3=[.59,.665,.745,.79,.81,.815,.82,.825,.835,.85,.87,.89,.90,.895,.88],
   zs=[.575,.665,.765,.835,.83,.805,.79,.79,.81,.85,.905,.945,.94,.92,.895],
   W=[.89,.95,.985,1.0,.985,.965,.955,.95,.95,.965,1.0,1.015,1.01,.985,.96],
   rn=.12,sn=.30,wrapF=.30,rake=.02,crease=.03,tailrake=.05),
  sidewin=[(.46,.87),(.18,1.02),(-.02,1.085),(-.22,1.105),(-.45,1.10),(-.70,1.06),(-.86,1.0),(-.82,.93),(-.55,.90),(0,.875)],
  grille=[(0,.56),(.46,.55),(.56,.48),(.50,.24),(.40,.20),(0,.19)], duct=[(.66,.42),(.84,.44),(.87,.30),(.80,.20),(.62,.20)],
  head=[(2.20,.62),(2.12,.80),(1.98,.90),(1.78,.945),(1.80,.88),(1.95,.80),(2.06,.62)],
  led=[[(2.175,.65),(2.105,.79),(1.975,.885),(1.84,.915),(1.84,.90),(1.965,.868),(2.09,.775),(2.155,.65)],[(2.12,.65),(2.06,.76),(1.96,.835),(1.955,.82),(2.045,.75),(2.10,.65)]],
  vents=[[(1.55,.14),(1.50,.40),(1.34,.40),(1.38,.14)],[(1.25,.14),(1.20,.40),(1.06,.40),(1.10,.14)]],
  intake=[(.80,.66),(.70,.70),(.60,.66),(.66,.44),(.74,.36),(.80,.40)],
  door=[(.44,.80),(.47,.60),(.44,.24),(.34,.19),(-.62,.19),(-.72,.26),(-.76,.50),(-.82,.78),(-.86,.875),(-.4,.845),(.12,.825)],
  tail=[(0,.80),(.30,.80),(.30,.785),(.52,.785),(.56,.81),(.86,.80),(.90,.70),(.60,.70),(.54,.768),(0,.785)],mz=.80),
'sable':dict(wing='duck',scoop=False,rim=2,cab=.06,louvres=7,exh=(-.16,.16),ez=.40,
  K=dict(z0=[.50,.60,.70,.77,.825,.905,1.02,1.15,1.225,1.215,1.155,1.06,.955,.90,.865],
   y2=[.36,.42,.47,.51,.54,.56,.555,.53,.515,.51,.50,.48,.47,.47,.47],
   z2=[.49,.59,.69,.76,.81,.855,.95,1.085,1.17,1.16,1.095,1.0,.915,.88,.855],
   zs=[.50,.65,.785,.845,.825,.79,.77,.77,.79,.835,.89,.93,.915,.88,.85],
   z3=[.49,.60,.70,.765,.785,.79,.79,.80,.82,.845,.87,.89,.885,.87,.85],
   W=[.80,.90,.965,.99,.97,.95,.935,.93,.935,.965,1.01,1.03,1.02,.985,.93],
   wrapF=.46,rn=.24,sn=.50,rt=.16,st=.35,crease=.012,wrapR=.20),
  head=[(2.02+.145*math.cos(a)*1.35-.10,.735+.115*math.sin(a)) for a in np.linspace(0,2*math.pi,28,endpoint=False)][::-1],
  led=[[(1.92+px,.735+py) for px,py in q] for q in ([(-.05,-.075),(-.05,-.055),(.09,-.055),(.09,-.075)],[(-.05,-.028),(-.05,-.008),(.12,-.008),(.12,-.028)],[(-.05,.018),(-.05,.038),(.10,.038),(.10,.018)])],
  grille=[(0,.33),(.42,.325),(.47,.27),(.42,.20),(0,.19)],duct=[(.52,.40),(.78,.42),(.82,.30),(.76,.20),(.50,.20)],
  vents=[[(1.72,.10),(1.66,.34),(1.50,.36),(1.56,.10)]],
  sidewin=[(.50,.86),(.20,1.03),(.02,1.10),(-.18,1.125),(-.45,1.12),(-.78,1.07),(-1.12,.965),(-1.02,.935),(-.55,.90),(0,.87)],
  intake=[(-.68,.62),(-.90,.72),(-.93,.66),(-.86,.50),(-.76,.50)],mz=.79),
}
if __name__=='__main__':
    import time
    for k in (sys.argv[1].split(',') if len(sys.argv)>1 else SPECS):
        reset(); std_mats(); t=time.time(); r=build(SPECS[k]); print(k,'built',time.time()-t,len(r[0].data.polygons)); place(*r[1:])
        studio(f'/home/claude/race/shots/{k}_a.png',res=(800,430),spp=24); studio(f'/home/claude/race/shots/{k}_b.png',cam=(-5.2,3.6,2.0),res=(800,430),spp=24)
