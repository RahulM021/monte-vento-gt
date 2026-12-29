# Cars with their own silhouettes: race truck, hot rod, dune buggy, tiny city car, fifties grand prix car; box rally car, show wedge, bubble electric, open spyder
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from car4 import *; import bike2 as B2; from bike2 import mod,bev,melt,helmet,pipe,cyl,springs,spokewheel,tipped,lampround,barrel,limb,ball,circ as cir
def prof(poly,hw,m='paint',b=.05,taper=None,seg=3,name='bodyp'): # side profile pushed out to width hw, edges rounded; taper: list of (z,scale)
    o=prism(poly,'y',-hw,hw,m); o.name=name
    if taper:
        zs,ks=zip(*taper)
        for v in o.data.vertices: v.co.y*=float(np.interp(v.co.z,zs,ks))
    fix_normals(o); return bev(o,b,seg,.7) if b else o
def quad(p,m,t=.012): # flat panel through 4 points, pushed out along its normal
    p=np.array(p,float); n=np.cross(p[1]-p[0],p[3]-p[0]); n/=np.linalg.norm(n); o=obj_from(np.vstack([p+n*t,p-n*t]),[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],'panel',[m]); fix_normals(o); return bev(o,min(t*.6,.006),2)
def arch(o,ax,R,lo=.4,hi=1.6): boolean(o,prism([(ax+R*math.cos(a),R*math.sin(a)+R*.88) for a in np.linspace(0,2*math.pi,56,endpoint=False)],'y',lo,hi,'black',mirror=True)); auto(o,.6)
def side(P,poly,y,m='glass',t=.014,b=.02): [P.append(plate(round_poly(poly,b,3),'y',y*s,t,m,'sidep')) for s in (1,-1)]
def driver(x,z,sx=.36,kit='race',lean=-.10): # seated behind a wheel; x,z = hips
    a,b=('suita','suitb') if kit=='race' else ('tan','tan'); C=[]; hx,hz=x+lean,z+.50
    for s in (1,-1): C+=[((x,.06*s,z),(hx+.01,.08*s,hz-.10),.115,.105,a),((hx,.07*s,hz-.04),(hx,.17*s,hz-.05),.075,.066,b),((hx,.175*s,hz-.06),(x+.12,.26*s,z+.26),.060,.050,a),((x+.12,.26*s,z+.26),(x+sx-.03,.13*s,z+.33),.048,.036,b),((x+sx-.03,.13*s,z+.33),(x+sx+.02,.12*s,z+.34),.042,.036,'black'),((x,.08*s,z-.02),(x+.42,.12*s,z+.02),.09,.075,a)]
    C.append(((hx,0,hz-.02),(hx+.02,0,hz+.10),.060,.056,'black')); L=[melt(C,.013,'drv')]; helmet((hx+.03,hz+.22),.02,'race' if kit=='race' else 'old',L); return L
def swheel(x,z,r=.17,tilt=.35):
    o=revolve([(r+.013*math.cos(a),.013*math.sin(a)) for a in np.linspace(0,2*math.pi,8,endpoint=False)],28,'black',name='sw'); h=revolve([(.0001,.008),(.045,.008),(.045,-.008),(.0001,-.008)],14,'black',closed=False); L=[o,h]+[add_box((math.cos(a)*r*.5,0,math.sin(a)*r*.5),(r,.006,.022),'chrome',rot=(0,-a,0),bevel=0) for a in (0,2.09,4.19)]
    for q in L: mod(q); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    o=join(L,'swh'); o.rotation_euler=(0,0,math.pi/2+0); mod(o); bpy.ops.object.transform_apply(rotation=True); o.rotation_euler=(0,-tilt,0); o.location=(x,0,z); return o
def wrap(P,zs=1.,xs=1.): # apply transforms, join, and map paint
    for o in P: mod(o); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); [o.data.uv_layers.remove(l) for l in list(o.data.uv_layers)]
    o=join(P,'body'); me=o.data; [me.uv_layers.remove(l) for l in list(me.uv_layers)]; l=me.uv_layers.new(name='UVMap'); uv=[]
    for p in me.polygons:
        top=abs(p.normal.z)>.62 or abs(p.normal.x)>.8
        for li in p.loop_indices:
            x,y,z=me.vertices[me.loops[li].vertex_index].co; U=min(max((x*xs+2.5)/5,0),1); uv+=(U,.5+.5*(min(max(y,-1.09),1.09)+1.1)/2.2) if top else (U,(0 if p.normal.y>0 else .25)+.25*min(max(z*zs,.01),1.34)/1.35)
    l.data.foreach_set('uv',uv); return o
