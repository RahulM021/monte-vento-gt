# Three more original cars: electric hypercar, desert rally truck, sixties racer
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from car3 import *
VOL=dict(wing='none',mirz=.90,tailsep=[[(0.02,.845),(.88,.825),(.90,.805),(.02,.825)],[(.80,.80),(.90,.80),(.86,.60),(.80,.60)]],scoop=False,rim=1,cab=.34,louvres=0,exh=(),mz=.76,
  K=dict(x=[2.38,2.20,1.90,1.44,1.12,0.90,0.66,0.36,-0.04,-0.46,-0.92,-1.40,-1.84,-2.14,-2.32],
   z0=[.46,.54,.625,.70,.77,.86,.985,1.10,1.165,1.15,1.085,.995,.915,.885,.865],y2=[.44,.47,.50,.515,.525,.52,.505,.48,.455,.435,.41,.39,.38,.38,.39],
   z2=[.455,.532,.615,.69,.755,.835,.945,1.05,1.11,1.095,1.03,.945,.885,.86,.845],y3=[.60,.655,.69,.71,.72,.725,.73,.735,.735,.725,.705,.68,.66,.65,.64],z3=[.45,.53,.62,.70,.725,.73,.74,.755,.775,.80,.825,.84,.845,.84,.83],
   zs=[.45,.56,.715,.83,.80,.745,.725,.73,.76,.81,.87,.905,.89,.865,.84],W=[.88,.945,.985,1.0,.975,.945,.93,.93,.945,.98,1.02,1.03,1.01,.975,.94],
   scoop=[0,0,0,0,.03,.07,.09,.09,.07,.04,.01,0,0,0,0],zb=[.12,.11,.10,.10,.10,.10,.10,.10,.10,.10,.10,.115,.18,.27,.34],
   rn=.14,sn=.46,wrapF=.40,rake=.16,crease=.030,tailrake=.12,wrapR=.14,rt=.16,st=.30),
  sidewin=[(.60,.82),(.34,.985),(.12,1.055),(-.08,1.08),(-.34,1.07),(-.64,1.01),(-.95,.915),(-.70,.88),(-.3,.85),(.25,.825)],
  grille=[(0,.24),(.30,.24),(.36,.21),(.32,.17),(0,.165)],duct=[(.60,.40),(.84,.44),(.87,.26),(.80,.18),(.70,.18)],
  head=[(2.17,.40),(2.12,.62),(2.00,.80),(1.84,.90),(1.88,.80),(2.02,.62),(2.09,.40)],led=[[(2.155,.36),(2.105,.61),(1.985,.785),(1.86,.875),(1.86,.855),(1.97,.765),(2.085,.60),(2.13,.36)]],
  vents=[[(1.62,.16),(1.40,.46),(1.26,.46),(1.42,.16)]],intake=[(-.30,.62),(-.70,.77),(-.92,.79),(-.86,.66),(-.62,.58)],
  door=[(.88,.72),(.82,.46),(.70,.24),(.58,.19),(-.12,.19),(-.24,.27),(-.38,.52),(-.60,.79),(-.2,.80),(.35,.765)])
CLA=dict(ax=1.28,rf=.335,rr=.345,wf=.20,wr=.24,rim=.215,style=0,trk=.775,chrome=True,K=dict(x=[2.30,2.15,1.85,1.35,.95,.60,.30,.0,-.35,-.75,-1.1,-1.45,-1.8,-2.05,-2.18],
 W=[.70,.83,.92,.96,.94,.92,.91,.91,.92,.945,.975,.985,.95,.90,.80],z0=[.56,.66,.765,.835,.865,.89,.965,1.115,1.225,1.215,1.13,1.03,.95,.905,.84],
 y2=[.30,.38,.44,.48,.50,.51,.52,.51,.495,.485,.47,.45,.43,.42,.40],z2=[.55,.65,.745,.812,.842,.865,.915,1.045,1.165,1.155,1.07,.98,.91,.87,.815],
 y3=[.47,.57,.64,.68,.70,.71,.715,.72,.72,.715,.70,.685,.665,.635,.58],z3=[.545,.645,.735,.785,.795,.795,.795,.80,.805,.82,.845,.86,.85,.825,.78],
 zs=[.54,.665,.80,.865,.83,.78,.765,.77,.79,.835,.89,.91,.875,.83,.77],zb=[.26,.21,.17,.15,.15,.15,.15,.15,.15,.15,.15,.16,.20,.26,.33],scoop=[0,0,0,0,.02,.035,.04,.04,.035,.02,0,0,0,0,0],
 rn=.30,rt=.14,sn=.60,st=.36,wrapF=.44,wrapR=.24,rake=.06,tailrake=.06,crease=.004))
