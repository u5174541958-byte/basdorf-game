"""Northern native zone. Run after terrain.py."""
from mesh import *
from shapely import Point,STRtree
import mapbox_earcut as ear
# Reuse the parent atlas convention, without running legacy workstation scripts.
def face(W,o,N,w,h,col,mat,cls=0,uv=None,off=0.,size=None):
    """upright rectangle centred at o (3-vector, centre) facing N"""
    N=nrm(N);T=nrm(np.cross(N,Y)) if abs(N[1])<.99 else np.array((1.,0,0));U=np.cross(T,N);U=U if U[1]>=0 else -U;c=np.asarray(o,float)+N*off;a,b,d,e=c-T*w/2-U*h/2,c+T*w/2-U*h/2,c+T*w/2+U*h/2,c-T*w/2+U*h/2
    if uv is None:
        s=size or SIZE.get(mat,1.);k=np.array([(q@T/s,q[1]/s) for q in(a,b,d,e)]);k-=np.floor(k.min(0));uv=k
    W.poly([a,e,d,b],[uv[0],uv[3],uv[2],uv[1]],col,mat,cls,N)
def opening(W,o,N,w,h,cell,off=.008):
    if h<.30 or w<.25:return
    """window or door in the wall plane; the shader sets it back into the wall"""
    face(W,o,N,w,h,(w/6*255,h/6*255,cell),WIN,2,[(0,0),(1,0),(1,1),(0,1)],off)
def sill(W,o,N,w,h,col=(186,184,178)):
    if h<.30 or w<.25:return
    T=np.cross(N,Y);W.box(np.asarray(o,float)-Y*(h/2+.025)+N*.05,math.atan2(-T[2],T[0]),(w+.12,.045,.15),col,MATT,1,'f')
W=World();items=[];labels={};counts=collections.Counter()
def add(id,kind,grade,src,x,z,**kw):
 items.append(dict(id=str(id),kind=kind,grade=grade,source=src,x=round(x,4),z=round(z,4),**kw));counts[kind]+=1
from foundations import foundations
east=hasattr(sys.modules['native'],'zone')
if not east:
 from extras import evidence
 city.extend(evidence())
