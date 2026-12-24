import sys; sys.path.insert(0,'/home/claude/race/blender'); import cv2; from carlib import *; from noise2 import *
O='/home/claude/race/site/'; rng=np.random.default_rng(11)
# palm frond texture
W,H=256,512; ss=3; i=np.zeros((H*ss,W*ss,4),np.float32); 
for k in range(74):
    t=.06+k/74*.93; y=H*ss*(1-t); L=W*ss*.47*np.sin(np.pi*min(1,t*1.02+.03))**.55*(1-.25*t)
    for sd in (-1,1):
        a=math.radians(rng.uniform(26,44)); e=(W*ss/2+sd*math.cos(a)*L*rng.uniform(.88,1.04),y-math.sin(a)*L*.85); g=rng.uniform(.62,1.22); cv2.fillPoly(i,[np.array([(W*ss/2,y-4*ss),(W*ss/2,y+3*ss),((W*ss/2+e[0])/2,(y+e[1])/2+3.4*ss),e,((W*ss/2+e[0])/2,(y+e[1])/2-2*ss)]).astype(np.int32)],(46*g,112*g,92*g,255),cv2.LINE_AA)
cv2.line(i,(W*ss//2,H*ss),(W*ss//2,int(H*ss*.03)),(60,120,130,255),4*ss,cv2.LINE_AA); i=cv2.resize(i,(W,H),interpolation=cv2.INTER_AREA); a_=i[...,3:]/255; c=np.where(a_>.05,i[...,:3]/np.maximum(a_,1e-3),(40,96,80)); cv2.imwrite(O+'palm.png',np.dstack([np.clip(c,0,255),i[...,3]]).astype(np.uint8))
reset(); MATS.clear(); 
for n,m in (('solid',.9),('bark',1),('palm',.8),('tuft',.9)): mat(n,(1,1,1),0,m)
def done(o,cols,uv,N=None):
    a=o.data.color_attributes.new('Color','FLOAT_COLOR','POINT'); q=np.ones((len(o.data.vertices),4),np.float32); q[:,:3]=cols; a.data.foreach_set('color',q.ravel()); o.data.color_attributes.active_color=a; l=o.data.uv_layers.new(name='UVMap'); vi=np.empty(len(o.data.loops),int); o.data.loops.foreach_get('vertex_index',vi); l.data.foreach_set('uv',np.asarray(uv,float)[vi].ravel())
    if N is not None: N=np.asarray(N,float); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; o.data.normals_split_custom_set_from_vertices(N.tolist())
# saguaro: ribbed columns with arms
V=[];F=[];C=[]
def col_(path,rad,ribs=9,k=36):
    P=np.array(smooth_poly(path,5,False)); n=len(P); R=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(rad)),rad); t=np.gradient(P,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; b=len(V)
    for j in range(n):
        u=np.cross(t[j],(0,1,0.01)); u/=np.linalg.norm(u); w=np.cross(t[j],u)
        for q in range(k): a=2*math.pi*q/k; rr=R[j]*(1+.13*math.cos(ribs*a)); V.append(P[j]+(u*math.cos(a)+w*math.sin(a))*rr); g=.62+.38*(.5+.5*math.cos(ribs*a)); C.append((.085*g,.150*g,.058*g))
    for j in range(n-1):
        for q in range(k): F.append((b+j*k+q,b+j*k+(q+1)%k,b+(j+1)*k+(q+1)%k,b+(j+1)*k+q))
    V.append(P[-1]+t[-1]*R[-1]*.5); C.append((.10,.16,.07)); 
    for q in range(k): F.append((b+(n-1)*k+q,b+(n-1)*k+(q+1)%k,len(V)-1))
col_([(0,0,-.3),(0,0,1.6),(.05,0,3.4),(.05,.02,5.2)],[.23,.27,.26,.23,.12]); col_([(.15,0,2.0),(.75,.1,2.1),(1.0,.12,2.6),(1.02,.12,4.1)],[.13,.17,.17,.16,.08],7,24); col_([(-.15,0,2.6),(-.65,-.15,2.75),(-.85,-.2,3.2),(-.86,-.2,4.3)],[.12,.15,.15,.14,.07],7,24)
o=obj_from(V,F,'cactus',['solid'],smooth=True); fix_normals(o); done(o,C,[(0,0)]*len(V))
# boulder
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1); o=bpy.context.object; o.name=o.data.name='boulder'; co=np.array([v.co for v in o.data.vertices]); n=fbm(co[:,0]*1.4+co[:,2]*.8+5,co[:,1]*1.4-co[:,2]*.9+3,4,8); q=np.sign(co)*np.abs(co)**.8; co=q*(.62+.75*n)[:,None]*np.array([1,.85,.72]); o.data.vertices.foreach_set('co',co.ravel()); o.data.materials.append(MATS['solid']); auto(o,.42); g=.7+.5*n; done(o,np.c_[g*.36,g*.17,g*.085],[(0,0)]*len(co))
# palm
V=[];F=[];C=[];U=[];N=[];MI=[]; P=np.array(smooth_poly([(0,0,-.4),(.15,0,2.4),(.55,.05,5.0),(1.1,.05,7.6)],4,False)); k=9
for j,p in enumerate(P):
    r=.24-.10*j/len(P)+(.018 if j%2 else 0)
    for q in range(k+1): a=2*math.pi*q/k; V.append(p+np.array([math.cos(a),math.sin(a),0])*r); N.append((math.cos(a),math.sin(a),0)); U.append((q/k*2,p[2]*.6)); C.append((.75,.68,.6))