def cals(s): return make_caliper(s['rim'],s['wf'])
def std(s): return (make_wheel(s['rf'],s['wf'],s['rim'],s['style'],'wheelF'),make_wheel(s['rr'],s['wr'],s.get('rimr',s['rim']),s['style'],'wheelR'),cals(s))
# ---------- race truck
TRU=dict(ax=1.62,rf=.49,rr=.49,wf=.30,wr=.50,rim=.285,style=1,trk=.84,trf=.90)
def truck2(s):
    P=[]; cab=prof([(2.36,.50),(2.44,.62),(2.44,1.26),(2.34,1.40),(2.10,2.16),(1.98,2.28),(.66,2.32),(.58,2.24),(.58,.50)],1.08,b=.075,taper=[(0,1),(1.35,1),(2.3,.93)],seg=4); arch(cab,1.62,.60); P.append(cab)
    roof=prof([(1.96,2.26),(1.72,2.40),(.95,2.66),(.62,2.68),(.60,2.26)],.88,b=.09,taper=[(2.2,1),(2.7,.82)],seg=4); P.append(roof)
    yw=lambda z:1.08*float(np.interp(z,[0,1.35,2.3],[1,1,.93]))
    P.append(quad([(2.352,-.96,1.42),(2.352,.96,1.42),(2.125,.90,2.10),(2.125,-.90,2.10)],'glass',.020)); [P.append(sweep([(2.37,.35*q,1.42),(2.20,.35*q+.42,1.92)],[(-.012,-.006),(.012,-.006),(.012,.006),(-.012,.006)],'black')) for q in (-1.2,.2)]
    P.append(prof([(2.36,2.12),(2.16,2.16),(2.12,2.26),(2.34,2.20)],.92,'black',.015)) # visor
    for sg in (1,-1):
        z0,z1=1.44,2.08; P.append(quad([(1.96,sg*(yw(z0)+.004),z0),(1.80,sg*(yw(z1)+.004),z1),(.98,sg*(yw(z1)+.004),z1),(.98,sg*(yw(z0)+.004),z0)][::sg],'glass',.010)); P.append(bev(add_box((1.02,1.09*sg,1.28),(.16,.03,.035),'black',bevel=0),.008))
        P.append(plate(ringp([(1.98,1.30),(.86,1.30),(.86,.72),(1.05,.62)],.012),'y',1.084*sg,.012,'black','gapd') if False else add_box((.84,1.080*sg,1.50),(.012,.012,1.3),'black',bevel=0))
        P.append(bev(add_box((2.18,1.22*sg,1.78),(.09,.20,.44),'black',bevel=0),.03)); P.append(add_box((2.128,1.22*sg,1.78),(.008,.17,.40),'chrome',bevel=0)); P.append(pipe([(2.05,1.0*sg,1.95),(2.18,1.18*sg,1.95)],.014,'black'))
        for k in range(3): P.append(bev(add_box((1.02+.0,1.02*sg,.60+.22*k-.05),(.30,.14,.03),'chrome',bevel=0),.008))
        tipped(P,[(.42,.80*sg,.75),(.40,.82*sg,1.4),(.40,.82*sg,2.45),(.28,.82*sg,2.72)],.075,'chrome',.078); P.append(revolve_at([(.086,-.45),(.092,-.45),(.092,.45),(.086,.45)],(.40,.82*sg,1.65),'rim'))
        P.append(prof2([(.52,.42),(.52,1.02),(.20,1.10),(-.86,1.10),(-1.02,.92),(-1.02,.42)],.72*sg,1.08*sg)); 
        g=prof2([(-1.05,.94),(-1.16,1.14),(-2.12,1.14),(-2.28,.98),(-2.28,.80),(-2.12,.90),(-1.18,.90)],.60*sg,1.08*sg,.04); P.append(g)
        P.append(bev(add_box((-.35,1.085*sg,.70),(.70,.012,.30),'black',bevel=0),.03)); P.append(bev(add_box((-2.30,.72*sg,.80),(.03,.40,.10),'tail',bevel=0),.01)); P.append(bev(add_box((-2.26,.80*sg,.40),(.02,.44,.36),'caliper',bevel=0),.006))
        for z in (.80,.62): P.append(bev(add_box((2.45,.80*sg,z+.05),(.03,.34,.12),'led' if z>.7 else 'lampglass',bevel=0),.02))
    # front: slatted grille and deep bumper
    P.append(bev(add_box((2.44,0,1.02),(.03,1.10,.46),'black',bevel=0),.03)); [P.append(bev(add_box((2.462,0,.84+.09*k),(.02,1.04,.026),'chrome',bevel=0),.006)) for k in range(5)]
    P.append(prof([(2.52,.22),(2.56,.34),(2.50,.60),(2.30,.62),(2.18,.40),(2.22,.22)],1.12,b=.04)); P.append(bev(add_box((2.54,0,.40),(.03,1.15,.16),'black',bevel=0),.02)); P.append(plate([(2.66,-1.0),(2.66,1.0),(2.52,1.13),(2.1,1.13),(2.1,-1.13),(2.52,-1.13)],'z',.20,.025,'carbon','split'))
    # chassis, deck, tank, wing
    P.append(add_box((-.70,0,.62),(3.3,.86,.16),'black',bevel=.02)); P.append(bev(add_box((-.30,0,1.03),(1.35,1.42,.05),'chrome',bevel=0),.012)); P.append(prof([(.56,1.10),(.56,2.10),(.30,1.95),(-.10,1.10)],.60,'black',.05)); P.append(cyl((-1.62,0,1.10),(0,0,1),.36,.07,'black',30)); P.append(cyl((-1.62,0,.80),(0,1,0),.10,1.2,'rim'))
    for y in (.38,-.38): P.append(plate([(-1.80,1.12),(-2.12,1.12),(-2.40,1.62),(-2.20,1.62)],'y',y,.025,'carbon','py'))
    P.append(wing(2.0,.42,-2.28,1.66,'carbon',-10)); P.append(plate(round_poly([(-2.02,1.74),(-2.52,1.80),(-2.52,1.48),(-2.08,1.50)],.03),'y',1.0,.018,'paint','ep',True))
    return wrap(P,.50,.95)
def ringp(p,w): return p
def prof2(poly,y0,y1,b=.05): o=prism(poly,'y',min(y0,y1),max(y0,y1),'paint'); fix_normals(o); return bev(o,b,3,.7) if b else o
def revolve_at(p,c,m): o=revolve(p,24,m,name='shield'); o.rotation_euler=(math.pi/2,0,0); o.location=c; return o
# ---------- hot rod
ROD=dict(ax=1.36,rf=.315,rr=.40,wf=.15,wr=.36,rim=.20,rimr=.21,style=2,trk=.80,trf=.72,chrome=1)
def hotrod(s):
    P=[]; 
    c=Shell(tube([(.60,.40,.98,.42,4.5,0),(.48,.47,1.02,.40,5,0),(.20,.56,1.05,.38,5,0),(-.25,.60,1.06,.37,5,0),(-.75,.60,1.05,.38,4.6,0),(-1.10,.55,1.0,.40,4.0,0),(-1.40,.44,.86,.42,3.4,0),(-1.62,.26,.66,.46,2.8,0)],nu=70,nv=60,name='tub')); gap(c,[(.30,1.0),(.30,.48),(-.55,.48),(-.55,1.0)],'y',.3,1.0,True,False); gap(c,sym([(-1.02,0),(-1.04,.36),(-1.48,.22),(-1.50,0)]),'z',.6,1.2,False); P.append(c.finish())
    top=prof([(.24,1.02),(.06,1.36),(-.04,1.42),(-.72,1.41),(-.92,1.32),(-1.00,1.02)],.545,b=.075,taper=[(1.0,1),(1.45,.90)],seg=4); P.append(top); yw=lambda z:.545*float(np.interp(z,[1,1.45],[1,.9]))
    P.append(quad([(.215,-.44,1.085),(.215,.44,1.085),(.095,.40,1.325),(.095,-.40,1.325)],'glass',.012)); P.append(quad([(-.985,.30,1.13),(-.985,-.30,1.13),(-.945,-.28,1.27),(-.945,.28,1.27)],'glass',.012))
    for sg in (1,-1):
        for a,b in ((.06,-.42),(-.50,-.82)): P.append(quad([(a,sg*(yw(1.09)+.003),1.09),(a-.03 if a>0 else a,sg*(yw(1.33)+.003),1.33),(b+(.03 if b<-.7 else 0),sg*(yw(1.33)+.003),1.33),(b,sg*(yw(1.09)+.003),1.09)][::sg],'glass',.008))
        P.append(sweep([(1.52,.24*sg,.46),(.55,.40*sg,.40),(-.9,.42*sg,.42),(-1.35,.40*sg,.62)],[(-.03,-.05),(.03,-.05),(.03,.05),(-.03,.05)],'black'))
        for k in range(4): x=1.10-.17*k; P.append(limb([(x,.20*sg,.76),(x-.02,.40*sg,.74),(x-.12,.50*sg,.55),(x-.26,.56*sg,.44)],[.027,.027],'chrome',12))
        tipped(P,[(.72,.56*sg,.45),(.20,.68*sg,.34),(-.75,.70*sg,.30)],.045,'chrome',.047)
        lampround(P,(1.40,.40*sg,.84),.090); P.append(pipe([(1.36,.40*sg,.78),(1.40,.24*sg,.56)],.014,'chrome')); P.append(pipe([(1.36,0,.40),(1.36,.66*sg,.315)],.028,'chrome')); P.append(pipe([(.70,.40*sg,.42),(1.34,.62*sg,.33)],.016,'chrome'))
        lampround(P,(-1.52,.34*sg,.60),.045,'chrome',-1); P.append(cyl((-1.36,.40*sg,.40),(0,1,0),.05,.5,'black')); springs(P,(-1.20,.42*sg,.45),(-1.05,.40*sg,.85),.04,'chrome'); P.append(pipe([(-.6,.42*sg,.42),(-1.34,.52*sg,.40)],.02,'chrome'))
    # grille shell, engine, blower
    g=prof2([(1.62,.40),(1.60,.98),(1.55,1.06),(1.44,1.06),(1.42,.40)],-.25,.25,.05); P.append(g); P.append(bev(add_box((1.605,0,.70),(.04,.36,.50),'black',bevel=0),.03)); [P.append(add_box((1.628,y,.70),(.010,.010,.48),'chrome',bevel=0)) for y in np.linspace(-.15,.15,9)]; P.append(ball((1.58,0,1.085),(.05,.02,.02),'chrome'))
    P.append(bev(add_box((.96,0,.60),(.78,.30,.40),'rim',bevel=0),.03)); 
    for sg in (1,-1): P.append(bev(add_box((.94,.20*sg,.86),(.70,.17,.14),'chrome',rot=(-.75*sg,0,0),bevel=0),.03,3)); [P.append(pipe([(1.24-.2*k,.26*sg,.91),(1.14-.2*k,.30*sg,.80)],.010,'caliper',6)) for k in range(4)]
    P.append(bev(add_box((.94,0,1.00),(.50,.24,.17),'chrome',bevel=0),.05,3)); [P.append(add_box((.74+.05*k,0,1.00),(.014,.255,.15),'chrome',bevel=0)) for k in range(9)]; P.append(cyl((1.24,0,.99),(1,0,0),.075,.07,'black')); P.append(cyl((1.24,0,.58),(1,0,0),.095,.07,'black')); P.append(bev(add_box((1.24,0,.79),(.05,.12,.42),'black',bevel=0),.02))
    P.append(bev(add_box((.94,0,1.12),(.34,.20,.09),'rim',bevel=0),.02)); P.append(prof([(1.18,1.16),(1.20,1.33),(1.10,1.37),(.72,1.28),(.72,1.16)],.19,'chrome',.04)); [P.append(cyl((1.195,y,1.245),(1,0,.1),.055,.02,'black')) for y in (-.12,0,.12)]
    P.append(cyl((-1.02,0,.56),(0,1,0),.0,.0,'black') if False else bev(add_box((-1.70,0,.50),(.03,.30,.10),'white',bevel=0),.006)); 
    P=wrap(P); wf,wr,cal=std(s); return (P,)+chromed(wf,wr)+(cal,)
