"""Evidence-directed road profile refinement for BASDORF 1.9.7. No chunk/terrain rewrites.
The render and surface masks share the same signed distance grid. Preserve zone 0 and intersections.
"""
from scenery_grid import *
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
import xml.etree.ElementTree as ET
from pathlib import Path
import hashlib
BASE=A.copy()
# routes were exported by BASDORF eastern survey. Only documented segments are changed.
R=json.load(open(Path(__file__).parent/'road-inputs/east-routes.json'))
def sample(points,step=.32):
 p=np.asarray(points,float);d=np.diff(p,axis=0);l=np.linalg.norm(d,axis=1);a=[];t=[];s=[];start=0
 for v,w,L in zip(p[:-1],d,l):
  if L<.01:continue
  q=np.arange(0,L,step);a.extend(v+q[:,None]*w/L);t.extend([w/L]*len(q));s.extend(start+q);start+=L
 a.append(p[-1]);t.append(t[-1]);s.append(start)
 return np.asarray(a),np.asarray(t),np.asarray(s)
def grid(points,margin):
 p=np.asarray(points);lo=p.min(0)-margin;hi=p.max(0)+margin
 j,i=np.floor((lo[0]+614.4)/.6),np.floor((1843.2-hi[1])/.6)
 J_,I_=np.ceil((hi[0]+614.4)/.6),np.ceil((1843.2-lo[1])/.6)
 rr,cc=np.mgrid[int(max(0,i)):int(min(4096,I_)),int(max(0,j)):int(min(4096,J_))]
 return rr,cc,np.stack([(cc+.5)*.6-614.4,1843.2-(rr+.5)*.6],-1)
def sdval(d):return np.clip(np.rint(128+51*d),0,255).astype('u1')
def valid(P):return (np.max(P,axis=-1)>502)&(np.max(P,axis=-1)<1497)&(np.min(P,axis=-1)>-497)
def fade(x):return np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
def rgb_mask(a):
 colors=np.array([[108,105,78],[104,108,109],[166,162,149],[149,132,105],[162,148,132]],'u1')
 k=np.where(a[0]>128,1,np.where(a[3]>128,4,np.where(a[1]>128,2,np.where(a[2]>128,3,0))))
 return colors[k]
def patch_profile(route,width,reason):
 pts=route['paths'][0];p,t,s=sample(pts)
 rr,cc,P=grid(pts,10);d,ind=cKDTree(p).query(P);along=s[ind]
 # Never affect another named street at a junction; preserve 10 m around all its vertices/segments.
 other=[]
 for w in R:
  if w['name']==route['name']:continue
  if w['kind'] not in ('residential','living_street','unclassified','service','secondary','tertiary','track','footway','path','cycleway'):continue
  for path in w['paths']:
   q=np.asarray(path)
   if q[:,0].max()<P[...,0].min()-12 or q[:,0].min()>P[...,0].max()+12 or q[:,1].max()<P[...,1].min()-12 or q[:,1].min()>P[...,1].max()+12:continue
   if len(q)>1:other.extend(sample(q,1)[0])
 junction=cKDTree(other).query(P)[0] if other else np.full(d.shape,100.)
 amt=fade((np.minimum(along,s[-1]-along)-9)/8)*fade((junction-6)/5)
 ok=valid(P)&(d<5.8)&(amt>0)&(BASE[0,rr,cc]>12)&(BASE[3,rr,cc]<128)
 # Exact width targets refer to the reported construction design, not a new survey.
 val=sdval(width/2-d)
 old=A[0,rr,cc]
 new=np.rint(old*(1-amt)+val*amt).astype('u1')
 # Do not widen over a mapped sidewalk or other paving.
 ok &= ((new<=old)|(BASE[1,rr,cc]<128))
 A[0,rr[ok],cc[ok]]=new[ok]
 report.append(dict(zone=2,name='Rosenstraße',id=route['id'],target_width_m=width,length_m=round(float(s[-1]),1),changed_pixels=int(np.count_nonzero(ok&(old!=new))),detail=reason))
