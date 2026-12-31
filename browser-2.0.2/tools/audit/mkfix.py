# fix.bin for the game: closing walls and roofs, backs for one-sided surfaces, shifts for panels that lie in the same plane
import sys;sys.path.insert(0,'/home/claude/au')
from lib import *
import pickle,collections,struct,subprocess
ROOF={3,4,5,9,16,19,20,21,22,23,122};SIGN=set(range(33,40))
Z=np.load('patches.npz');ND={k:pickle.load(open(f'nudge_{k}.pkl','rb')) for k in 'nf'}
def tris(T,M,C,U=None):return [(T[i],int(M[i]),tuple(int(v) for v in C[i]),None if U is None else U[i]) for i in range(len(T))]
P=[(Z['T'][i],int(Z['M'][i]),tuple(int(v) for v in Z['C'][i]),None) for i in range(len(Z['T']))]
cell=lambda T:tuple(np.floor(T.mean(0)[[0,2]]/153.6).astype(int))
def backs(rows,kind):
    out=[];D={}
    for r in rows:
        k,i=r[0],r[1]
        if i<0:
            T=Z['T'][-1-i];m=int(Z['M'][-1-i]);c=tuple(int(v) for v in Z['C'][-1-i]);uv=None;V=T
        else:
            if k not in D:
                d=load(k,kind);W=d['V'].astype(np.float64)
                if k in ND[kind]:_,ix,dq=ND[kind][k];W[ix]+=dq*.005
                D[k]=(d,W)
            d,W=D[k];j=d['I'][i];V=W[j];m=int(d['M'][j[0]]);c=tuple(int(v) for v in d['C'][j[0]][:3]);uv=d['UV'][j]
        n=np.cross(V[1]-V[0],V[2]-V[0]);n/=np.linalg.norm(n)+1e-9
        if m in SIGN:m,c,uv=64,(118,120,122),None
        elif m in ROOF and n[1]>.25:m,c,uv=64,(150,142,130),None        # boards under the tiles
        out.append((V[::-1].copy(),m,c,None if uv is None else uv[::-1].copy()))
    return out
if __name__=='__main__':
    n=pickle.load(open('holes_p.pkl','rb'));seen={(r[0],r[1]) for r in n}
    drop='drop' in sys.argv
    for f_ in [a for a in sys.argv[1:] if a!='drop']:                                    # later rounds: only surfaces of the town itself count
        for r in pickle.load(open(f_,'rb')):
            if r[1]>=0 and (r[0],r[1]) not in seen:seen.add((r[0],r[1]));n.append(r)
    HID={k:set(v) for k,v in pickle.load(open('extra_fix.pkl','rb'))['hide'].items()};n=[r for r in n if r[1]<0 or r[1] not in HID.get(r[0],())]   # nothing behind a plate that goes
    B=backs(n,'n');print('closing',len(P),'backs',len(B))
    parts_=collections.defaultdict(list)
    EX=pickle.load(open('extra_fix.pkl','rb'));B+=[(np.asarray(T,float),m,c,None) for T,m,c in EX['tri']];HD=EX['hide'];nc=collections.Counter()
    if drop:                                                    # a repair that would lie exactly on a proper face stays away
        rk=pickle.load(open('redundant.pkl','rb'))[2];n0=len(B);key=lambda t:tuple(np.rint(np.r_[t[0].mean(0)*50,np.cross(t[0][1]-t[0][0],t[0][2]-t[0][0])*20]).astype(int));B=[t for t in B if key(t) not in rk];print('left out on proper faces',n0-len(B))
    for q,t in enumerate(P+B):
        k=cell(t[0]);k=f'{k[0]},{k[1]}';parts_[k].append(t);nc[k]+=q<len(P)
    f=[];o=0;head=[];blob=b''
    GD=pickle.load(open('/home/claude/fx/ground.pkl','rb'));keys=sorted(set(parts_)|set(ND['n'])|set(ND['f'])|set(GD)|set(HD))
    for k in keys:
        L=parts_.get(k,[]);x0,z0=[(int(v)+.5)*153.6 for v in k.split(',')];b=b''
        for T,m,c,uv in L:
            g=np.cross(T[1]-T[0],T[2]-T[0]);g/=np.linalg.norm(g)+1e-9;q=np.rint((T-[x0,0,z0])*200).astype(np.int32);u=np.zeros((3,2),np.int16) if uv is None else uv.astype(np.int16);b+=struct.pack('<4B',m,*c)+struct.pack('<4b',*[int(round(v*120)) for v in g],0)+q.astype('<i4').tobytes()+u.astype('<i2').tobytes()
        nd=[]
        for kind in 'nf':
            if k in ND[kind]:
                cnt,ix,dq=ND[kind][k];ok=np.abs(dq).max(1)<127;ix,dq=ix[ok],dq[ok];d=load(k,kind);chk=int(np.rint((d['V'][ix][:,0].astype(np.float64)-d['J']['x'])*200).astype(np.int64).sum()%65521);dl=np.diff(np.r_[0,ix]).astype('<u4');nd.append((cnt,len(ix),chk,dl.astype('<u2').tobytes() if len(dl) and dl.max()<65536 else None,dq.astype(np.int8).tobytes()));assert nd[-1][3] is not None or not len(ix),(k,kind)
            else:nd.append((0,0,0,b'',b''))
        gr=GD.get(k,[]);gb=b''.join(struct.pack('<HHH',c_,a_,len(v_)) for c_,a_,v_ in gr)+b''.join(v_ for _,_,v_ in gr);hd=[]
        for t_ in HD.get(k,[]):
            if hd and hd[-1][0]+hd[-1][1]==t_:hd[-1][1]+=1
            else:hd.append([t_,1])
        gb+=b'\0'*(-len(gb)%2);head.append((k,nc[k],len(L),*[v for q in nd for v in q[:3]],len(gr),len(hd)));hb=b''.join(struct.pack('<II',*q) for q in hd);f.append(b+nd[0][3]+nd[0][4]+b'\0'*(nd[0][1]&1)+nd[1][3]+nd[1][4]+b'\0'*(nd[1][1]&1)+gb+hb)
    import json
    h=json.dumps(head,separators=(',',':')).encode();h+=b' '*((4-(len(h)+4)%4)%4);out=struct.pack('<I',len(h))+h+b''.join(q+b'\0'*(-len(q)%4) for q in f)
    open('fix.bin','wb').write(out);print('fix.bin',len(out),'parts',len(keys),'triangles',sum(q[2] for q in head),'moved corners',sum(q[4]+q[7] for q in head))
    T=np.array([t[0] for t in P+B]);np.savez('fixall.npz',T=T,M=np.array([t[1] for t in P+B]),C=np.array([t[2] for t in P+B]))
