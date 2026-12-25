# Indian theme props: lorry, auto-rickshaw, chai stall, gateway, palace, stupa, cow, camel, flag pole.
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from carlib import *
OUT=os.path.join(HERE,'..','site','india'); os.makedirs(OUT,exist_ok=True)
reset(); MATS.clear()
for n in ('solid','art','glow'): mat(n,(1,1,1),0,.7)
def lin(h): h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255)**2.2) for i in (0,2,4))
C={k:lin(v) for k,v in dict(saffron='#e8730c',red='#b3161b',maroon='#6d1023',yellow='#f0b400',green='#137a45',leaf='#2f7d32',blue='#1350a8',sky='#2a8fc7',pink='#d6357a',cream='#efe3c8',white='#eeeae0',sand='#d9a866',sandd='#b27f45',black='#17171a',tyre='#1c1c1e',grey='#77797c',wood='#7a4f2b',dark='#0c0d10',gold='#d9a21b',clay='#a8512b',skin='#8a5a3b',steel='#a9adb2',glass='#10161c').items()}
class B:
    def __init__(s): s.V=[];s.F=[];s.C=[];s.U=[];s.M=[]
    def add(s,V,F,c,m=0,uv=None):
        b=len(s.V); s.V+=[tuple(v) for v in V]
        for k,f in enumerate(F):
            s.F.append(tuple(b+i for i in f)); s.C.append(C[c] if isinstance(c,str) else c); s.M.append(m); s.U.append(uv[k] if uv else [(0,0)]*len(f))
    def box(s,x0,x1,y0,y1,z0,z1,c,skip=''):
        V=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]; s.add(V,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],c)
    def art(s,P,r,m=1): # quad p0 bottom-left, p1 bottom-right, p2 top-right, p3 top-left seen from outside; r = atlas pixels
        x0,y0,x1,y1=[q/1024 for q in r]; s.add(P,[(0,1,2,3)],(1,1,1),m,[[(x0,1-y1),(x1,1-y1),(x1,1-y0),(x0,1-y0)]])
    def lathe(s,x,y,prof,c,k=16,ph=0,sx=1,sy=1):
        V=[];F=[]; n=len(prof)
        for r,z in prof:
            for j in range(k): a=2*math.pi*(j+ph)/k; V.append((x+r*math.cos(a)*sx,y+r*math.sin(a)*sy,z))
        for i in range(n-1):
            for j in range(k): F.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
        s.add(V,F,c)
    def cyl(s,p0,p1,r0,r1,c,k=8):
        p0,p1=np.array(p0,float),np.array(p1,float); t=p1-p0; t/=np.linalg.norm(t); u=np.cross(t,(0,0,1) if abs(t[2])<.9 else (1,0,0)); u/=np.linalg.norm(u); w=np.cross(t,u); V=[]
        for p,r in ((p0,r0),(p1,r1)): V+=[p+(u*math.cos(2*math.pi*j/k)+w*math.sin(2*math.pi*j/k))*r for j in range(k)]
        F=[(j,(j+1)%k,k+(j+1)%k,k+j) for j in range(k)]+[tuple(range(k-1,-1,-1)),tuple(range(k,2*k))]; s.add(V,F,c)
    def prism(s,poly,y0,y1,c,cf=None): # poly in x,z, counter-clockwise from -y
        n=len(poly); V=[(a,y0,b) for a,b in poly]+[(a,y1,b) for a,b in poly]; s.add(V,[tuple(range(n))],c); s.add(V,[tuple(range(2*n-1,n-1,-1))],c)
        for i in range(n): j=(i+1)%n; s.add([V[i],V[j],V[j+n],V[i+n]],[(3,2,1,0)],cf or c)
    def make(s,name,ang=.6,fix=False):
        o=obj_from(s.V,s.F,name,['solid','art','glow'],s.M); me=o.data; a=me.color_attributes.new('Color','FLOAT_COLOR','CORNER'); q=np.ones((len(me.loops),4),np.float32); u=np.zeros((len(me.loops),2)); k=0
        for p in me.polygons:
            for j,l in enumerate(p.loop_indices): q[l,:3]=s.C[p.index]; u[l]=s.U[p.index][j]
        a.data.foreach_set('color',q.ravel()); me.color_attributes.active_color=a; l=me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv',u.ravel()); 
        if fix: fix_normals(o)
        auto(o,ang); used=sorted(set(s.M)); 
        return o
