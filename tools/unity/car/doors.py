"""Cuts the two front doors out of the Mercedes (plants.bpk) and the Porsche (car_911_0.bpk), so that they can be opened. The triangles are divided exactly along the gap around the door, positions stay those of the body.
python3 -I doors.py IN.bpk OUT.bpk mercedes|porsche"""
import struct,zlib,sys,numpy as np
IN,OUT,WHO=sys.argv[1:4]
b=open(IN,'rb').read();N=struct.unpack_from('<I',b,8)[0];E=[]
for i in range(N):
    o=12+i*60;raw,pk,at,c=struct.unpack_from('<IIqI',b,o+24);E.append([b[o:o+24],b[o+44:o+60],raw,c,b[at:at+pk]])
nm=[e[0].rstrip(b'\0').decode() for e in E]
def get(k):e=E[nm.index(k)];return zlib.decompress(e[4],-15) if e[3] else e[4]
def put(k,d,dim=None):
    z=zlib.compressobj(9,zlib.DEFLATED,-15);p=z.compress(d)+z.flush();e=E[nm.index(k)];e[2]=len(d);e[3]=1;e[4]=p
    if dim is not None:q=list(struct.unpack('<4I',e[1]));q[0]=dim;e[1]=struct.pack('<4I',*q)
def save():
    at=12+60*len(E);h=b[:12];t=b'';d=[]
    for e in E:t+=e[0]+struct.pack('<IIqI',e[2],len(e[4]),at,e[3])+e[1];d.append(e[4]);at+=len(e[4])
    open(OUT,'wb').write(h+t+b''.join(d));print(OUT,at//1000,'KB')
# gap around the left front door seen from the side: z ahead, y up
GAP={'mercedes':[(.774,.322),(.800,.42),(.830,.54),(.836,.68),(.832,.78),(.816,.844),(.79,.89),(.73,.946),(.66,1.02),(.54,1.148),(.42,1.276),(.32,1.345),(.22,1.383),(.05,1.400),(-.283,1.402),(-.272,1.2),(-.266,.98),(-.258,.76),(-.262,.48),(-.286,.328)],
     'porsche':[(.690,.262),(.708,.40),(.712,.56),(.708,.66),(.700,.73),(.680,.78),(.644,.824),(.600,.854),(.560,.868),(.30,.876),(0.,.882),(-.505,.888),(-.535,.874),(-.560,.83),(-.574,.76),(-.560,.67),(-.524,.58),(-.470,.48),(-.400,.38),(-.340,.324),(-.260,.290),(-.160,.276),(.2,.266),(.6,.259)]}[WHO]
G=np.array(GAP)
def inside(q):
    z,y=q[...,0],q[...,1];r=np.zeros(z.shape,bool);j=len(G)-1
    for i in range(len(G)):
        a,c=G[i],G[j];m=(a[1]>y)!=(c[1]>y);r^=m&(z<(c[0]-a[0])*(y-a[1])/(c[1]-a[1]+1e-12)+a[0]);j=i
    return r
def cut(V,tri,deep):
    """V: rows of numbers, first three the place. Returns body triangles, left, right and the rows with the new corners. deep(y): how far inwards the door reaches."""
    V=[*V];body=[];door=([],[]);P=np.array([v[:3] for v in V]);c=P[tri];lo=c.min(1);hi=c.max(1);box=(hi[:,2]>G[:,0].min())&(lo[:,2]<G[:,0].max())&(hi[:,1]>G[:,1].min())&(lo[:,1]<G[:,1].max());m=c.mean(1);far=np.abs(m[:,0])>np.array([deep(y) for y in m[:,1]]);body=tri[~(box&far)].tolist();new=0
    for t in tri[box&far]:
        s=0 if P[t][:,0].mean()<0 else 1;L=[[V[k] for k in t]];ids=[list(t)];work=[(list(t),L[0])];
        for i in range(len(G)):
            a,e=G[i],G[(i+1)%len(G)];d=e-a;n=np.array([-d[1],d[0]])/np.hypot(*d);out=[]
            for k,w in work:
                q=np.array([[r[2],r[1]] for r in w]);h=(q-a)@n;u=(q-a)@d/(d@d)
                if h.max()<1e-5 or h.min()>-1e-5 or u.max()<-.001 or u.min()>1.001:out.append((k,w));continue
                # does the piece of the line really pass through this triangle?
                x=[]
                for j in range(3):
                    f=(j+1)%3
                    if (h[j]>0)!=(h[f]>0):r=h[j]/(h[j]-h[f]);x.append(u[j]+(u[f]-u[j])*r)
                if len(x)<2 or max(x)<=0 or min(x)>=1:out.append((k,w));continue
                A,B=[],[]
                for j in range(3):
                    f=(j+1)%3;(A if h[j]>0 else B).append((k[j],w[j]))
                    if (h[j]>0)!=(h[f]>0):
                        r=h[j]/(h[j]-h[f]);z=w[j]+(w[f]-w[j])*r;V.append(z);p=(len(V)-1,z);A.append(p);B.append(p);new+=1
                for S in(A,B):
                    for j in range(1,len(S)-1):out.append(([S[0][0],S[j][0],S[j+1][0]],[S[0][1],S[j][1],S[j+1][1]]))
            work=out
        for k,w in work:
            q=np.mean([[r[2],r[1]] for r in w],0);(door[s] if inside(q) else body).append(k)
    return np.array(body,int).reshape(-1,3),[np.array(d,int).reshape(-1,3) for d in door],np.array(V),new
def area(V,t):
    p=V[t][:,:,:3];return np.linalg.norm(np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]),axis=1).sum()/2 if len(t) else 0