for j in range(len(P)-1):
    for q in range(k): F.append((j*(k+1)+q,j*(k+1)+q+1,(j+1)*(k+1)+q+1,(j+1)*(k+1)+q)); MI.append(0)
top=P[-1]
for f in range(22):
    a=f*2.399; el=1.05-1.35*(f/21); L=rng.uniform(3.0,3.7); d=np.array([math.cos(a),math.sin(a),0]); s_=np.array([-d[1],d[0],0]); b=len(V); p=top.copy(); an=el; n_=6
    for j in range(n_+1):
        t=j/n_; wd=.62; V+=[p-s_*wd-np.array([0,0,.20])*math.sin(t*3),p+s_*wd-np.array([0,0,.20])*math.sin(t*3)]; U+=[(0,t),(1,t)]; g=(.55+.45*t)*(.62+.38*(1-f/21)); C+=[(g,g,g)]*2; nn=np.array([-math.sin(an)*d[0],-math.sin(an)*d[1],math.cos(an)])*1.0+np.array([0,0,.5]); N+=[nn-s_*.4,nn+s_*.4]; p=p+(d*math.cos(an)+np.array([0,0,1])*math.sin(an))*L/n_; an-=.30+.05*j
    for j in range(n_): F.append((b+2*j,b+2*j+1,b+2*j+3,b+2*j+2)); MI.append(1)
o=obj_from(V,F,'palm',['bark','palm'],MI,smooth=True); done(o,C,U,N)
# desert shrub
V=[];F=[];C=[];U=[];N=[]
for f in range(13):
    a=f*2.399; r=.34*math.sqrt(f/13); lean=rng.uniform(.2,.62)*(f>1); d=np.array([math.cos(a),math.sin(a),0]); s_=np.array([-d[1],d[0],0]); w=.55; h=rng.uniform(.7,1.05); p=d*r; b=len(V); tp=p+d*lean*h+np.array([0,0,h]); V+=[p-s_*w-(0,0,.08),p+s_*w-(0,0,.08),tp+s_*w,tp-s_*w]; U+=[(0,0),(1,0),(1,1),(0,1)]; N+=[d*.5+(0,0,.7)]*4; F.append((b,b+1,b+2,b+3)); g=rng.uniform(.8,1.15); C+=[(g*.7,g*.62,g*.6)]*2+[(g*1.25,g*1.05,g*.95)]*2
o=obj_from(V,F,'shrub',['tuft'],smooth=True); done(o,C,U,N)
bpy.ops.export_scene.gltf(filepath=O+'flora.glb',export_format='GLB',export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_animations=False)
print([ (o.name,len(o.data.polygons)) for o in bpy.data.objects])
