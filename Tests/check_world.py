"""Validate mesh and collision data without a Unity installation."""
from pathlib import Path
from struct import unpack_from
import gzip,math,json
root=Path(__file__).resolve().parents[1]
assets=root/'Assets'/'Resources'
blob=gzip.decompress(b''.join(f.read_bytes() for f in sorted(assets.glob('Town*.bytes'))))
offset=0
def read(fmt):
    global offset
    items=unpack_from('<'+fmt,blob,offset)
    from struct import calcsize
    offset+=calcsize('<'+fmt)
    return items
def count():
    i=read('i')[0]
    assert 0<=i<1000000
    return i
def string():
    return read(str(count())+'s')[0].decode()
def vec(n=3):
    v=read(str(n)+'f')
    assert all(math.isfinite(x) for x in v)
    return v
def mesh():
    n=count()
    for _ in range(n):
        vec(8);read('I')
    indices=count()
    assert indices%3==0 and n and indices
    ids=read(str(indices)+'i')
    assert 0<=min(ids) and max(ids)<n
    return indices//3
parts={}
for i in range(count()):
    name=string();parent=string()
    assert not parent or parent in parts
    parts[name]=vec()
for i in range(4):
    x,y,z=parts['Axle'+str(i)]
    assert (z>0)==(i%2==0) and abs(y-.348)<.01
for key in ['Torso','Leg0','Leg1','LegB0','LegB1','Arm0','Arm1','ArmB0','ArmB1','Car','Shell','Town','Player']:
    assert key in parts
triangles=0
styles=set()
groups=count()
for _ in range(groups):
    assert string() in parts
    style=string();styles.add(style)
    if style.startswith('Surface'):assert (assets/(('Surface30' if style=='Surface32' else style)+'.png')).is_file()
    triangles+=mesh()
assert {'Ground','Light','Tail','Glass','Paint','Surface30','Surface31','Surface32'}<=styles
proto=[mesh() for i in range(count())]
batches=count()
for _ in range(batches):
    kind,n=count(),count()
    triangles+=proto[kind]*n
    for j in range(n):
        vec(7);read('I')
walls=count();edges=[]
for i in range(walls):
    h=vec(1)[0]
    pts=[vec(2) for j in range(count())]
    assert len(pts)>=3 and 0<=h<160
    edges.extend(zip(pts,pts[1:]+pts[:1]))
poles=[vec() for i in range(count())]
assert offset==len(blob)
def clearance(x,z):
    def distance(edge):
        (a,b),(c,d)=edge
        dx,dz=c-a,d-b
        t=min(1,max(0,((x-a)*dx+(z-b)*dz)/(dx*dx+dz*dz or 1)))
        return math.hypot(a+t*dx-x,b+t*dz-z)
    return min(min(map(distance,edges)),min(math.hypot(a-x,b-z)-r for a,b,r in poles))
assert clearance(216.66,-337.83)>.31
angle=math.radians(-103.247)
for i in range(-3,4):
    assert clearance(218.4+math.sin(angle)*i*.5,-335.1+math.cos(angle)*i*.5)>1
for name in ['asphalt_02','grass_path_2','brick_pavement','rough_plaster_03','roof_tiles_14']:
    for k in ['Diffuse','Rough','nor_gl']:
        assert (assets/(name+'_'+k+'.jpg')).read_bytes()[:2]==b'\xff\xd8'
print(dict(parts=len(parts),groups=groups,batches=batches,triangles=triangles,walls=walls,poles=len(poles),bytes=offset))
