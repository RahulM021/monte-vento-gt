import bpy, numpy as np, math, sys
sys.path.insert(0,'/home/claude/race/blender'); from noise2 import *
W=int(sys.argv[1]); S=int(sys.argv[2]); out=sys.argv[3]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
TH=sys.argv[5]; MESA=TH=='mesa'; AZ,EL=[math.radians(q) for q in ((168,13) if MESA else (200,11))]
sun=np.array([math.cos(EL)*math.cos(AZ),math.cos(EL)*math.sin(AZ),math.sin(EL)])
# mountains
na,nr=3000,300; a=np.linspace(0,2*math.pi,na,endpoint=False); r=1500*(14000/1500)**np.linspace(0,1,nr)
A,R=np.meshgrid(a,r); X=R*np.cos(A);Y=R*np.sin(A)
big=fbm(np.cos(A)*1.6+5,np.sin(A)*1.6+9,3,3)
env=np.clip((R-1500)/3200,0,1)**1.4*np.clip((14500-R)/5000,0,1)
Z=(ridged(X/3300+3,Y/3300+8,8,11)*.82+.18*ridged(X/900+3,Y/900+8,6,17))*(1150+2300*np.clip(big*1.9-.45,0,1))*env+fbm(X/900,Y/900,5,5)*150*np.clip((R-1500)/900,0,1)-25
if MESA:
    q=fbm(X/2300+3.3,Y/2300+8.2,5,31)+.02*(fbm(X/190,Y/190,3,5)-.5); st=lambda a,b:(lambda t:t*t*(3-2*t))(np.clip((q-a)/(b-a),0,1)); Z=(st(.50,.522)*260+st(.56,.576)*240+st(.61,.628)*300)*np.clip((R-1700)/1500,0,1)*(1+R/9000)+fbm(X/600,Y/600,5,5)*70-25
else: Z=Z*1.05
V=np.c_[X.ravel(),Y.ravel(),Z.ravel()]; I=np.arange(na*nr).reshape(nr,na); J=np.roll(I,-1,1)
F=np.stack([I[:-1],J[:-1],J[1:],I[1:]],-1).reshape(-1,4)
me=bpy.data.meshes.new('mtn'); me.from_pydata(V.tolist(),[],F.tolist()); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.update()
o=bpy.data.objects.new('mtn',me); sc.collection.objects.link(o)
def N(nt,t,**k):
    n=nt.nodes.new(t)
    for a,b in k.items(): setattr(n,a,b)
    return n
