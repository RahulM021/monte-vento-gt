import bpy,cv2,numpy as np,sys
th,src,dst,pv=sys.argv[1:5]; im=bpy.data.images.load(src); im.colorspace_settings.name='Non-Color'; w,h=im.size; b=np.empty(w*h*4,np.float32); im.pixels.foreach_get(b); i=b.reshape(h,w,4)[::-1,:,:3][:int(round(h*.515))]
v=(np.arange(i.shape[0])+.5)/h; s=np.sin(np.clip((.5-v)*np.pi,0,None)); az=((np.arange(w)+.5)/w-.5)*-2*np.pi; sa=np.radians(168 if th=='mesa' else 200); toward=(.5+.5*np.cos(az-sa))[None,:,None]; s=s[:,None,None]; sky=(np.clip((.5-v)*60,0,1))[:,None,None]
if th=='mesa': g=np.array([.80,.72,.80])*(1-np.exp(-s*3.2))+np.array([1.05,.80,.58])*np.exp(-s*3.2); i=i*(g*.86); i=i+sky*(np.exp(-s*5.5)*np.array([.95,.40,.12])*(.30+.95*toward)+np.exp(-s*2.2)*np.array([.20,.07,.10]))
else: g=np.array([.86,.82,.98]); i=i*g; i=i+sky*(np.exp(-s*6)*np.array([.62,.30,.30])*(.35+.75*toward)+np.exp(-s*2.5)*np.array([.10,.05,.10]))
i=np.clip(i,0,4); cv2.imwrite(dst,(np.sqrt(i/4)*255+.5).astype(np.uint8)[...,::-1],[1,88]); t=np.clip((i*(2.51*i+.03))/(i*(2.43*i+.59)+.14),0,1)**(1/2.2); cv2.imwrite(pv,cv2.resize((t*255).astype(np.uint8)[...,::-1],(1024,264),interpolation=cv2.INTER_AREA))
