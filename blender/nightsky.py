import numpy as np, cv2, sys; sys.path.insert(0,'/home/claude/race/blender'); from noise2 import *
W=5120; H=2560; h=int(round(H*.515)); rng=np.random.default_rng(5); ss=2
u=(np.arange(W)+.5)/W; v=(np.arange(h)+.5)/H; el=(.5-v)*np.pi; az=(u-.5)*2*np.pi    # az: +x centre, left = +y
E,A=np.meshgrid(el,az,indexing='ij'); s=np.sin(np.clip(E,0,None))
top=np.array([.006,.011,.030]); mid=np.array([.022,.034,.078]); hor=np.array([.20,.125,.13])
a=np.clip(s/.5,0,1)[...,None]**.6; im=mid*(1-a)+top*a; g=np.exp(-s*9)[...,None]*(0.65+.35*np.cos(A*1.0-1.7))[...,None]; im=im+hor*g
X=np.cos(E)*np.cos(-A)/(s+.12); Y=np.cos(E)*np.sin(-A)/(s+.12); n=fbm(X*1.1+4,Y*1.1+9,7,3,.55); c=np.clip((n-.56)*4.5,0,1)*np.clip(s*7,0,1); im=im*(1-.55*c[...,None])+c[...,None]*(np.array([.050,.045,.060])+hor*.55*np.exp(-s*4)[...,None])
im=im.astype(np.float32); st=np.zeros((h,W),np.float32)
for k in range(5200):
    x=int(rng.integers(0,W)); y=int(np.arccos(rng.random())/np.pi*H*1.0); y=int(H*.5-np.arcsin(rng.random())/np.pi*H)
    if y<h: st[y,x]=max(st[y,x],rng.random()**7*4+.10)
im+=(cv2.GaussianBlur(st,(0,0),.8)*2.2*(1-c)*np.clip(s*4-.2,0,1))[...,None]*np.array([.9,.95,1.])
def put(az0,el0): return int(((az0/(2*np.pi))+.5)*W),int((.5-el0/np.pi)*H)
mx,my=put(np.radians(-120),np.radians(58)); 
yy,xx=np.mgrid[0:h,0:W]; kx=np.cos(np.radians(58)); d=np.hypot((xx-mx)*kx,yy-my); moon=np.clip((19-d)/1.5,0,1); im+=moon[...,None]*np.array([2.6,2.7,2.6])*(.75+.35*fbm(xx/9.,yy/9.,3,2)[...,None])+(np.exp(-d/50)*.10+np.exp(-d/190)*.035)[...,None]*np.array([.7,.85,1.2])
# far skyline, layered
def layer(dist,seed,hmin,hmax,base,lit,cond):
    r=np.random.default_rng(seed); x=0
    while x<W:
        w=int(r.uniform(18,60)*900/dist*1.6); ang=(x/W-.5)*360; dens=cond(ang); hh=r.uniform(hmin,hmax)*(1+2.2*(r.random()<.10))*dens; ph=int(hh/dist/np.pi*H); y0=int(H*.5)-ph; y1=int(H*.5)+6
        if ph>3 and r.random()<.93:
            im[max(0,y0):y1,x:x+w]=np.array(base)*r.uniform(.7,1.3); col=np.array([1.0,.72,.40]) if r.random()<.65 else np.array([.65,.85,1.0]); p=r.uniform(.12,.5)
            for yy_ in range(y0+3,int(H*.5)-2,5):
                for xx_ in range(x+3,min(W-2,x+w-3),5):
                    if r.random()<p: im[yy_:yy_+2,xx_:xx_+2]=col*lit*r.uniform(.4,1.3)
            if hh>140: im[y0-7:y0-4,x+w//2:x+w//2+3]=np.array([3.,.2,.1])
        x+=w+int(r.uniform(0,6))
sea=lambda a:1.0 if a<0 else .75       # negative az is toward -y (left of image is +y)
layer(3000,1,40,150,(.040,.040,.062),.55,lambda a:.9); layer(1900,2,30,110,(.022,.024,.038),.9,lambda a:.8 if abs(a-90)>45 else .5)
yy0=int(H*.5); im[yy0:]=np.array([.012,.017,.026]); 
e=np.sqrt(np.clip(im/4,0,1)); e+=rng.normal(0,.0016,e.shape)[...]; cv2.imwrite('/home/claude/race/site/porto/sky.jpg',(np.clip(e,0,1)*255+.5).astype(np.uint8)[...,::-1],[1,90]); t=np.clip(im*1.6,0,None); t=t/(1+t*.8); cv2.imwrite('/home/claude/race/shots/sky_porto.jpg',cv2.resize((np.clip(t,0,1)**(1/2.2)*255).astype(np.uint8)[...,::-1],(1024,264),interpolation=cv2.INTER_AREA))
