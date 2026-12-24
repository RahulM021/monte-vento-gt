import sys; sys.path.insert(0,'/home/claude/race/blender'); import car as C1
from car import *
def F(k,*v): return {k:list(v)}
LMH=dict(ax=1.42,rf=.35,rr=.355,wf=.32,wr=.34,rim=.255,style=1,trk=.835,K=dict(x=[2.42,2.25,1.92,1.42,1.05,.8,.5,.2,-.2,-.6,-1.0,-1.42,-1.8,-2.15,-2.42],
 W=[.92,.975,1.0,1.0,.97,.93,.90,.90,.92,.96,1.0,1.01,1.0,.985,.97],z0=[.34,.42,.48,.54,.62,.74,.88,1.0,1.05,1.035,.965,.86,.76,.68,.62],
 y2=[.20,.24,.27,.29,.33,.37,.385,.375,.355,.335,.305,.265,.225,.20,.20],z2=[.335,.415,.475,.53,.605,.70,.82,.93,.98,.96,.885,.785,.70,.64,.60],
 y3=[.34,.40,.43,.45,.49,.53,.55,.55,.54,.53,.51,.49,.47,.46,.46],z3=[.33,.39,.43,.46,.50,.54,.56,.57,.58,.59,.60,.61,.60,.58,.56],
 zs=[.38,.56,.735,.82,.74,.63,.58,.575,.595,.67,.80,.87,.85,.79,.73],zb=[.10,.095,.09,.09,.09,.09,.09,.09,.09,.09,.09,.11,.17,.25,.32],scoop=[0,0,0,0,.03,.08,.11,.11,.09,.05,.01,0,0,0,0],
 rn=.18,rt=.06,sn=.5,st=.12,wrapF=.34,wrapR=.04,rake=.06,tailrake=.0,crease=.02))
MUS=dict(ax=1.40,rf=.348,rr=.355,wf=.26,wr=.31,rim=.205,style=2,trk=.80,chrome=True,K=dict(x=[2.42,2.36,2.1,1.5,1.1,.75,.45,.1,-.3,-.7,-1.1,-1.5,-1.9,-2.25,-2.40],
 W=[.91,.935,.955,.965,.955,.95,.945,.94,.945,.955,.975,.98,.965,.94,.92],z0=[.82,.86,.905,.94,.955,.97,1.0,1.12,1.30,1.335,1.30,1.18,1.06,1.0,.965],
 y2=[.45,.5,.52,.54,.56,.57,.58,.575,.56,.55,.55,.55,.55,.55,.55],z2=[.815,.855,.90,.93,.945,.955,.97,1.06,1.235,1.28,1.24,1.125,1.03,.985,.955],
 y3=[.62,.66,.70,.72,.74,.75,.76,.765,.765,.76,.75,.74,.73,.72,.72],z3=[.81,.845,.89,.915,.925,.93,.935,.94,.945,.95,.955,.965,.96,.945,.93],
 zs=[.80,.835,.88,.905,.905,.905,.905,.905,.915,.935,.965,.97,.955,.935,.915],zb=[.26,.22,.18,.16,.16,.16,.16,.16,.16,.16,.16,.17,.21,.27,.31],scoop=[0,0,0,0,.01,.015,.02,.02,.02,.01,0,0,0,0,0],
 rn=.07,rt=.05,sn=.10,st=.09,wrapF=.07,wrapR=.05,rake=-.03,tailrake=-.10,crease=.045))