def wheel(b,x,y,z,r,w,sg):
    b.cyl((x,y-w/2,z),(x,y+w/2,z),r,r,'tyre',18); b.cyl((x,y+sg*w/2,z),(x,y+sg*(w/2+.02),z),r*.6,r*.55,'red',14); b.cyl((x,y+sg*w/2,z),(x,y+sg*(w/2+.07),z),r*.22,r*.18,'yellow',8)
ART=dict(side=(0,0,1024,256),tail=(0,256,512,640),crown=(512,256,1024,448),chai=(512,448,1024,576),awn=(512,576,1024,640),frieze=(0,640,1024,768),cloth=(0,768,256,1024),jhar=(256,768,512,1024),flag=(512,768,896,1024),auto=(896,768,1024,1024))
# ---- decorated lorry
def lorry():
    b=B(); b.box(-4,4.1,-.55,.55,.62,.86,'black')
    for x in (3.05,-1.9,-3.0):
        for sg in (-1,1): wheel(b,x,sg*1.0,.52,.52,.34,sg)
    b.box(-4.05,2.15,-1.22,1.22,.98,2.75,'saffron'); b.box(-4.0,2.1,-1.12,1.12,2.75,2.78,'wood')
    for sg in (-1,1):
        y=sg*1.235; P=[(-4.0,y,1.02),(2.1,y,1.02),(2.1,y,2.70),(-4.0,y,2.70)]; b.art(P if sg<0 else [P[1],P[0],P[3],P[2]],ART['side'])
        for x in np.linspace(-4.0,2.1,8): b.box(x-.04,x+.04,min(sg*1.23,sg*1.29),max(sg*1.23,sg*1.29),.98,2.84,'yellow')
        b.box(-4.05,2.15,min(sg*1.2,sg*1.3),max(sg*1.2,sg*1.3),2.72,2.82,'red'); b.box(-3.6,-1.2,sg*1.1-.03,sg*1.1+.03,.95,1.0,'black')
        for x in np.arange(-3.6,2.0,.4): b.cyl((x,sg*1.2,.98),(x,sg*1.2,.72),.02,.045,'black',5)
    b.art([(-4.07,1.18,1.02),(-4.07,-1.18,1.02),(-4.07,-1.18,2.70),(-4.07,1.18,2.70)],ART['tail'])
    for sg in (-1,1): b.box(-4.12,-4.05,sg*1.0-.12,sg*1.0+.12,.80,.94,'red')
    # cab
    prof=[(2.3,.75),(4.12,.75),(4.18,1.35),(4.10,1.75),(3.92,2.72),(2.3,2.78)]; b.prism(prof,-1.18,1.18,'red','saffron')
    b.add([(4.115,-1.02,1.80),(4.115,1.02,1.80),(3.945,.98,2.62),(3.945,-.98,2.62)],[(0,1,2,3)],'glass'); b.box(4.02,4.07,-.03,.03,1.8,2.6,'yellow')
    for sg in (-1,1):
        P=[(2.75,sg*1.19,1.80),(3.85,sg*1.19,1.80),(3.72,sg*1.19,2.55),(2.75,sg*1.19,2.55)]; b.add(P,[(0,1,2,3) if sg<0 else (3,2,1,0)],'glass'); P=[(2.65,sg*1.195,1.0),(3.85,sg*1.195,1.0),(3.85,sg*1.195,1.7),(2.65,sg*1.195,1.7)]; b.add(P,[(0,1,2,3) if sg<0 else (3,2,1,0)],'green')
        b.cyl((4.15,sg*.85,1.2),(4.24,sg*.85,1.2),.17,.16,'cream',14); b.box(4.16,4.2,sg*.85-.24,sg*.85+.24,1.42,1.5,'yellow'); b.cyl((3.9,sg*1.2,2.3),(4.1,sg*1.5,2.3),.02,.02,'steel',5); b.box(4.05,4.12,sg*1.5-.1,sg*1.5+.1,2.0,2.4,'black')
    b.box(4.18,4.24,-.6,.6,1.0,1.4,'steel'); [b.box(4.235,4.25,y-.02,y+.02,1.02,1.38,'black') for y in np.linspace(-.5,.5,9)]; b.box(4.12,4.36,-1.2,1.2,.58,.84,'yellow'); [b.box(4.362,4.37,y-.13,y+.13,.6,.82,'black') for y in np.linspace(-1.0,1.0,5)]
    # crown over the cab
    b.box(2.25,4.05,-1.2,1.2,2.74,2.84,'yellow'); b.add([(3.98,-1.2,2.84),(3.98,1.2,2.84),(4.2,1.2,3.55),(4.2,-1.2,3.55),(3.9,-1.2,2.84),(3.9,1.2,2.84),(4.12,1.2,3.55),(4.12,-1.2,3.55)],[(7,6,5,4),(3,2,6,7),(0,3,7,4),(1,5,6,2)],'saffron'); b.art([(3.985,-1.2,2.84),(3.985,1.2,2.84),(4.205,1.2,3.55),(4.205,-1.2,3.55)],ART['crown'])
    for y in np.linspace(-1.1,1.1,9): b.lathe(4.16,y,[(.0,3.53),(.09,3.6),(.09,3.68),(.0,3.78)],('green','yellow','pink')[int(round((y+1.1)/.275))%3],6)
    # load: sacks
    for x in np.arange(-3.4,1.9,1.05):
        for y in (-.6,.6): b.lathe(x,y,[(.5,2.6),(.58,2.8),(.5,3.02),(.0,3.1)],'sand' if int((x+3.4)/1.05+y)%2 else 'sandd',8,.5,1.0,.95)
    return b.make('lorry')
