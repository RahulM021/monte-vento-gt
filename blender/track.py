import numpy as np, json
from scipy.interpolate import CubicSpline
from scipy.optimize import lsq_linear
from scipy.ndimage import gaussian_filter1d
import scipy.sparse as sp
# x,y,elev
V=[(445,-225,44,0.6),(492,10,70,8),(372,112,38,13),(438,300,75,19),(402,432,27,21),(290,408,27,20),(283,205,42,8),(118,172,55,4),(98,298,30,8),(18,326,30,11),(2,432,36,15),
 (-225,446,95,17),(-395,340,46,13),(-335,195,40,9),(-492,92,58,7),(-500,-225,60,0)]
ALPINE=V
MAPS={'monte':ALPINE,
'mesa':[(520,-225,75,.4),(600,55,95,6),(395,200,46,12),(425,425,66,20),(170,478,120,24),(55,262,46,15),(-118,250,46,12),(-160,440,62,17),(-430,455,88,21),(-468,185,34,13),(-248,120,30,9),(-300,-35,46,5),(-545,-70,56,3),(-540,-225,58,.0)],
'porto':[(335,-225,24,.3),(330,-66,21,1.2),(478,-52,21,1.6),(474,140,24,2.2),(296,146,20,2.4),(300,318,34,2),(60,330,20,1.4),(30,262,20,1.2),(-120,268,22,1),(-150,335,22,1),(-318,330,30,1.4),(-312,128,21,1.8),(-118,120,21,1.6),(-124,4,22,1),(-452,-6,34,.6),(-448,-225,32,.0)],
'fjell':[(405,-225,48,.3),(492,-30,44,8),(300,72,36,15),(345,225,46,21),(505,330,29,27),(300,452,64,31),(118,372,46,25),(96,196,37,17),(-66,160,36,15),(-92,345,44,19),(-312,392,72,15),(-338,186,34,10),(-492,120,46,6),(-510,-225,58,.0)],
'isla':[(470,-225,44,.8),(560,-70,60,8),(420,70,48,15),(505,215,50,20),(360,360,62,23),(196,262,34,21),(70,392,50,18),(-120,352,58,14),(-176,196,34,9),(-60,70,36,6),(-226,-6,38,5.5),(-398,128,58,8),(-560,20,48,6),(-545,-225,56,.4)],
'kaede':[(436,-225,46,.5),(516,-46,46,6),(352,52,34,11),(414,206,40,16),(585,318,46,21),(440,492,76,25),(226,418,40,23),(236,236,36,18),(66,166,36,13),(-46,326,44,15),(-240,428,74,12),(-430,336,48,8),(-330,164,36,6),(-512,44,50,3),(-492,-225,58,.0)],
'ring':[(590,-225,95,.2),(640,0,84,1),(448,96,62,2),(548,268,74,3),(392,440,92,4),(160,346,52,3),(66,140,46,2),(-94,164,52,2),(-116,372,74,3),(-342,452,96,3),(-560,306,74,2),(-428,118,52,1),(-628,-42,62,.4),(-606,-225,72,.0)]}
WALL={'monte':12.5,'mesa':14.0,'porto':8.6,'fjell':11.5,'isla':12.0,'kaede':11.0,'ring':15.0}
MAP='monte'
def outline(step=.25):
    V=MAPS[MAP]; n=len(V); P=np.array([v[:2] for v in V],float); pts=[];zs=[]
    ent=[]
    for i in range(n):
        p,a,b=P[i],P[i-1],P[(i+1)%n]; u=(a-p)/np.linalg.norm(a-p); w=(b-p)/np.linalg.norm(b-p); ang=np.arccos(np.clip(u@w,-1,1)); R=V[i][2]; tl=R/np.tan(ang/2)
        bis=(u+w)/np.linalg.norm(u+w); ent.append((p+u*tl,p+w*tl,p+bis*R/np.sin(ang/2),R,tl))
    for i in range(n):
        e,x,c,R,tl=ent[i]; nx=ent[(i+1)%n]; gap=np.linalg.norm(nx[0]-x)
        if np.linalg.norm(P[i]-P[(i+1)%n])<tl+nx[4]: print('OVERLAP',i)
        a0=np.arctan2(*(e-c)[::-1]);a1=np.arctan2(*(x-c)[::-1]); da=(a1-a0+np.pi)%(2*np.pi)-np.pi; m=max(3,int(abs(da)*R/step))
        for t in np.linspace(0,1,m,endpoint=False): q=a0+da*t; pts.append(c+R*np.array([np.cos(q),np.sin(q)])); zs.append(V[i][3])
        m=max(2,int(gap/step)); k=np.linspace(0,1,m,endpoint=False)
        for t in k: pts.append(x+(nx[0]-x)*t); zs.append(V[i][3]+(V[(i+1)%n][3]-V[i][3])*(3*t*t-2*t**3))
    Q=np.array(pts); st=np.argmin(np.abs(Q[:,0]+250)+np.abs(Q[:,1]+225)); Q=np.roll(Q,-st,0); Z=np.roll(np.array(zs),-st)
    return np.c_[Q,Z]