HAT=dict(ax=1.24,rf=.325,rr=.325,wf=.25,wr=.25,rim=.225,style=1,trk=.80,K=dict(x=[1.98,1.9,1.7,1.25,.95,.75,.5,.2,-.2,-.6,-1.0,-1.3,-1.6,-1.82,-1.92],
 W=[.85,.905,.945,.965,.93,.91,.90,.90,.90,.92,.955,.97,.95,.92,.89],z0=[.74,.82,.90,.96,.99,1.03,1.15,1.32,1.42,1.435,1.42,1.39,1.33,1.17,1.03],
 y2=[.42,.48,.5,.52,.54,.56,.57,.57,.565,.56,.555,.55,.54,.56,.58],z2=[.735,.815,.89,.945,.975,1.0,1.09,1.255,1.36,1.375,1.36,1.33,1.27,1.12,1.0],
 y3=[.58,.63,.66,.68,.70,.72,.73,.735,.735,.73,.725,.72,.71,.70,.70],z3=[.73,.80,.86,.90,.92,.925,.93,.94,.95,.96,.97,.98,.98,.97,.94],
 zs=[.70,.77,.85,.90,.89,.88,.88,.89,.90,.92,.95,.96,.95,.93,.91],zb=[.22,.20,.18,.17,.17,.17,.17,.17,.17,.17,.17,.18,.21,.25,.28],scoop=[0,0,0,0,.01,.02,.03,.03,.03,.02,0,0,0,0,0],
 rn=.10,rt=.06,sn=.24,st=.12,wrapF=.20,wrapR=.07,rake=.04,tailrake=-.32,crease=.035))
def sym(p): return p+[(a,-b) for a,b in p[-1::-1] if b>1e-6]
def symx(p): return p+[(-a,b) for a,b in p[-1::-1] if a>1e-6]
def disc(x,y,z,r,m,th=.03,ring='chrome'):
    o=revolve([(.0001,0),(r*.86,0),(r*.86,-.004)],28,m,closed=False,name='lamp'); q=revolve([(r*.84,.004),(r*.9,.02),(r,.016),(r*1.02,-th),(r*.84,-th)],28,ring,name='ring'); out=[]
    for a in (o,q): a.rotation_euler=(0,0,-math.pi/2); a.location=(x,y,z); out.append(a)
    return out
def common(c,s,lo=.56):
    for ax,r in ((s['ax'],s['rf']+.05),(-s['ax'],s['rr']+.05)):
        poly=[(ax+r*math.cos(a),r*.985*math.sin(a)+s['rf']) for a in np.linspace(0,2*math.pi,72,endpoint=False)]; boolean(c.body,prism(poly,'y',lo,1.4,'black',mirror=True))
def gap(c,p,ax,lo,hi,mir=True,closed=True,r=.05): c.recess(ringprism(round_poly(p,r,4) if closed else p,ax,lo,hi,.0065,mir,closed),.012,'black')
def finishparts(c,P,name='body'):
    body=c.finish(); 
    for o in P:
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); add_uv(o)
    return join([body]+P,name)
def wheels(s):
    wf=make_wheel(s['rf'],s['wf'],s['rim'],s['style'],'wheelF'); wr=make_wheel(s['rr'],s['wr'],s['rim'],s['style'],'wheelR'); cal=make_caliper(s['rim'],s['wf'])
    if s.get('chrome'):
        for w in (wf,wr):
            for i,m in enumerate(w.data.materials):
                if m.name=='rim': w.data.materials[i]=MATS['chrome']
                if m.name=='tyremark': w.data.materials[i]=MATS['white']
    return wf,wr,cal
def mirrors(P,mx,y,z,a=(.10,.105,.062),zb=None):
    for s in (1,-1):
        m=obj_from(*uvsphere(*a,20,12),'mirror',['paint'],smooth=True)
        for v in m.data.vertices:
            if v.co.x<-.03: v.co.x=-.03
        m.data.update(); m.location=(mx,y*s,z); auto(m,.7); P.append(m); w,h=a[1]*.8,a[2]*.75
        P.append(obj_from([(mx-.033,(y-w)*s,z-h),(mx-.033,(y+w)*s,z-h),(mx-.033,(y+w)*s,z+h),(mx-.033,(y-w)*s,z+h)],[(0,1,2,3) if s<0 else (3,2,1,0)],'mg',['chrome']))
        P.append(sweep([(mx+.03,(y-.2)*s,zb or z-.1),(mx+.01,(y-.03)*s,z-.02)],[(-.018,-.007),(.018,-.007),(.018,.007),(-.018,.007)],'carbon'))