TRK=dict(ax=1.36,rf=.41,rr=.41,wf=.29,wr=.29,rim=.225,style=2,trk=.83,K=dict(x=[2.02,1.94,1.76,1.35,1.02,.80,.52,.2,-.2,-.6,-.86,-1.02,-1.5,-1.95,-2.06],
 W=[.88,.92,.945,.955,.945,.94,.935,.935,.935,.94,.945,.95,.955,.945,.92],z0=[.98,1.04,1.075,1.10,1.12,1.15,1.34,1.60,1.70,1.70,1.64,1.19,1.155,1.15,1.12],
 y2=[.55,.58,.60,.61,.62,.63,.62,.60,.59,.59,.59,.62,.64,.64,.64],z2=[.975,1.03,1.06,1.085,1.10,1.12,1.28,1.54,1.64,1.64,1.58,1.165,1.14,1.135,1.11],
 y3=[.70,.73,.75,.76,.77,.775,.775,.775,.775,.775,.775,.775,.78,.775,.76],z3=[.96,1.01,1.04,1.065,1.075,1.08,1.085,1.09,1.095,1.10,1.105,1.11,1.11,1.105,1.08],
 zs=[.93,.98,1.03,1.05,1.04,1.035,1.035,1.045,1.055,1.065,1.075,1.08,1.08,1.07,1.04],zb=[.60,.53,.47,.43,.43,.43,.43,.43,.43,.43,.43,.43,.47,.56,.62],scoop=[0,0,0,0,.01,.015,.02,.02,.02,.01,0,0,0,0,0],
 rn=.08,rt=.05,sn=.14,st=.09,wrapF=.10,wrapR=.05,rake=-.04,tailrake=-.06,crease=.04))
circ=lambda x,z,r,n=28:[(x+r*math.cos(a),z+r*math.sin(a)) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
def volt(c): # light bar across the nose, thin ducktail, closed underbody
    P=[c]
    def add(o):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); add_uv(o); P.append(o)
    add(wing(1.50,.24,-2.16,1.03,'carbon',-10)); [add(plate([(-2.0,.88),(-2.16,.88),(-2.25,1.02),(-2.12,1.03)],'y',.58*s,.014,'paint','py')) for s in (1,-1)]
    for s in (1,-1): add(plate(round_poly([(-1.15,.96),(-1.9,.93),(-2.22,.90),(-2.22,.86),(-1.2,.86)],.02),'y',.50*s,.018,'paint','keel'))
    return join(P,'body')