def chromed(*w):
    for q in w:
        for i,m in enumerate(q.data.materials):
            if m.name=='rim': q.data.materials[i]=MATS['chrome']
            if m.name=='tyremark': q.data.materials[i]=MATS['white']
    return w
# ---------- dune buggy
BUG=dict(ax=1.26,rf=.35,rr=.42,wf=.22,wr=.33,rim=.20,rimr=.22,style=2,trk=.82,trf=.80)
def buggy(s):
    P=[]; T=lambda *p,r=.026,m='caliper':P.append(limb(list(p),[r,r],m,12)); 
    tub=tube([(1.62,.10,.66,.50,2.6,0),(1.40,.24,.76,.42,3,0),(1.0,.36,.86,.36,3.4,0),(.62,.46,.92,.34,4,0),(.40,.52,.90,.33,4.6,0)],nu=26,nv=44,name='nose'); P.append(tub); P.append(bev(add_box((-.10,0,.36),(1.35,1.0,.07),'black',bevel=0),.02)); 
    for sg in (1,-1):
        P.append(prof2([(.44,.34),(.44,.88),(.20,.70),(-.40,.66),(-.72,.86),(-.80,.34)],.46*sg,.55*sg,.025)); T((1.45,.20*sg,.62),(.62,.50*sg,.98),(.14,.52*sg,1.52),(-.55,.52*sg,1.60),(-.92,.48*sg,1.10),(-1.62,.34*sg,.72)); T((.62,.50*sg,.98),(-.92,.50*sg,1.0)); T((-.55,.52*sg,1.60),(-.62,.52*sg,.40)); T((-.55,.30*sg,1.60),(-1.55,.32*sg,.86)); T((1.45,.20*sg,.62),(.44,.52*sg,.36),(-.75,.52*sg,.36),(-1.55,.34*sg,.52)); T((.14,.52*sg,1.52),(.44,.52*sg,.60),r=.020)
        # long-travel suspension
        for z,zz in ((.48,.36),(.62,.42)): T((1.05,.22*sg,z),(1.26,.70*sg,zz),(1.45,.20*sg,z),r=.020,m='chrome')
        T((-.70,.40*sg,.44),(-1.26,.72*sg,.42),r=.034,m='black'); T((-1.45,.30*sg,.55),(-1.26,.72*sg,.42),r=.022,m='black'); springs(P,(1.24,.62*sg,.42),(.98,.36*sg,1.0),.045,'tyremark',9); springs(P,(-1.18,.62*sg,.44),(-.95,.46*sg,1.28),.050,'tyremark',10)
        lampround(P,(1.52,.24*sg,.80),.085,'black'); P.append(bev(add_box((-.18,.26*sg,.50),(.46,.40,.14),'black',bevel=0),.05,3)); P.append(bev(add_box((-.42,.26*sg,.86),(.13,.40,.72),'black',rot=(0,-.22,0),bevel=0),.05,3)); P.append(bev(add_box((-1.64,.30*sg,.78),(.03,.10,.07),'tail',bevel=0),.01))
        P.append(prof2([(1.62,.80),(1.50,.86),(1.05,.86),(.94,.78),(1.05,.83),(1.50,.83)],.62*sg,.96*sg,.008)); P.append(prof2([(-.86,.86),(-1.0,.94),(-1.52,.94),(-1.66,.84),(-1.52,.91),(-1.0,.91)],.62*sg,1.0*sg,.008))
    T((.14,-.52,1.52),(.14,.52,1.52)); T((-.55,-.52,1.60),(-.55,.52,1.60)); T((-.92,-.48,1.10),(-.92,.48,1.10)); T((-1.62,-.34,.72),(-1.62,.34,.72)); T((.62,-.50,.98),(.62,.50,.98)); T((1.66,-.30,.50),(1.70,-.28,.66),(1.70,.28,.66),(1.66,.30,.50)); P.append(bev(add_box((-.20,0,1.605),(.74,1.0,.025),'paint',bevel=0),.008))
    for y in (-.36,-.12,.12,.36): P+=disc(.20,y,1.63,.085,'led',.06,'black')
    # flat four at the back with a stinger exhaust
    P.append(bev(add_box((-1.28,0,.58),(.46,.36,.30),'rim',bevel=0),.05,3)); 
    for sg in (1,-1):
        for x in (-1.16,-1.38):
            for k in range(6): P.append(add_box((x,(.20+.035*k)*sg,.56),(.17,.014,.17),'chrome',bevel=.004))
            P.append(bev(add_box((x,.42*sg,.56),(.17,.04,.18),'rim',bevel=0),.02)); P.append(limb([(x,.33*sg,.46),(x-.10,.30*sg,.36),(-1.62,.12*sg,.42),(-1.72,0,.52)],[.024,.026],'chrome',12))
    P.append(revolve_at([(.0001,-.12),(.15,-.12),(.17,-.06),(.17,.06),(.15,.12),(.0001,.12)],(-1.30,0,.86),'black')); tipped(P,[(-1.70,0,.50),(-1.80,0,.70),(-2.02,0,1.05)],.045,'chrome',.062); P.append(cyl((-1.30,0,1.03),(0,0,1),.11,.09,'chrome'))
    P+=driver(-.16,.62,.44); P.append(swheel(.34,.99,.16,.5)); P.append(pipe([(-1.5,.33,.9),(-1.62,.34,2.35)],.006,'black',6)); P.append(quad([(-1.62,.342,2.32),(-1.62,.342,2.12),(-1.95,.342,2.12),(-1.95,.342,2.32)],'caliper',.004)); return (wrap(P),)+std(s)
