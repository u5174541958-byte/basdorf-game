import json,struct,numpy as np
T={'Uint8Array':np.uint8,'Int8Array':np.int8,'Uint32Array':np.dtype('<u4'),'Float32Array':np.dtype('<f4'),'Uint16Array':np.dtype('<u2')}
def load(f):
    b=open(f,'rb').read();n=struct.unpack('<I',b[:4])[0];J=json.loads(b[4:4+n]);o=4+n
    return J['meta'],{k:np.frombuffer(b,T[t],l//np.dtype(T[t]).itemsize,o+a) for k,(a,l,t) in J['a'].items()}