def classic(s):
    c=Car({**BASE,**s['K']}); common(c,s); P=[]
    ws=[(.46,0),(.445,.24),(.39,.47),(.29,.625),(.18,.655),(-.08,.52),(-.14,.44),(-.155,.23),(-.16,0)]; c.recess(prism(round_poly(sym(ws),.03),'z',.8,1.6,'black'),.008,'glass')
    c.recess(prism(round_poly([(.12,.855),(-.05,.985),(-.22,1.075),(-.46,1.115),(-.62,1.105),(-.66,.87)],.04),'y',.35,.80,'black',True),.008,'glass'); c.recess(prism(round_poly([(-.73,.875),(-.72,1.09),(-.92,1.035),(-1.10,.935),(-1.06,.885)],.03),'y',.35,.80,'black',True),.008,'glass')
    c.recess(prism(round_poly(sym([(-.80,0),(-.82,.40),(-1.34,.37),(-1.42,.30),(-1.44,0)]),.03),'z',.85,1.6,'black'),.008,'glass')
    c.recess(prism([(.40*math.cos(a),.44+.10*math.sin(a)) for a in np.linspace(0,2*math.pi,40,endpoint=False)],'x',1.8,2.7,'black'),.10,'black')
    for y in (-.52,.52): c.recess(prism(circ(y,.36,.055),'x',1.6,2.7,'black'),.05,'black')
    for i in range(3): x0=.86-.10*i; c.recess(prism([(x0,.68),(x0-.05,.44),(x0-.095,.44),(x0-.045,.68)],'y',.7,1.3,'black',True),.03,'black')
    for i in range(2): x0=-.98-.11*i; c.recess(prism([(x0,.76),(x0-.04,.60),(x0-.09,.60),(x0-.05,.76)],'y',.7,1.3,'black',True),.03,'black')
    for y in (.17,.34): c.recess(prism(round_poly([(2.02,y-.06),(2.02,y+.06),(1.93,y+.05),(1.93,y-.05)],.015),'z',.4,1.2,'black',True),.03,'black')
    gap(c,[(.46,.78),(.49,.55),(.45,.28),(.37,.23),(-.52,.23),(-.62,.32),(-.68,.56),(-.70,.84),(-.2,.83),(.18,.82)],'y',.5,1.3); gap(c,sym([(2.06,0),(2.0,.36),(1.4,.52),(.72,.54),(.68,.3),(.66,0)]),'z',.5,1.3,False); gap(c,sym([(-1.62,0),(-1.62,.36),(-2.02,.34),(-2.04,0)]),'z',.7,1.3,False)
    P.append(add_box((2.16,0,.44),(.02,.76,.010),'chrome')); [P.append(add_box((2.16,y,.44),(.012,.008,.17),'chrome')) for y in np.linspace(-.27,.27,7)]
    ring=[(2.20-.10*abs(math.cos(a))**2,.415*math.cos(a),.44+.112*math.sin(a)) for a in np.linspace(0,2*math.pi,40,endpoint=False)]; P.append(sweep(ring,[(-.012,-.010),(.012,-.010),(.012,.010),(-.012,.010)],'chrome',closed=True,upv=(1,0,.001)))
    for sg in (1,-1):
        l=obj_from(*uvsphere(.09,.10,.10,20,12),'hl',['led'],smooth=True); l.location=(1.895,.650*sg,.645); P.append(l); r=revolve([(.098,-.02),(.112,-.02),(.114,.012),(.100,.016)],28,'chrome',name='bez'); r.rotation_euler=(0,0,-math.pi/2-.25*sg); l_=(1.925,.655*sg,.650); r.location=l_; P.append(r)
        for q in disc(-2.13,.52*sg,.70,.062,'tail',.05): q.rotation_euler=(0,0,math.pi/2); P.append(q)
        for q in disc(-2.13,.34*sg,.70,.045,'tyremark',.05): q.rotation_euler=(0,0,math.pi/2); P.append(q)
        for y in (.30,.42):
            e=revolve([(.034,0),(.040,-.004),(.040,.42),(.033,.42),(.033,.02)],20,'chrome',name='ex'); e.rotation_euler=(0,0,-math.pi/2); e.location=(-2.30,y*sg,.31); P.append(e)
    P.append(plate(round_poly([(-1.98,.90),(-2.22,.86),(-2.27,.985),(-2.20,.985)],.01),'y',0,1.10,'paint','duck')); P.append(sweep([(.40,.05,.955),(.26,.16,1.03),(.05,.18,1.105)],[(-.008,-.004),(.008,-.004),(.008,.006),(-.008,.006)],'black'))
    cap=revolve([(.0001,.02),(.045,.018),(.055,.0),(.055,-.02),(.0001,-.02)],20,'chrome',closed=False); cap.rotation_euler=(math.pi/2,0,0); bpy.data.objects.remove(cap,do_unlink=True)
    for sg in (1,-1): m=obj_from(*uvsphere(.05,.06,.045,16,10),'mir',['chrome'],smooth=True); m.location=(1.05,.70*sg,.98); P.append(m); P.append(sweep([(1.06,.70*sg,.80),(1.05,.70*sg,.97)],[(-.007,-.007),(.007,-.007),(.007,.007),(-.007,.007)],'chrome'))
    return finishparts(c,P)