def lmh(s):
    c=Car({**BASE,**s['K']}); common(c,s,.665); P=[]
    ws=[(.86,0),(.84,.16),(.76,.30),(.62,.385),(.30,.345),(.20,.30),(.17,.15),(.165,0)]; c.recess(prism(round_poly(sym(ws),.02),'z',.5,1.4,'black'),.008,'glass')
    c.recess(prism(round_poly([(.52,.685),(.28,.86),(.05,.925),(-.25,.935),(-.52,.90),(-.62,.80),(-.40,.70),(0,.665)],.03),'y',.2,.62,'black',True),.008,'glass')
    c.recess(prism(round_poly(symx([(0,.28),(.34,.275),(.40,.22),(.36,.15),(0,.145)]),.02),'x',1.9,2.9,'black'),.06,'black')
    c.recess(prism(round_poly([(.50,.36),(.80,.42),(.84,.24),(.52,.18)],.02),'x',1.9,2.9,'black',True),.06,'black')
    c.recess(prism(round_poly([(2.22,.60),(2.20,.86),(1.86,.93),(1.80,.88),(1.98,.70)],.02),'z',.35,1.1,'black',True),.012,'lampglass')
    for d in (0,.075,.15): c.recess(prism([(2.17-d,.66+d*.6),(2.15-d,.86+d*.2),(2.115-d,.865+d*.2),(2.135-d,.66+d*.6)],'z',.35,1.1,'black',True),.016,'led')
    for i in range(5): x0=1.62-.075*i; c.recess(prism([(x0,.66),(x0-.03,.93),(x0-.062,.93),(x0-.032,.66)],'z',.5,1.2,'black',True),.03,'black')
    for i in range(5): x0=-1.18-.075*i; c.recess(prism([(x0,.66),(x0-.03,.93),(x0-.062,.93),(x0-.032,.66)],'z',.5,1.2,'black',True),.03,'black')
    c.recess(prism(round_poly([(-.15,.30),(-.55,.56),(-.85,.60),(-.90,.42),(-.60,.24)],.03),'y',.6,1.3,'black',True),.07,'black')
    c.recess(prism([(.62,.70),(.92,.74),(.92,.40),(.86,.40),(.86,.67),(.62,.645)],'x',-3,-1.9,'black',True),.012,'tail')
    c.recess(prism(round_poly(symx([(0,.56),(.56,.60),(.80,.58),(.80,.38),(0,.38)]),.03),'x',-3,-1.95,'black'),.06,'black')
    gap(c,[(.70,.60),(.52,.30),(.20,.18),(-.10,.18),(-.30,.34),(-.42,.60),(-.40,.66),(0,.62),(.45,.63)],'y',.3,1.3); gap(c,sym([(2.10,0),(2.05,.34),(1.4,.46),(.98,.36),(.98,0)]),'z',.3,1.0,False)
    P.append(plate([(2.52-.34*abs(y)**2.4,y) for y in np.linspace(-.95,.95,33)]+[(1.75,.95),(1.75,-.95)],'z',.085,.018,'carbon','split')); P.append(plate([(.95,.93),(-.95,.93),(-.95,1.02),(.95,.99)],'z',.09,.02,'carbon','skirt',True))
    P.append(plate(round_poly([(-.35,1.0),(-.75,1.10),(-1.6,1.09),(-2.28,1.10),(-2.33,.70),(-1.4,.80)],.04),'y',0,.018,'paint','fin'))
    P.append(wing(1.86,.34,-2.26,1.03,'carbon',-8)); P.append(wing(1.86,.13,-2.50,1.10,'carbon',-24)); P.append(plate(round_poly([(-1.75,.70),(-2.0,1.12),(-2.62,1.15),(-2.62,.60),(-2.3,.50)],.05),'y',.955,.014,'paint','ep',True))
    for y in (-.66,-.4,-.14,.14,.4,.66): P.append(plate([(-1.75,.12),(-2.5,.12),(-2.52,.26),(-2.40,.42),(-2.0,.34)],'y',y,.012,'carbon','df'))
    V=[(-.05,-.10,1.03),(-.05,.10,1.03),(-.05,.075,1.13),(-.05,-.075,1.13),(-.75,-.05,1.02),(-.75,.05,1.02),(-.7,.035,1.05),(-.7,-.035,1.05)]; o=obj_from(V,[(0,3,2,1),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(0,1,5,4)],'sc',['paint','black'],[1,0,0,0,0,0]); auto(o,.5); P.append(o)
    mirrors(P,.62,.80,.86,(.10,.10,.055),.70)
    for y in (-.30,.30):
        e=revolve([(.045,0),(.052,-.005),(.052,.18),(.044,.18),(.044,.02)],24,'chrome',name='ex'); e.rotation_euler=(0,0,-math.pi/2); e.location=(-2.46,y,.48); P.append(e)
    P.append(add_box((-2.47,0,.45),(.03,.12,.05),'tail')); return finishparts(c,P)
