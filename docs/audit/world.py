"""reads web/world.bin: J (json) and A (arrays), town vertices in metres"""
import json,struct,gzip,numpy as np
def load(f='/home/claude/v11/web/world.bin'):
    b=gzip.open(f,'rb').read();n=struct.unpack('<I',b[4:8])[0];J=json.loads(b[8:8+n]);base=(8+n+3)&~3;T={'f4':'<f4','i4':'<i4','u4':'<u4','i2':'<i2','u2':'<u2','i1':'i1','u1':'u1'}
    return J,{k:np.frombuffer(b,T[t],c,base+o) for k,(o,c,t) in J['a'].items()}
def town(J,A):
    p=A['sp'].reshape(-1,3)/200.;off=np.zeros((len(p),2));cs=sorted((c for c in J['cells'] if any(r[1] for r in c[4])),key=lambda c:c[0])
    for i,c in enumerate(cs):
        e=cs[i+1][0] if i+1<len(cs) else len(p);off[c[0]:e]=(c[1],c[2])
    p=p.copy();p[:,0]+=off[:,0];p[:,2]+=off[:,1];return p
