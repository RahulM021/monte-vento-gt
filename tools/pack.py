"""Shrinks a Blender .glb (or a plain .json) into public/assets: pack.py model.glb name [position bits] | pack.py data.json name
Models get meshopt compression, then everything is gzipped. The game unpacks them in js/main.js (open_)."""
import sys,os,gzip,subprocess,tempfile
A=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public','assets'); GT=os.environ.get('GLTF','/home/claude/race/node_modules/.bin/gltf-transform')
def z(data,name): open(os.path.join(A,name),'wb').write(gzip.compress(data,9,mtime=0)); return os.path.getsize(os.path.join(A,name))
def pack(src,name,bits=14):
    if src.endswith('.json'): return z(open(src,'rb').read(),name+'.json.gz')
    with tempfile.TemporaryDirectory() as t:
        a,b=t+'/a.glb',t+'/b.glb'; subprocess.run([GT,'weld',src,a],check=True,capture_output=True)
        subprocess.run([GT,'meshopt',a,b,'--level','high','--quantize-position',str(bits),'--quantize-normal','8','--quantize-texcoord','12','--quantize-color','8'],check=True,capture_output=True); return z(open(b,'rb').read(),name+'.glb.gz')
if __name__=='__main__': print(sys.argv[2],pack(sys.argv[1],sys.argv[2],int(sys.argv[3]) if len(sys.argv)>3 else 14))