def muscle(s):
    c=Car({**BASE,**s['K']}); common(c,s); P=[]
    ws=[(.52,0),(.51,.25),(.46,.50),(.36,.665),(.24,.70),(-.13,.56),(-.21,.48),(-.225,.25),(-.23,0)]; c.recess(prism(round_poly(sym(ws),.025),'z',.8,1.6,'black'),.008,'glass')
    c.recess(prism(round_poly([(.14,.985),(-.10,1.12),(-.26,1.205),(-.58,1.235),(-.95,1.205),(-1.22,1.10),(-1.34,1.01),(-1.1,.99)],.03),'y',.35,.79,'black',True),.008,'glass')
    c.recess(prism(round_poly(sym([(-1.06,0),(-1.08,.40),(-1.12,.46),(-1.55,.44),(-1.66,.38),(-1.68,0)]),.03),'z',.95,1.6,'black'),.008,'glass')
    c.recess(prism(round_poly(symx([(0,.76),(.80,.755),(.85,.70),(.82,.56),(0,.555)]),.025),'x',2.0,2.9,'black'),.085,'black')
    c.recess(prism(symx([(0,.80),(.10,.80),(.10,.70),(.78,.70),(.78,.80),(.84,.80),(.84,.64),(0,.64)]) if False else round_poly([(.16,.80),(.78,.795),(.77,.665),(.16,.665)],.012),'x',-3,-2.0,'black',True),.03,'black')
    for a in (.21,.42,.63): c.recess(prism(round_poly([(a,.785),(a+.145,.785),(a+.145,.682),(a,.682)],.01,2),'x',-3,-2.0,'black',True),.035,'tail')
    gap(c,[(.50,.88),(.52,.60),(.48,.28),(.40,.22),(-.72,.22),(-.80,.30),(-.82,.60),(-.80,.93),(-.3,.925),(.2,.92)],'y',.5,1.3); gap(c,sym([(2.26,0),(2.24,.60),(1.6,.70),(.70,.66),(.66,.3),(.64,0)]),'z',.7,1.3,False); gap(c,sym([(-1.80,0),(-1.80,.58),(-2.26,.62),(-2.27,0)]),'z',.7,1.3,False)
    for i in range(3): x0=1.0-.09*i; c.recess(prism([(x0,.70),(x0-.03,.52),(x0-.055,.52),(x0-.025,.70)],'y',.7,1.3,'black',True),.02,'black')
    P.append(add_box((2.30,0,.655),(.02,1.56,.015),'chrome')); 
    for z in (.60,.71): P.append(add_box((2.29,0,z),(.015,.62,.008),'chrome'))
    for y in (.69,.50,-.50,-.69): P+=disc(2.37,y,.657,.082,'led')
    bar=lambda x,b,z,y1: smooth_poly([(x-b*.9,-y1,z),(x-b*.22,-y1*.93,z),(x,-y1*.7,z),(x,y1*.7,z),(x-b*.22,y1*.93,z),(x-b*.9,y1,z)],5,False)
    P.append(sweep(bar(2.52,.30,.44,.95),[(-.03,-.055),(.02,-.05),(.035,0),(.02,.05),(-.03,.055)],'chrome')); P.append(sweep(bar(-2.52,-.30,.50,.94),[(.03,-.055),(-.02,-.05),(-.035,0),(-.02,.05),(.03,.055)],'chrome'))
    P.append(add_box((2.40,0,.30),(.06,1.5,.07),'black')); V=[(1.52,-.20,.93),(1.52,.20,.93),(1.50,.18,1.03),(1.50,-.18,1.03),(.86,-.22,.955),(.86,.22,.955),(.90,.17,.985),(.90,-.17,.985)]; o=obj_from(V,[(0,3,2,1),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(0,1,5,4)],'sc',['paint','black'],[1,0,0,0,0,0]); auto(o,.4); P.append(o)
    P.append(plate(round_poly([(-2.10,.965),(-2.44,.955),(-2.50,1.07),(-2.44,1.075)],.01),'y',0,1.62,'paint','duck'))
    mirrors(P,.36,.99,1.02,(.07,.08,.05),.93)
    for y in (-.62,-.50,.50,.62):
        e=revolve([(.034,0),(.040,-.004),(.040,.3),(.033,.3),(.033,.02)],20,'chrome',name='ex'); e.rotation_euler=(0,0,-math.pi/2); e.location=(-2.50,y,.31); P.append(e)
    for y in (.985,-.985):
        e=revolve([(.036,-.45),(.036,.45),(.028,.45),(.028,-.45)],16,'chrome',name='sp'); e.rotation_euler=(0,0,-math.pi/2); e.location=(-.10,y*.99,.19); P.append(e)
    P.append(sweep([(.50,.05,1.0),(.36,.16,1.075),(.12,.18,1.15)],[(-.008,-.004),(.008,-.004),(.008,.006),(-.008,.006)],'black')); return finishparts(c,P)
