# Original grand-prix style race bikes with a tucked-in rider. x forward, y left, z up; wheels at +-AX
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from car2 import *
AX=.715; RF,RR=.30,.32
c8=lambda r,n=10,q=1:[(r*math.cos(a),r*q*math.sin(a)) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
def buv(o): # side view fills the texture: left half above, right half below
    me=o.data; [me.uv_layers.remove(l) for l in list(me.uv_layers)]; l=me.uv_layers.new(name='UVMap'); uv=[]
    for p in me.polygons:
        b=0 if p.center.y>=0 else .5
        for li in p.loop_indices: x,y,z=me.vertices[me.loops[li].vertex_index].co; uv+=((x+1.1)/2.2,b+.5*min(max(z,.004),1.196)/1.2)
    l.data.foreach_set('uv',uv)
def limb(pts,rs,m,n=14,name='limb',flat=1.): # tapered tube with round ends through points
    P=np.array(smooth_poly(pts,8,False) if len(pts)>2 else [np.array(pts[0])+(np.array(pts[1])-np.array(pts[0]))*t for t in np.linspace(0,1,9)],float); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; L/=L[-1]; R=np.interp(L,np.linspace(0,1,len(rs)),rs)
    t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; P0=[P[0]-t[0]*R[0]*math.sin(a) for a in (1.3,.9,.45)]; P1=[P[-1]+t[-1]*R[-1]*math.sin(a) for a in (.45,.9,1.3)]
    Q=np.vstack([P0,P,P1]); R=np.r_[[R[0]*math.cos(a) for a in (1.3,.9,.45)],R,[R[-1]*math.cos(a) for a in (.45,.9,1.3)]]; t=np.vstack([[t[0]]*3,t,[t[-1]]*3]); V=[];F_=[]; up=np.array((0,1,.01))
    for p,r,q in zip(Q,R,t):
        s=np.cross(up,q); s/=np.linalg.norm(s); u=np.cross(q,s); V+=[p+s*r*math.cos(a)+u*r*flat*math.sin(a) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
    k=len(Q); F_=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(k-1) for j in range(n)]+[tuple(range(n)),tuple(range(k*n-1,(k-1)*n-1,-1))]
    o=obj_from(V,F_,name,[m],smooth=True); fix_normals(o); auto(o,.9); return o
def ball(c,r,m,n=16):
    r=(r,r,r) if np.isscalar(r) else r; o=obj_from(*uvsphere(*r,n,max(6,n//2)),'ball',[m],smooth=True); o.location=c; return o
def bikewheel(R,W,rim,name,discs):
    w=W/2; P=[]; A=np.linspace(-1,1,15); crown=[(R-w*.62*(1-math.sqrt(1-(.985*a)**2)),w*a) for a in A] # round tyre so it can lean
    prof=[(rim-.004,-w*.72),(rim+.02,-w*.90)]+crown+[(rim+.02,w*.90),(rim-.004,w*.72)]; seg=56
    P.append(revolve(prof,seg,'rubber',name='tyre',sharp=.9)); P.append(revolve([(rim+.016,w*.925),(rim+.019,w*.93),(rim+.024,w*.955),(rim+.026,w*.94)][:3]+[(rim+.02,w*.90)],seg,'tyremark',name='mark'))
    r=rim; P.append(revolve([(r,-w*.72),(r+.006,-w*.76),(r-.012,-w*.72),(r-.026,-w*.3),(r-.026,w*.3),(r-.012,w*.72),(r+.006,w*.76),(r,w*.72)],seg,'rim',name='barrel'))
    V=[];F_=[]
    for i in range(5):
        for sg in (1,-1):
            a0=2*math.pi*i/5; b=len(V)
            for k in range(5):
                t=k/4; rr=.04+(r-.018-.04)*t; a=a0+sg*.20*t; h=.016-.004*t; er=np.array([math.cos(a),0,math.sin(a)]); et=np.array([-math.sin(a),0,math.cos(a)])
                for tt,y in ((-1,-.014),(-1,.014),(1,.014),(1,-.014)): V.append(er*rr+et*h*tt+np.array([0,y,0]))
            for k in range(4):
                for j in range(4): q=b+k*4; F_.append((q+j,q+(j+1)%4,q+4+(j+1)%4,q+4+j))
    s=obj_from(V,F_,'spokes',['rim']); fix_normals(s); auto(s,.5); P.append(s); P.append(revolve([(.0001,-.075),(.022,-.075),(.03,-.05),(.045,-.045),(.045,.045),(.03,.05),(.022,.075),(.0001,.075)],20,'rim',closed=False,name='hub'))
    for y in discs: P.append(revolve([(.085,y-.003),(.16 if len(discs)>1 else .11,y-.003),(.16 if len(discs)>1 else .11,y+.003),(.085,y+.003)],40,'disc',name='disc')); P.append(revolve([(.03,y-.004),(.088,y-.004),(.088,y+.004),(.03,y+.004)],12,'black',name='bell'))
    o=join(P,name); return o
def build_bike(g):
    P=[]; fk=[]; rd=[]
    A=lambda *o:P.extend(o); K=lambda *o:fk.extend(o); D=lambda *o:rd.extend(o)
    nx=g.get('nose',.86); zt=g.get('top',1.08); hw=g.get('wide',1.); bot=g.get('belly',.155)
    # ---- fairing: one shell from the nose to the belly pan, cut open for the wheel, engine vents and screen
    st=[(nx,.035*hw,.865,.80,2.2,0),(nx-.05,.10*hw,.925,.735,2.3,0),(nx-.14,.165*hw,.99,.69,2.6,0),(nx-.27,.215*hw,zt-.03,.655,2.8,0),(.46,.235*hw,zt,.60,2.8,0),(.40,.238*hw,zt-.01,.44,2.9,0),(.35,.238*hw,zt-.05,.26,3.0,0),(.27,.236*hw,.99,bot+.02,3.0,0),(.05,.226*hw,.88,bot,2.8,0),(-.18,.20*hw,.74,bot+.01,2.7,0),(-.33,.155*hw,.58,bot+.035,2.6,0),(-.43,.09*hw,.45,bot+.08,2.3,0)]
    c=Shell(tube(st,nu=84,nv=56,name='fairing'))
    c.recess(prism(round_poly([(.28,.80),(.20,.44),(.03,.40),(-.10,.62),(.02,.76)],.05),'y',.05,.6,'black',True),.055,'black')
    c.recess(prism(round_poly([(-.16,.52),(-.22,.24),(-.32,.26),(-.30,.52)],.03),'y',.05,.6,'black',True),.03,'black')
    for i in range(3): x=.42-.055*i; c.recess(prism([(x,.74),(x-.05,.60),(x-.075,.60),(x-.025,.74)],'y',.05,.6,'black',True),.02,'black')
    sc=g.get('screen',(.70,.40)); c.recess(prism(round_poly(sym([(sc[0],0),(sc[0]-.03,.075),(sc[1]+.02,.155*hw),(sc[1]-.02,.12),(sc[1]-.02,0)]),.03),'z',.93,1.4,'black'),.006,'glass')
    c.recess(prism(round_poly(symx([(0,.775),(.085,.79),(.085,.845),(0,.85)] if not g.get('twin') else [(.03,.775),(.12,.79),(.11,.845),(.03,.845)]),.012),'x',.70,1.2,'black') if not g.get('twin') else prism(round_poly([(.03,.78),(.12,.80),(.105,.85),(.03,.845)],.012),'x',.70,1.2,'black',True),.05,'black')
    gap(c,[(.42,.86),(.10,.83),(-.10,.72),(-.22,.60)],'y',.06,.6,True,False)
    b=c.finish(); A(b)
    # ---- tank, seat, tail
    A(tube([(.34,.10,.99,.80,2.6,0),(.24,.16,1.035,.78,2.7,0),(.05,.175,1.045,.76,2.7,0),(-.14,.145,.985,.74,2.6,0),(-.27,.095,.88,.72,2.5,0),(-.33,.07,.84,.72,2.4,0)],nu=30,nv=32,name='tank')); A(plate([(.24,1.036),(.02,1.047),(-.06,1.035),(-.06,1.02),(.24,1.02)],'y',0,.12,'black','pad'))
    tu=g.get('tail',1.0); A(tube([(-.24,.085,.82,.70,2.4,0),(-.40,.135,.83,.72,3.0,0),(-.55,.145,.865,.75,3.0,0),(-.68,.135,.955*tu,.80,2.8,0),(-.82,.105,1.00*tu,.88,2.6,0),(-.95,.065,1.015*tu,.94*tu,2.3,0),(-1.02,.03,1.01*tu,.975*tu,2.2,0)],nu=36,nv=32,name='tail')); A(plate(round_poly([(-.30,.845),(-.62,.885),(-.62,.86),(-.30,.825)],.008,2),'y',0,.22,'black','seat')); A(add_box((-1.0,0,.965*tu),(.03,.05,.022),'tail',bevel=.004))
    # ---- frame, swingarm, engine, pipes
    bar=[(-.018,-.045),(.018,-.045),(.018,.045),(-.018,.045)]
    for s in (1,-1):
        A(sweep(smooth_poly([(.42,.07*s,.86),(.18,.175*s,.80),(-.12,.175*s,.66),(-.26,.13*s,.46)],6,False),bar,'chrome')); A(sweep(smooth_poly([(-.22,.095*s,.44),(-.42,.125*s,.47),(-.60,.13*s,.40),(-.745,.13*s,RR)],6,False),[(-.014,-.05),(.014,-.05),(.014,.045),(-.014,.045)],'chrome' if g.get('bright') else 'carbon'))
        A(add_box((-.72,.142*s,RR),(.11,.02,.06),'rim')); A(limb([(-.20,.20*s,.42),(-.20,.29*s,.42)],[.012,.012],'chrome',8)); A(add_box((-.19,.17*s,.41),(.09,.02,.07),'rim'))
        A(sweep([(-.40,.09*s,.74),(-.62,.08*s,.80)],bar[:2]+[(.012,.02),(-.012,.02)],'black'))
    A(add_box((.02,0,.47),(.46,.30,.40),'black',bevel=.03))
    for s in (1,-1):
        e=revolve([(.0001,.03),(.05,.03),(.062,.022),(.075,.02),(.085,.0),(.085,-.03),(.0001,-.03)],26,'rim',closed=False,name='cover'); e.location=(.06+.03*s,.182*s,.50); e.rotation_euler=(0,0,0 if s>0 else math.pi); A(e); A(ball((-.02,.185*s,.62),(.07,.03,.04),'rim',12))
    A(limb([(-.24,0,.40),(-.24,0,.66)],[.035,.035],'chrome',12))
    A(sweep([(-.10,-.15,.35),(-.40,-.125,.36),(-.72,-.115,.325)],[(-.006,-.03),(.006,-.03),(.006,.035),(-.006,.035)],'black')) # chain
    def pipe(pts,r,mouth): 
        A(limb(pts,[r*.8,r,r],'rim',14)); p=np.array(pts[-1]); d=p-np.array(pts[-2]); d/=np.linalg.norm(d); e=revolve([(mouth,-.05),(mouth,.03),(mouth-.004,.034),(mouth-.008,.03),(mouth-.008,-.05)],22,'chrome',name='tip'); k=revolve([(.0001,-.02),(mouth-.006,-.02)],16,'black',closed=False,name='hole'); ry=math.atan2(-d[1],math.hypot(d[0],d[2])*0+1)
        for o in (e,k): o.rotation_mode='QUATERNION'; o.rotation_quaternion=Vector((0,1,0)).rotation_difference(Vector(d)); o.location=tuple(p+d*.03); A(o)
    if g['pipes']=='low': pipe([(-.10,-.10,.24),(-.32,-.17,.26),(-.52,-.185,.33)],.042,.045)
    if g['pipes']=='high': pipe([(-.30,-.06,.72),(-.55,-.06,.80),(-.94,-.05,.90)],.034,.036); pipe([(-.10,-.10,.24),(-.34,-.17,.27),(-.50,-.18,.31)],.038,.042)
    if g['pipes']=='twin': [pipe([(-.26,.12*s,.56),(-.55,.165*s,.68),(-.86,.165*s,.80)],.036,.038) for s in (1,-1)]
    # ---- wings
    def aero(x,z,span,ch,y0,drop,m='carbon',ang=-10):
        for s in (1,-1):
            q=[(x,y0*s,z),(x-ch,y0*s,z+.03),(x-ch-.02,(y0+span)*s,z+.03-drop),(x-.03,(y0+span)*s,z-drop)]; V=q+[(a,b_,h-.010) for a,b_,h in q]; o=obj_from(V,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'aw',[m]); fix_normals(o); A(o)
    if g['wings']>=1: aero(nx-.10,.90,.15,.12,.10,.05); 
    if g['wings']>=2:
        aero(nx-.12,.80,.15,.11,.10,-.02); [A(plate(round_poly([(nx-.11,.93),(nx-.26,.955),(nx-.27,.79),(nx-.13,.775)],.02),'y',(.252)*s,.010,'paint','awe')) for s in (1,-1)]
        for s in (1,-1): A(plate(round_poly([(.30,.40),(.08,.38),(.02,.25),(.24,.23)],.03),'y',.250*s,.010,'carbon','side')); A(add_box((.16,.245*s,.33),(.05,.04,.008),'carbon'))
        A(wing(.25,.10,-.99,1.075*tu,'carbon',-8)); [A(plate([(-.92,.98*tu),(-1.0,.98*tu),(-1.03,1.08*tu),(-.95,1.08*tu)],'y',.075*s,.008,'carbon','tw')) for s in (1,-1)]
    # ---- fork, bars, front mudguard (turns with the wheel)
    for s in (1,-1):
        K(limb([(.545,.105*s,.90),(.655,.105*s,.50)],[.027,.027],'tyremark' if g.get('gold') else 'chrome',12)); K(limb([(.645,.105*s,.56),(.72,.105*s,.29)],[.032,.030],'black',12)); K(add_box((.70,.105*s,.31),(.07,.035,.10),'rim')); K(add_box((.60,.092*s,.36),(.06,.045,.10),'caliper',rot=(0,.5,0),bevel=.01))
        K(limb([(.535,.10*s,.925),(.44,.30*s,.90)],[.015,.015],'black',8)); K(limb([(.475,.215*s,.908),(.43,.325*s,.897)],[.021,.021],'rubber',10)); K(limb([(.53,.19*s,.90),(.50,.315*s,.885)],[.006,.005],'chrome',6))
    K(add_box((.55,0,.90),(.06,.24,.025),'rim')); K(sweep([(AX+(RF+.022)*math.cos(a),0,RF+(RF+.022)*math.sin(a)) for a in np.linspace(.85,2.75,18)],[(-.075,-.055),(-.045,-.012),(0,.004),(.045,-.012),(.075,-.055),(.068,-.055),(.04,-.018),(0,-.003),(-.04,-.018),(-.068,-.055)],'paint',upv=(0,1,0)))
    # ---- rider
    D(tube([(-.645,.03,.96,.92,2.1,0),(-.60,.11,1.02,.88,2.3,0),(-.50,.165,1.10,.865,2.5,0),(-.34,.175,1.185,.90,2.5,0),(-.14,.18,1.265,.99,2.5,0),(.04,.205,1.325,1.075,2.4,0),(.13,.17,1.315,1.12,2.3,0),(.19,.085,1.285,1.15,2.2,0)],m='suita',nu=34,nv=28,name='torso'))
    D(tube([(-.30,.03,1.22,1.12,2.2,0),(-.18,.075,1.335,1.15,2.3,0),(-.03,.085,1.40,1.18,2.3,0),(.07,.06,1.385,1.2,2.2,0),(.10,.03,1.35,1.2,2.2,0)],m='suitb',nu=20,nv=18,name='hump'))
    for s in (1,-1):
        D(limb([(.05,.185*s,1.235),(.14,.31*s,1.09),(.235,.375*s,.985)],[.078,.062,.052],'suita')); D(limb([(.235,.375*s,.985),(.34,.345*s,.955),(.435,.29*s,.925)],[.054,.046,.036],'suitb')); D(ball((.452,.272*s,.915),(.055,.05,.042),'black',12)); D(ball((.05,.19*s,1.25),(.09,.075,.075),'suitb',14))
        D(limb([(-.45,.10*s,.96),(-.20,.24*s,.885),(.03,.315*s,.79)],[.105,.092,.070],'suita')); D(limb([(.03,.315*s,.79),(-.12,.275*s,.62),(-.27,.225*s,.475)],[.066,.064,.044],'suitb')); D(ball((.055,.335*s,.785),(.055,.045,.075),'black',12)); D(limb([(-.265,.225*s,.50),(-.30,.225*s,.40)],[.052,.046],'black')); D(limb([(-.30,.225*s,.395),(-.13,.235*s,.385)],[.042,.034],'black'))
    h=obj_from(*uvsphere(.150,.122,.140,28,18),'helmet',['suitb','lampglass','suita'],smooth=True)
    for p in h.data.polygons: q=p.center; p.material_index=1 if (q.x>.045 and -.035<q.z<.048) else 2 if abs(q.y)<.035 and q.z>0 else 0
    for v in h.data.vertices:
        if v.co.x>.05 and v.co.z<-.03: v.co.x+=.028
        if v.co.x<-.08 and v.co.z>.0: v.co.x-=.03
    h.location=(.265,0,1.335); h.rotation_euler=(0,.22,0); D(h); D(limb([(.14,0,1.25),(.22,0,1.29)],[.075,.07],'black'))
    out=[]
    for nm,L in (('body',P),('fork',fk),('rider',rd)):
        for o in L:
            bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
        o=join(L,nm); buv(o); out.append(o)
    return out+[bikewheel(RF,.125,.215,'wheelF',(.075,-.075)),bikewheel(RR,.19,.215,'wheelR',(.10,))]
BIKES={'tempesta':dict(nose=.88,top=1.085,wings=2,pipes='high',gold=1,tail=1.01,twin=1,screen=(.68,.42)),
 'kaze':dict(nose=.84,top=1.07,wide=1.05,wings=1,pipes='low',bright=1,tail=1.0,screen=(.66,.40),belly=.17),
 'mistral':dict(nose=.80,top=1.10,wide=1.10,wings=0,pipes='twin',bright=1,tail=.985,screen=(.68,.36),belly=.16,gold=1)}
def bmats():
    ('paint' in MATS and bpy.data.materials.get('paint')) or std_mats(); mat('white',(.8,.8,.78),0,.6); mat('suita',(.55,.03,.02),0,.5); mat('suitb',(.85,.85,.83),0,.5); r=None
def make_bike(k): bmats(); r=build_bike(BIKES[k]); q=bpy.data.objects.get('ref'); q and bpy.data.objects.remove(q,do_unlink=True); return r
if __name__=='__main__':
    import traceback
    for k in (sys.argv[1].split(',') if len(sys.argv)>1 else BIKES):
        try:
            reset(); MATS.clear(); r=make_bike(k); print(k,[(o.name,sum(len(p.vertices)-2 for p in o.data.polygons)) for o in r]); r[3].location=(AX,0,RF); r[4].location=(-AX,0,RR)
            studio(f'/home/claude/race/shots/{k}_a.png',res=(900,620),spp=20,cam=(2.3,2.6,1.35),tgt=(0,0,.68),lens=58); studio(f'/home/claude/race/shots/{k}_b.png',res=(900,620),spp=20,cam=(-2.4,-2.4,1.5),tgt=(0,0,.68),lens=58)
        except Exception: traceback.print_exc()
