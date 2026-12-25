"""open seams at the corners of houses: long upright wall edges whose nearest other face is 6..100 mm away.   slits.py [world.pkl] [show]"""
import sys,pickle,ctypes,numpy as np,time;sys.path.insert(0,'/home/claude/v11/audit');from look_ import gy
C=ctypes.CDLL('/home/claude/v11/audit/slit.so');fp=np.ctypeslib.ndpointer(np.float32,flags='C');C.slit.argtypes=[fp,ctypes.c_int,ctypes.c_int,ctypes.c_float,ctypes.c_float,ctypes.c_float,fp,ctypes.c_int]
f=sys.argv[1] if len(sys.argv)>1 and sys.argv[1]!='-' else '/home/claude/v11/data/world.pkl';W=pickle.load(open(f,'rb'));H=[o for o in W if o[1] in('building','structure') and o[5][0] is not None];A_=np.concatenate([np.concatenate([t['p'].reshape(-1,9) for t in o[5][:2] if t is not None]) for o in H]).astype(np.float32);I_=np.concatenate([np.full(sum(len(t)//3 for t in o[5][:2] if t is not None),i) for i,o in enumerate(H)]);T_=A_.reshape(-1,3,3);L_,U_=T_.min(1),T_.max(1);nr={id(o):i for i,o in enumerate(H)};      # walls of the next house close a seam too
out=np.zeros((200000,5),np.float32);R=[];T0=time.time()
for o in W:
    if o[1] not in('building','structure') or o[5][0] is None or not o[0].startswith(('Wohnhaus','Gewerbebau','Garage','Nebengeb','Wochenend','Schuppen','Gartenhaus')):continue      # photo places have boards and frames in front of the wall on purpose
    P=np.ascontiguousarray(o[5][0]['p'].reshape(-1,9),np.float32);T3=P.reshape(-1,3,3);lo,hi=T3.min((0,1))-.2,T3.max((0,1))+.2;k=np.flatnonzero((L_<hi).all(1)&(U_>lo).all(1));k=k[I_[k]!=nr[id(o)]];own=len(P);P=np.ascontiguousarray(np.concatenate([P,A_[k]]+([o[5][1]['p'].reshape(-1,9)] if o[5][1] is not None else [])),np.float32);n=C.slit(P,len(P),own,1.2,.006,.1,out,len(out))
    if n>0:
        q=out[:n].copy();q=q[[y>gy(x,z)+.03 for x,y,z in q[:,:3]]]      # above the ground only
        if not len(q):continue
        b=q[int(q[:,3].argmax())];R.append((float((q[:,3]*q[:,4]).sum()),o[0],float(q[:,4].sum()),float(q[:,3].max()),b[:3].round(2).tolist()))
import os,json
if os.environ.get('DUMP'):json.dump([[r[1],r[0],r[2],r[3],r[4]] for r in R],open(os.environ['DUMP'],'w'),ensure_ascii=False)
R.sort(reverse=True);print('objects',len(R),'open area m2',round(sum(r[0] for r in R),2),'length m',round(sum(r[2] for r in R)),'in',round(time.time()-T0),'s')
for r in R[:int(sys.argv[2]) if len(sys.argv)>2 else 12]:print(f'{r[0]:.3f} m2 {r[1][:32]:32s} length {r[2]:.1f} widest {r[3]*1000:.0f} mm at {r[4]}')