footprints=[polygon(b) for b in city];houses=STRtree(footprints)
routes=list(roads());barriers=STRtree(footprints+[l.buffer(w/2+(.18 if k!='secondary' else 2.2)) for _,k,t,w,l in routes])
off=np.array([0.,0.,Z]);white=(124,124,124)
def buildings():
 oldids=str(J['objs'])
 for b,foot in zip(city,footprints):
  x,z=b['center'];key=b['id'];r=random.Random(key)
  if key in oldids:
   add(key,'existing','A',b['tile'],x,z,bbox=b['extent'],appearance='unchanged');continue
  assert east or z>=E
  W.begin(key,'building','LGB '+b['tile']+' | facade C',False,9999,78)
  col,mat=r.choice([(0xe5dfd4,PLASTER),(0xe3d3b3,PLASTER),(0xd4cabe,PLASTER),(0xdcdad4,PLASTER),(0xc6beb1,PLASTER),(0xab7256,CLINKER)])
  lo=min(p[1] for k,q in b['faces'] for p in q[0])
  top=max(p[1] for k,q in b['faces'] for p in q[0])
  if east:
   # Render LoD2, varying the existing component family by function and available frontage.
   small=foot.area<45 or b['fn'].endswith(('2463','2723','2720'))
   if small:col,mat=r.choice([(0xcac5bb,PLASTER),(0xa68b70,PLANK),(0xb6aba0,CLINKER)])
  flats=0;windows=0;door=False;faces=0;err=0
  for k,q in b['faces']:
   if k=='GroundSurface':continue
   assert len(q)==1
   p=np.asarray(q[0])-off
   if np.allclose(p[0],p[-1],rtol=0,atol=.00001):p=p[:-1]
   center=p.mean(0);v=p-center;N=nrm(np.cross(v,np.roll(v,-1,axis=0)).sum(0))
   if np.linalg.norm(N)<.9:counts['degenerate']+=1;continue
   roof=k=='RoofSurface'
   if roof and N[1]<0:N=-N
   if not roof and foot.contains(Point((center+off+N*.04)[[0,2]])) and not foot.contains(Point((center+off-N*.04)[[0,2]])):N=-N
   T=nrm(np.cross(N,Y if abs(N[1])<.98 else [1,0,0]));U=np.cross(T,N)
   uv=np.stack([v@T,v@U],1);poly=Polygon(uv);area=0
   for ix in ear.triangulate_float64(uv,np.array([len(p)],'u4')).reshape(-1,3):
    tri=p[ix];sign=np.dot(np.cross(tri[1]-tri[0],tri[2]-tri[0]),N)
    if abs(sign)<1.e-7:continue
    area+=abs(sign)/2
    if sign<0:tri=tri[::-1]
    W.poly(tri,[(0,0)]*3,white if roof else col,(21 if N[1]>.987 else 20) if roof else mat,n=N)
    if roof:W.o.col.append(('tri',*tri.ravel().tolist()))
   err+=abs(poly.area-area);faces+=1
   if roof or abs(N[1])>.03:continue
   a,h0,c,h1=poly.bounds;w=c-a;h=h1-h0
   if w<1.95 or h<2.2 or foot.area<27:continue
   # Short gutter and outlet along exposed, level eaves only. Geometry grade C.
   if w>3 and h>2.65 and poly.covers(box(a+.09,h1-.17,c-.09,h1-.07)):
    p0=center+T*(a+.11)+U*(h1-.11)+N*.062
    p1=center+T*(c-.11)+U*(h1-.11)+N*.062
    if not any(len(houses.query(Point((pt+off)[[0,2]]),predicate='intersects')) for pt in (p0,p1,(p0+p1)/2)):
     W.tube(p0,p1,.056,.056,0x66696b,GALV,6,1)
     hbase=groundY(p0[0],p0[2]+Z)
     if hbase<p0[1]-1 and hbase>center[1]+h0-.45:
      W.tube(p0,[p0[0],hbase+.015,p0[2]],.047,.047,0x737475,GALV,6,1)
   if east and small:
    if not door and w>3 and poly.covers(box(-1.3,h0+.05,1.3,h0+2.17)):
     o=center+U*(h0+1.11)
     if not len(houses.query(Point((o+off+N*.25)[[0,2]]),predicate='intersects')):
      face(W,o,N,2.55,2.10,0xaba8a0,SHEET,1,off=.025);door=True
    continue
   rows=max(1,int((h+.4)/2.75));cols=max(1,int(w/(r.choice([2.65,2.95,3.3]) if east else 2.95)))
   for j in range(rows):
    for i in range(cols):
     u=a+(i+.5)*w/cols;d=not door and i==0 and j==0 and w>=4.0 and center[1]+h0<lo+.5
     ww,hh=(1.03,2.04) if d else (1.22,1.31)
     sy=h0+(.05 if d else .87)+j*2.8+hh/2
     if not poly.covers(box(u-ww/2-.16,sy-hh/2-.02,u+ww/2+.16,sy+hh/2+.12)):continue
     o=center+T*u+U*sy;pt=Point((o+off+N*.22)[[0,2]])
     if len(houses.query(pt,predicate='intersects')):continue
     if o[1]-hh/2<groundY(pt.x,pt.y)-.07:continue
     opening(W,o,N,ww,hh,r.randrange(40,44) if d else r.randrange(16),.017)
     if east:
      # Projecting edge profiles give near views physical window and door depth.
      for side in (-1,1):
       W.box(o+N*.05+T*side*(ww/2+.028),math.atan2(-T[2],T[0]),(.055,hh+.095,.095),0xd9d7d1,MATT,1,'f')
      W.box(o+N*.05+Y*(hh/2+.028),math.atan2(-T[2],T[0]),(ww+.11,.055,.10),0xd9d7d1,MATT,1,'f')
     if d:door=True
     else:sill(W,o,N,ww,hh);windows+=1
  baseDelta,foundation=foundations(W,b,foot,houses,lo,top)
  add(key,'LoD2' if b['tile'].startswith('33') else 'LoD1' if b['tile'].startswith('LoD1') else 'survey','A' if b['tile'].startswith('33') else 'C',b['tile'],x,z,bbox=b['extent'],function=b['fn'],facade='C',windows=windows,door=door,height=round(top-lo,3),faces=faces,areaError=round(err,5),baseDelta=baseDelta,foundation=foundation)
