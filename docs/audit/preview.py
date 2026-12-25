"""quick look at corrected LoD2 houses: raw | corrected"""
import sys,copy,numpy as np,cv2
sys.path.insert(0,'/home/claude/v10/gen')
import ground as GR,survey as SV
raw=GR.lod2_raw();old={b['id'][-9:]:copy.deepcopy(b) for b in raw};L,log=SV.fix(raw);new={b['id'][-9:]:b for b in L}
def draw(b,az,S=230):
    c=np.mean([p for q in b['G'] for p in q],0);a=np.radians(az);f=np.array((np.sin(a),0,np.cos(a)));r=np.array((f[2],0,-f[0]));u=np.array((0,1,0))*.93+f*.37;im=np.full((S,S,3),235,np.uint8);d=[]
    R=max(np.abs((q-c)[:,[0,2]]).max() for q in b['G'])+3.
    for k in'WR':
        for q in b[k]:
            v=q-c-np.array((0,2.5,0));n=np.cross(q[1]-q[0],q[2]-q[0]);n=n/max(np.linalg.norm(n),1e-9);z=(v@f).mean();s=.55+.45*abs(n@np.array((.4,.75,.5)));d.append((z,np.stack([(v@r)/R*S/2+S/2,S/2-(v@u)/R*S/2],1),(np.array((90,90,200) if k=='R' else (200,215,225))*s).astype(int).tolist()))
    for z,p,col in sorted(d,key=lambda t:-t[0]):cv2.fillPoly(im,[np.round(p*8).astype(np.int32)],col,8,3);cv2.polylines(im,[np.round(p*8).astype(np.int32)],True,(40,40,40),1,8,3)
    return im
out=[]
for i,k in log['annex']:
    if len(sys.argv)<2 and max(abs(k[0][0]),abs(k[0][1]))>560:continue
    if not any(t[2]>0 for t in k)==(len(sys.argv)<2):continue
    t=[t for t in k if t[2]>0][0] if len(sys.argv)<2 else k[0];c=np.mean([p for q in old[i]['G'] for p in q],0);az=np.degrees(np.arctan2(c[0]-t[0],c[2]-t[1]))+25
    a,b=draw(old[i],az),draw(new[i],az);cv2.putText(a,i[-5:],(4,14),0,.45,(0,0,0),1);cv2.putText(b,str(t),(4,14),0,.38,(0,0,0),1);out.append(np.hstack([a,b]))
while len(out)%4:out.append(out[0]*0)
cv2.imwrite('/tmp/o.jpg',np.vstack([np.hstack(out[i:i+4]) for i in range(0,len(out),4)]),[1,88]);print(len(log['annex']),[(i,k) for i,k in log['annex'] if k[0][2]<0])