# ---------- tiny city car
PIX=dict(ax=.95,rf=.262,rr=.262,wf=.15,wr=.15,rim=.165,style=2,trk=.60,chrome=1)
def pixie(s):
    P=[]; c=Shell(tube([(1.46,.26,.66,.38,2.6,0),(1.40,.46,.76,.30,3,0),(1.22,.59,.85,.25,3.4,0),(.80,.655,.905,.22,3.8,0),(.20,.67,.92,.21,4,0),(-.50,.675,.93,.21,4,0),(-1.05,.64,.90,.24,3.6,0),(-1.32,.52,.82,.31,3.1,0),(-1.44,.32,.70,.40,2.7,0)],nu=80,nv=72,name='tubb'))
    for ax in (.95,-.95): boolean(c.body,prism([(ax+.315*math.cos(a),.262+.31*math.sin(a)) for a in np.linspace(0,2*math.pi,50,endpoint=False)],'y',.44,1.0,'black',mirror=True))
    gap(c,[(.42,.92),(.42,.34),(-.42,.34),(-.42,.92)],'y',.3,1.0,True,False); gap(c,sym([(1.36,0),(1.30,.30),(.80,.42),(.72,0)]),'z',.6,1.2,False); c.recess(prism(round_poly(symx([(0,.52),(.26,.52),(.26,.44),(0,.44)]),.02),'x',1.0,2,'black'),.03,'black'); P.append(c.finish())
    r=Shell(tube([(.74,.36,.95,.80,3,0),(.62,.50,1.05,.80,3.2,0),(.36,.565,1.25,.80,3.4,0),(.10,.575,1.36,.80,3.4,0),(-.35,.575,1.395,.80,3.4,0),(-.80,.55,1.33,.80,3.4,0),(-1.05,.50,1.18,.80,3.2,0),(-1.22,.38,.95,.80,3,0)],nu=64,nv=64,name='rooff'))
    r.recess(prism(round_poly([(.92,-.44),(.92,.44),(.30,.40),(.30,-.40)],.05),'z',.98,1.6,'black'),.006,'glass') if False else r.recess(prism(round_poly(symx([(0,1.29),(.36,1.27),(.44,1.02),(.42,.98),(0,.98)]),.04),'x',.30,1.4,'black'),.006,'glass'); r.recess(prism(round_poly(symx([(0,1.29),(.30,1.27),(.36,1.06),(0,1.05)]),.05),'x',-1.6,-.80,'black'),.006,'glass')
    r.recess(prism(round_poly([(.40,.98),(.16,1.27),(-.12,1.30),(-.12,.98)],.03),'y',.35,.9,'black',True),.006,'glass'); r.recess(prism(round_poly([(-.18,.98),(-.18,1.30),(-.62,1.28),(-.80,1.14),(-.82,.98)],.03),'y',.35,.9,'black',True),.006,'glass'); rf=r.finish(); rf.data.materials[0]=MATS['white']; P.append(rf)
    for sg in (1,-1): lampround(P,(1.375,.42*sg,.70),.098); lampround(P,(-1.375,.44*sg,.66),.045,'chrome',-1); P.append(ball((.62,.72*sg,1.0),(.04,.055,.04),'chrome')); P.append(pipe([(.62,.64*sg,.90),(.62,.71*sg,.99)],.008,'chrome',8)); P.append(bev(add_box((.0,.678*sg,.80),(.12,.02,.018),'chrome',bevel=0),.006)); P.append(add_box((0,.672*sg,.62),(2.0,.012,.014),'chrome',bevel=0)); P.append(ball((1.36,.50*sg,.52),(.03,.035,.028),'tyremark'))
    for x,sx in ((1.50,1),(-1.50,-1)): P.append(sweep(smooth_poly([(x-.28*sx,-.60,.36),(x-.05*sx,-.46,.36),(x,0,.36),(x-.05*sx,.46,.36),(x-.28*sx,.60,.36)],6,False),[(-.02,-.035),(.02,-.03),(.03,0),(.02,.03),(-.02,.035)],'chrome')); [P.append(bev(add_box((x+.01*sx,.24*q,.36),(.04,.04,.12),'chrome',bevel=0),.012)) for q in (1,-1)]
    P.append(ball((1.455,0,.62),(.02,.07,.045),'chrome')); P.append(bev(add_box((-1.45,0,.54),(.02,.34,.10),'white',bevel=0),.006)); tipped(P,[(-1.2,.30,.24),(-1.52,.30,.24)],.022,'chrome',.024)
    # roof rack with a suitcase and a spare wheel
    for y in (-.40,.40): P.append(pipe([(.05,y,1.45),(-.78,y,1.45)],.011,'chrome',8)); [P.append(pipe([(x,y,1.45),(x,y*1.02,1.35)],.010,'chrome',8)) for x in (0,-.72)]
    for x in np.linspace(.0,-.72,6): P.append(pipe([(x,-.40,1.44),(x,.40,1.44)],.008,'chrome',8))
    P.append(bev(add_box((-.18,.08,1.535),(.34,.52,.16),'tan',bevel=0),.03,3)); [P.append(add_box((-.18,.08+y,1.537),(.355,.03,.17),'black',bevel=0)) for y in (-.14,.14)]; P.append(bev(add_box((-.55,-.10,1.51),(.26,.40,.12),'caliper',bevel=0),.025,3))
    P=wrap(P); wf,wr,cal=std(s); return (P,)+chromed(wf,wr)+(cal,)
