"""Convert the user-supplied Unity package FBX to BASDORF BDC2, preserving UVs.
Run Blender in background with BASDORF_FBX set to the extracted FBX path.
"""
import bpy, numpy as np, pathlib, os, json, gzip, struct, hashlib, math
from mathutils import Vector
D=pathlib.Path(__file__).resolve().parents[1]/'dist'
fbx=pathlib.Path(os.environ['BASDORF_FBX'])
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
bpy.ops.import_scene.fbx(filepath=str(fbx))
old=json.loads((D/'driving-core.json').read_text())['core'][0]
raw=gzip.decompress((D/old).read_bytes());n=struct.unpack_from('<I',raw,4)[0];meta=json.loads(raw[8:8+n]);base=(8+n+3)&~3
def arr(k):
 o,c,t=meta['a'][k];return np.frombuffer(raw,{'i2':'<i2','i1':'i1','u1':'u1','u4':'<u4'}[t],count=c,offset=base+o).tolist()
P,N,U,C,I=[arr(k) for k in ('mp','mn','mu','mc','mi')]
meta['positionScaleAt']=len(P)//3;meta['positionScale']=5000
models=meta['models'];objs=[o for o in bpy.context.scene.objects if o.type=='MESH']
textures=['Chassis_df','Cover_df','Engine1_df','Engine_df','Interior0_df','Interior1_df','kapo_df','Leather0_df','Leather1_df','Lights_df','mirrors','Plastic0_df','Tire0_df','Tire1_df','Velvet1_df','Velvet_df']
texmap={name:80+i for i,name in enumerate(textures)}
# Source has front at -Y; convert to +Z (driver on negative X). Normalize to 5.16m overall length.
S=.925;YC=-.13
def point(v):return np.array([-v[0]*S,v[2]*S,-(v[1]-YC)*S])
def normal(v):return np.array([-v[0],v[2],-v[1]])
def mat(m,pos):
 name=m.name
 if name=='Glass':return 98,(200,220,235)
 if name=='primary':return 100,(87,90,94)
 if name=='secondary':return 101,(65,68,72)
 if name=='chassis.0':return 102,(195,197,200)
 if name=='Rim':return 102,(206,206,204)
 if name=='chassis.3':return 72,(26,28,30)
 if name=='chassis.4':return 65,(70,71,74)
 if name=='Plate.001' or name=='Object273.3':return 65,(223,222,212)
 if name=='Object267.3':return 71,(175,32,28)
 if m.use_nodes:
  for nd in m.node_tree.nodes:
   if nd.type=='TEX_IMAGE' and nd.image:
    key=pathlib.Path(nd.image.name).stem
    if key in texmap:
     code=texmap[key]
     if key=='Lights_df':code=96 if pos[2]>1.5 else 97 if pos[2]<-1.5 else code
     return code,(255,255,255)
 return 65,tuple(int(math.sqrt(max(0,min(1,x)))*255) for x in m.diffuse_color[:3])
wheels=['FL','FR','BL','BR'];steer=bpy.data.objects['Wheel'];root=np.zeros(3);wheelCenters={}
def worldverts(o):return np.array([point(o.matrix_world @ v.co) for v in o.data.vertices])
for name in wheels:
 v=worldverts(bpy.data.objects[name]);wheelCenters[name]=((v.min(0)+v.max(0))/2).tolist()
V=worldverts(steer);steerCenter=(V.min(0)+V.max(0))/2;_,_,vt=np.linalg.svd(V-steerCenter,full_matrices=False);axis=vt[-1];axis*=np.sign(axis[2])
print('wheel centers',wheelCenters,'steering',steerCenter.tolist(),'axis',axis.tolist())
SPEED_FACES={1735,2042,17237,17238,17240,17241};RPM_FACES={9409,13437,14574,17232,17233}
SPEED_PIVOT=point([.414915,-.8703,1.05497]);RPM_PIVOT=point([.312865,-.8705,1.06294])
def pack(name,objects,glass=False,origin=root,only=None):
 begin=len(I);keys={};pts=[];ntri=0
 for o in objects:
  mesh=o.data;mesh.calc_loop_triangles();uv=mesh.uv_layers.active.data if mesh.uv_layers.active else None
  nv=o.matrix_world.to_3x3().inverted().transposed();coords=worldverts(o)
  for tri in mesh.loop_triangles:
   if only is not None and tri.polygon_index not in only:continue
   if only is None and o.name=='Body-Chassis-Origine' and tri.polygon_index in SPEED_FACES|RPM_FACES:continue
   m=mesh.materials[tri.material_index];isglass=m.name=='Glass'
   if isglass!=glass:continue
   code,color=mat(m,coords[list(tri.vertices)].mean(0))
   if only is not None:code=103
   ntri+=1
   # Negative determinant coordinate transform requires reversing triangle order.
   for ix in [0,2,1]:
    li=tri.loops[ix];vi=mesh.loops[li].vertex_index;p=coords[vi]-origin;nr=normal((nv@mesh.corner_normals[li].vector).normalized())
    tex=uv[li].uv if uv else (0,0);u=np.clip(np.round(np.array([tex[0],1-tex[1]])*8191.75),-32767,32767).astype(int)
    pp=tuple(np.round(p*5000).astype(int));nn=tuple(np.clip(np.round(nr*127),-127,127).astype(int));cc=tuple(color)+(255,);key=(pp,nn,tuple(u),cc,code)
    if key not in keys:
     keys[key]=len(P)//3;P.extend(pp);N.extend((*nn,code));U.extend(u);C.extend(cc);pts.append(p)
    I.append(keys[key])
 if not pts:raise Exception('Empty mesh '+name)
 p=np.array(pts);models.append({'name':name,'lod':[[begin,len(I)-begin]],'dist':[400],'r':round(float(np.linalg.norm(p,axis=1).max()),3),'h':round(float(p[:,1].max()),3),'w':round(float(np.abs(p[:,0]).max()),3)})
 print(name,ntri,'tris',len(keys),'vertices', 'bbox',np.round(p.min(0),3),np.round(p.max(0),3))
 return [p.min(0).tolist(),p.max(0).tolist()]