def flare(ax,R,y,m='paint'):
    A=np.linspace(-.12*math.pi+math.pi*.02,1.10*math.pi,30); return sweep([(ax+R*math.cos(a),y,.325+R*math.sin(a)) for a in A],[(-.035,-.05),(.03,-.03),(.03,.03),(-.035,.05)] if y>0 else [(.035,.05),(-.03,.03),(-.03,-.03),(.035,-.05)],m,upv=(0,1,0))
def hatch(s):
    c=Car({**BASE,**s['K']}); common(c,s); P=[]
    ws=[(.60,0),(.59,.25),(.54,.48),(.44,.64),(.36,.68),(-.02,.56),(-.10,.48),(-.115,.25),(-.12,0)]; c.recess(prism(round_poly(sym(ws),.025),'z',.8,1.7,'black'),.008,'glass')
    c.recess(prism(round_poly([(.30,.985),(.10,1.14),(-.08,1.26),(-.40,1.315),(-.58,1.32),(-.60,.99)],.03),'y',.35,.80,'black',True),.008,'glass'); c.recess(prism(round_poly([(-.68,.995),(-.67,1.32),(-1.0,1.315),(-1.38,1.265),(-1.50,1.02)],.03),'y',.35,.80,'black',True),.008,'glass')
    c.recess(prism(round_poly(symx([(0,1.33),(.42,1.32),(.52,1.10),(0,1.08)]),.03),'x',-3,-1.35,'black'),.008,'glass')
    c.recess(prism(round_poly(symx([(0,.70),(.36,.70),(.36,.62),(0,.62)]),.015),'x',1.5,2.6,'black'),.05,'black'); c.recess(prism(round_poly(symx([(0,.52),(.50,.52),(.62,.42),(.56,.27),(0,.27)]),.03),'x',1.5,2.6,'black'),.07,'black')
    c.recess(prism(round_poly([(.42,.735),(.80,.755),(.83,.64),(.44,.60)],.03),'x',1.5,2.6,'black',True),.014,'lampglass')
    for q in ([(.47,.715),(.78,.732),(.785,.715),(.47,.698)],[(.47,.665),(.79,.675),(.79,.655),(.47,.638)]): c.recess(prism(q,'x',1.5,2.6,'black',True),.018,'led')
    c.recess(prism(round_poly([(1.36,.12),(1.30,.36),(1.12,.36),(1.16,.12)],.015),'z',.6,1.3,'black',True),.03,'black')
    c.recess(prism(round_poly([(.66,.95),(.80,.94),(.85,.70),(.70,.70)],.025),'x',-3,-1.4,'black',True),.012,'tail'); c.recess(prism(round_poly(symx([(0,.62),(.40,.62),(.40,.50),(0,.50)]),.02),'x',-3,-1.4,'black'),.02,'black'); c.recess(prism(round_poly(symx([(0,.40),(.70,.42),(.66,.28),(0,.27)]),.02),'x',-3,-1.4,'black'),.05,'black')
    gap(c,[(.50,.88),(.54,.60),(.52,.28),(.44,.22),(-.50,.22),(-.60,.30),(-.63,.60),(-.63,.93),(-.2,.92),(.2,.91)],'y',.5,1.3); gap(c,sym([(1.80,0),(1.76,.46),(1.2,.62),(.72,.60),(.70,.3),(.69,0)]),'z',.7,1.3,False)
    for ax in (s['ax'],-s['ax']):
        for y in (.955,-.955): P.append(flare(ax,.40,y))
        for y in (.86,-.86): P.append(plate([(ax-.42,.42),(ax-.46,.42),(ax-.50,.07),(ax-.46,.07)],'y',y,.24,'caliper','flap'))
    P.append(plate([(2.03-.20*abs(y)**2.4,y) for y in np.linspace(-.86,.86,25)]+[(1.6,.86),(1.6,-.86)],'z',.19,.03,'black','sp')); P.append(plate([(.80,.90),(-.80,.90),(-.80,.97),(.80,.97)],'z',.19,.05,'black','sk',True))
    P.append(wing(1.36,.30,-1.80,1.56,'carbon',-10)); P.append(plate(round_poly([(-1.60,1.60),(-2.02,1.64),(-2.04,1.36),(-1.72,1.36)],.03),'y',.69,.014,'paint','ep',True)); 
    for y in (-.36,.36): P.append(plate([(-1.42,1.37),(-1.74,1.30),(-1.92,1.54),(-1.74,1.56)],'y',y,.016,'carbon','py'))
    P.append(add_box((1.93,0,.86),(.06,1.02,.05),'black')); 
    for y in (-.40,-.135,.135,.40): P+=disc(2.0,y,.885,.105,'led',.09,'black')
    V=[(-.10,-.16,1.40),(-.10,.16,1.40),(-.08,.13,1.52),(-.08,-.13,1.52),(-.62,-.14,1.42),(-.62,.14,1.42),(-.6,.10,1.46),(-.6,-.10,1.46)]; o=obj_from(V,[(0,3,2,1),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7),(0,1,5,4)],'sc',['paint','black'],[1,0,0,0,0,0]); auto(o,.4); P.append(o)
    mirrors(P,.46,.98,1.02,(.08,.09,.065),.95); e=revolve([(.045,0),(.052,-.005),(.052,.18),(.044,.18),(.044,.02)],24,'chrome',name='ex'); e.rotation_euler=(0,0,-math.pi/2); e.location=(-2.0,.45,.30); P.append(e)
    P.append(sweep([(-1.2,0,1.39),(-1.32,0,1.75)],[(.004,0),(0,.004),(-.004,0),(0,-.004)],'black')); return finishparts(c,P)