# ---------- fifties grand prix car
BOL=dict(ax=1.26,rf=.335,rr=.35,wf=.15,wr=.19,rim=.22,trk=.70)
def cigar(s):
    P=[]; c=Shell(tube([(2.0,.15,.60,.36,2.2,0),(1.93,.215,.67,.30,2.3,0),(1.70,.275,.75,.25,2.5,0),(1.30,.325,.82,.22,2.8,0),(.80,.355,.865,.20,3,0),(.35,.38,.90,.19,3.2,0),(-.10,.40,.93,.19,3.2,0),(-.55,.395,.96,.20,3,0),(-.95,.35,.95,.23,2.7,0),(-1.40,.24,.83,.30,2.4,0),(-1.80,.11,.68,.40,2.2,0),(-1.98,.03,.60,.50,2,0)],nu=100,nv=64,name='cigar'))
    c.recess(prism([(.155*math.cos(a),.48+.105*math.sin(a)) for a in np.linspace(0,2*math.pi,36,endpoint=False)],'x',1.6,2.4,'black'),.12,'black'); c.recess(prism([(-.12+.36*math.cos(a),.275*math.sin(a)) for a in np.linspace(0,2*math.pi,40,endpoint=False)],'z',.72,1.4,'black'),.24,'black')
    gap(c,sym([(1.60,0),(1.56,.14),(.62,.20),(.60,0)]),'z',.5,1.2,False,r=.02); 
    for k in range(9): x=1.42-.075*k; c.recess(prism([(x,.60),(x-.02,.44),(x-.036,.44),(x-.016,.60)],'y',.1,.6,'black',True),.015,'black')
    P.append(c.finish()); P.append(tube([(-.44,.06,1.0,.85,2.4,0),(-.52,.13,1.13,.80,2.5,0),(-.70,.13,1.12,.8,2.4,0),(-1.10,.07,.98,.7,2.2,0),(-1.4,.02,.84,.7,2,0)],nu=26,nv=28,name='head')); [P.append(add_box((1.985,y,.48),(.006,.005,.17),'chrome',bevel=0)) for y in np.linspace(-.11,.11,7)]
    P.append(quad([(.22,-.25,.90),(.22,.25,.90),(.12,.20,1.075),(.12,-.20,1.075)],'clear',.004)); 
    for sg in (1,-1):
        P.append(quad([(.215,.25*sg,.905),(.11,.20*sg,1.07),(-.08,.32*sg,.99),(-.10,.34*sg,.925)][::sg],'clear',.004))
        for ax,ys in ((1.26,.28),(-1.26,.24)):
            for dx,z,zz in ((.20,.30,.24),(-.16,.30,.24),(.14,.60,.46),(-.12,.60,.46)): P.append(pipe([(ax+dx,ys*sg,z),(ax,.64*sg,zz)],.014,'chrome',8))
            springs(P,(ax-.05,.54*sg,.30),(ax-.08,.30*sg,.72 if ax>0 else .78),.035,'black',7)
        lampround(P,(.35,.43*sg,1.02),.045,'chrome'); P.append(pipe([(.33,.36*sg,.90),(.33,.43*sg,1.0)],.008,'chrome',8))
    for k in range(4): P.append(limb([(1.20-.14*k,-.32,.66),(1.16-.14*k,-.42,.62),(1.02-.14*k,-.45,.55)],[.022,.024],'chrome',10))
    tipped(P,[(1.05,-.45,.56),(.30,-.485,.50),(-1.0,-.48,.48),(-1.80,-.40,.50)],.045,'chrome',.047); P.append(revolve_at([(.052,-.4),(.056,-.4),(.056,.4),(.052,.4)],(.0,0,-9),'black') if False else add_box((-.12,-.545,.49),(.9,.012,.10),'black')); cap=cyl((-.95,0,.985),(-.18,0,1),.055,.04,'chrome'); P.append(cap); P.append(bev(add_box((-1.99,0,.60),(.03,.06,.06),'tail',bevel=0),.01))
    P+=driver(-.24,.50,.40,'race',-.06); P.append(swheel(.20,.885,.175,.35)); wf=spokewheel(.335,.15,.22,'wheelF',(.0,),'wire','chrome','chrome'); wr=spokewheel(.35,.19,.22,'wheelR',(.0,),'wire','chrome','chrome'); return wrap(P),wf,wr,make_caliper(.20,.12)
# ---------- eighties box rally car (new Kivi)
BOX=dict(ax=1.20,rf=.32,rr=.32,wf=.27,wr=.27,rim=.215,style=2,trk=.80)
def boxrally(s):
    P=[]; low=prof([(1.94,.24),(2.0,.40),(1.98,.70),(1.86,.76),(.92,.885),(-1.62,.94),(-1.80,.90),(-1.83,.46),(-1.72,.26)],.80,b=.035); [arch(low,a,.385) for a in (1.20,-1.20)]; P.append(low)
    top=prof([(1.02,.86),(.46,1.33),(.36,1.375),(-.98,1.385),(-1.10,1.35),(-1.70,.92)],.77,b=.045,taper=[(.86,1),(1.4,.83)]); P.append(top); yw=lambda z:.77*float(np.interp(z,[.86,1.4],[1,.83]))
    P.append(quad([(.965,-.66,.915),(.965,.66,.915),(.500,.585,1.305),(.500,-.585,1.305)],'glass',.014)); P.append(quad([(-1.64,.62,.975),(-1.64,-.62,.975),(-1.165,-.56,1.31),(-1.165,.56,1.31)],'glass',.014))
    for sg in (1,-1):
        for A in ([(.80,.95),(.42,1.27),(.02,1.29),(.02,.95)],[(-.04,.95),(-.04,1.29),(-.66,1.30),(-.66,.95)],[(-.74,.95),(-.74,1.30),(-1.02,1.28),(-1.38,.97)]): P.append(quad([(x,sg*(yw(z)+.004),z) for x,z in A][::-sg],'glass',.007))
        for ax in (1.20,-1.20): # squared blisters
            o=prof2([(ax-.56,.30),(ax-.50,.66),(ax-.38,.80),(ax+.34,.80),(ax+.48,.66),(ax+.52,.30)],.74*sg,.965*sg,.03); boolean(o,prism([(ax+.385*math.cos(a),.32+.385*math.sin(a)) for a in np.linspace(0,2*math.pi,48,endpoint=False)],'y',.70*sg if sg>0 else -1.2,1.2 if sg>0 else -.70,'black')); auto(o,.6); P.append(o); P.append(bev(add_box((ax-.47,.86*sg,.24),(.012,.22,.36),'caliper',bevel=0),.004))
        P.append(plate([(.62,.24),(-.62,.24),(-.62,.36),(.62,.36)],'y',.86*sg,.10,'paint','sill')); P.append(bev(add_box((-.86,.90*sg,.98) if False else (-.62,.815*sg,.66),(.22,.05,.20),'black',bevel=0),.02))
        P.append(bev(add_box((1.985,.60*sg,.60),(.04,.36,.15),'led',bevel=0),.015)); P.append(bev(add_box((-1.83,.58*sg,.76),(.03,.40,.16),'tail',bevel=0),.012)); P.append(bev(add_box((-1.835,.32*sg,.76),(.03,.10,.16),'tyremark',bevel=0),.01)); P.append(bev(add_box((.80,.88*sg,1.02),(.10,.15,.11),'paint',bevel=0),.02))
    P.append(bev(add_box((2.0,0,.60),(.03,.80,.13),'black',bevel=0),.01)); [P.append(add_box((2.015,0,.555+.03*k),(.01,.78,.007),'chrome',bevel=0)) for k in range(4)]; P.append(prof([(2.14,.17),(2.16,.24),(2.04,.40),(1.90,.40),(1.84,.17)],.92,b=.02)); P.append(bev(add_box((2.075,0,.31),(.03,.95,.085),'black',bevel=0),.01)); P.append(plate([(2.26,-.90),(2.26,.90),(1.9,.96),(1.9,-.96)],'z',.155,.02,'carbon','spl'))
    for y in (-.45,-.15,.15,.45): lampround(P,(2.12,y,.62 if False else .60),.118,'black')
    P.append(bev(add_box((2.05,0,.60),(.10,1.10,.05),'black',bevel=0),.01)); P.append(prof([(1.62,.775),(1.42,.87),(1.10,.90),(1.08,.84),(1.6,.76)],.30,b=.02)); P.append(bev(add_box((1.60,0,.815),(.04,.50,.05),'black',bevel=0),.008)); P.append(prof([(-.35,1.38),(-.40,1.47),(-.72,1.43),(-.74,1.38)],.20,b=.02)); P.append(bev(add_box((-.352,0,1.425),(.02,.34,.06),'black',bevel=0),.008))
    for y in (.66,-.66): P.append(plate(round_poly([(-1.30,1.18),(-1.42,1.62),(-1.98,1.66),(-2.02,1.40),(-1.80,.92),(-1.62,.92)],.03),'y',y,.03,'paint','wp'))
    P.append(wing(1.34,.46,-1.72,1.60,'paint',-9,th=.11)); P.append(wing(1.30,.20,-1.93,1.40,'carbon',-20)); tipped(P,[(-1.7,-.45,.32),(-1.95,-.45,.32)],.05,'chrome',.052); P.append(bev(add_box((-1.84,0,.52),(.02,.44,.12),'white',bevel=0),.006)); P.append(pipe([(-.95,.2,1.38),(-1.05,.2,1.75)],.005,'black',6)); return (wrap(P),)+std(s)