body=[o for o in objs if o.name not in wheels+['Wheel']]
bounds=pack('mercedes_body',body);pack('mercedes_glass',body,True)
for name in wheels:pack('mercedes_'+name.lower(),[bpy.data.objects[name]],origin=np.array(wheelCenters[name]))
pack('mercedes_steering',[steer],origin=steerCenter)
pack('mercedes_speedneedle',[bpy.data.objects['Body-Chassis-Origine']],origin=SPEED_PIVOT,only=SPEED_FACES)
pack('mercedes_rpmneedle',[bpy.data.objects['Body-Chassis-Origine']],origin=RPM_PIVOT,only=RPM_FACES)
# Copy the previously created driver hands only, excluding the previous wheel.
hand=next(m for m in models if m['name']=='cockpit_wheel');off,num=hand['lod'][0];start=len(I);new={}
for i in range(off,off+num,3):
 a=I[i:i+3]
 if not all(tuple(C[k*4:k*4+3]) in [(194,151,117),(71,90,81)] for k in a):continue
 for k in a:
  if k not in new:
   new[k]=len(P)//3;P.extend([round(x*1.08*25) for x in P[k*3:k*3+3]]);N.extend(N[k*4:k*4+4]);U.extend(U[k*2:k*2+2]);C.extend(C[k*4:k*4+4])
  I.append(new[k])
if len(I)>start:models.append({'name':'mercedes_hands','lod':[[start,len(I)-start]],'dist':[400],'r':.3,'h':.23,'w':.23})
# Repack without modifying existing model offsets / environment assets.
out=bytearray();newmeta={}
for k,data,dtype,t in [('mp',P,'<i2','i2'),('mn',N,'i1','i1'),('mu',U,'<i2','i2'),('mc',C,'u1','u1'),('mi',I,'<u4','u4')]:
 while len(out)%4:out.append(0)
 newmeta[k]=[len(out),len(data),t];out.extend(np.array(data,dtype=dtype).tobytes())
meta['models']=models;meta['a']=newmeta;j=json.dumps(meta,separators=(',',':')).encode();header=b'BDC2'+struct.pack('<I',len(j))+j;header+=b'\0'*(-len(header)%4);uncompressed=header+out;gz=gzip.compress(uncompressed,compresslevel=9,mtime=0);name='core-mercedes-'+hashlib.sha256(gz).hexdigest()[:8]+'.bin';(D/name).write_bytes(gz)
data={'core':[name,len(gz),len(uncompressed)],'textures':textures,'wheels':wheelCenters,'steering':steerCenter.tolist(),'steerAxis':axis.tolist(),'bounds':bounds,'hands':len(I)>start,'speedPivot':SPEED_PIVOT.tolist(),'rpmPivot':RPM_PIVOT.tolist()}
(D/'mercedes-model.json').write_text(json.dumps(data,separators=(',',':')))
print('FINISHED',data)
# Save a Blender scene temporarily to verify cockpit placement.
for m in bpy.data.materials:
 if not m.use_nodes:continue
 p=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
 if not p:continue
 im=next((n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and pathlib.Path(n.image.filepath).is_file()),None)
 if im:m.node_tree.links.new(im.outputs['Color'],p.inputs['Base Color'])
 if m.name=='primary':p.inputs['Base Color'].default_value=(.165,.165,.165,1)
 if m.name=='Glass':p.inputs['Alpha'].default_value=0.07
bpy.ops.wm.save_as_mainfile(filepath='/tmp/mercedes-inspect.blend')