def auto_():
    b=B(); [wheel(b,x,y,.26,.26,.12,1 if y>=0 else -1) for x,y in ((1.05,0),(-.75,.56),(-.75,-.56))]
    low=[(-1.25,.35),(1.0,.35),(1.28,.62),(1.18,1.05),(.72,1.12),(.62,.62),(-.25,.62),(-.32,1.02),(-1.28,1.02)]
    b.prism(low[:4]+[(.80,1.12),(.70,.60),(-.25,.60),(-.32,1.02),(-1.28,1.02)],-.64,.64,'green','green')
    b.box(-1.29,-.3,-.66,.66,.98,1.05,'yellow'); b.box(-1.2,-.35,-.5,.5,1.03,1.12,'maroon'); b.box(-1.24,-1.08,-.52,.52,1.1,1.5,'maroon')
    cano=[(-1.32,1.02),(-1.16,1.02),(-1.12,1.62),(.62,1.70),(.90,1.10),(.98,1.10),(.76,1.80),(.55,1.88),(-1.12,1.80),(-1.30,1.62)]; b.prism(cano[:4]+[(.62,1.70),(.70,1.82),(.55,1.88),(-1.12,1.80),(-1.30,1.62)],-.66,.66,'yellow','yellow')
    for sg in (-1,1): b.cyl((1.0,sg*.6,1.05),(.62,sg*.6,1.76),.028,.028,'black',6); b.cyl((-.3,sg*.62,1.0),(-.3,sg*.62,1.76),.024,.024,'black',6); b.cyl((1.0,sg*.62,1.1),(1.1,sg*.8,1.25),.012,.012,'black',5); b.box(1.08,1.11,sg*.8-.05,sg*.8+.05,1.2,1.36,'black')
    b.add([(1.03,-.56,1.08),(1.03,.56,1.08),(.68,.56,1.72),(.68,-.56,1.72)],[(0,1,2,3)],'glass'); b.add([(1.02,-.56,1.08),(1.02,.56,1.08),(.67,.56,1.72),(.67,-.56,1.72)],[(3,2,1,0)],'glass'); b.cyl((1.24,0,.86),(1.32,0,.86),.12,.11,'cream',12); b.box(1.14,1.3,-.5,.5,.42,.50,'black')
    b.art([(-1.335,.6,1.08),(-1.335,-.6,1.08),(-1.315,-.6,1.60),(-1.315,.6,1.60)],ART['auto']); [b.box(-1.31,-1.28,sg*.55-.06,sg*.55+.06,.7,.82,'red') for sg in (-1,1)]
    man(b,.28,0,.62,'sand','white',seat=1); return b.make('auto')
