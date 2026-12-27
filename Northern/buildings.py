import json,numpy as np
from navigation import world
import os
ALL=os.environ.get('BASDORF_ALL_ROOFS')=='1'
A=json.load(open('Northern/QA/objects.json'));B=[o for o in A if o['kind'] in ('survey','LoD1','LoD2')]
R=[(np.array(a),np.array(b)) for o in A if o['kind']=='secondary' for a,b in zip(o['path'],o['path'][1:])]
def near(o):
 p=np.array([o['x'],o['z']]);return min((np.linalg.norm(p-q),*q) for a,b in R for d in [b-a] for q in [a+d*np.clip((p-a)@d/(d@d),0,1)])
from prepare import load,cache,local,geo,data,ET
from pathlib import Path
import shapely as sh,csv,hashlib,math,gzip,struct
from refine_world import chunk_manifest
Q=Path('Northern/QA')
src=json.load(open(Q/'sources.json'))
for o in src:
 f=cache/o['file'];o['current']=hashlib.sha256(f.read_bytes()).hexdigest()
 if f.suffix=='.zip' and not ALL:assert o['current']==o['sha256']
if not ALL:(Q/'buildings_sources.json').write_text(json.dumps([[o['file'],o['url'],o['current'],'2026-12-27'] for o in src],indent=1))
D={};P={}
for e in ET.parse(cache/'GebaeudeBauwerk_0_1000.xml').findall('.//{*}GebaeudeBauwerk'):
 k=e.findtext('{*}oid')[:16];D[k]=[e.findtext('{*}'+n,'') for n in ('lagebeztxt','funktion')]
 P[k]=sh.union_all([sh.Polygon(local(*np.fromstring(t.text,sep=' ').reshape(-1,2).T)).buffer(0) for t in e.findall('.//{*}exterior//{*}posList')])
city={b['id']:b for b in load('city.json')}
W,N=load('osm.json');osm=[(i,sh.Polygon(p).buffer(0),t) for i,p,t in W if 'building' in t and len(p)>3]
for k in city:
 if k not in P:P[k]=sh.union_all([sh.Polygon(np.array(q[0])[:,[0,2]]).buffer(0) for f,q in city[k]['faces'] if f=='GroundSurface'])
rgb=np.load(data/'dop.npy',mmap_mode='r');H=np.load(data/'bdom.npy');T=np.load(data/'dgm.npy')
def samples(poly):
 if poly.is_empty:return np.array([],dtype=int),np.array([],dtype=int)
 a,b,c,d=poly.bounds
 x,z=np.meshgrid(np.arange(max(0,int((a+500)*5)),min(5000,math.ceil((c+500)*5))),np.arange(max(0,int((1500-d)*5)),min(5000,math.ceil((1500-b)*5))))
 m=sh.contains_xy(poly,(x+.5)/5-500,1500-(z+.5)/5)
 return z[m],x[m]
def link(x,z):
 lon,lat=geo(x,z);return f'https://www.openstreetmap.org/?mlat={lat:.7f}&mlon={lon:.7f}#map=19/{lat:.7f}/{lon:.7f}'