# ---------- show wedge (new Cuneo)
WED=dict(ax=1.36,rf=.315,rr=.355,wf=.26,wr=.37,rim=.225,style=2,trk=.84)
def wedge(s):
    P=[]; low=prof([(2.30,.20),(2.36,.30),(2.34,.375),(1.36,.665),(.60,.72),(-1.40,.86),(-2.16,.89),(-2.24,.84),(-2.18,.40),(-2.02,.24)],.985,b=.022,seg=2,taper=[(.2,.94),(.52,1),(.90,.93)]); arch(low,1.36,.375); arch(low,-1.36,.415); P.append(low)
    for sg in (1,-1): # raised front wings over the tyres
        o=prof2([(1.86,.47),(1.70,.655),(1.52,.715),(1.18,.735),(.92,.70),(.74,.60)],.70*sg,.985*sg,.018); boolean(o,prism([(1.36+.375*math.cos(a),.33+.36*math.sin(a)) for a in np.linspace(0,2*math.pi,48,endpoint=False)],'y',.5*sg if sg>0 else -1.3,1.3 if sg>0 else -.5,'black')); auto(o,.6); P.append(o)
    top=prof([(1.42,.63),(.10,1.045),(-.04,1.07),(-.46,1.07),(-1.66,.885),(-1.7,.80)],.86,b=.02,taper=[(.62,1.0),(.86,.92),(1.08,.66)],seg=2); P.append(top); yw=lambda z:.86*float(np.interp(z,[.62,.86,1.08],[1,.92,.66]))
    P.append(quad([(1.30,-.72,.690),(1.30,.72,.690),(.15,.55,1.050),(.15,-.55,1.050)],'glass',.014))
    for sg in (1,-1):
        P.append(quad([(x,sg*(yw(z)+.004),z) for x,z in [(.80,.80),(.20,.99),(-.38,1.03),(-.38,.80)]][::-sg],'glass',.008)); P.append(quad([(x,sg*(yw(z)+.004),z) for x,z in [(-.46,.80),(-.46,1.02),(-1.10,.93),(-1.36,.86)]][::-sg],'black',.008)); [P.append(quad([(x,sg*(yw(.82)+.013),.82),(x-.05,sg*(yw(.98-.03*k)+.013),.98-.03*k),(x-.08,sg*(yw(.98-.03*k)+.013),.98-.03*k),(x-.03,sg*(yw(.82)+.013),.82)][::sg],'paint',.006)) for k,x in enumerate((-.60,-.78,-.96))]
        P.append(prof2([(-.42,.42),(-.84,.70),(-.98,.70),(-.98,.40)],.90*sg,1.0*sg,.0)); P.append(quad([(-.46,.996*sg,.44),(-.84,.996*sg,.68),(-.95,.996*sg,.68),(-.95,.996*sg,.43)][::-sg],'black',.010)); P.append(quad([(1.92,.52*sg,.505),(1.92,.84*sg,.505),(1.62,.86*sg,.592),(1.62,.52*sg,.592)][::sg],'lampglass',.006)); [P.append(quad([(1.90-.13*k,.55*sg,.516+.038*k),(1.90-.13*k,.81*sg,.516+.038*k),(1.84-.13*k,.82*sg,.533+.038*k),(1.84-.13*k,.55*sg,.533+.038*k)][::sg],'led',.009)) for k in range(2)]
        P.append(plate([(.95,.17),(-.95,.17),(-.95,.27),(.95,.24)],'y',.975*sg,.03,'black','sk')); P.append(add_box((.62,.965*sg,.52),(.010,.05,.30),'black',bevel=0)); P.append(quad([(-1.36-.54,.985*sg,.50),(-1.36+.44,.985*sg,.50),(-1.36+.30,.985*sg,.80),(-1.36-.38,.985*sg,.80)][::-sg],'paint',.03) if False else add_box((-.62,.955*sg,.60),(.010,.05,.22),'black',bevel=0)); P.append(bev(add_box((.62,.90*sg,.86),(.12,.16,.075),'paint',bevel=0),.015)); P.append(pipe([(.66,.72*sg,.80),(.62,.84*sg,.86)],.012,'black'))
    for k in range(7): x=-.62-.16*k; z=1.052-.0265*k*1.02; P.append(bev(add_box((x,0,z+.018),(.13,1.02-.02*k,.014),'black',rot=(0,.10,0),bevel=0),.004)) # slatted engine cover
    P.append(quad([(-2.235,-.86,.80),(-2.235,.86,.80),(-2.20,.86,.56),(-2.20,-.86,.56)],'black',.012)); P.append(quad([(-2.246,.84,.785),(-2.246,-.84,.785),(-2.240,-.84,.735),(-2.240,.84,.735)],'tail',.012)); [P.append(quad([(-2.232,.84*q if False else (.30+.18*j)*q,.70),(-2.232,(.44+.18*j)*q,.70),(-2.212,(.44+.18*j)*q,.60),(-2.212,(.30+.18*j)*q,.60)],'tail',.010)) for q in (1,-1) for j in range(3)]
    for y in (-.13,-.04,.04+.0,.13): tipped(P,[(-2.0,y,.46),(-2.26,y,.46)],.038,'chrome',.040)
    P.append(plate([(2.46,-.88),(2.46,.88),(2.1,.96),(2.1,-.96)],'z',.17,.018,'carbon','spl')); [P.append(plate([(-1.8,.18),(-2.34,.18),(-2.30,.36),(-2.0,.34)],'y',y,.014,'carbon','df')) for y in (-.6,-.3,0,.3,.6)]; P.append(quad([(2.352,-.55,.27),(2.352,.55,.27),(2.346,.55,.34),(2.346,-.55,.34)],'black',.008))
    for sg in (1,-1): P.append(plate(round_poly([(-1.72,.86),(-2.02,.88),(-2.38,1.10),(-2.16,1.10)],.02),'y',.74*sg,.025,'paint','vw')) # twin upright fins joined by a flat blade
    P.append(bev(add_box((-2.24,0,1.105),(.30,1.90,.022),'paint',rot=(0,-.10,0),bevel=0),.008)); return (wrap(P),)+std(s)