def tube(st,m='paint',cy=0,nu=60,nv=48,name='tube',cap=None):
    S=np.array(st,float); S=S[np.argsort(S[:,0])]; x=np.linspace(S[0,0],S[-1,0],nu); f=lambda k:gaussian_filter1d(PchipInterpolator(S[:,0],S[:,k])(np.linspace(S[0,0],S[-1,0],400)),9,mode='nearest'); g=np.linspace(S[0,0],S[-1,0],400); w,zt,zb,p,yo=[np.interp(x,g,f(k)) for k in (1,2,3,4,5)]
    V=[];F_=[]; t=np.linspace(0,2*np.pi,nv,endpoint=False)
    for i in range(nu):
        cs,sn=np.cos(t),np.sin(t); e=2/p[i]; Y=np.sign(cs)*np.abs(cs)**e*w[i]+cy+yo[i]; Z=np.sign(sn)*np.abs(sn)**e*(zt[i]-zb[i])/2+(zt[i]+zb[i])/2; V+=[(x[i],a,b) for a,b in zip(Y,Z)]
    for i in range(nu-1):
        for j in range(nv): a=i*nv+j;b=i*nv+(j+1)%nv;F_.append((a,b,b+nv,a+nv))
    F_+= [tuple(range(nv)),tuple(range(nu*nv-1,(nu-1)*nv-1,-1))]; o=obj_from(V,F_,name,[m]+([cap] if cap else []),[0]*(len(F_)-1)+[1 if cap else 0],smooth=True); fix_normals(o); auto(o,.8); return o
