import sys; sys.path.insert(0,'/home/claude/race/blender'); from carlib import *
O='/home/claude/race/site/'; reset(); MATS.clear(); rng=np.random.default_rng(5)
def tmat(name,tex,alpha):
    m=mat(name,(1,1,1),0,.8); nt=m.node_tree; nt.nodes.clear(); t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(O+tex); d=nt.nodes.new('ShaderNodeEmission'); vc=nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name='Color'; mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
    nt.links.new(t.outputs[0],mx.inputs[6]); nt.links.new(vc.outputs[0],mx.inputs[7]); nt.links.new(mx.outputs[2],d.inputs[0]); o=nt.nodes.new('ShaderNodeOutputMaterial')
    if alpha:
        tr=nt.nodes.new('ShaderNodeBsdfTransparent'); ms=nt.nodes.new('ShaderNodeMixShader'); nt.links.new(t.outputs[1],ms.inputs[0]); nt.links.new(tr.outputs[0],ms.inputs[1]); nt.links.new(d.outputs[0],ms.inputs[2]); nt.links.new(ms.outputs[0],o.inputs[0])
    else: nt.links.new(d.outputs[0],o.inputs[0])
tmat('bark','bark.jpg',False); tmat('spruce','spruce.png',True); tmat('leaf','leaf.png',True)
def build(name,cards,tubes,m):
    V=[];F=[];U=[];C=[];Nn=[];MI=[]
    for path,rad,k in tubes:
        P=np.array(path,float); b=len(V)
        for i,(p,r) in enumerate(zip(P,rad)):
            for j in range(k+1):
                a=2*math.pi*j/k; d=np.array([math.cos(a),math.sin(a),0]); V.append(p+d*r); Nn.append(d); U.append((j/k*2,p[2]/3)); C.append((.8,.8,.8))
        for i in range(len(P)-1):
            for j in range(k): F.append((b+i*(k+1)+j,b+i*(k+1)+j+1,b+(i+1)*(k+1)+j+1,b+(i+1)*(k+1)+j)); MI.append(0)
    for vs,fs,us,ns,cs in cards:
        b=len(V); V+=list(vs);U+=list(us);Nn+=list(ns);C+=list(cs); F+=[tuple(b+i for i in f) for f in fs]; MI+=[1]*len(fs)
    o=obj_from(V,F,name,['bark',m],MI,smooth=True); l=o.data.uv_layers.new(name='UVMap'); vi=[x.vertex_index for x in o.data.loops]; l.data.foreach_set('uv',np.array(U)[vi].ravel())
    a=o.data.color_attributes.new('Color','FLOAT_COLOR','POINT'); q=np.ones((len(V),4),np.float32); q[:,:3]=C; a.data.foreach_set('color',q.ravel()); o.data.color_attributes.active_color=a
    N=np.array(Nn); N/=np.linalg.norm(N,axis=1)[:,None]; o.data.normals_split_custom_set_from_vertices(N.tolist()); return o
def spruce(H=15,wh=24,per=6,R0=2.9):
    cards=[]
    for w in range(wh):
        t=w/(wh-1); z=1.0+(H-1.9)*t**.95; L=R0*(1-t)**.85+.55; off=rng.uniform(0,6.28); k=per if t<.8 else 4
        for j in range(k):
            a=off+2*math.pi*j/k+rng.normal(0,.15); l=L*rng.uniform(.85,1.15); d=np.array([math.cos(a),math.sin(a),0]); s=np.array([-d[1],d[0],0]); up=.25+.9*t; hw=l*.60
            roll=rng.normal(0,.5); s2=s*math.cos(roll)+np.array([0,0,1])*math.sin(roll)
            p0=np.array([0,0,z]); p1=p0+d*l*.55+np.array([0,0,l*(.55*up-.28)]); p2=p0+d*l+np.array([0,0,l*(.8*up-.62)])
            vs=[];us=[];ns=[];cs=[]
            for q,(p,v) in enumerate(((p0,.0),(p1,.55),(p2,1))):
                for sd in (-1,1): vs.append(p+s2*sd*hw); us.append((.5+.5*sd,v)); ns.append(d*(.5+.5*v)+np.array([0,0,.75])+s*sd*.35); g=(.38+.62*v)*(.72+.28*t); cs.append((g,g,g))
            cards.append((vs,[(0,1,3,2),(2,3,5,4)],us,ns,cs))
    for a in (0,1.57): # tip
        s=np.array([math.cos(a),math.sin(a),0]); p=np.array([0,0,H-1.6]); cards.append(([p-s*.55,p+s*.55,p+s*.55+(0,0,2.2),p-s*.55+(0,0,2.2)],[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],[(s*x+(0,0,.8)) for x in (-1,1,1,-1)],[(1,1,1)]*4))
    return build('spruce',cards,[([(0,0,-.6),(0,0,H*.5),(0,0,H-.6)],(.24,.13,.02),6)],'spruce')