def truck(s):
    c=Car({**BASE,**s['K']}); common(c,s); P=[]; R=s['rf']
    ws=[(.78,0),(.77,.26),(.72,.52),(.64,.68),(.56,.70),(.20,.60),(.10,.52),(.085,.26),(.08,0)]; c.recess(prism(round_poly(sym(ws),.025),'z',1.0,2.0,'black'),.008,'glass')
    c.recess(prism(round_poly([(.52,1.14),(.30,1.36),(.10,1.52),(-.12,1.60),(-.34,1.61),(-.36,1.13)],.03),'y',.35,.85,'black',True),.008,'glass'); c.recess(prism(round_poly([(-.42,1.13),(-.40,1.61),(-.66,1.60),(-.76,1.50),(-.80,1.15)],.03),'y',.35,.85,'black',True),.008,'glass')
    c.recess(prism(round_poly(symx([(0,.98),(.50,.98),(.54,.90),(.50,.80),(0,.80)]),.02),'x',1.6,2.6,'black'),.07,'black'); c.recess(prism(round_poly(symx([(0,.76),(.46,.76),(.42,.66),(0,.66)]),.02),'x',1.6,2.6,'black'),.05,'black')
    c.recess(prism(round_poly([(.58,.985),(.86,.965),(.86,.86),(.58,.86)],.025),'x',1.4,2.6,'black',True),.014,'lampglass')
    for q in ([(.60,.965),(.84,.95),(.84,.935),(.60,.95)],[(.60,.89),(.84,.89),(.84,.875),(.60,.875)]): c.recess(prism(q,'x',1.4,2.6,'black',True),.018,'led')
    c.recess(prism(round_poly([(1.60,.12),(1.54,.42),(1.30,.42),(1.34,.12)],.02),'z',.8,1.5,'black',True),.03,'black'); c.recess(prism(round_poly([(.72,1.06),(.86,1.05),(.86,.80),(.72,.80)],.02),'x',-3,-1.6,'black',True),.012,'tail')
    c.recess(prism(round_poly(sym([(-1.10,0),(-1.10,.60),(-1.92,.62),(-1.92,0)]),.03),'z',.95,1.6,'black'),.22,'black')
    gap(c,[(.72,1.06),(.74,.85),(.70,.52),(.62,.48),(-.60,.48),(-.72,.56),(-.78,.85),(-.80,1.10),(-.2,1.105),(.3,1.09)],'y',.5,1.3); gap(c,sym([(1.88,0),(1.86,.50),(1.3,.62),(.92,.62),(.90,.3),(.89,0)]),'z',.9,1.4,False)
    for ax in (s['ax'],-s['ax']):
        for y in (.95,-.95): A_=np.linspace(-.02*math.pi,1.02*math.pi,28); P.append(sweep([(ax+(R+.10)*math.cos(a),y,R+(R+.10)*math.sin(a)) for a in A_],[(-.045,-.06),(.03,-.035),(.03,.035),(-.045,.06)] if y>0 else [(.045,.06),(-.03,.035),(-.03,-.035),(.045,-.06)],'black',upv=(0,1,0)))
        for y in (.83,-.83): P.append(plate([(ax-.50,.52),(ax-.54,.52),(ax-.57,.16),(ax-.53,.16)],'y',y,.28,'caliper','flap'))
        for y in (.60,-.60): P.append(limb_([(ax,y*.95,.45),(ax-.05,y*.9,.95)],.035,'caliper')); P.append(sweep([(ax+.22,.28*np.sign(y),.44),(ax,.70*np.sign(y),.41)],PR,'rim')); P.append(sweep([(ax-.22,.28*np.sign(y),.44),(ax,.70*np.sign(y),.41)],PR,'rim'))
    P.append(add_box((0,0,.45),(3.1,1.2,.12),'black')); P.append(plate([(2.10,-.42),(2.10,.42),(1.62,.52),(1.62,-.52)],'z',.50,.02,'chrome','skid'))
    bar=smooth_poly([(1.90,-.86,.66),(2.12,-.60,.66),(2.16,0,.66),(2.12,.60,.66),(1.90,.86,.66)],6,False); P.append(sweep(bar,[(-.05,-.05),(.04,-.045),(.05,0),(.04,.045),(-.05,.05)],'black')); P.append(sweep(smooth_poly([(2.10,-.40,.66),(2.20,-.38,.90),(2.18,-.34,1.02),(2.18,.34,1.02),(2.20,.38,.90),(2.10,.40,.66)],6,False),PR,'chrome'))
    P.append(add_box((-2.06,0,.66),(.08,1.72,.12),'black')); 
    for y in (-.45,-.15,.15,.45): P+=disc(.10,y,1.725,.080,'led',.07,'black')
    P.append(add_box((.05,0,1.655),(.06,1.16,.035),'black')); [P.append(add_box((.02,y,1.62),(.10,.04,.10),'black')) for y in (-.5,0,.5)]
    hoop=[(-.98,-.66,1.08),(-1.0,-.66,1.60),(-1.0,-.56,1.72),(-1.0,.56,1.72),(-1.0,.66,1.60),(-.98,.66,1.08)]; P.append(sweep(smooth_poly(hoop,6,False),PR2,'black')); [P.append(sweep([(-1.0,.60*sg,1.68),(-1.86,.62*sg,1.12)],PR2,'black')) for sg in (1,-1)]
    for dx,dz,rot in ((-1.45,1.17,.34),(-1.62,1.33,.34)): w=make_wheel(.39,.26,.225,2,'spare'); w.rotation_euler=(math.pi/2+0,0,0); w.rotation_euler=(math.pi/2,rot*0,0); w.location=(dx,0,dz); P.append(w); break
    P.append(add_box((-1.18,.42,1.10),(.22,.26,.30),'caliper',bevel=.02)); sn=[(.66,.90,1.02),(.62,.965,1.10),(.40,.90,1.55),(.36,.88,1.80)]; P.append(sweep(smooth_poly(sn,6,False),[(a*1.6,b*1.6) for a,b in PR],'black')); P.append(add_box((.40,.88,1.82),(.12,.09,.10),'black',bevel=.02))
    mirrors(P,.60,.98,1.20,(.07,.10,.09),1.10); e=revolve([(.045,0),(.052,-.005),(.052,.3),(.044,.3),(.044,.02)],22,'chrome',name='ex'); e.rotation_euler=(0,0,-math.pi/2); e.location=(-2.12,.60,.52); P.append(e)
    return finishparts(c,P)
