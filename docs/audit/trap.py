"""places where a player can get in (walking, jumping, falling) but not out again; and yards nobody can enter -> data/trap.json"""
import sys,json,ctypes,numpy as np,cv2
sys.path.insert(0,'/home/claude/v11/audit');from world import load
J,A=load();E=614.4;N=4040;cs=A['cs'].reshape(-1,7).astype(np.float32);cc=A['cc'].reshape(-1,5).astype(np.float32);cb=A['cb'].reshape(-1,7)
hg=A['hg'].reshape(1025,1025)/1000.-30;hf=A['hf'].reshape(1025,1025).astype(np.float32);hk=A['hk'].reshape(1025,1025)/1000.
v=(np.arange(N)+.5)*.25-505;u=((v+E)/1.2).astype(np.float32);w=((E-v)/1.2).astype(np.float32);U,V=np.meshgrid(u,w);sm=lambda a:cv2.remap(a.astype(np.float32),U,V,cv2.INTER_LINEAR);G=sm(hg);G=np.where(sm(hf)<0,G-sm(hk),G).astype(np.float32)
g=lambda x,z:float(G[int(np.clip((z+505)/.25,0,N-1)),int(np.clip((x+505)/.25,0,N-1))])
# flats like in the game: closed rings lower than 2.2 m, boxes
P=[];Hh=[];ring=[];r0=0;same=True
for i in range(len(cs)):
    s=cs[i]
    if not ring:r0=s[5]
    ring.append((s[0],s[1]));same=s[5]==s[6]==r0 and (same if len(ring)>1 else True)
    if np.hypot(s[2]-ring[0][0],s[3]-ring[0][1])<.03:
        if same and len(ring)>2 and r0-g(*ring[0])<2.2:P.append(ring);Hh.append(r0)
        ring=[]
    elif i+1>=len(cs) or np.hypot(cs[i+1][0]-s[2],cs[i+1][1]-s[3])>.03:ring=[]
sg=[cs]
for x,y,z,a,bw,h,d in cb:
    c,s=np.cos(a),np.sin(a);q=[(x+m*bw/2*c+n*d/2*s,z-m*bw/2*s+n*d/2*c) for m,n in((-1,-1),(1,-1),(1,1),(-1,1))];P.append(q);Hh.append(y+h/2);sg.append(np.array([[*q[k],*q[(k+1)%4],y-h/2,y+h/2,y+h/2] for k in range(4)],np.float32))
seg=np.ascontiguousarray(np.concatenate(sg),np.float32);po=np.cumsum([0]+[len(p) for p in P]).astype(np.int32);pp=np.concatenate([np.array(p,np.float32) for p in P]).astype(np.float32);ph=np.array(Hh,np.float32);out=np.zeros(N*N,np.uint8);st=np.zeros(2,np.int32);par=np.full(N*N,-1,np.int32)
C=ctypes.CDLL('/home/claude/v11/audit/trap.so');f=np.ctypeslib.ndpointer(np.float32,flags='C');i4=np.ctypeslib.ndpointer(np.int32,flags='C');ct=np.ascontiguousarray(A['ct'],np.float32);C.trap.argtypes=[f,ctypes.c_int,f,ctypes.c_int,i4,f,f,ctypes.c_int,f,ctypes.c_int,f,ctypes.c_float,ctypes.c_float,np.ctypeslib.ndpointer(np.uint8,flags='C'),i4,i4]
C.trap(seg,len(seg),np.ascontiguousarray(cc),len(cc),po,pp,ph,len(P),ct,len(ct)//9,np.ascontiguousarray(G),J['start'][0],J['start'][1],out,st,par);o=out.reshape(N,N);print('states forward/back',st.tolist(),'reachable %.1f %%'%(100*(o&1>0).mean()),'free but never reached %.2f %%'%(100*((o&5)==4).mean()))
m=((o&2)>0).astype(np.uint8);n,lb,s_,ce=cv2.connectedComponentsWithStats(m,connectivity=8);R=[]
for k in range(1,n):
    x,z=ce[k]*.25-505;x0,y0,w_,h_=s_[k,:4];yy,xx=np.nonzero(lb[y0:y0+h_,x0:x0+w_]==k);c=(yy[0]+y0)*N+xx[0]+x0;g_=0
    while g_<200000 and par[c]>=0 and lb[c//N,c%N]==k:e=c;c=par[c];g_+=1
    R.append(dict(into=[round(float(e%N*.25-505+.12),2),round(float(e//N*.25-505+.12),2)],frm=[round(float(c%N*.25-505+.12),2),round(float(c//N*.25-505+.12),2)],x=round(float(x),1),z=round(float(z),1),area=round(s_[k,4]*.0625,2),ground=int((o[lb==k]&8>0).any()) if s_[k,4]<200000 else 1))
R.sort(key=lambda r:-r['area']);json.dump(R,open('/home/claude/v11/data/trap.json','w'));print('traps',len(R),'area',sum(r['area'] for r in R));[print(r) for r in R[:25]]
np.save('/home/claude/v11/data/trap.npy',o)