FOR=dict(ax=1.56,rf=.345,rr=.35,wf=.32,wr=.40,rim=.232,style=1,trk=.80)
class Shell(Car):
    def __init__(s,o):
        s.body=o; s.ref=o.copy(); s.ref.data=o.data.copy(); s.ref.name='ref'; bpy.context.scene.collection.objects.link(s.ref); s.ref.hide_render=True; me=s.ref.data; s.V=np.array([v.co for v in me.vertices]); s.N=np.array([v.normal for v in me.vertices]); s.bvh=BVHTree.FromPolygons([tuple(v) for v in s.V],[tuple(p.vertices) for p in me.polygons])
def formula(s):
    # station: x, half width, top, bottom, squareness, y offset
    c=Shell(tube([(2.46,.055,.27,.19,2.4,0),(2.2,.10,.34,.20,2.6,0),(1.8,.145,.45,.22,2.8,0),(1.4,.19,.545,.22,3,0),(1.0,.245,.61,.19,3,0),(.6,.31,.655,.15,3,0),(.2,.36,.68,.12,3,0),(-.2,.37,.70,.11,3,0),(-.6,.33,.68,.11,2.8,0),(-1.2,.24,.56,.12,2.6,0),(-1.8,.15,.45,.15,2.4,0),(-2.15,.09,.40,.2,2.2,0)],nu=90,nv=64)); P=[]
    c.recess(prism([(.02+.40*math.cos(a),.235*math.sin(a)*(1-.12*math.cos(a))) for a in np.linspace(0,2*math.pi,40,endpoint=False)],'z',.52,1.1,'black'),.17,'black')
    gap(c,sym([(2.0,0),(1.98,.09),(1.35,.15),(.75,.20),(.74,0)]),'z',.3,1.0,False,r=.02)
    P.append(tube([(-.18,.125,.985,.66,2.6,0),(-.35,.16,1.0,.55,2.5,0),(-.7,.165,.96,.45,2.3,0),(-1.2,.125,.80,.4,2.2,0),(-1.7,.07,.62,.35,2.1,0),(-2.1,.03,.48,.36,2,0)],name='cover',cap='black'))
    P.append(plate(round_poly([(-.6,.90),(-1.0,.93),(-1.95,.80),(-2.02,.52),(-1.2,.6)],.03),'y',0,.014,'paint','fin'))
    for sg in (1,-1): P.append(tube([(.22,.185,.60,.24,4,.52*sg),(.05,.215,.625,.18,3.6,.53*sg),(-.4,.215,.60,.13,3.2,.52*sg),(-.9,.16,.47,.12,2.8,.44*sg),(-1.35,.09,.33,.12,2.6,.30*sg),(-1.7,.04,.25,.12,2.2,.20*sg)],name='pod',cap='black',nv=40))
    P.append(plate(round_poly(sym([(.75,.30),(.55,.70),(.1,.78),(-1.05,.78),(-1.18,.52),(-1.95,.46)]),.03),'z',.075,.02,'carbon','floor'))
    for k,(x,z,ch,an) in enumerate(((2.42,.115,.26,-3),(2.24,.155,.17,-14),(2.11,.205,.14,-24))): P.append(wing(1.84,ch,x,z,'paint' if k==1 else 'carbon',an,curv=-.004,th=.09))
    P.append(plate(round_poly([(2.56,.06),(2.52,.24),(2.08,.33),(1.98,.30),(2.0,.06)],.03),'y',.925,.014,'paint','fep',True)); 
    for y in (.09,-.09): P.append(plate([(2.42,.12),(2.30,.12),(2.18,.26),(2.40,.25)],'y',y,.014,'carbon','npy'))
    P.append(wing(1.02,.34,-2.18,.90,'carbon',-10)); P.append(wing(1.02,.17,-2.40,1.0,'paint',-30,th=.09)); P.append(wing(.98,.18,-2.22,.44,'carbon',-14)); P.append(plate(round_poly([(-1.92,.92),(-1.98,1.05),(-2.52,1.09),(-2.56,.66),(-2.40,.34),(-2.12,.34),(-2.05,.62)],.05),'y',.52,.014,'paint','rep',True)); P.append(plate([(-1.96,.42),(-2.12,.42),(-2.28,.88),(-2.12,.89)],'y',0,.02,'carbon','rpy'))
    halo=smooth_poly([(-.42,.27,.80),(-.15,.285,.885),(.20,.235,.905),(.44,.11,.90),(.50,0,.895),(.44,-.11,.90),(.20,-.235,.905),(-.15,-.285,.885),(-.42,-.27,.80)],5,False); pr=[(.028*math.cos(a),.022*math.sin(a)) for a in np.linspace(0,2*math.pi,10,endpoint=False)]; P.append(sweep(halo,pr,'carbon')); P.append(sweep([(.50,0,.89),(.56,0,.78),(.60,0,.65)],pr,'carbon'))
    h=obj_from(*uvsphere(.145,.125,.14,24,16),'helmet',['caliper','lampglass'],smooth=True); 
    for p in h.data.polygons:
        q=p.center; p.material_index=1 if (q.x>.055 and -.03<q.z<.055) else 0
    h.location=(-.08,0,.80); P.append(h); P.append(add_box((.30,0,.665),(.05,.26,.07),'black'))
    rod=[(.012*math.cos(a),.022*math.sin(a)) for a in np.linspace(0,2*math.pi,8,endpoint=False)]
    for sg in (1,-1):
        for ax,ys,z1,z2 in ((s['ax'],.16,.26,.47),(-s['ax'],.17,.24,.42)):
            for dx in (.26,-.20): P.append(sweep([(ax+dx,ys*sg,z2),(ax,.68*sg,.46)],rod,'carbon')); P.append(sweep([(ax+dx,ys*sg,z1),(ax,.68*sg,.22)],rod,'carbon'))
            P.append(sweep([(ax+.02,(ys+.02)*sg,.50 if ax>0 else .24),(ax,.66*sg,.24 if ax>0 else .46)],rod,'carbon'))
    mirrors(P,.42,.56,.74,(.06,.085,.04),.66); P.append(add_box((-2.24,0,.36),(.03,.09,.13),'tail')); P.append(add_box((-.32,0,1.03),(.09,.20,.035),'black')); e=revolve([(.05,0),(.057,-.005),(.057,.2),(.05,.2),(.05,.02)],24,'chrome',name='ex'); e.rotation_euler=(0,0,-math.pi/2); e.location=(-2.18,0,.52); P.append(e)
    return finishparts(c,P)
