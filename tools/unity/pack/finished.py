"""Reads the finished packs of the map (Assets/StreamingAssets/basdorf/part_*.bpk), which hold the repairs that the raw data do not have: corners, triangles, maps of the surfaces."""
import os,sys,zlib,numpy as np
H_=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H_,H_+'/..']
from paths import PACKS
import thin
def index(folder=PACKS):
    """key of every part -> file"""
    o={}
    for f in sorted(os.listdir(folder)):
        if f.startswith('part_') and f.endswith('.bpk'):
            for e in thin.entries(thin.read(folder+f)):
                if e[0].endswith('.in'):o[e[0][:-3]]=folder+f
    return o
class Pack:
    def __init__(s,f):s.b=thin.read(f);s.E={e[0]:e for e in thin.entries(s.b)}
    def raw(s,n):e=s.E[n];p=s.b[e[3]:e[3]+e[2]];return np.frombuffer(zlib.decompress(p,-15) if e[4] else p,np.uint8)
    def at(s,k):return s.raw(k+'.in').view('<f4')                     # middle x, height 0, z, height 0 of the fine half
    def maps(s,k):
        """signed distances in metres to street, paving, loose ground, setts: 256x256x4, north up"""
        r=s.raw(k+'.pm');return np.stack([(np.cumsum(np.cumsum(r[c*65536:(c+1)*65536].reshape(256,256).astype(np.int64),0),1)%256) for c in range(4)],-1).astype(np.uint8)
    def cells(s,k,what):
        """kd kind of ground (0 lawn, 1 street, 2 setts, 3 paving, 4 loose, 5 wood), eg room for blades of grass (0 = none)"""
        return (np.cumsum(np.cumsum(s.raw(f'{k}.{what}').reshape(256,256).astype(np.int64),0),1)%256).astype(np.uint8)
    def _idx(s,n):
        q=s.raw(n).astype(np.int64);e=len(q)//4;d=q[:e]|q[e:2*e]<<8|q[2*e:3*e]<<16|q[3*e:]<<24;return (np.concatenate([[0],np.cumsum(d==0)[:-1]])-d).reshape(-1,3) if e else np.zeros((0,3),np.int64)
    def town(s,k,w):
        """w: n near, f fine, a far -> places in the part (n,3), material, triangles"""
        n=s.E[f'{k}.{w}v'][5][0]
        if n==0:return np.zeros((0,3)),np.zeros(0,np.int64),np.zeros((0,3),np.int64)
        r=s.raw(f'{k}.{w}v');q=[]
        for c in range(3):z=r[2*c*n:(2*c+1)*n].astype(np.int64)|r[(2*c+1)*n:(2*c+2)*n].astype(np.int64)<<8;q.append((np.cumsum((z>>1)^-(z&1))+32768)%65536-32768)
        return np.stack(q,1)*.005,np.cumsum(r[9*n:10*n].astype(np.int64))%256,s._idx(f'{k}.{w}i')