def man(b,x,y,z,top,leg,seat=0,turban='saffron',yaw=0):
    h=0 if seat else .82
    if seat: [b.cyl((x-.1,y+s*.1,z+.12),(x+.32,y+s*.1,z+.12),.08,.07,leg,6) for s in (-1,1)]
    else: [b.cyl((x,y+s*.09,z),(x,y+s*.09,z+.85),.07,.09,leg,6) for s in (-1,1)]
    zz=z+(.08 if seat else .62); b.lathe(x,y,[(.20,zz),(.18,zz+.35),(.21,zz+.62),(.08,zz+.72)],top,8,0,.75,1.05); [b.cyl((x,y+s*.22,zz+.6),(x+.22,y+s*.2,zz+.28),.05,.045,top,6) for s in (-1,1)]
    b.lathe(x,y,[(.0,zz+.68),(.09,zz+.74),(.105,zz+.84),(.08,zz+.94),(.0,zz+.98)],'skin',8); b.lathe(x-.01,y,[(.115,zz+.86),(.16,zz+.92),(.13,zz+1.02),(.0,zz+1.06)],turban,8)
def stall():
    b=B(); b.box(-1.5,1.5,-.35,.35,0,.95,'blue'); b.art([(-1.5,-.36,.05),(1.5,-.36,.05),(1.5,-.36,.90),(-1.5,-.36,.90)],ART['frieze']); b.box(-1.6,1.6,-.5,.45,.95,1.02,'wood')
    for x in (-1.75,1.75):
        for y,h in ((-1.25,2.25),(1.35,2.75)): b.cyl((x,y,0),(x,y,h),.05,.045,'wood',7)
    b.add([(-2.0,-1.6,2.12),(2.0,-1.6,2.12),(2.0,1.55,2.86),(-2.0,1.55,2.86)],[(3,2,1,0)],'cream'); b.art([(-2.0,-1.6,2.14),(2.0,-1.6,2.14),(2.0,1.55,2.88),(-2.0,1.55,2.88)],ART['awn']); b.art([(-2.0,-1.62,1.9),(2.0,-1.62,1.9),(2.0,-1.60,2.14),(-2.0,-1.60,2.14)],ART['awn'])
    b.box(-1.55,1.55,-1.52,-1.46,2.28,3.05,'maroon'); b.art([(-1.5,-1.53,2.32),(1.5,-1.53,2.32),(1.5,-1.53,3.02),(-1.5,-1.53,3.02)],ART['chai'])
    b.box(-1.7,1.7,1.25,1.31,0,2.5,'green'); [b.box(-1.5,1.5,1.0,1.28,z,z+.04,'wood') for z in (1.35,1.8)]
    for i,x in enumerate(np.linspace(-1.35,1.35,11)): 
        for z in (1.39,1.84): b.lathe(x,1.12,[(.07,z),(.075,z+.2),(.05,z+.25),(.0,z+.26)],('red','yellow','green','sky','pink')[(i+int(z*3))%5],7)
    b.lathe(-.85,-.05,[(.12,1.02),(.2,1.08),(.21,1.2),(.12,1.34),(.03,1.37),(.03,1.42),(.0,1.43)],'steel',12); b.cyl((-1.02,-.05,1.16),(-1.24,-.05,1.36),.03,.02,'steel',6)
    b.lathe(-.2,0,[(.2,1.02),(.24,1.16),(.23,1.18),(.0,1.13)],'black',12); [b.cyl((x,-.3,1.02),(x,-.3,1.12),.035,.045,'clay',7) for x in np.linspace(.25,1.25,8)]
    for x,y in ((2.35,.3),(2.7,-.15),(2.35,-.55)): b.lathe(x,y,[(.12,0),(.27,.16),(.28,.3),(.14,.46),(.17,.54),(.0,.54)],'clay',12)
    b.box(-1.4,1.4,-1.42,-1.1,.42,.47,'wood'); [b.box(x-.04,x+.04,-1.4,-1.12,0,.42,'wood') for x in (-1.25,1.25)]
    man(b,-.4,.75,0,'white','white',turban='pink'); man(b,2.1,-1.3,0,'saffron','cream',turban='red'); man(b,-2.15,-.9,0,'sky','white',turban='yellow'); return b.make('stall')
