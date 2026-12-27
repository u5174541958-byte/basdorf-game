"""Reusable low-rise building references from the user's existing verified inventory.
Actual mesh/UV/material data can be extracted from the original world file.
Never replace a known LoD2 footprint or claim the reference facade is the target.
"""
import argparse,csv,json,math
from pathlib import Path
import numpy as np
from navigation import world
ROOT=Path(__file__).resolve().parents[1];CAT=ROOT/'Northern/house_library.json'

def catalogue():
 j,_=world(0);by={o[0]:o for o in j['objs'] if o[1]=='building' and o[3] and o[4]>=0};out=[]
 for r in csv.DictReader(open(ROOT/'BUILDING_INVENTORY.csv',encoding='utf-8-sig'),delimiter=';'):
  name=r['объект'];dims=[float(r[k]) for k in ('ширина X','ширина Z','высота')]
  if name not in by or r['внешний вид подтверждён снимком']!='да' or not (4<=dims[2]<=8 and 5<=dims[0]<=20 and 5<=dims[1]<=20):continue
  if any(k in name.lower() for k in ('bistro','netto','gartenhaus','schuppen','garage')):continue
  o=by[name];out.append(dict(id=f'house-{len(out)+1:02d}',name=name,source=r['источник'],sourcePosition=[float(r[k]) for k in ('X','земля Y','Z')],dimensions=dims,meshTriangles=sum(t[1] for t in o[5])//3,sourceVerified=True,targetGrade='C',roofNeedsRebake=True))
 return out

def match(width,depth,height,limit=.16):
 """Rotation (90°) and maximum size mismatch; returns no candidate if too different."""
 if min(width,depth,height)<=0:raise ValueError('positive metres required')
 matches=[]
 for house in json.loads(CAT.read_text()):
  a,b,h=house['dimensions']
  for rot,w,d in [(0,a,b),(90,b,a)]:
   ratio=[width/w,depth/d,height/h];score=max(abs(v-1) for v in ratio)
   if score<=limit:matches.append(dict(id=house['id'],name=house['name'],rotation=rot,scale=[round(v,4) for v in ratio],mismatch=round(score,4),targetGrade='C'))
 return sorted(matches,key=lambda h:h['mismatch'])[:5]

def extract(id,path):
 house=next(h for h in json.loads(CAT.read_text()) if h['id']==id);j,get=world(0);o=next(o for o in j['objs'] if o[0]==house['name']);base,ox,oz=j['cells'][o[4]][:3];pivot=np.array(house['sourcePosition']);si=get('si');chunks=[si[at:at+n]+base for at,n in o[5]];allidx=np.concatenate(chunks);unique,inv=np.unique(allidx,return_inverse=True);xyz=get('sp').reshape(-1,3)[unique].astype('f')/200+[ox,0,oz]-pivot
 # Each class (solid, fine trim, decals, cutouts) and original material IDs/UVs are retained.
 # Roof ortho material IDs 20..24 are tied to the source map: bake/reselect the roof material before placing elsewhere.
 normals=get('sn').reshape(-1,4)[unique];uv=get('su').reshape(-1,2)[unique];colors=get('sc').reshape(-1,4)[unique]
 seg=get('cs').reshape(-1,7)[o[7]:o[7]+o[8]].copy();seg-=np.array([pivot[0],pivot[2],pivot[0],pivot[2],pivot[1],pivot[1],pivot[1]])
 posts=get('cc').reshape(-1,5)[o[9]:o[9]+o[10]].copy();posts-=np.array([pivot[0],pivot[2],0,pivot[1],pivot[1]])
 boxes=get('cb').reshape(-1,7)[o[11]:o[11]+o[12]].copy();boxes[:,:3]-=pivot
 floors=get('ct').reshape(-1,9)[o[15]:o[15]+o[16]].copy();floors-=np.tile(pivot,3)
 np.savez_compressed(path,positions=xyz.astype('f4'),normal_material=normals,uv=uv,color=colors,indices=inv.astype('u4'),class_counts=np.array([len(q) for q in chunks]),segments=seg,posts=posts,boxes=boxes,floors=floors,metadata=json.dumps(house,ensure_ascii=False))
 return len(unique),len(inv)//3
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--catalogue',action='store_true');p.add_argument('--match',nargs=3,type=float);p.add_argument('--extract',nargs=2);a=p.parse_args()
 if a.catalogue:CAT.write_text(json.dumps(catalogue(),ensure_ascii=False,indent=2)+'\n');print('templates',len(json.loads(CAT.read_text())))
 if a.match:print(json.dumps(match(*a.match),ensure_ascii=False,indent=2))
 if a.extract:print('vertices, triangles:',extract(*a.extract))
