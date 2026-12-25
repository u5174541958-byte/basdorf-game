"""ray casting over a triangle soup (rays.c -> raylib.so)"""
import ctypes,os,numpy as np
from concurrent.futures import ThreadPoolExecutor
_C=ctypes.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'raylib.so'));_f=np.ctypeslib.ndpointer(np.float32,flags='C');_i=np.ctypeslib.ndpointer(np.int32,flags='C');_b=np.ctypeslib.ndpointer(np.int8,flags='C');_u=np.ctypeslib.ndpointer(np.uint8,flags='C');I,F=ctypes.c_int,ctypes.c_float
_C.rt_new.restype=ctypes.c_void_p;_C.rt_new.argtypes=[_f,I];_C.rt_free.argtypes=[ctypes.c_void_p];_C.rt_cast.argtypes=[ctypes.c_void_p,_f,_f,_f,_f,I,_f,_i,_b];_C.rt_exposed.argtypes=[ctypes.c_void_p,_f,_i,I,_f,_u,I,F,F,I,I,F,I,_f]
class Rays:
    def __init__(s,P):s.P=np.ascontiguousarray(P,np.float32).reshape(-1,3,3);s.t=_C.rt_new(s.P.ravel(),len(s.P))
    def __del__(s):
        if s.t:_C.rt_free(s.t);s.t=None
    def cast(s,O,D,t1=1e3,t0=1e-3):
        """nearest hits: distance, triangle (-1 none), side (+1 front, -1 back)"""
        O=np.ascontiguousarray(O,np.float32).reshape(-1,3);D=np.ascontiguousarray(D,np.float32).reshape(-1,3);n=len(O);t=np.zeros(n,np.float32);i=np.zeros(n,np.int32);b=np.zeros(n,np.int8);a=np.broadcast_to(np.float32(t0),n).copy();e=np.broadcast_to(np.asarray(t1,np.float32),n).copy();k=[(j,min(n,j+65536)) for j in range(0,n,65536)]
        def go(q):
            x,y=q;_C.rt_cast(s.t,O[x:y].copy().ravel(),D[x:y].copy().ravel(),a[x:y].copy(),e[x:y].copy(),y-x,(u:=np.zeros(y-x,np.float32)),(v:=np.zeros(y-x,np.int32)),(w:=np.zeros(y-x,np.int8)));t[x:y]=u;i[x:y]=v;b[x:y]=w
        with ThreadPoolExecutor(2) as ex:list(ex.map(go,k))
        return t,i,b
    def exposed_of(s,P,ix,*a):
        """the same for triangles of another list"""
        q=Rays.__new__(Rays);q.t=s.t;q.P=np.ascontiguousarray(P,np.float32)
        try:return q.exposed(ix,*a)
        finally:q.t=None
    def exposed(s,ix,G,IN,gs,E,rays=24,depth=1,den=4.,first=False):
        """how much of the open can be seen from the back of a triangle (0..1, best of many points on it), and the share of the points that see more than an eighth. den: points per square metre, first: stop at the first point that sees something"""
        ix=np.asarray(ix,np.int32);o=np.zeros((len(ix),2),np.float32);G=np.ascontiguousarray(G,np.float32);IN=np.ascontiguousarray(IN,np.uint8);F_=s.P.ravel();k=[(j,min(len(ix),j+1024)) for j in range(0,len(ix),1024)]
        def go(q):x,y=q;u=np.zeros(2*(y-x),np.float32);_C.rt_exposed(s.t,F_,ix[x:y].copy(),y-x,G.ravel(),IN.ravel(),G.shape[0],gs,E,rays,depth,den,int(first),u);o[x:y]=u.reshape(-1,2)
        with ThreadPoolExecutor(2) as ex:list(ex.map(go,k))
        return o
