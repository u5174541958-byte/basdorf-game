"""Tracks, booms, lanes of the traffic -> life.bpk.   pack.py OUT"""
import sys,os,json,pickle,struct,numpy as np
from soup import *
from bpk import *
import graph as G
from roads import free
OUT=sys.argv[1] if len(sys.argv)>1 else PACKS;pk=Pak()
# ---- tracks: four ways of travel, place every 2 m, height of the rail heads
R=pickle.load(open(LIFE+'tracks.pkl','rb'));names=['north','south','north2','south2'];P=np.concatenate([R[k] for k in names]).astype('<f4');pk.add('life.track',P.tobytes());pk.add('life.trackn',np.array([len(R[k]) for k in names],'<i4').tobytes())
B=json.load(open(os.path.join(H_,'booms.json')));pk.add('life.boom',np.array([[b['x'],b['y'],b['z'],b['yaw'],b['l'],b['g'],b['w']] for b in B],'<f4').tobytes())
# ---- network
LN,CN=G.LN,G.CN;alive=sorted(G.alive);num={i:k for k,i in enumerate(alive)};cn=[c for c in CN if c['f'] in G.alive and c['t'] in G.alive];node={}
def nid(n):return node.setdefault(str(n),len(node))
W=[];PT=[];first=0;nxt=[];edge={}
byf={}
for j,c in enumerate(cn):byf.setdefault(c['f'],[]).append(len(alive)+j)
STOP=[]                                   # path, metres along, kind (1 level crossing, 2 lights of the main crossing, 3 push button lights, 4 give way), number
def seg(p0,p1,a,b):
    """crossing of the way p0-p1 with the line a-b: share of the way or None"""
    d=p1-p0;e=b-a;q=d[0]*e[1]-d[1]*e[0]
    if abs(q)<1e-9:return None
    w=a-p0;u=(w[0]*e[1]-w[1]*e[0])/q;v=(w[0]*d[1]-w[1]*d[0])/q;return u if 0<=u<=1 and -.35<=v<=1.35 else None
xy=lambda b:np.array([b['x'],b['z']])
A=B[:8];C=B[8:];LINES=[(0,xy(A[0]),xy(A[5]),xy(A[3]),xy(A[4])),(1,xy(C[0]),xy(C[1]),xy(C[2]),xy(C[3]))]      # crossing, line of the booms on one side, on the other side
main=np.array(G.R.pos['264464868']);push=np.array(G.R.pos['393328020']);print('main crossing',main.round(1),'push button',push.round(1))
def cross(P,a,b):
    s=0
    for p,q in zip(P,P[1:]):
        u=seg(p,q,a,b)
        if u is not None:return s+u*np.hypot(*(q-p))
        s+=np.hypot(*(q-p))
    return None
def add(P,kind,speed,single,ed,nd,nx,turn):
    global first
    i=len(W);P=np.asarray(P,float);l=float(np.hypot(*np.diff(P,axis=0).T).sum());W.append([first,len(P),kind,speed,single,ed,nd,len(nxt),len(nx),turn]);nxt.extend(nx);PT.append(P);first+=len(P)
    for g,a1,b1,a2,b2 in LINES:
        s1,s2=cross(P,a1,b1),cross(P,a2,b2)
        if s1 is None and s2 is None:continue
        s=s1 if s2 is None or s1 is not None and s1<s2 else s2;STOP.append([i,max(.5,s-2.6),1,g]);print('  level crossing',g,'path',i,LN[alive[i]]['name'] if i<len(alive) else 'bend','stop at',round(s-2.6,1),'of',round(l,1))
    return i,l
for i in alive:
    l=LN[i];k,ln=add(l['P'],0,13.9 if l['h']=='secondary' else 2.8 if l['h']=='living_street' and l['w']<4.2 else 5.5 if l['h']=='living_street' else 8.3,int(l['single'])+2*int(l['single'] and l['tight']),l['e']*2+l['s'],nid(l['b']),byf.get(i,[]),0)
    if str(l['b'])=='264464868':STOP.append([k,max(.5,ln-.3),2,0 if l['name'].startswith('Prenzlauer') else 1])
    elif l['h']!='secondary' and any(LN[cn[c-len(alive)]['t']]['h']=='secondary' for c in byf.get(i,[])):STOP.append([k,max(.5,ln-.3),4,0])
    d=np.hypot(*(l['P']-push).T)
    if d.min()<4 and l['h']=='secondary':
        j=int(d.argmin());s=float(np.hypot(*np.diff(l['P'][:j+1],axis=0).T).sum());STOP.append([k,max(.5,s-4.2),3,0]);print('  push button lights: path',k,'stop at',round(s-4.2,1),'of',round(ln,1))
for j,c in enumerate(cn):
    k=c['turn'];P=c['P'];q=np.gradient(np.unwrap(np.arctan2(*np.gradient(P,axis=0).T)));st=np.hypot(*np.gradient(P,axis=0).T);R_=1/max(1e-4,np.percentile(np.abs(q)/np.maximum(st,1e-3),80));add(P,1,min(13.9 if LN[c['f']]['h']=='secondary' and LN[c['t']]['h']=='secondary' else 8.3,max(2.6,(2.1*R_)**.5)),0,-1,nid(c['node']),[num[c['t']]],k)
PT=np.concatenate(PT).astype('<f4');pk.add('life.way',np.array(W,'<f4').tobytes());pk.add('life.next',np.array(nxt,'<i4').tobytes());pk.add('life.place',PT.tobytes());pk.add('life.stop',np.array(sorted(STOP),'<f4').tobytes())
nn=np.zeros((len(node),2),'<f4')
for n,i in node.items():
    if n in G.R.pos:nn[i]=G.R.pos[n]
    else:nn[i]=(1e5,1e5)
pk.add('life.node',nn.tobytes())
print('ways',len(W),'lanes',len(alive),'places',len(PT),'stops',len(STOP),'junctions',len(node),'bytes',pk.write(OUT+'life.bpk'))
