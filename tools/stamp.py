"""Run after changing anything in public/assets, fonts or icons: updates the download sizes in main.js and the cache name in sw.js."""
import os,re,json,hashlib
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public'); A=os.path.join(P,'assets')
s={f:os.path.getsize(os.path.join(A,f)) for f in sorted(os.listdir(A)) if not f.endswith('_thumb.jpg') and not f.startswith('theme_')}
p=os.path.join(P,'js/main.js'); t=open(p).read(); open(p,'w').write(re.sub(r'/\*SIZES\*/.*?/\*END\*/',lambda _:'/*SIZES*/'+json.dumps(s)+'/*END*/',t))
h=hashlib.sha256()
for d in ('assets','fonts','icons'):
    for f in sorted(os.listdir(os.path.join(P,d))): h.update(f.encode()); h.update(open(os.path.join(P,d,f),'rb').read())
p=os.path.join(P,'sw.js'); t=open(p).read(); open(p,'w').write(re.sub(r"ASSETS = '[^']*'","ASSETS = 'assets-"+h.hexdigest()[:10]+"'",t)); print(h.hexdigest()[:10],round(sum(s.values())/1e6,1),'MB')