if WHO=='mercedes':
    def planes(d,n,dt):return np.stack([np.frombuffer(d,np.uint8)[i*n:(i+1)*n] for i in range(4)],1).copy().view(dt).ravel()
    def split(a):a=np.ascontiguousarray(a).view(np.uint8).reshape(-1,4);return a.T.tobytes()
    d=get('models.p');P=planes(d,len(d)//4,'<f4').reshape(3,-1).T;n=len(P);R=np.frombuffer(get('models.r'),np.uint8).reshape(12,n);d=get('models.i');I=planes(d,len(d)//4,'<i4');T=get('models.t').decode().split('\n')
    Q=np.concatenate([P,((R[:3]^128).astype(np.int8)).T,R[3:4].T,np.stack([(R[4].astype(np.uint16)|R[5].astype(np.uint16)<<8).astype(np.int16),(R[6].astype(np.uint16)|R[7].astype(np.uint16)<<8).astype(np.int16)],1),R[8:12].T],1).astype(float)
    row=[l.split(';')[0] for l in T];IX=[I];at=len(I);add=[]
    for base in('mercedes_body','mercedes_glass'):
        f=T[row.index(base)].split(';');s,c=map(int,f[1].split(',')[0].split(':'));tri=I[s:s+c].reshape(-1,3);u,inv=np.unique(tri,return_inverse=True)
        bo,do,Z,new=cut(Q[u],inv.reshape(-1,3),(lambda y:.640) if base=='mercedes_glass' else (lambda y:.665 if y<.97 else .655));extra=Z[len(u):];m=np.concatenate([u,np.arange(len(Q),len(Q)+len(extra))]);Q=np.concatenate([Q,extra]);print(base,'body %.2f m2'%area(Z,bo),'doors %.2f %.2f m2'%(area(Z,do[0]),area(Z,do[1])),'new corners',new)
        z=m[bo].ravel();IX.append(z);f[1]=f'{at}:{len(z)}';at+=len(z);T[row.index(base)]=';'.join(f)
        for k,side in enumerate('lr'):z=m[do[k]].ravel();IX.append(z);g=list(f);g[0]='mercedes_door'+side+('_glass' if 'glass' in base else '');g[1]=f'{at}:{len(z)}';at+=len(z);add.append(';'.join(g))
    while T and T[-1]=='':T.pop()
    T+=add;I=np.concatenate(IX).astype('<i4');nv=len(Q);print('corners',n,'->',nv);put('models.p',split(Q[:,:3].T.astype('<f4')),nv)
    nn=(np.clip(np.round(Q[:,3:6]),-127,127).astype(np.int8).view(np.uint8)^128).T;uv=np.round(Q[:,7:9]).astype(np.int16).view(np.uint16).reshape(-1,2);rr=np.concatenate([nn,np.round(Q[:,6:7]).astype(np.uint8).T,(uv[:,0]&255).astype(np.uint8)[None],(uv[:,0]>>8).astype(np.uint8)[None],(uv[:,1]&255).astype(np.uint8)[None],(uv[:,1]>>8).astype(np.uint8)[None],np.round(Q[:,9:13]).astype(np.uint8).T]);put('models.r',rr.tobytes(),nv);put('models.i',split(I),len(I));put('models.t','\n'.join(T).encode())
else:
    D=np.dtype([('p','<f4',3),('n','i1',4),('t','i1',4),('c','u1',4),('u','<f4',2)]);v=np.frombuffer(get('porsche.v'),D);I=np.frombuffer(get('porsche.i'),'<u4').astype(int);Q=np.concatenate([v['p'],v['n'],v['t'],v['c'],v['u']],1).astype(float);T=get('porsche.t').decode().split('\n');O=[];IX=[];at=0;tot=[0,0,0]
    for l in T:
        f=l.split(';')
        if len(f)<5:continue
        tri=I[int(f[3]):int(f[3])+int(f[4])].reshape(-1,3);S=[(f[0],tri)]
        if f[0]=='porsche_body':
            cl,tx=int(f[1]),int(f[2]);p=Q[tri][:,:,:3];c=p.mean(1)
            if tx in(2,3):k=c[:,0]<0;S=[('porsche_doorl',tri[k]),('porsche_doorr',tri[~k])]
            elif cl in(7,8,9):k=(np.abs(c[:,0])>.56)&(c[:,2]>-.62)&(c[:,2]<.42)&(c[:,1]>.83)&(p[:,:,2].min(1)>-.63)&(cl==7);S=[(f[0],tri[~k]),('porsche_doorl',tri[k&(c[:,0]<0)]),('porsche_doorr',tri[k&(c[:,0]>0)])]
            else:
                u,inv=np.unique(tri,return_inverse=True);bo,do,Z,new=cut(Q[u],inv.reshape(-1,3),lambda y:.70 if tx==1 else .62);ex=Z[len(u):];m=np.concatenate([u,np.arange(len(Q),len(Q)+len(ex))]);Q=np.concatenate([Q,ex]);S=[(f[0],m[bo]),('porsche_doorl',m[do[0]]),('porsche_doorr',m[do[1]])]
        for g,(name,t) in enumerate(S):
            if len(t)==0:continue
            z=t.ravel();IX.append(z);O.append(';'.join([name,f[1],f[2],str(at),str(len(z))]+f[5:]));at+=len(z);tot[g]+=area(Q,t)
    w=np.zeros(len(Q),D);w['p']=Q[:,:3]
    def unit(a):a=a.copy();l=np.linalg.norm(a[:,:3],axis=1,keepdims=True)+1e-9;a[:,:3]*=127/l;return np.clip(np.round(a),-127,127).astype(np.int8)
    w['n']=unit(Q[:,3:7]);w['t']=unit(Q[:,7:11]);w['c']=np.round(Q[:,11:15]).astype(np.uint8);w['u']=Q[:,15:17];w[:len(v)]=v;print('body, left, right m2',np.round(tot,2),'corners',len(v),'->',len(w),'groups',len(T),'->',len(O));put('porsche.v',w.tobytes(),len(w));put('porsche.i',np.concatenate(IX).astype('<u4').tobytes());put('porsche.t','\n'.join(O).encode())
save()