def build(ds=2.0,hw=6.5):
    Q=outline(); Q=np.vstack([Q,Q[:1]])
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Q[:,:2],axis=0),axis=1))]; n=int(round(L[-1]/ds)); s=np.arange(n)*L[-1]/n
    c=np.c_[[np.interp(s,L,Q[:,k]) for k in range(3)]].T; c[:,2]=gaussian_filter1d(c[:,2],20,mode='wrap')
    for k in (0,1): c[:,k]=gaussian_filter1d(c[:,k],4.5,mode='wrap')
    d1=(np.roll(c[:,:2],-1,0)-np.roll(c[:,:2],1,0)); T=d1/np.linalg.norm(d1,axis=1)[:,None]; N=np.c_[-T[:,1],T[:,0]]
    h=np.unwrap(np.arctan2(T[:,1],T[:,0])); dsr=L[-1]/n
    dh=np.arctan2(np.sin(np.roll(h,-1)-np.roll(h,1)),np.cos(np.roll(h,-1)-np.roll(h,1))); K=gaussian_filter1d(dh/(2*dsr),2,mode='wrap')
    bank=np.clip(gaussian_filter1d(K,10,mode='wrap')*-1.6,-.055,.055)   # tan(bank): + d (left) lower when turning left
    # walls
    k=gaussian_filter1d(K,12,mode='wrap'); w0=WALL[MAP]; wl=np.full(n,w0);wr=np.full(n,w0)
    ext=np.clip((np.abs(k)-.004)/.012,0,1)*(5 if MAP=='porto' else 15 if MAP=='ring' else 12 if MAP=='mesa' else 11)
    ext=gaussian_filter1d(ext,8,mode='wrap'); wr+=np.where(k>0,ext,0); wl+=np.where(k<0,ext,0)
    wr=gaussian_filter1d(wr,8,mode='wrap'); wl=gaussian_filter1d(wl,8,mode='wrap')
    st=((c[:,0]>-360)&(c[:,0]<275)&(c[:,1]<-190)); pit=gaussian_filter1d(st.astype(float),8,mode='wrap')
    wl=wl*(1-pit)+9.5*pit; wr=wr*(1-pit)+(11.0 if MAP!='porto' else 9.6)*pit
    # racing line : min curvature
    I=np.arange(n); D=sp.csr_matrix((np.r_[np.ones(n),-2*np.ones(n),np.ones(n)],(np.r_[I,I,I],np.r_[(I-1)%n,I,(I+1)%n])),(n,n))
    A=sp.vstack([D@sp.diags(N[:,0]),D@sp.diags(N[:,1]),sp.identity(n)*1e-4]).tocsr(); b=-np.r_[D@c[:,0],D@c[:,1],np.zeros(n)]
    m=hw-1.45; r=lsq_linear(A,b,(-m,m),max_iter=400,tol=1e-12); e=gaussian_filter1d(r.x,3,mode='wrap')
    p=c[:,:2]+N*e[:,None]; d1=(np.roll(p,-1,0)-np.roll(p,1,0))/2; d2=np.roll(p,-1,0)-2*p+np.roll(p,1,0)
    kl=gaussian_filter1d((d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])/np.linalg.norm(d1,axis=1)**3,3,mode='wrap')
    return dict(n=n,L=L[-1],ds=dsr,c=c,T=T,N=N,h=h,K=K,bank=bank,wl=wl,wr=wr,line=e,kl=kl,hw=hw,pit=pit)
def road_z(tr,i,d):
    hw=tr['hw']; dd=np.clip(d,-hw-1.5,hw+1.5); return tr['c'][i,2]+tr['bank'][i]*dd-.018*np.maximum(np.abs(d)-hw-1.5,0)
if __name__=='__main__':
    import cv2,sys; rows=[]
    for MAP in MAPS:
        t=build(); d2=((t['c'][:,None,:2]-t['c'][None,::1,:2])**2).sum(-1); idx=np.arange(t['n']); sep=np.abs(idx[:,None]-idx[None]); sep=np.minimum(sep,t['n']-sep); print(MAP,'L',round(t['L']),'minR',round(1/np.abs(t['K']).max(),1),'closest',round(np.sqrt(d2[sep>60].min())),'maxgrade',round(np.abs(np.gradient(t['c'][:,2])/t['ds']).max(),3))
        im=np.full((560,800,3),40,np.uint8); f=lambda p:(int(400+p[0]*.62),int(330-p[1]*.62))
        for i in range(t['n']): c=t['c'][i,:2];N=t['N'][i]; cv2.line(im,f(c+N*t['wl'][i]),f(c-N*t['wr'][i]),(60,110,60),2)
        for i in range(t['n']):
            c=t['c'][i,:2]+t['N'][i]*t['line'][i]; cv2.circle(im,f(c),1,(200,200,255),-1)
            if i%100==0: cv2.putText(im,str(i),f(t['c'][i,:2]+t['N'][i]*30),0,.4,(255,255,255),1)
        rows.append(im)
    cv2.imwrite('../shots/track.png',np.vstack([np.hstack(rows[i:i+2]) if i+2<=len(rows) else np.hstack([rows[i],rows[i]*0]) for i in range(0,len(rows),2)][2:]))