# ---------- bubble electric (new Voltra)
BUB=dict(ax=1.42,rf=.345,rr=.345,wf=.24,wr=.24,rim=.262,style=0,trk=.80,trf=.84)
def bubble(s):
    P=[]; c=Shell(tube([(2.34,.34,.50,.24,3,0),(2.26,.62,.58,.17,3.2,0),(2.05,.84,.66,.13,3.2,0),(1.70,.965,.735,.115,3.2,0),(1.36,.985,.755,.11,3.2,0),(.95,.93,.71,.11,3.2,0),(.45,.83,.66,.11,3.2,0),(-.05,.82,.67,.11,3.2,0),(-.60,.90,.74,.11,3.2,0),(-1.10,.975,.80,.11,3.2,0),(-1.55,.98,.80,.12,3.2,0),(-2.00,.88,.74,.17,3,0),(-2.30,.66,.66,.27,2.8,0),(-2.44,.44,.60,.36,2.6,0)],nu=120,nv=96,name='pod'))
    boolean(c.body,prism([(1.42+.40*math.cos(a),.345+.40*math.sin(a)) for a in np.linspace(0,2*math.pi,60,endpoint=False)],'y',.62,1.4,'black',mirror=True)); boolean(c.body,prism([(-1.42+.38*math.cos(a),min(.36,.345+.38*math.sin(a))) for a in np.linspace(0,2*math.pi,60,endpoint=False)],'y',.62,1.4,'black',mirror=True))
    gap(c,[(-1.86,.36),(-1.82,.60),(-1.60,.72),(-1.24,.72),(-1.02,.60),(-.98,.36)],'y',.62,1.3,True,False); gap(c,[(.90,.62),(.78,.30),(.30,.22),(-.40,.22),(-.56,.40),(-.50,.68)],'y',.5,1.3,True,False)
    c.recess(prism([(y,.60+.02*math.cos(y*3)) for y in np.linspace(-.80,.80,24)]+[(y,.572+.02*math.cos(y*3)) for y in np.linspace(.80,-.80,24)],'x',1.6,2.8,'black'),.014,'led'); c.recess(prism([(y,.625) for y in np.linspace(-.80,.80,24)]+[(y,.595) for y in np.linspace(.80,-.80,24)],'x',-3,-1.7,'black'),.014,'tail'); c.recess(prism(round_poly(symx([(0,.30),(.52,.30),(.60,.22),(0,.20)]),.02),'x',1.6,2.9,'black'),.05,'black'); P.append(c.finish())
    can=tube([(1.30,.05,.735,.62,2.1,0),(1.12,.27,.80,.60,2.2,0),(.80,.45,.93,.58,2.3,0),(.35,.575,1.09,.56,2.4,0),(-.10,.60,1.155,.56,2.4,0),(-.55,.55,1.13,.58,2.4,0),(-1.05,.42,1.02,.60,2.3,0),(-1.55,.23,.90,.64,2.2,0),(-1.95,.05,.79,.68,2.1,0)],m='glass',nu=80,nv=64,name='canopy'); P.append(can)
    P.append(sweep([(x,0,z+.004) for x,z in ((.20,1.128),(-.10,1.155),(-.55,1.13),(-1.05,1.02),(-1.55,.90),(-1.95,.79))],[(-.06,-.004),(.06,-.004),(.05,.010),(-.05,.010)],'paint')); P.append(plate(round_poly([(-1.10,.98),(-1.75,1.09),(-2.36,1.13),(-2.42,1.06),(-2.18,.74),(-1.7,.80)],.04),'y',0,.022,'paint','fin')); P.append(plate([(2.46,-.50),(2.46,.50),(2.30,.80),(1.95,.96),(1.95,-.96),(2.30,-.80)],'z',.105,.016,'carbon','spl')); P.append(plate([(.95,.90),(-.98,.90),(-.98,.99),(.95,.95)],'z',.11,.02,'carbon','sk',True))
    for sg in (1,-1): P.append(limb([(.78,.52*sg,.80),(.74,.86*sg,.92)],[.010,.008],'carbon',8)); P.append(ball((.73,.90*sg,.93),(.05,.055,.028),'black')); P.append(sweep([(.92,.952*sg,.40),(0,.835*sg,.40),(-.95,.968*sg,.40)],[(-.006,-.012),(.006,-.012),(.006,.012),(-.006,.012)],'led'))
    for y in np.linspace(-.6,.6,7): P.append(plate([(-1.9,.14),(-2.46,.20),(-2.44,.34),(-2.1,.30)],'y',y,.012,'carbon','df'))
    return (wrap(P),)+std(s)