DOME=[(1.0,0),(1.1,.16),(1.13,.42),(1.02,.78),(.74,1.1),(.4,1.34),(.16,1.5),(.07,1.66),(.0,1.68)]
def dome(b,x,y,z,r,c,k=16): b.lathe(x,y,[(q*r,z+h*r) for q,h in DOME],c,k); b.lathe(x,y,[(.05*r,z+1.62*r),(.13*r,z+1.78*r),(.05*r,z+1.9*r),(.0,z+2.25*r)],'gold',8)
def chhatri(b,x,y,z,r,c,cd,k=8):
    b.lathe(x,y,[(r*1.05,z),(r*1.05,z+.12*r),(.0,z+.12*r)],c,k,.5)
    for j in range(k): a=2*math.pi*(j+.5)/k; b.cyl((x+math.cos(a)*r*.85,y+math.sin(a)*r*.85,z+.1*r),(x+math.cos(a)*r*.85,y+math.sin(a)*r*.85,z+1.35*r),.075*r,.065*r,c,6)
    b.lathe(x,y,[(.0,z+1.30*r),(1.42*r,z+1.26*r),(1.42*r,z+1.33*r),(.95*r,z+1.50*r),(.92*r,z+1.62*r)],c,16); dome(b,x,y,z+1.6*r,r*.86,cd)
def cusp(w,h,n=9,lobes=7): # underside of a cusped arch, from left to right
    P=[]; 
    for k in range(lobes):
        for t in np.linspace(0,1,n,endpoint=False): a=math.pi*(1-(k+t)/lobes); q=1-.085*math.sin(math.pi*t); P.append((w*math.cos(a)*q,h*math.sin(a)**.8*q))
    P.append((w,0)); return P
