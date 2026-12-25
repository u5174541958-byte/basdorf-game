"""Automatic check of a new zone and of its borders with the zones that stand already.   ZONE=0_-1 python3 check.py   exit code 1 when something is wrong"""
import sys,os,json,pickle,subprocess;sys.path.insert(0,'/home/claude/v11/gen')
from ground import *
import seam,chunks
from scipy.spatial import cKDTree
bad=0
def ok(c,t):
    global bad
    print('PASS' if c else 'FAIL',t,flush=True);bad+=not c
# ---- the map file itself
J,A=chunks.read(WEB+'world.bin');O=J['objs'];nv=len(A['sp'])//3;ends=[c[0] for c in J['cells'][1:]]+[nv]
ok(len(J['cells'])==576 and all(not k or c[0]+int(A['si'][s:s+k].max())<nv for c in J['cells'] for s,k in c[4]) and all(not c[5][1] or int(A['gi'][c[5][0]:c[5][0]+c[5][1]].max())<len(A['gp'])//3 for c in J['cells']),f"map file: {len(O)} objects, {len(A['si'])//3} triangles, {len(A['gi'])//3} ground triangles, {len(A['id'])//11} plants and small things")
W=pickle.load(open(DATA+'world.pkl','rb'));B=lod2();kinds=collections.Counter(o[1] for o in W);print('    ',dict(kinds))
# ---- nothing made up: neither windows nor doors nor signs, no fences, no lamps
dec=sum(len(o[5][2])//3 for o in W if o[5][2] is not None);names=[m['name'] for m in J['models'] if m['n'] and m['name'].startswith(('lamp','car'))]
ok(dec==0 and not set(kinds)&{'sign','fence','lamps','cars','signal','marking'} and not names,f'plain houses: {dec} painted windows or doors, assumed things {names}')
ok(sum(o[1]=='building' for o in W)==len(B),f'every official house once: {len(B)}')
# ---- height of the houses against the official model
H={o[0].split(' ')[-1]:o for o in W if o[1]=='building'};dy=[]
for b in B:
    o=H.get(b['id'][-9:]);p=o and o[5][0]
    if p is None or not b['R']:continue
    dy.append(float(p['p'][:,1].max())-max(float(r[:,1].max()) for r in b['R']))
dy=np.array(dy);ok(np.abs(dy).max()<.12,f'height of {len(dy)} houses against the official model: largest difference {np.abs(dy).max():.2f} m')
# ---- floating or doubled parts, by the same audit as in the first zone
r=subprocess.run(['python3',ROOT+'audit/audit.py'],capture_output=True,text=True,env=os.environ,cwd=ROOT+'audit');L=json.load(open(DATA+'audit.json')) if r.returncode==0 else None;c=collections.Counter(a['type'] for a in L or []);ok(L is not None and len(L)<30 and not c.get('floating'),f'audit of all faces: {dict(c)} {r.stderr[-300:] if r.returncode else ""}')
# ---- borders
def rim(f,k):
    """ground corners on the border: along -> set of heights"""
    g=np.load(f+'gmesh.npz');P=np.concatenate([g[n].astype(float) for n in('land','kerb','road')]);ax=0 if k in 'we' else 2;s={'w':-E_,'e':E_,'n':E_,'s':-E_}[k];q=P[np.abs(P[:,ax]-s)<1e-3];return q[:,2-ax],q[:,1]
for k,f in seam.neighbours().items():
    a,ya=rim(DATA,k);b,yb=rim(f,seam.OPP[k]);ta,tb=cKDTree(np.c_[a,ya]),cKDTree(np.c_[b,yb]);da,db=tb.query(np.c_[a,ya])[0],ta.query(np.c_[b,yb])[0]
    ok(max(da.max(),db.max())<.012,f'border {k}: ground without gap or step, {len(np.unique(a.round(2)))} and {len(np.unique(b.round(2)))} points, largest distance {max(da.max(),db.max())*1000:.0f} mm')
    d=seam.SIDE[k];off=np.array((d[0]*2*E_,0,d[1]*2*E_));N_=pickle.load(open(f+'world.pkl','rb'))
    # rails: ends at the border meet
    def rails(L,s,ax,sh):
        o=[]
        for q in L:
            if q[1]=='rail' and q[5][0] is not None:p=q[5][0]['p'].astype(float);o.append(p[np.abs(p[:,ax]-s)<.02]+sh)
        return np.concatenate(o) if o else np.zeros((0,3))
    ax=0 if k in 'we' else 2;s={'w':-E_,'e':E_,'n':E_,'s':-E_}[k];ra=rails(W,s,ax,0);rb=rails(N_,-s,ax,off)
    if len(ra) or len(rb):x=cKDTree(ra).query(rb)[0].max() if len(ra) and len(rb) else 99.;y=cKDTree(rb).query(ra)[0].max() if len(ra) and len(rb) else 99.;ok(max(x,y)<.03,f'border {k}: rails meet, {len(ra)} and {len(rb)} corners, largest distance {max(x,y)*1000:.0f} mm')
    # houses: on one side only, none forgotten
    ia={b['id'] for b in B};nm={o[0].split(' ')[-1] for o in N_ if o[1] in('building','structure','collider')};dbl=[i for i in ia if i[-9:] in nm];L=json.load(open(GEO+'lod2.json'));lost=[]
    for q in L:
        p=np.concatenate([np.array(p)[:,:2] for t,p in q['s'] if t=='G'] or [np.zeros((1,2))]);m=(p.min(0)+p.max(0))/2;m=np.array((m[0],-m[1]));i=0 if k in 'we' else 1;e=(m[i]-s/1.)*np.sign(s)
        if 0<=e<20 and abs(m[1-i])<E_ and q['id'][-9:] not in nm:lost.append(q['id'][-9:])
    ok(not dbl,f'border {k}: houses that stand on both sides {dbl[:5]}');ok(not lost,f'border {k}: houses that no zone has {lost[:8]}')
    # trees twice
    def trees(D,sh):I=pickle.load(open(D+'inst.pkl','rb'));q=[(i[0]+sh[0],i[2]+sh[2]) for n in I if n[:3] in('pin','bir','spr','lin','map','oak','hor','fru') for i in I[n]];q=np.array(q);j=0 if k in 'we' else 1;return q[np.abs(q[:,j]-s)<12]
    ta,tb=trees(DATA,np.zeros(3)),trees(f,off);n=int((cKDTree(tb).query(ta)[0]<.8).sum()) if len(ta) and len(tb) else 0;ok(n==0,f'border {k}: trees that stand twice {n} of {len(ta)}+{len(tb)}')
    a,b=[cv2.imread(q+'base.png').astype(int) for q in(DATA,f)];e=np.abs(seam.line(a,k)-seam.line(b,seam.OPP[k])).mean();ok(e<2.5,f'border {k}: colour of the ground, mean difference {e:.1f} of 255')
sys.exit(1 if bad else 0)