MODELS={'umbra':(LMH,lmh),'bronson':(MUS,muscle),'kivi':(HAT,hatch),'stiletto':(FOR,formula)}
def make(k):
    s,f=MODELS[k]; mat('white',(.8,.8,.78),0,.6); car=f(s); r=bpy.data.objects.get('ref'); r and bpy.data.objects.remove(r,do_unlink=True); return (car,)+wheels(s)
def place2(s,wf,wr,cal):
    for ax,w,R in ((s['ax'],wf,s['rf']),(-s['ax'],wr,s['rr'])):
        for sg in (1,-1):
            for src in (w,cal):
                o=src.copy(); bpy.context.scene.collection.objects.link(o); o.location=(ax,s['trk']*sg,R); o.rotation_euler=(0,0,0 if sg>0 else math.pi)
    wf.hide_render=wr.hide_render=cal.hide_render=True
if __name__=='__main__':
    import traceback
    for k in (sys.argv[1].split(',') if len(sys.argv)>1 else MODELS):
        try:
            reset(); std_mats(); r=make(k); print(k,'built',len(r[0].data.polygons)); place2(MODELS[k][0],*r[1:])
            studio(f'/home/claude/race/shots/{k}_a.png',res=(800,430),spp=20); studio(f'/home/claude/race/shots/{k}_b.png',cam=(-5.4,3.6,2.1),res=(800,430),spp=20)
        except Exception: traceback.print_exc()