SPAN=13.6
def gate():
    b=B(); W=SPAN; T=1.5
    for sg in (-1,1):
        x=sg*(W+T); b.box(x-T-.15,x+T+.15,-T-.15,T+.15,-3,1.0,'sandd'); b.box(x-T,x+T,-T,T,1.0,8.4,'sand')
        for z in (1.0,4.55,8.0): b.box(x-T-.12,x+T+.12,-T-.12,T+.12,z,z+.18,'cream')
        for y,s in ((-T-.02,1),(T+.02,-1)):
            for z in (1.35,4.85): b.art([(x-s*1.1,y,z),(x+s*1.1,y,z),(x+s*1.1,y,z+3.0),(x-s*1.1,y,z+3.0)],ART['jhar'])
        for s in (-1,1): X=x+s*(T+.02); [b.art([(X,-s*1.1,z),(X,s*1.1,z),(X,s*1.1,z+3.0),(X,-s*1.1,z+3.0)],ART['jhar']) for z in (1.35,4.85)]
        b.lathe(x,0,[(.0,8.4),(2.9,8.35),(2.9,8.5),(2.0,8.9)],'cream',4,.5); chhatri(b,x,0,8.8,1.55,'cream','red')
    c=cusp(W,1.9); z0=6.3; top=9.4; V=[];F=[] # spandrel: arch below, frieze above
    for y in (-.8,.8):
        for x,z in c: V+=[(x,y,z0+z),(x,y,top)]
    n=len(c)
    for i in range(n-1): a=2*i; b_=2*n+2*i; F+=[(a,a+2,a+3,a+1),(b_+1,b_+3,b_+2,b_),(a,b_,b_+2,a+2),(a+1,a+3,b_+3,b_+1)]
    b.add(V,F,'sand')
    for y,s in ((-.83,1),(.83,-1)): b.art([(-s*W*.98,y,8.0+.2),(s*W*.98,y,8.2),(s*W*.98,y,9.3),(-s*W*.98,y,9.3)],ART['frieze'])
    b.box(-W,W,-1.05,1.05,9.35,9.6,'cream')
    for i,x in enumerate(np.linspace(-W+1.5,W-1.5,9)):
        if i==4: chhatri(b,x,0,9.6,1.35,'cream','saffron')
        else: b.lathe(x,0,[(.45,9.6),(.45,10.0)],'cream',8,.5); dome(b,x,0,10.0,.42,'red' if i%2 else 'saffron',12)
    return b.make('gate')
def palace():
    b=B()
    def block(x0,x1,y0,y1,z0,z1,c,win=4.2):
        b.box(x0,x1,y0,y1,z0,z1,c); b.box(x0-.35,x1+.35,y0-.35,y1+.35,z1-.5,z1,'cream')
        for y,s,X0,X1 in ((y0-.05,1,x0,x1),(y1+.05,-1,x0,x1)):
            n=max(1,int((X1-X0)/win)); w=(X1-X0)/n
            for f in range(max(1,int((z1-z0-.8)/4.6))):
                for i in range(n): a=X0+(i+.5)*w; z=z0+.5+f*4.6; b.art([(a-s*1.45,y,z),(a+s*1.45,y,z),(a+s*1.45,y,z+3.9),(a-s*1.45,y,z+3.9)],ART['jhar'])
        for x,s in ((x0-.05,-1),(x1+.05,1)):
            n=max(1,int((y1-y0)/win)); w=(y1-y0)/n
            for f in range(max(1,int((z1-z0-.8)/4.6))):
                for i in range(n): a=y0+(i+.5)*w; z=z0+.5+f*4.6; b.art([(x,a-s*1.45,z),(x,a+s*1.45,z),(x,a+s*1.45,z+3.9),(x,a-s*1.45,z+3.9)],ART['jhar'])
    b.box(-37,37,-15,15,-12,1.5,'sandd'); block(-34,34,-12,12,1.5,12,'sand'); block(-20,20,-9,9,12,21.5,'sand'); block(-9,9,-7,7,21.5,30,'sand')
    for sx in (-1,1):
        for sy in (-1,1): b.lathe(sx*34,sy*12,[(4,-10),(4,16.5),(4.6,17),(4.6,17.6),(.0,17.6)],'sand',12); chhatri(b,sx*34,sy*12,17.6,3.2,'cream','red'); chhatri(b,sx*20,sy*9,21.5,2.2,'cream','saffron'); chhatri(b,sx*9,sy*7,30,1.5,'cream','saffron')
        for x in (24,29): chhatri(b,sx*x,-9.5,12,1.5,'cream','red')
    b.lathe(0,0,[(5.6,30),(5.6,32),(5.9,32.2)],'cream',20); dome(b,0,0,32.2,5.2,'red',24)
    for s,y in ((1,-12.4),(-1,12.4)): b.box(-5,5,min(y,y-s*1.2),max(y,y-s*1.2),1.5,14.5,'cream'); Y=y-s*1.25; c=[(x*3.4,z*3.0) for x,z in cusp(1,1)]; P=[(-3.4,2)]+[(x,8+z) for x,z in c]+[(3.4,2)]; b.add([(x,Y,z) for x,z in P],[tuple(range(len(P)-1,-1,-1)) if s>0 else tuple(range(len(P)))],'dark')
    return b.make('palace')
