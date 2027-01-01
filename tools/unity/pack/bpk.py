"""Container of the Unity edition. BPK1: u32 count, entries (name 24 bytes, raw size, packed size, offset, codec, four numbers), data.
codec 0 stored, 1 deflate"""
import struct,zlib,numpy as np
def deflate(b,l=9):
    c=zlib.compressobj(l,zlib.DEFLATED,-15,9);return c.compress(b)+c.flush()
class Pak:
    def __init__(s):s.E=[];s.D=[];s.n=0
    def add(s,name,data,meta=(0,0,0,0),codec=1):
        b=data if isinstance(data,(bytes,bytearray)) else np.ascontiguousarray(data).tobytes()
        p=deflate(b) if codec==1 else b
        if codec==1 and len(p)>len(b)*.97:p,codec=b,0
        s.E.append((name,len(b),len(p),s.n,codec,tuple(int(v) for v in meta)+(0,)*(4-len(meta))));s.D.append(p);s.n+=len(p);e=-s.n%8;s.D.append(b'\0'*e);s.n+=e
    def write(s,f):
        head=12+len(s.E)*(24+4+4+8+4+16)
        with open(f,'wb') as o:
            o.write(b'BPK1'+struct.pack('<II',1,len(s.E)))
            for n,a,b,c,d,m in s.E:
                assert len(n)<24,n;o.write(n.encode().ljust(24,b'\0')+struct.pack('<IIqI4i',a,b,c+head,d,*m))
            for d in s.D:o.write(d)
        return head+s.n
def zig(d):return ((d<<1)^(d>>31)).astype(np.uint32)
def d16(a):
    """int16 column: difference to the previous one, zigzag, low bytes then high bytes"""
    a=a.astype(np.int32);d=np.diff(a,prepend=0);d=((d+32768)&65535)-32768;z=zig(d)&65535;return z.astype('<u2').view(np.uint8).reshape(-1,2).T.tobytes() if len(a) else b''
def d8(a):
    a=a.astype(np.int32);return (np.diff(a,prepend=0)&255).astype(np.uint8).tobytes()
def vertices(v20):
    """20 byte vertices of the browser engine -> planes"""
    n=len(v20)//20;v=np.frombuffer(v20,np.uint8).reshape(n,20);i=v[:,:16].copy().view('<i2').reshape(n,8)
    return b''.join([d16(i[:,0]),d16(i[:,1]),d16(i[:,2]),d8(v[:,8]),d8(v[:,9]),d8(v[:,10]),d8(v[:,11]),d16(i[:,6]),d16(i[:,7]),d8(v[:,16]),d8(v[:,17]),d8(v[:,18]),d8(v[:,19])])
def indices(ix):
    """highest index so far minus index; u32 split into four planes"""
    ix=np.asarray(ix,np.int64);m=np.maximum.accumulate(np.concatenate([[-1],ix]))[:-1]+1;d=(m-ix).astype('<u4');assert len(d)==0 or (m-ix).min()>=0;return d.view(np.uint8).reshape(-1,4).T.tobytes()
def compact(v,ix,stride):
    """drops empty triangles and vertices without one, numbers the vertices in the order of use"""
    ix=ix.reshape(-1,3);k=(ix[:,0]!=ix[:,1])&(ix[:,1]!=ix[:,2])&(ix[:,0]!=ix[:,2]);return k
def order(v,ix):
    """vertices in the order of their first use"""
    if len(ix)==0:return v[:0],ix
    u,f,inv=np.unique(ix,return_index=True,return_inverse=True);o=np.argsort(f,kind='stable');r=np.empty(len(o),np.int64);r[o]=np.arange(len(o));return v[u[o]],r[inv.reshape(-1)]
def planes4(a):
    a=np.ascontiguousarray(a);n=a.itemsize;return a.view(np.uint8).reshape(-1,n).T.tobytes()
def grid(a):
    """2D prediction from the left, upper and upper left neighbour (bytes)"""
    a=a.astype(np.int32);p=np.zeros_like(a);p[:,1:]+=a[:,:-1];p[1:,:]+=a[:-1,:];p[1:,1:]-=a[:-1,:-1];return ((a-p)&255).astype(np.uint8).tobytes()
def mips(a,levels):
    """smaller and smaller copies of a picture of bytes"""
    o=[a]
    for l in range(1,levels):
        b=o[-1].astype(np.uint16);o.append(((b[0::2,0::2]+b[1::2,0::2]+b[0::2,1::2]+b[1::2,1::2]+2)>>2).astype(np.uint8))
    return o