suff='ckwq ckwh ckwe clr2 ckw3 ckwn ckwu ckwB ckxb ckxn ckxv'.split();suff.remove('ckwB')
G=[next(o for o in B if o['id'].endswith(t)) for t in suff]
if ALL:G += sorted([o for o in B if o not in G and o['id'] in city],key=lambda o:(o['z'],o['x']))
F={r['id']:r for r in csv.DictReader(open(Q/'foundations.csv'))}
ids={o['id'] for o in B};assert len(ids)==281
with open(Q/('buildings_all_draft.csv' if ALL else 'buildings.csv'),'w',encoding='utf-8-sig') as file:
 w=csv.writer(file);w.writerow(['ID','Адрес ALKIS A или OSM B','X','Z','Назначение ALKIS','Геометрия','Высота модели м','bDOM–DGM p95 м','Основание','OSM B','Теги OSM','Карта','Источник геометрии','Дата','Статус','Нужно'])
 for o in G+[o for o in B if o not in G]+[o for o in A if o['kind']=='existing']:
  k=o['id'];x,z=o['x'],o['z'];p=P.get(k,sh.box(*o['bbox']));addr,fn=D.get(k,['','']);a,b=samples(p);ht=round(float(np.percentile(H[a,b]-T[a//5,b//5],95)),2) if len(a) else ''
  matches=[(g.intersection(p).area/g.union(p).area,i,t) for i,g,t in osm if g.intersects(p) and g.area];v,i,t=max(matches,default=(0,'',{}))
  if v<.55:i='';t={}
  if not addr and 'addr:street' in t and 'addr:housenumber' in t:addr=t['addr:street']+' '+t['addr:housenumber']+' (B)'
  u=next((r['url'] for r in src if r['file']=='lod2_'+o['source'].split()[-1]+'.zip'),src[-2]['url'])
  w.writerow([k,addr or 'D',x,z,fn or 'D',o['kind']+' '+o['grade'],o.get('height',''),ht,F.get(k,{}).get('review',''),'https://www.openstreetmap.org/way/'+i if i else '',str({a:b for a,b in t.items() if a in ['building','building:levels','roof:shape','roof:colour','roof:material','building:material','shop']}),link(x,z),u,'2025-11-20' if 'lod2' in u else '2026-12-27','буфер, сохранено' if o['kind']=='existing' else '01 крыша' if o in G else 'ожидает','фасад, окна, вход, материал, цоколь и трубы D'])
  if o in G:print(k,addr,round(x),round(z),link(x,z),ht)
domain=sh.box(-500,500,500,1500);known=ids|{o['id'] for o in A if o['kind']=='existing'}
print('extra',set(city)-known,[k for k,p in P.items() if k not in known and p.intersects(domain)])
cover=sh.union_all([P[k] for k in known if k in P])
extra=[]
for i,p,t in osm:
 p=p.intersection(domain)
 if p.area>6 and p.intersection(cover).area<.2*p.area:
  a,b=samples(p);extra.append([i,*np.round(p.centroid.coords[0],2),round(float(np.median(H[a,b]-T[a//5,b//5])),2) if len(a) else None])
print('osm extras',len(extra));(Q/'osm_review.json').write_text(json.dumps(extra))
for k,x,z,*_ in json.load(open(Q/'unresolved.json')):
 a,b=samples(P[k[:16]]);h=H[a,b]-T[a//5,b//5];print(k,D[k[:16]][1],np.round(np.percentile(h,[50,95,100]),2),round(P[k[:16]].intersection(cover).area,1))
print('mast',[(i,p,t.get('man_made')) for i,p,t in N if i=='2613262979'])
j,g=world(1);sp=g('sp').reshape(-1,3);sn=g('sn').reshape(-1,4);si=g('si')
patch={};cams=[];keys={};colors=[];vertex_owners={}
for o in G:
 k=o['id'];x,z=o['x'],o['z'];b=next(b for b in j['objs'] if b[0]==k);base,ox,oz=j['cells'][b[4]][:3];start,n=b[5][0];vs=np.unique(si[start:start+n]+base);vs=vs[np.isin(sn[vs,3],[20,21])]
 if not len(vs):continue
 roof=[np.array(q[0]) for name,q in city[k]['faces'] if name=='RoofSurface']
 surfaces=[]
 for face in roof:
  poly=sh.Polygon(face[:,[0,2]]).buffer(0);a,l=samples(poly.buffer(-.45) if poly.area>6 and not poly.buffer(-.45).is_empty else poly)
  if not len(a):continue
  mat=np.c_[face[:,0],face[:,2],np.ones(len(face))];coef=np.linalg.lstsq(mat,face[:,1],rcond=None)[0];err=H[a,l]-62-(((l+.5)/5-500)*coef[0]+(1500-(a+.5)/5)*coef[1]+coef[2])
  pix=rgb[a,l].astype(float);ok=(abs(err)<.65)&(pix[:,3]<1.4*pix[:,2]+10)
  if ok.sum()>12:surfaces.append((poly,pix[ok,:3][:,::-1]))
 if not surfaces:continue
 allpix=np.concatenate([v for _,v in surfaces]);median=np.median(allpix,axis=0)
 print(k,len(vs),len(allpix),median)
 colors.append([k,len(allpix),*median.tolist()])
 for v in vs:
  xyz=sp[v].astype(int)+np.rint(np.array([ox,0,oz+1228.8])*200).astype(int);t=tuple(map(int,xyz));m=int(sn[v,3]);col=np.rint(np.clip(median*1.17+12,49,224)).astype(int).tolist()
  keys[t+(m,)]=[int(v),m-17,*col];patch[int(v)]=[m-17,*col];vertex_owners[int(v)]=k
 _,u,v=near(o);cams.append([k,round(float(u),3),round(float(v),3),x,z,o['height']])
Path('Assets/Data/Zones/0_1/buildings01.csv').write_text(''.join(','.join(map(str,[v,*r]))+'\n' for v,r in sorted(patch.items())))
(Q/('roof_review_all.json' if ALL else 'group01.json')).write_text(json.dumps(dict(cameras=cams,roofRGB=colors),indent=1))
p,s,i,n,m=chunk_manifest();edits={};matched=[set(),set()]
for key,r in m['chunks'].items():
 ix,iz=map(int,key.split(','))
 if iz<4:continue
 for lev,k in enumerate((0,3)):
  raw=gzip.decompress((Path('browser')/r[k]).read_bytes());L=struct.unpack_from('<I',raw,4)[0];h=json.loads(raw[8:8+L]);off=(8+L+3)&~3
  a,c,*_=h['a']['sp'];a+=off
  if not c:continue
  d=np.frombuffer(raw,'u1',2*c,a).reshape(2,c).astype('i4');d=d[0]+256*d[1];pos=np.cumsum(((d>>1)^-(d&1)).reshape(3,-1),axis=1).astype('i2').T.astype(int)+np.rint([(ix+.5)*30720,h['y']*200,(iz+.5)*30720]).astype(int)
  a,c,*_=h['a']['sn'];mats=np.frombuffer(raw,'u1',c,off+a).reshape(4,-1)[3]
  for idx in np.where(np.isin(mats,[3,4] if lev else [20,21]))[0]:
   v=keys.get(tuple(pos[idx])+(int(mats[idx])+17*lev,))
   if v:edits.setdefault(r[k],[]).append([int(idx),*v[1:]]);matched[lev].add(v[0])
print('matches',list(map(len,matched)),len(patch))
assert all(any(r[2:]==v[1:] for rows in edits.values() for r in rows) for v in patch.values())
m['roof01']=edits
if ALL:
 from collections import Counter
 totals=Counter(vertex_owners.values());near_counts=Counter(vertex_owners[v] for v in matched[0]);far_counts=Counter(vertex_owners[v] for v in matched[1])
 (Q/'roof_coverage.json').write_text(json.dumps({k:[n,near_counts[k],far_counts[k]] for k,n in totals.items()},indent=1))
 p.write_text(s[:i]+json.dumps(m,ensure_ascii=False,separators=(',',':'))+s[i+n:]);raise SystemExit
# Gutter must stay under an actual roof along its full span. Remove unpaired drops.
from shapely import STRtree
polys=[];planes=[]
for b in city.values():
 for f,q in b['faces']:
  if f!='RoofSurface':continue
  a=np.array(q[0]);poly=sh.Polygon(a[:,[0,2]]).buffer(0)
  if poly.area<.01:continue
  polys.append(poly);planes.append(np.linalg.lstsq(np.c_[a[:,0],a[:,2],np.ones(len(a))],a[:,1],rcond=None)[0])
tree=STRtree(polys)
def supported(x,y,z):
 p=sh.Point(x,z)
 return any(-.005<=np.dot([x,z,1],planes[t])-y<=.38 for t in tree.query(p,predicate='dwithin',distance=.17))
def valid(r):
 _,x,y,z,a,_,_,l=r
 return all(supported(x+math.sin(a)*t,y,z+math.cos(a)*t) for t in np.linspace(-l/2,l/2,1+math.ceil(l/.2)))
keep=[];drops=[]
for rows in m['environment'].values():
 for r in rows:
  if r[3]>614.4 and r[0]==44 and valid(r):
   keep.append(r);_,x,y,z,a,_,_,l=r
   for d in (-1,1):drops.append(np.array([x+d*math.sin(a)*(l/2-.2),y,z+d*math.cos(a)*(l/2-.2)]))
for key,rows in m['environment'].items():
 m['environment'][key]=[r for r in rows if r[3]<=614.4 or r[0] not in [44,45] or (r[0]==44 and r in keep) or (r[0]==45 and any(np.linalg.norm(d-[r[1],r[2]+r[6],r[3]])<.08 for d in drops))]
print('north gutters retained',len(keep),len([r for rows in m['environment'].values() for r in rows if r[0]==45 and r[3]>614.4]))
p.write_text(s[:i]+json.dumps(m,ensure_ascii=False,separators=(',',':'))+s[i+n:])