def stupa():
    b=B(); [b.box(-r,r,-r,r,z,z+.55,'white') for r,z in ((3.1,-1.5),(3.1,-.4),(2.6,.15),(2.1,.7))]; b.box(-3.15,3.15,-3.15,3.15,.05,.16,'red'); b.box(-2.15,2.15,-2.15,2.15,1.2,1.3,'saffron')
    b.lathe(0,0,[(1.35,1.3),(1.7,1.7),(1.85,2.4),(1.6,3.1),(1.0,3.6),(.7,3.75)],'white',24); b.box(-.62,.62,-.62,.62,3.7,4.35,'gold'); b.box(-.72,.72,-.72,.72,4.35,4.45,'red')
    b.lathe(0,0,[z for i in range(9) for z in ((.52-.045*i,4.45+.2*i),(.52-.045*i,4.58+.2*i),(.42-.04*i,4.6+.2*i))]+[(.0,6.3)],'gold',14); b.lathe(0,0,[(.0,6.2),(.45,6.25),(.3,6.4),(.0,6.75)],'gold',12); return b.make('stupa')
def pole():
    b=B(); b.lathe(0,0,[(.3,-.6),(.3,.25),(.12,.3),(.06,.4),(.045,8.9),(.09,8.95),(.09,9.05),(.0,9.12)],'cream',10); return b.make('pole')
# ---- animals from metaballs
def animal(name,balls,res,paint,extra,dec):
    for o in list(bpy.data.objects):
        if o.type=='META': bpy.data.objects.remove(o)
    mb=bpy.data.metaballs.new(name); mb.resolution=res; mb.threshold=.35; o=bpy.data.objects.new(name+'m',mb); bpy.context.scene.collection.objects.link(o)
    def cap(p,q,r0,r1):
        p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); n=max(2,int(L/(min(r0,r1)*.42))+1)
        for t in np.linspace(0,1,n): e=mb.elements.new(); e.co=p+(q-p)*t; e.radius=(r0+(r1-r0)*t)*1.42
    for z in balls: cap(*z)
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); q=bpy.data.objects.new(name+'q',me); bpy.context.scene.collection.objects.link(q)
    m=q.modifiers.new('d','DECIMATE'); m.ratio=min(1,dec/max(1,len(me.polygons)*2)); me=bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(q)
    b=B(); V=np.array([v.co for v in me.vertices]); F=[tuple(p.vertices) for p in me.polygons]; off=len(b.V); b.V+=[tuple(v) for v in V]
    for f in F: c=V[list(f)].mean(0); b.F.append(f); b.C.append(paint(c)); b.M.append(0); b.U.append([(0,0)]*len(f))
    extra(b); print(name,len(me.polygons)); return b.make(name,1.2)
def ring(b,c,R,r,cols,tilt,n=16):
    for i in range(n): a=2*math.pi*i/n; p=np.array([math.sin(tilt)*math.sin(a)*R,math.cos(a)*R*.72,math.cos(tilt)*math.sin(a)*R])+c; b.lathe(p[0],p[1],[(.0,p[2]-r),(r,p[2]-r*.4),(r,p[2]+r*.4),(.0,p[2]+r)],cols[i%len(cols)],6)
def saddle(b,x0,x1,top,yw,drop): # cloth over the back, painted from the atlas
    n=9; P=[]; 
    for i in range(n): a=-1.25+2.5*i/(n-1); P.append((yw*math.sin(a)*1.02,top-drop*(1-math.cos(a))))
    for i in range(n-1): u0,u1=i/(n-1)*256,(i+1)/(n-1)*256; (y0,z0),(y1,z1)=P[i],P[i+1]; b.art([(x0,y0,z0),(x1,y0,z0),(x1,y1,z1),(x0,y1,z1)],(0,1024-u1,256,1024-u0))