def math_(nt,op,a,b=None,clamp=False):
    n=N(nt,'ShaderNodeMath',operation=op,use_clamp=clamp)
    for i,v in enumerate((a,b)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: nt.links.new(v,n.inputs[i])
    return n.outputs[0]
def mix(nt,f,a,b):
    n=N(nt,'ShaderNodeMix',data_type='RGBA'); 
    if isinstance(f,(int,float)): n.inputs[0].default_value=f
    else: nt.links.new(f,n.inputs[0])
    for i,v in ((6,a),(7,b)):
        if isinstance(v,tuple): n.inputs[i].default_value=(*v,1)
        else: nt.links.new(v,n.inputs[i])
    return n.outputs[2]
def smooth(nt,v,lo,hi):
    n=N(nt,'ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); nt.links.new(v,n.inputs[0]); n.inputs[1].default_value=lo; n.inputs[2].default_value=hi; return n.outputs[0]
m=bpy.data.materials.new('m'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
geo=N(nt,'ShaderNodeNewGeometry'); sp=N(nt,'ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'],sp.inputs[0]); sn=N(nt,'ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Normal'],sn.inputs[0])
def noise(scale,det=8,rough=.6,vec=None):
    n=N(nt,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rough; nt.links.new(vec or geo.outputs['Position'],n.inputs['Vector']); return n.outputs[0]
n1=noise(.0016); n2=noise(.009,9,.72); n3=noise(.05,4,.7)
forest=mix(nt,n3,(.012,.028,.011),(.045,.075,.026)); meadow=mix(nt,n1,(.11,.14,.045),(.17,.16,.06)); rock=mix(nt,n2,(.075,.072,.07),(.27,.25,.23)); snow=(.80,.84,.90)
h=math_(nt,'ADD',sp.outputs[2],math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',n1,.5),900)); hs=math_(nt,'ADD',sp.outputs[2],math_(nt,'MULTIPLY',math_(nt,'SUBTRACT',n2,.5),500))
if MESA:
    wv=N(nt,'ShaderNodeMapRange'); band=noise(1,4,.6,(lambda cx:(nt.links.new(sp.outputs[2],cx.inputs[2]),cx.outputs[0])[1])(N(nt,'ShaderNodeCombineXYZ')))
    zc=N(nt,'ShaderNodeCombineXYZ'); nt.links.new(math_(nt,'MULTIPLY',sp.outputs[2],.035),zc.inputs[2]); band=noise(1.0,5,.65,zc.outputs[0])
    rk=mix(nt,smooth(nt,band,.38,.62),(.17,.055,.025),(.46,.19,.09)); sandc=mix(nt,n1,(.36,.19,.09),(.46,.28,.15)); c=mix(nt,smooth(nt,sn.outputs[2],.93,.78),sandc,rk)
else:
  c=mix(nt,smooth(nt,n2,.44,.54),meadow,forest)
  c=mix(nt,math_(nt,'MAXIMUM',smooth(nt,h,520,1000),smooth(nt,sn.outputs[2],.70,.52)),c,rock)
  c=mix(nt,math_(nt,'MULTIPLY',smooth(nt,hs,1150,1600),smooth(nt,sn.outputs[2],.45,.66)),c,snow)
  c=mix(nt,math_(nt,'MULTIPLY',smooth(nt,n2,.36,.50),smooth(nt,sn.outputs[2],.42,.62)),c,(.78,.83,.90))
d=N(nt,'ShaderNodeBsdfDiffuse'); nt.links.new(c,d.inputs[0])
b=N(nt,'ShaderNodeBump'); b.inputs['Strength'].default_value=.8; b.inputs['Distance'].default_value=130; nt.links.new(n2,b.inputs['Height']); nt.links.new(b.outputs[0],d.inputs['Normal'])
cam_=N(nt,'ShaderNodeCameraData'); ha=math_(nt,'SUBTRACT',1,math_(nt,'EXPONENT',math_(nt,'MULTIPLY',cam_.outputs['View Distance'],-1/(9500 if MESA else 13000))))
ha=math_(nt,'MULTIPLY',ha,smooth(nt,sp.outputs[2],2600,-200)); ha=math_(nt,'ADD',ha,.05,True)
e=N(nt,'ShaderNodeEmission'); e.inputs[0].default_value=(1.0,.62,.36,1) if MESA else (.80,.72,.82,1); e.inputs[1].default_value=.80 if MESA else .85
ms=N(nt,'ShaderNodeMixShader'); nt.links.new(ha,ms.inputs[0]); nt.links.new(d.outputs[0],ms.inputs[1]); nt.links.new(e.outputs[0],ms.inputs[2])
ou=N(nt,'ShaderNodeOutputMaterial'); nt.links.new(ms.outputs[0],ou.inputs[0]); me.materials.append(m)
# ground disc so lower hemisphere is grass-coloured
bpy.ops.mesh.primitive_circle_add(vertices=64,radius=2600,fill_type='NGON',location=(0,0,-30)); g=bpy.context.object
gm=bpy.data.materials.new('g'); gm.use_nodes=True; bs=next(n for n in gm.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); bs.inputs['Base Color'].default_value=((.30,.17,.09,1) if MESA else (.72,.76,.84,1)); bs.inputs['Roughness'].default_value=1; g.data.materials.append(gm)
# world
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; nt=w.node_tree; nt.nodes.clear()
sky=N(nt,'ShaderNodeTexSky'); print([i.identifier for i in sky.bl_rna.properties['sky_type'].enum_items])
sky.sky_type='MULTIPLE_SCATTERING'; sky.sun_disc=False; sky.sun_elevation=EL; sky.sun_rotation=math.pi/2-AZ; sky.air_density=1.0
try: sky.aerosol_density=2.6 if MESA else 1.1
except Exception: pass
tc=N(nt,'ShaderNodeTexCoord'); sx=N(nt,'ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); z=math_(nt,'MAXIMUM',sx.outputs[2],0.0)
def plane(k,off=(0,0),st=(1,1)):
    dz=math_(nt,'ADD',z,k); cx=N(nt,'ShaderNodeCombineXYZ')
    nt.links.new(math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'DIVIDE',sx.outputs[0],dz),st[0]),off[0]),cx.inputs[0]); nt.links.new(math_(nt,'ADD',math_(nt,'MULTIPLY',math_(nt,'DIVIDE',sx.outputs[1],dz),st[1]),off[1]),cx.inputs[1]); return cx.outputs[0]
def wn(vec,scale,det,rough,dist=0):
    n=N(nt,'ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=det; n.inputs['Roughness'].default_value=rough; n.inputs['Distortion'].default_value=dist; nt.links.new(vec,n.inputs['Vector']); return n.outputs[0]
# cumulus layer: density and a sun-offset density for shading
p0=plane(.10,(3.1,7.7)); p1=plane(.10,(3.1+sun[0]*.09,7.7+sun[1]*.09))
d0=wn(p0,.95,12,.56,.25); d1=wn(p1,.95,12,.56,.25); cov=wn(plane(.10,(20,4)),.35,3,.5)
th=math_(nt,'SUBTRACT',.75 if MESA else .66,math_(nt,'MULTIPLY',cov,.30))
dens=smooth(nt,math_(nt,'SUBTRACT',d0,th),.0,.085); lit=smooth(nt,math_(nt,'SUBTRACT',d1,d0),.06,-.075); thick=smooth(nt,math_(nt,'SUBTRACT',d0,th),.04,.20)
cc=mix(nt,lit,*(((.62,.40,.36),(2.2,1.45,.85)) if MESA else ((.56,.54,.68),(1.9,1.45,1.25)))); cc=mix(nt,math_(nt,'MULTIPLY',thick,.45),cc,(.66,.42,.38) if MESA else (.56,.54,.66))
cir=wn(plane(.22,(1,2),(.5,1.6)),1.1,10,.62,1.2); cird=math_(nt,'MULTIPLY',smooth(nt,cir,.50,.80),.55)
hz=smooth(nt,z,.015,.13)
bg0=N(nt,'ShaderNodeVectorMath',operation='SCALE'); nt.links.new(sky.outputs[0],bg0.inputs[0]); bg0.inputs['Scale'].default_value=float(sys.argv[4]) if len(sys.argv)>4 else .12
cl=mix(nt,math_(nt,'MULTIPLY',cird,hz),bg0.outputs[0],(1.7,1.15,.80) if MESA else (1.5,1.15,1.05)); cl=mix(nt,math_(nt,'MULTIPLY',dens,hz),cl,cc)
bg=N(nt,'ShaderNodeBackground'); nt.links.new(cl,bg.inputs[0]); wo=N(nt,'ShaderNodeOutputWorld'); nt.links.new(bg.outputs[0],wo.inputs[0])
sl=bpy.data.lights.new('sun','SUN'); sl.energy=4.6; sl.color=(1,.70,.42) if MESA else (1,.80,.66); sl.angle=.01; so=bpy.data.objects.new('sun',sl); sc.collection.objects.link(so)
from mathutils import Vector
so.rotation_euler=Vector(sun).to_track_quat('Z','Y').to_euler()
cd=bpy.data.cameras.new('c'); cd.type='PANO'
try: cd.panorama_type='EQUIRECTANGULAR'
except Exception: cd.cycles.panorama_type='EQUIRECTANGULAR'
cd.clip_end=50000; co=bpy.data.objects.new('c',cd); sc.collection.objects.link(co); sc.camera=co; co.location=(0,0,12); co.rotation_euler=(math.pi/2,0,-math.pi/2)  # centre looks +x
sc.render.engine='CYCLES'; sc.cycles.samples=S; sc.cycles.use_denoising=True; sc.cycles.max_bounces=2; sc.render.resolution_x=W; sc.render.resolution_y=W//2
sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; sc.render.filepath=out; sc.render.use_border=True; sc.render.use_crop_to_border=False; sc.render.border_min_x=0; sc.render.border_max_x=1; sc.render.border_min_y=.485; sc.render.border_max_y=1; bpy.ops.render.render(write_still=True)
