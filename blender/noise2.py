import numpy as np
def vnoise(x,y,seed=0):
    xi=np.floor(x).astype(np.int64); yi=np.floor(y).astype(np.int64); xf=x-xi; yf=y-yi
    def h(a,b):
        n=(a*374761393+b*668265263+seed*1274126177)&0xffffffff; n=((n^(n>>13))*1274126177)&0xffffffff; return ((n^(n>>16))&0xffff)/65535.
    u=xf**3*(xf*(xf*6-15)+10); v=yf**3*(yf*(yf*6-15)+10)
    return (h(xi,yi)*(1-u)+h(xi+1,yi)*u)*(1-v)+(h(xi,yi+1)*(1-u)+h(xi+1,yi+1)*u)*v
def fbm(x,y,o=5,seed=0,g=.5):
    s=0;a=1;t=0
    for i in range(o): s=s+a*vnoise(x*2**i+17*i,y*2**i-31*i,seed+i); t+=a; a*=g
    return s/t
def ridged(x,y,o=6,seed=0):
    s=0;a=1;t=0;w=1
    for i in range(o):
        n=1-np.abs(2*vnoise(x*2**i+13*i,y*2**i+7*i,seed+i)-1); n=n*n*w; w=np.clip(n*1.6,0,1); s=s+a*n; t+=a; a*=.5
    return s/t
