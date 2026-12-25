import bpy,cv2,numpy as np,sys
v,src,dst=sys.argv[1:4]; mp,td=v.split('_'); im=bpy.data.images.load(src); im.colorspace_settings.name='Non-Color'; w,h=im.size; b=np.empty(w*h*4,np.float32); im.pixels.foreach_get(b); i=b.reshape(h,w,4)[::-1,:,:3][:int(round(h*.515))].copy(); H=i.shape[0]
vv=(np.arange(H)+.5)/h; s=np.sin(np.clip((.5-vv)*np.pi,0,None)); az=((np.arange(w)+.5)/w-.5)*-2*np.pi; AZ={'monte':145,'mesa':168,'fjell':200,'porto':-60}[mp]; toward=(.5+.5*np.cos(az-np.radians(AZ)))[None,:,None]; s=s[:,None,None]; sky=(np.clip((.5-vv)*60,0,1))[:,None,None]
if td=='sunset': i=i*(np.array([.82,.74,.80])*(1-np.exp(-s*3))+np.array([1.0,.80,.66])*np.exp(-s*3)); i=i+sky*(np.exp(-s*5.5)*np.array([.90,.34,.12])*(.18+.95*toward)+np.exp(-s*2.2)*np.array([.34,.13,.10]))
if mp=='porto': # the same skyline as the night picture, seen through haze
    hz=np.array([.62,.72,.86]) if td=='day' else np.array([.95,.50,.34]); k=w/5120
    def layer(dist,seed,hmin,hmax,cond,fog):
        r=np.random.default_rng(seed); x=0
        while x<5120:
            wd=int(r.uniform(18,60)*900/dist*1.6); ang=(x/5120-.5)*360; hh=r.uniform(hmin,hmax)*(1+2.2*(r.random()<.10))*cond(ang); ph=int(hh/dist/np.pi*2560); y0=int((1280-ph)*k); y1=int(1286*k)
            if ph>3 and r.random()<.93:
                t=np.array([.36,.35,.34])*r.uniform(.55,1.25)*(np.array([1,1,1]) if td=='day' else np.array([.62,.42,.40])); X0,X1=int(x*k),int((x+wd)*k); col=t*(1-fog)+hz*fog*(1 if td=='day' else .75); i[max(0,y0):y1,X0:X1]=col; q=max(1,int(2*k)); i[max(0,y0):y1,X0:X0+q]=col*1.18
                r.random(); r.uniform(.12,.5); st=max(3,int(5*k)); i[max(0,y0)+2:y1-2:st,X0+q:max(X0+q,X1-q)]*=.80
                for _ in range(0): pass
            x+=wd+int(r.uniform(0,6))
    layer(3000,1,40,150,lambda a:.9,.62); layer(1900,2,30,110,lambda a:.8 if abs(a-90)>45 else .5,.40); i[int(1280*k):]=np.array([.09,.16,.20]) if td=='day' else np.array([.20,.12,.12])
i=np.clip(i,0,4); cv2.imwrite(dst,(np.sqrt(i/4)*255+.5).astype(np.uint8)[...,::-1],[1,88]); t=np.clip((i*(2.51*i+.03))/(i*(2.43*i+.59)+.14),0,1)**(1/2.2); cv2.imwrite(f'/home/claude/race/shots/sky_{v}.jpg',cv2.resize((t*255).astype(np.uint8)[...,::-1],(1024,264),interpolation=cv2.INTER_AREA))