def broad(H=12):
    cards=[];tubes=[([(0,0,-.6),(.1,.05,1.6),(.2,-.1,3.4),(.1,0,6)],(.34,.24,.19,.08),7)]
    blobs=[(np.array([0,0,H*.68]),np.array([3.5,3.5,3.3]),85)]
    for j in range(7):
        a=j*.9+rng.uniform(-.2,.2); c=np.array([math.cos(a)*2.7,math.sin(a)*2.7,H*rng.uniform(.42,.64)]); blobs.append((c,np.array([2.0,2.0,1.6])*rng.uniform(.9,1.2),26)); tubes.append(([(.15,0,2.6+j*.2),tuple(c*.5+np.array([0,0,1.6])),tuple(c)],(.12,.08,.03),4))
    cen=np.array([0,0,H*.55])
    for c,r,k in blobs:
        for i in range(k):
            u=rng.normal(size=3); u/=np.linalg.norm(u); p=c+u*r*rng.uniform(.62,1.0); n=(p-cen)*np.array([1,1,1.1]); n/=np.linalg.norm(n); f=u+rng.normal(0,.55,3); f/=np.linalg.norm(f); x=np.cross(f,rng.normal(size=3)); x/=np.linalg.norm(x); y=np.cross(f,x); s=rng.uniform(.85,1.35)
            rr=np.linalg.norm((p-cen)/np.array([4.7,4.7,4.8])); g=np.clip(.42+.62*rr**1.5,.4,1.05)*(.72+.28*np.clip((p[2]-3)/7,0,1))
            vs=[p-x*s-y*s,p+x*s-y*s,p+x*s+y*s,p-x*s+y*s]; cards.append((vs,[(0,1,2,3)],[(0,0),(1,0),(1,1),(0,1)],[n+(v-p)*.12+(0,0,.25) for v in vs],[(g,g,g)]*4))
    return build('broad',cards,tubes,'leaf')
ob=[spruce(),broad()]
print([len(o.data.polygons)*2 for o in ob])
# strip images from materials for export (textures are loaded by the page)
def render(o,path,H,W):
    sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=64; sc.cycles.use_denoising=False; sc.cycles.transparent_max_bounces=48; sc.cycles.max_bounces=3; sc.render.film_transparent=True; sc.view_settings.view_transform='Standard'
    if not sc.world: 
        w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=1.15
        cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co
    for q in ob: q.hide_render=q is not o
    co=sc.camera; co.data.ortho_scale=H; co.location=(0,-60,H/2-.0); co.rotation_euler=(math.pi/2,0,0); sc.render.resolution_y=768; sc.render.resolution_x=int(768*W/H); sc.render.image_settings.color_mode='RGBA'; sc.render.filepath=path; bpy.ops.render.render(write_still=True)
render(ob[0],'/tmp/imp0.png',15.6,10.4); render(ob[1],'/tmp/imp1.png',13,12)
for o in ob: o.hide_render=False
for m in MATS.values(): m.node_tree.nodes.clear(); b=m.node_tree.nodes.new('ShaderNodeBsdfPrincipled'); q=m.node_tree.nodes.new('ShaderNodeOutputMaterial'); m.node_tree.links.new(b.outputs[0],q.inputs[0])
bpy.ops.object.select_all(action='DESELECT')
for o in ob: o.select_set(True)
bpy.ops.export_scene.gltf(filepath=O+'trees.glb',export_format='GLB',use_selection=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_animations=False)
import cv2
sys.argv=['x']; 
def bleed(i):
    a=i[...,3]/255.; c=i[...,:3].astype(np.float32); done=a>.4; acc=np.where(done[...,None],c,0)
    for s in (2,5,14,40,120):
        w=done.astype(np.float32); cb=cv2.GaussianBlur(acc*w[...,None],(0,0),s); wb=cv2.GaussianBlur(w,(0,0),s); m=(~done)&(wb>.02); acc=np.where(m[...,None],cb/np.maximum(wb,1e-4)[...,None],acc); done=done|m
    return np.dstack([np.clip(acc,0,255),i[...,3]]).astype(np.uint8)
for k in (0,1):
    i=cv2.imread(f'/tmp/imp{k}.png',-1); i=cv2.resize(i,(512,768)); cv2.imwrite(O+f'imp{k}.png',bleed(i))
r=[cv2.imread(O+f'imp{k}.png',-1) for k in (0,1)]; cv2.imwrite('/home/claude/race/shots/imp.jpg',np.hstack([(a[...,:3]*(a[...,3:]/255.)+170*(1-a[...,3:]/255.)).astype(np.uint8) for a in r]+[a[...,:3] for a in r]))