def transit():
 rails=oldrail()
 for seq,(wid,k,t,w,line) in enumerate(routes):
  for g in get_parts(live.intersection(line)):
   if g.length<.05:continue
   mid=g.interpolate(.5,normalized=True);x,z=mid.coords[0]
   add('osm:'+wid+':'+str(seq),k,'B','OSM',x,z,length=round(g.length,3),width=w,widthGrade='B' if 'width' in t else 'C',path=np.array(g.coords).round(4).tolist(),tags=t)
   name=t.get('name')
   if name and k!='rail' and g.length>max(50,labels.get(name,[0])[0]):
    dx,dz=np.subtract(g.interpolate(g.length/2+3).coords[0],g.interpolate(g.length/2-3).coords[0])
    labels[name]=[g.length,[name,round(x,1),round(z-Z,1),round((math.degrees(math.atan2(dz,dx))+90)%180-90,1)]]
   if k not in ('rail','secondary'):continue
   dist=np.arange(0,g.length,2.6 if k=='rail' else 12.)
   if k=='secondary':
    for i,d in enumerate(dist):
     if d+4>g.length:continue
     a,b=[np.array(g.interpolate(d+j).coords[0]) for j in (0,4)]
     normal=nrm([b[1]-a[1],a[0]-b[0]])*.06
     W.begin('stripe '+wid+' '+str(i),'paint','OSM C',False,140)
     for r in range(4):
      u=a+(b-a)*r/4;v=a+(b-a)*(r+1)/4
      p=[[x,groundY(x,z)+.023,z-Z] for x,z in (u-normal,v-normal,v+normal,u+normal)]
      W.poly(p,[(0,0)]*4,0xdddcd5,MATT)
    continue
   ctr=np.array([g.interpolate(d).coords[0] for d in [*dist,g.length]])
   ds=np.gradient(ctr,axis=0);ds/=np.linalg.norm(ds,axis=1)[:,None]
   ns=ds[:,[1,0]]*[1,-1];heights=np.array([groundY(*p)+.27 for p in ctr])
   ends={}
   for i in (0,-1):
    if wid in rails and abs(ctr[i,1]-E)<.001:
     saved=rails[wid];ends[i%len(ctr)]=saved[np.argsort(saved[:,[0,2]]@ns[i])]
     heights+=(saved[0,1]-heights[i])*np.maximum(0,1-np.linalg.norm(ctr-ctr[i],axis=1)/16)
   last=None
   for i,((x,z),n,h) in enumerate(zip(ctr,ns,heights)):
    v=ends.get(i,np.array([[x+q*n[0],h,z+q*n[1]] for q in (-.7525,-.6825,.6825,.7525)]))-off
    if i:
     if (i-1)%16==0:W.begin('rail '+wid+'x'+str(i),'rail','OSM | C',False,550)
     for j in (0,2):
      a,b=last[j:j+2];c,d=v[j:j+2]
      W.quad(a,c,d,b,0xc3bfb7,GALV)
      W.quad(a,a-Y*.15,c-Y*.15,c,0x896955,MATT)
      W.quad(b,d,d-Y*.15,b-Y*.15,0x896955,MATT)
     if np.linalg.norm(ctr[i]-ctr[i-1])>1.8:
      u,vz=(ctr[i]+ctr[i-1])/2
      W.put('sleeper',u,(heights[i-1]+h)/2-.27,vz-Z,math.atan2(*ds[i]))
    last=v
def planting():
 R=random.Random(826);models=J['models']
 W.begin('North vegetation','trees','LGB bDOM + DOP',False)
 for i,(x,z,h,rad) in enumerate(load('trees.json')):
  if east:x-=X
  pt=Point(x,z);rad=min(rad,float(pt.distance(barriers.geometries[barriers.nearest(pt)]))-.24)
  if rad<1 or rad/h<.085:counts['excluded']+=1;continue
  m=R.choice(models[9:14] if h>17 else models[5:9] if h<7 else models[:11])
  y=groundY(x,z);W.put(m['name'],x,y-.06,z-Z,R.random()*math.tau,rad/m['w'],h/m['h'],(R.randint(218,255),R.randint(226,255),R.randint(215,250)))
  W.cyl(x,z-Z,min(.28,h*.011),y-.2,y+h*.63)
  add('peak:'+str(i),'tree','C','bDOM/DOP',x,z,h=h,r=round(rad,3),model=m['name'])
 for id,(x,z),t in nodes:
  k=t.get('highway')
  if k not in ('street_lamp','bus_stop') or not live.contains(Point(x,z)):continue
  if len(barriers.query(Point(x,z).buffer(.2),predicate='intersects')):counts['held']+=1;continue
  y=groundY(x,z);W.begin('osm:'+id,'lamps' if k=='street_lamp' else 'street','OSM',False,220)
  if k=='street_lamp':W.put('lamp_grey',x,y,z-Z)
  else:
   W.tube([x,y,z-Z],[x,y+2.6,z-Z],.04,.04,0x959797,GALV)
   W.box([x,y+2.42,z-Z],0,(.46,.46,.05),0xe7d851,PAINT)
  W.cyl(x,z-Z,.085,y-.1,y+(4 if k=='street_lamp' else 2.6));add('node:'+id,k,'B','OSM',x,z,appearance='C')
if __name__=='__main__':
 from details import merge,garden
 buildings();merge(W);transit();planting();garden(W,add,barriers);print(counts,flush=True)
 write('objects.json',items);finish(W,[v[1] for v in labels.values()])