def cow():
    legs=[((x,s*.2,.72),(x+dx,s*.2,.36),.105,.062) for x,dx in ((.52,.02),(-.58,-.06)) for s in (-1,1)]+[((x+dx,s*.2,.36),(x+dx*.4,s*.2,.03),.060,.055) for x,dx in ((.52,.02),(-.58,-.06)) for s in (-1,1)]
    balls=[((-.6,0,1.0),(.45,0,.98),.33,.33),((.48,0,1.27),(.40,0,1.30),.17,.15),((.62,0,1.05),(.95,0,1.32),.21,.13),((.92,0,1.36),(1.24,0,1.17),.13,.085),((.62,0,.80),(.55,0,.66),.13,.08),((-.9,0,1.1),(-.94,0,.5),.03,.03)]+legs+[((.95,s*.12,1.38),(.90,s*.31,1.33),.045,.05) for s in (-1,1)]
    def paint(c):
        if c[2]<.09: return C['black']
        if c[0]>1.24: return lin('#8d6f62')
        if c[0]<-.88 and c[2]<.62: return C['black']
        return tuple(np.array(lin('#e6dfd0'))*(.80+.2*min(1,c[2]/1.1)))
    def ex(b):
        for s in (-1,1): b.cyl((.93,s*.09,1.47),(.90,s*.19,1.66),.034,.026,'saffron',7); b.cyl((.90,s*.19,1.66),(.97,s*.16,1.84),.026,.008,'green',7); b.lathe(1.09,s*.105,[(.0,1.29),(.022,1.31),(.0,1.33)],'black',6)
        ring(b,np.array([.74,0,1.10]),.30,.052,['saffron','yellow'],-.55,20); saddle(b,-.55,.28,1.375,.42,.62)
    return animal('cow',balls,.055,paint,ex,3400)
def camel():
    legs=[((x,s*.24,1.35),(x+dx,s*.22,.72),.13,.075) for x,dx in ((.62,.04),(-.62,-.10)) for s in (-1,1)]+[((x+dx,s*.22,.72),(x+dx*.3,s*.22,.05),.075,.062) for x,dx in ((.62,.04),(-.62,-.10)) for s in (-1,1)]
    balls=[((-.6,0,1.62),(.55,0,1.58),.36,.35),((-.12,0,1.98),(-.06,0,2.12),.27,.16),((.72,0,1.6),(1.12,0,1.42),.24,.17),((1.12,0,1.42),(1.42,0,1.75),.17,.14),((1.42,0,1.75),(1.52,0,2.35),.135,.115),((1.52,0,2.42),(1.92,0,2.28),.13,.085),((-.95,0,1.6),(-1.02,0,1.05),.032,.03)]+legs+[((1.47,s*.08,2.48),(1.42,s*.12,2.58),.035,.03) for s in (-1,1)]
    paint=lambda c: tuple(np.array(lin('#b98a55'))*(.72+.28*min(1,c[2]/1.9)))
    def ex(b): ring(b,np.array([1.22,0,1.52]),.27,.05,['pink','yellow','green'],-.5,16); saddle(b,-.55,.42,2.05,.47,.75); b.lathe(-.08,0,[(.30,2.02),(.32,2.12),(.2,2.2),(.0,2.24)],'red',12,0,1.2,.9)
    return animal('camel',balls,.07,paint,ex,3400)
objs=[lorry(),auto_(),stall(),gate(),palace(),stupa(),pole(),cow(),camel()]
for o in objs: print(o.name,len(o.data.vertices),len(o.data.polygons),[round(d,1) for d in o.dimensions])
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'india.blend'))
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,'india.glb'),export_format='GLB',export_yup=True,export_apply=False,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_animations=False,export_extras=False)
print('glb',os.path.getsize(os.path.join(OUT,'india.glb'))/1e6)