# Waldheimstraße, verified photo: rough shoulder opposite the existing path.
def shoulder():
 w=next(w for w in R if w['id']=='23304924');p,t,s=sample(w['paths'][0][::-1]);idx=cKDTree(p).query([1035,580])[1];center=s[idx]
 rr,cc,P=grid(p[(s>center-53)&(s<center+53)],10);d,ind=cKDTree(p).query(P);n=np.stack([-t[ind,1],t[ind,0]],-1)
 signed=((P-p[ind])*n).sum(-1) # left when looking NE
 # derive edge from existing asphalt, not the OSM nominal width; extend rough shoulder by <= .75 m
 asphalt=BASE[0,rr,cc];paving=BASE[1,rr,cc];gravel=BASE[2,rr,cc]
 dist_to_road=np.maximum(0,(128-asphalt.astype(float))/51)
 amount=fade((53-abs(s[ind]-center))/10)
 sd=np.minimum(dist_to_road-.07,.78-dist_to_road)
 val=sdval(sd);new=np.maximum(gravel,np.rint(gravel*(1-amount)+val*amount).astype('u1'))
 ok=valid(P)&(signed>0)&(d<7)&(asphalt<128)&(asphalt>65)&(paving<105)&(BASE[3,rr,cc]<105)&(amount>0)
 A[2,rr[ok],cc[ok]]=new[ok]
 report.append(dict(zone=3,name='Waldheimstraße',length_m=106,changed_pixels=int(np.count_nonzero(ok&(new!=gravel))),detail='Visual gravel/rough shoulder on the left, existing raised path and lamps on right retained. 2023 photograph only establishes this local segment.'))
# Northern B109: existing both-side paved strips; use municipal 2 m design width.
# Select only actual already-paved cells around street, not guessed position or newly invented footways.
def north():
 root=ET.parse(Path(__file__).parent/'road-inputs/north.osm').getroot()
 nodes={x.attrib['id']:(float(x.attrib['lon']),float(x.attrib['lat'])) for x in root.findall('node')}
 out=[];changed=0;length=0
 for way in root.findall('way'):
  tag={x.attrib['k']:x.attrib['v'] for x in way.findall('tag')}
  if tag.get('name')!='Prenzlauer Straße' or tag.get('sidewalk')!='both' or tag.get('sidewalk:both:surface')!='paving_stones':continue
  # Fit from published 4-zone bounds. Small sub-metre error is covered by existing-mask constraint.
  pts=[nodes[x.attrib['ref']] for x in way.findall('nd') if x.attrib['ref'] in nodes]
  if len(pts)<2:continue
  pts=np.array([((x-13.43670005)/.0000147973,(z-52.7130000)/.0000089864) for x,z in pts])
  p,t,s=sample(pts);sel=(p[:,0]>-490)&(p[:,0]<490)&(p[:,1]>535)&(p[:,1]<1480)
  if sel.sum()<10:continue
  rr,cc,P=grid(p[sel],14);d,ind=cKDTree(p).query(P);n=np.stack([-t[ind,1],t[ind,0]],-1);signed=((P-p[ind])*n).sum(-1)
  # Detect centre of both actual paved strips in cross-sections. Do not bridge side roads or absent paths.
  for sign in [-1,1]:
   offs=np.arange(3,10.01,.2)*sign;Q=p[:,None]+np.stack([-t[:,1],t[:,0]],1)[:,None]*offs[None,:,None]
   I=np.clip(((1843.2-Q[...,1])/.6).astype(int),0,4095);K=np.clip(((Q[...,0]+614.4)/.6).astype(int),0,4095)
   present=(BASE[1,I,K]>128)&(BASE[0,I,K]<128)
   size=present.sum(1);mid=(present*offs).sum(1)/np.maximum(size,1)
   # Select traces with measured pavement: keep narrow paths and exclude plazas/crossings.
   good=(size>=6)&(size<=14)&sel&(np.abs(mid)>3.4)&(np.abs(mid)<8.5)
   weight=fade((np.minimum(s,s[-1]-s)-8)/7)*good
   val=sdval(1.-np.abs(signed-mid[ind]))
   old=A[1,rr,cc];amt=weight[ind]*fade((2.1-np.abs(signed-mid[ind]))/.65)*.85
   ok=valid(P)&(amt>0)&(BASE[0,rr,cc]<118)&(BASE[1,rr,cc]>37)&(BASE[2,rr,cc]<138)&(BASE[3,rr,cc]<128)
   new=np.rint(old*(1-amt)+val*amt).astype('u1')
   A[1,rr[ok],cc[ok]]=new[ok]
   changed+=np.count_nonzero(ok&(new!=old));length+=good.sum()*.32
  out.append(way.attrib['id'])
 report.append(dict(zone=1,name='Prenzlauer Straße / L100',ids=out,target_width_m=2,length_m=round(length,1),changed_pixels=int(changed),detail='Existing paved shared-path edges only, both sides where supported by the previous map. Municipal design 2012; crossings and missing traces retained.'))