# ---------- open spyder (new Serafina)
def spyder():
    K=dict(SER['K']); n=len(K['x']); z=[.44,.525,.63,.715,.765,.80,.80,.79,.79,.82,.90,.93,.90,.875,.85]; K['z0']=z; K['z2']=[a-.01 for a in z]; s=dict(ax=1.36,rf=.345,rr=.358,K=K); c=Car({**BASE,**K}); common(c,s,.6); P=[]
    ck=[(-.10+.66*np.sign(math.cos(a))*abs(math.cos(a))**.7,.62*np.sign(math.sin(a))*abs(math.sin(a))**.7) for a in np.linspace(0,2*math.pi,48,endpoint=False)]; c.recess(prism(ck,'z',.55,1.4,'black'),.36,'black')
    c.recess(prism(round_poly([(2.02,.56),(1.98,.70),(1.80,.83),(1.42,.90),(1.44,.86),(1.72,.76),(1.90,.58)],.02),'z',.35,1.0,'black',True),.012,'lampglass'); c.recess(prism([(1.99,.585),(1.95,.70),(1.78,.81),(1.50,.875),(1.50,.86),(1.765,.795),(1.925,.69),(1.965,.585)],'z',.35,1.0,'black',True),.016,'led'); c.recess(prism(round_poly(symx([(0,.36),(.62,.40),(.74,.30),(.60,.19),(0,.185)]),.03),'x',1.6,2.8,'black'),.07,'black'); c.recess(prism(round_poly([(-.42,.34),(-.62,.62),(-.90,.80),(-1.0,.78),(-.92,.50),(-.70,.34)],.03),'y',.6,1.3,'black',True),.08,'black')
    c.recess(prism(circ(.62,.78,.075),'x',-3,-1.95,'black',True),.012,'tail'); c.recess(prism(circ(.42,.78,.06),'x',-3,-1.95,'black',True),.012,'tail'); c.recess(prism(round_poly(symx([(0,.66),(.72,.66),(.70,.46),(0,.44)]),.03),'x',-3,-1.95,'black'),.05,'black'); gap(c,[(.62,.76),(.62,.40),(.50,.22),(-.12,.22),(-.30,.42),(-.44,.74)],'y',.55,1.3,True,False); gap(c,sym([(2.0,0),(1.94,.40),(1.1,.58),(.86,.40),(.84,0)]),'z',.4,1.0,False)
    P.append(c.finish()); W=[(.62,-.60,.80),(.70,-.30,.81),(.72,0,.815),(.70,.30,.81),(.62,.60,.80)]; T=[(.42,-.55,1.03),(.49,-.28,1.05),(.51,0,1.055),(.49,.28,1.05),(.42,.55,1.03)]
    o=obj_from(W+T,[(i,i+1,i+6,i+5) for i in range(4)],'ws',['clear'],smooth=True); P.append(o); P.append(limb(T,[.012,.012],'black',8)); [P.append(limb([W[i],T[i]],[.013,.013],'black',8)) for i in (0,4)]
    for sg in (1,-1): P.append(tube([(-.62,.10,1.02,.78,2.6,.33*sg),(-.70,.20,1.06,.78,2.6,.33*sg),(-1.0,.19,1.01,.78,2.5,.33*sg),(-1.45,.12,.93,.80,2.3,.33*sg),(-1.75,.03,.89,.82,2.1,.33*sg)],nu=26,nv=30,name='hump')); P.append(limb([(-.60,.20*sg,.86),(-.60,.20*sg,1.08),(-.60,.46*sg,1.08),(-.60,.46*sg,.86)],[.018,.018],'chrome',10)); P.append(bev(add_box((-.40,.33*sg,.70),(.12,.40,.52),'tan',rot=(0,-.25,0),bevel=0),.05,3)); P.append(bev(add_box((-.16,.33*sg,.48),(.44,.40,.12),'tan',bevel=0),.05,3)); P+=[]
    dr=driver(-.22,.55,.40); [setattr(o,'location',Vector(o.location)+Vector((0,.33,0))) for o in dr]; P+=dr; w=swheel(.24,.86,.165,.4); w.location=(.24,.33,.86); P.append(w); P.append(add_box((.45,0,.76),(.16,1.1,.07),'black',bevel=.02)); mirrors(P,.62,.93,.88,(.10,.11,.055),.76); P.append(plate([(2.40-.30*abs(y)**2.4,y) for y in np.linspace(-.90,.90,25)]+[(1.72,.93),(1.72,-.93)],'z',.095,.018,'carbon','split')); P.append(plate([(.93,.93),(-.93,.93),(-.93,1.02),(.93,.96)],'z',.10,.02,'carbon','skirt',True))
    for y in (-.6,-.3,0,.3,.6): P.append(plate([(-1.8,.13),(-2.42,.13),(-2.42,.26),(-2.0,.32)],'y',y,.012,'carbon','fin'))
    for y in (-.10,.10): tipped(P,[(-2.1,y,.52),(-2.44,y,.52)],.05,'chrome',.052)
    for o in P: mod(o); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); add_uv(o)
    return join(P,'body'),make_wheel(.345,.30,.245,0,'wheelF'),make_wheel(.358,.33,.250,0,'wheelR'),make_caliper(.245,.30)
SPY=dict(ax=1.36,rf=.345,rr=.358,trk=.845)
FIVE={'goliath':(TRU,lambda s:(truck2(s),)+std(s)),'rusty':(ROD,hotrod),'skarab':(BUG,buggy),'pixie':(PIX,pixie),'bolide':(BOL,cigar),'kivi':(BOX,boxrally),'cuneo':(WED,wedge),'voltra':(BUB,bubble),'serafina':(SPY,lambda s:spyder())}
def make5(k):
    mat('white',(.8,.8,.78),0,.6); mat('suita',(.55,.03,.02),0,.5); mat('suitb',(.85,.85,.83),0,.5); mat('tan',(.30,.15,.06),0,.6); mat('skin',(.50,.30,.20),0,.6); mat('denim',(.05,.08,.16),0,.8); mat('clear',(.1,.12,.14),0,.05); s,f=FIVE[k]; r=f(s)
    for q in [o for o in bpy.data.objects if o.name.startswith('ref')]: bpy.data.objects.remove(q,do_unlink=True)
    return r
def place3(s,wf,wr,cal):
    for ax,w,R,tr in ((s['ax'],wf,s['rf'],s.get('trf',s['trk'])),(-s['ax'],wr,s['rr'],s['trk'])):
        for sg in (1,-1): o=w.copy(); bpy.context.scene.collection.objects.link(o); o.location=(ax,tr*sg,R); o.rotation_euler=(0,0,0 if sg>0 else math.pi)
    wf.hide_render=wr.hide_render=cal.hide_render=True
if __name__=='__main__':
    import traceback
    for k in (sys.argv[1].split(',') if len(sys.argv)>1 else FIVE):
        try:
            reset(); std_mats(); r=make5(k); print(k,'built',sum(len(p.vertices)-2 for p in r[0].data.polygons),[round(x,2) for x in r[0].dimensions]); place3(FIVE[k][0],*r[1:]); h=r[0].dimensions[2]; z=h*.48; d=1.25 if k=='goliath' else .78 if k=='pixie' else 1
            studio(f'/home/claude/race/shots/{k}_a.png',res=(800,430),spp=12,cam=(5.2*d,4.2*d,1.5+h*.4),tgt=(0,0,z)); studio(f'/home/claude/race/shots/{k}_b.png',cam=(-5.2*d,3.9*d,1.7+h*.4),res=(800,430),spp=12,tgt=(0,0,z))
        except Exception: traceback.print_exc()