PR=[(.022*math.cos(a),.022*math.sin(a)) for a in np.linspace(0,2*math.pi,10,endpoint=False)]; PR2=[(a*1.3,b*1.3) for a,b in PR]
def limb_(p,r,m): return sweep(p,[(r*math.cos(a),r*math.sin(a)) for a in np.linspace(0,2*math.pi,10,endpoint=False)],m,upv=(1,0,0))
NEW={'voltra':None,'marchesa':(CLA,classic),'rhinox':(TRK,truck)}
def make4(k):
    mat('white',(.8,.8,.78),0,.6)
    if k=='voltra': car,wf,wr,cal=build(dict(VOL)); return volt(car),wf,wr,cal
    s,f=NEW[k]; car=f(s); r=bpy.data.objects.get('ref'); r and bpy.data.objects.remove(r,do_unlink=True); return (car,)+wheels(s)
if __name__=='__main__':
    import traceback
    for k in (sys.argv[1].split(',') if len(sys.argv)>1 else NEW):
        try:
            reset(); std_mats(); r=make4(k); print(k,'built',sum(len(p.vertices)-2 for p in r[0].data.polygons),[round(x,2) for x in r[0].dimensions]); place(*r[1:]) if k=='voltra' else place2(NEW[k][0],*r[1:])
            z=.75 if k=='rhinox' else .5; studio(f'/home/claude/race/shots/{k}_a.png',res=(800,430),spp=16,tgt=(0,0,z)); studio(f'/home/claude/race/shots/{k}_b.png',cam=(-5.2,3.6,2.2),res=(800,430),spp=16,tgt=(0,0,z))
        except Exception: traceback.print_exc()