report=[]
patch_profile(next(w for w in R if w['id']=='23304896'),5.5,'Waldheimstraße–Rosengarten project width; preserve actual mapped sidewalk placement and junctions.')
patch_profile(next(w for w in R if w['id']=='36130753'),4.8,'Fliederstraße toward Waldkorso: narrower asphalt, no new sidewalk. Section outside game not changed.')
shoulder();north()
# Encode absolute replacement only for differing cells. Validate every changed texel outside zone 0.
changed=A!=BASE;patch={}
for ch,i,j in zip(*np.where(changed)):
 x=(j+.5)*.6-614.4;z=1843.2-(i+.5)*.6
 assert max(x,z)>502 and max(x,z)<1497 and min(x,z)>-497
for k in J['chunks']:
 x,z=map(int,k.split(','));u,v=(x+4)*256,(11-z)*256
 q=changed[:,v:v+256,u:u+256].reshape(4,-1)
 val=A[:,v:v+256,u:u+256].reshape(4,-1)
 runs=[]
 for ch,m in enumerate(q):
  ix=np.flatnonzero(m)
  if len(ix):
   for g in np.split(ix,np.flatnonzero(np.diff(ix)>1)+1):runs.append([ch,int(g[0]),val[ch,g].tolist()])
 if runs:patch[k]=runs
assert all(t['changed_pixels']>0 for t in report),report
assert np.count_nonzero(changed)==sum(len(values) for runs in patch.values() for _,_,values in runs)
print(json.dumps(report,ensure_ascii=False,indent=2));print('tiles',len(patch),'changed',int(changed.sum()))
(D/'roads-198.json').write_text(json.dumps(patch,separators=(',',':')))
(D/'roads-198-report.json').write_text(json.dumps({'base':'1.9.7 / 98e3711','patch_pixels':int(changed.sum()),'chunks':len(patch),'profiles':report,'limitations':'Surface masks and visual road cross sections only. Terrain, collision meshes, original road junctions, zone 0 and rails unchanged. No current survey of all roads.'},ensure_ascii=False,indent=2))
# compact engineering before/after plan views from actual packed mask, not game screenshots.
from PIL import Image,ImageDraw,ImageFont
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',20)
w=1300;out=Image.new('RGB',(w,940),'#eaf0f5');dr=ImageDraw.Draw(out)
dr.text((20,12),'BASDORF • profiles 1.9.7 / 1.9.8 (surface masks)',font=font,fill='#172431')
for k,(name,x,z) in enumerate([('Zone 1 • Prenzlauer Straße',-149,904),('Zone 2 • Rosenstraße',826,-169),('Zone 3 • Waldheimstraße',1035,577)]):
 i=int((1843.2-z)/.6);j=int((x+614.4)/.6);y=58+k*292
 dr.text((25,y),name,font=font,fill='#172431')
 for n,data in enumerate([BASE,A]):
  a=rgb_mask(data[:,i-58:i+58,j-144:j+144])
  im=Image.fromarray(a).resize((605,240),Image.Resampling.NEAREST);out.paste(im,(20+n*640,y+42))
  dr.text((20+n*640,y+23),'Before' if n==0 else 'After',font=font,fill='#172431')
out.save('/tmp/BASDORF-road-profile-check.png')
