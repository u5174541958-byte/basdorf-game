"""The on-board unit of the old Mercedes as it could have been built in the eighties: a thick box with a small green tube, hard keys, a radio with a lit scale and two knobs. Own design, no maker's name.
Writes merc_unit (box, tube, scale, lettering), merc_k0 to merc_k11 (keys) and merc_knob into the pack with the pieces of the town (plants.bpk), in the place of pieces of the same name.
python3 -I vintage.py IN.bpk OUT.bpk FONT.otf     All lengths in millimetres: x right, y up, z away from the driver; 0 is the middle of the front plate."""
import sys,struct,zlib,math,numpy as np
IN,OUT,FONT=sys.argv[1:4]
W,H=300,200
SIDE=[(s*121,y,42,34) for s in(-1,1) for y in(69,27,-15)];SET=[(-80+32*i,-82,28,16) for i in range(6)];KNOB=[(-121,-66),(121,-66)];TUBE=(0,27,176,122);SCALE=(0,-56,188,24)
PIC=(1280,960);TUBEPX=(0,0,1040,720);SCALEPX=(0,780,1280,164)
COAL=(30,31,33);PLATE=(44,46,48);IVORY=(214,203,178);KEY=(62,64,66);SILVER=(188,190,190);BLACK=(14,14,15);INK=(28,24,20)
# ---- pieces: corners of triangles with place, normal, material, colour, place in the picture
class Piece:
    def __init__(s):s.tri=[];s.mat=[];s.col=[];s.uv=[];s.grp=[];s.g=0
    def add(s,T,mat,col,uv=None,turn=False):
        for k,t in enumerate(T):s.tri.append([t[0],t[2],t[1]] if turn else t);s.mat.append(mat);s.col.append(col);s.uv.append(uv[k] if uv else [(0,0)]*3);s.grp.append(s.g)
    def new(s):s.g+=1
def rect(cx,cy,w,h,r,n=5):
    r=min(r,w/2,h/2);P=[]
    for q,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(n+1):a=math.radians(q*90+i*90/n);P.append((cx+sx*(w/2-r)+r*math.cos(a),cy+sy*(h/2-r)+r*math.sin(a)))
    return P
def loft(p,rings,mat,col,cap=True,capcol=None,capmat=None):
    """rings: (outline, z) from the back to the front; the last one is closed."""
    for (A,a),(B,b) in zip(rings,rings[1:]):
        n=len(A)
        for i in range(n):
            j=(i+1)%n;q=[(*A[i],a),(*A[j],a),(*B[j],b),(*B[i],b)];p.add([[q[0],q[1],q[2]],[q[0],q[2],q[3]]],mat,col,turn=True)
    if cap:
        p.new();A,a=rings[-1];c=np.mean(A,0);n=len(A);p.add([[(*A[i],a),(*A[(i+1)%n],a),(c[0],c[1],a)] for i in range(n)],capmat or mat,capcol or col,turn=True)
    p.new()
def box(p,cx,cy,w,h,r,back,front,bev,mat,col,**k):loft(p,[(rect(cx,cy,w,h,r),back),(rect(cx,cy,w,h,r),front+bev),(rect(cx,cy,w-bev*.6,h-bev*.6,r),front+bev*.3),(rect(cx,cy,w-bev*2,h-bev*2,max(.4,r-bev)),front)],mat,col,**k)
def frame(p,cx,cy,w,h,r,wide,lip,inner,mat,col,mat2=None,col2=None):
    """A raised frame: outside, round edge, slope down to the glass."""
    o=lambda d:rect(cx,cy,w+2*d,h+2*d,r+d)
    loft(p,[(o(wide),0),(o(wide),-lip+1.2),(o(wide-.5),-lip+.35),(o(wide-1.4),-lip),(o(wide*.45),-lip)],mat,col,cap=False);loft(p,[(o(wide*.45),-lip),(o(wide*.45-.8),-lip+.5),(o(0),-inner),(o(-1.5),-inner+.6)],mat2 or mat,col2 or col,cap=False)
# ---- lettering out of the outlines of the font
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True);F=bpy.data.fonts.load(FONT)
def word(p,s,cx,cy,size,z,col,mat=64,deep=.25):
    c=bpy.data.curves.new('t','FONT');c.body=s;c.font=F;c.size=size;c.align_x='CENTER';c.align_y='CENTER';c.resolution_u=3;o=bpy.data.objects.new('t',c);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.update();d=o.evaluated_get(bpy.context.evaluated_depsgraph_get());m=d.to_mesh();m.calc_loop_triangles();V=np.array([v.co[:2] for v in m.vertices]);lo,hi=V.min(0),V.max(0);V=V-(lo+hi)/2;T=[[(cx+V[i][0],cy+V[i][1],z-deep) for i in t.vertices] for t in m.loop_triangles];p.add(T,mat,col,turn=True);p.new();d.to_mesh_clear();bpy.data.objects.remove(o)
# ---- the box
u=Piece()
loft(u,[(rect(0,-6,W-26,H-24,12),150),(rect(0,-5,W-20,H-18,12),60),(rect(0,0,W,H,11),34),(rect(0,0,W,H,11),3.2),(rect(0,0,W-1.6,H-1.6,11),1.2),(rect(0,0,W-5,H-5,10),0)],64,COAL,capcol=PLATE)
loft(u,[(rect(0,0,W-12,H-12,8),0),(rect(0,0,W-12,H-12,8),-.9),(rect(0,0,W-14,H-14,7),-.9),(rect(0,0,W-14,H-14,7),0)],102,SILVER,cap=False)       # thin metal line around the plate
x,y,w,h=TUBE;frame(u,x,y,w,h,15,9,11,3.2,64,COAL,64,BLACK)
# a hood above the tube keeps the sun away
n=12
for i in range(n):
    a,b=-w/2-9+i*(w+18)/n,-w/2-9+(i+1)*(w+18)/n;f=lambda q:-11-13*min(1,(1-abs(q)/(w/2+9))*5)**.5;t,k=y+h/2+9,y+h/2+5.6
    A,B=f(a),f(b);u.add([[(a,t,-6),(b,t,-6),(b,t-1,B)],[(a,t,-6),(b,t-1,B),(a,t-1,A)],[(a,t-1,A),(b,t-1,B),(b,k,B)],[(a,t-1,A),(b,k,B),(a,k,A)],[(a,k,A),(b,k,B),(b,k-1,-10.5)],[(a,k,A),(b,k-1,-10.5),(a,k-1,-10.5)]],64,COAL)
u.new()
# bulged glass of the tube
def glass(p,box,px,bulge,z0,nx,ny,mat=105):
    cx,cy,w,h=box;P=lambda i,j:(cx-w/2+w*i/nx,cy+h/2-h*j/ny);Z=lambda i,j:z0-bulge*(1-((i/nx*2-1)**2)*.62-((j/ny*2-1)**2)*.38);Q=lambda i,j:((px[0]+px[2]*i/nx)/PIC[0],(px[1]+px[3]*j/ny)/PIC[1])
    for j in range(ny):
        for i in range(nx):
            c=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)];v=[(*P(*a),Z(*a)) for a in c];t=[Q(*a) for a in c];p.add([[v[0],v[1],v[2]],[v[0],v[2],v[3]]],mat,(16,18,21),[[t[0],t[1],t[2]],[t[0],t[2],t[3]]])
    p.new()
glass(u,(x,y,w+2,h+2),TUBEPX,4.6,-.2,16,12)
x,y,w,h=SCALE;frame(u,x,y,w,h,2.5,2.2,2.6,.9,102,SILVER,64,BLACK);glass(u,(x,y,w+1,h+1),SCALEPX,0,-.7,1,1)
for a,b in KNOB:
    for i in range(11):
        t=math.radians(-130+26*i);s,c=math.sin(t),math.cos(t);r0,r1=22.4,24.6;q=.28;u.add([[(a+s*r0-c*q,b+c*r0+s*q,-.2),(a+s*r0+c*q,b+c*r0-s*q,-.2),(a+s*r1+c*q,b+c*r1-s*q,-.2)],[(a+s*r0-c*q,b+c*r0+s*q,-.2),(a+s*r1+c*q,b+c*r1-s*q,-.2),(a+s*r1-c*q,b+c*r1+s*q,-.2)]],64,IVORY,turn=True)
u.new()
word(u,'ГРОМК',-121,-89.9,3.9,0,IVORY);word(u,'НАСТР',121,-89.9,3.9,0,IVORY);word(u,'BASDORF ELEKTRONIK',0,-38.4,3.5,-11,(150,150,146))
# ---- keys: each its own piece, the middle at 0, so that it can be pushed
keys=[]
for i,(a,b,w,h) in enumerate(SIDE+SET):
    k=Piece();side=i<6;box(k,0,0,w,h,3 if side else 1.6,1,-6.5 if side else -7.5,1.5 if side else 1.3,64,KEY if side else IVORY);t=['КАРТА','ПУТЬ','ЦЕЛЬ','+','–','СБРОС','1','2','3','4','5','6'][i];word(k,t,0,0,15 if t in '+–' else 8.6 if side else 9.5,-6.5 if side else -7.5,IVORY if side else INK);keys.append(k)
# ---- knob: turned metal on black, a white line shows where it stands
k=Piece();n=72;ring=lambda r,w=0:[((r-(w if i%2 else 0))*math.cos(i*2*math.pi/n),(r-(w if i%2 else 0))*math.sin(i*2*math.pi/n)) for i in range(n)]
loft(k,[(ring(20.4),0),(ring(20.4),-2),(ring(19),-2.6)],64,COAL,cap=False);loft(k,[(ring(18.4,.9),-2.4),(ring(17.9,.9),-15.2),(ring(16.9,.2),-16.6)],64,BLACK,cap=False);loft(k,[(ring(16.9),-16.6),(ring(15.9),-17.3),(ring(12.2),-17.0),(ring(11.6),-16.4)],102,SILVER,capcol=(120,122,124));q=.75;k.add([[(-q,10.8,-16.7),(q,10.8,-16.7),(q,17.2,-17.45)],[(-q,10.8,-16.7),(q,17.2,-17.45),(-q,17.2,-17.45)]],64,(250,248,240),turn=True)
# ---- normals: soft inside a group where the edge is flat, hard elsewhere
def finish(p,soft=42):
    T=np.array(p.tri,float);e=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]);l=np.linalg.norm(e,axis=1);ok=l>1e-9;T,e,l=T[ok],e[ok],l[ok];M,C,G=np.array(p.mat)[ok],np.array(p.col)[ok],np.array(p.grp)[ok];U=np.array(p.uv,float)[ok]
    N=e/l[:,None];key={};
    for i in range(len(T)):
        for j in range(3):key.setdefault((G[i],*np.round(T[i,j],3)),[]).append(i)
    V=[];cs=math.cos(math.radians(soft))
    for i in range(len(T)):
        for j in range(3):
            s=sum((e[k] for k in key[(G[i],*np.round(T[i,j],3))] if N[k]@N[i]>cs),np.zeros(3));s/=np.linalg.norm(s);V.append([*T[i,j]/1000,*s,M[i],*C[i],*U[i,j]])
    return np.array(V)
# ---- arrows of the indicators between the dials, in the place of the car itself: dark glass, and lit from behind
def arrow(s,grow=0):w,h,t=8.2+grow,5.6+grow,2.3+grow*.7;return [(s*w,0),(s*.6,h),(s*.6,t),(-s*w,t),(-s*w,-t),(s*.6,-t),(s*.6,-h)]
def sign(p,cx,cy,z,pts,mat,col):
    V=[(cx+a,cy+b,z) for a,b in pts];T=[[V[0],V[1],V[6]],[V[2],V[3],V[4]],[V[2],V[4],V[5]]]
    for q in T:
        e=np.cross(np.subtract(q[1],q[0]),np.subtract(q[2],q[0]));p.add([q],mat,col,turn=e[2]>0)
    p.new()
turns=Piece();lights=[]
for s,x in((-1,-433.7),(1,-333.9)):
    box(turns,x,952.5,23,15.5,3,684.5,679.6,.5,64,(9,10,11));sign(turns,x,952.5,679.4,arrow(s,.5),64,(13,40,22));l=Piece();sign(l,x,952.5,679.1,arrow(s),77,(60,255,105));lights.append(l)
parts={'merc_turns':turns,'merc_turnl':lights[0],'merc_turnr':lights[1],'merc_unit':u,**{'merc_k%d'%i:q for i,q in enumerate(keys)},'merc_knob':k}
# ---- into the pack
b=open(IN,'rb').read();N=struct.unpack_from('<I',b,8)[0];E=[]
for i in range(N):o=12+i*60;raw,pk,at,c=struct.unpack_from('<IIqI',b,o+24);E.append([b[o:o+24],b[o+44:o+60],raw,c,b[at:at+pk]])
nm=[e[0].rstrip(b'\0').decode() for e in E]
def get(k):e=E[nm.index(k)];return zlib.decompress(e[4],-15) if e[3] else e[4]
def put(k,d,dim):z=zlib.compressobj(9,zlib.DEFLATED,-15);p=z.compress(d)+z.flush();e=E[nm.index(k)];q=list(struct.unpack('<4I',e[1]));q[0]=dim;e[1]=struct.pack('<4I',*q);e[2]=len(d);e[3]=1;e[4]=p
def planes(d,n,dt):return np.stack([np.frombuffer(d,np.uint8)[i*n:(i+1)*n] for i in range(4)],1).copy().view(dt).ravel()
def split(a):a=np.ascontiguousarray(a).view(np.uint8).reshape(-1,4);return a.T.tobytes()
d=get('models.p');P=planes(d,len(d)//4,'<f4').reshape(3,-1).T;R=np.frombuffer(get('models.r'),np.uint8).reshape(12,-1);d=get('models.i');I=planes(d,len(d)//4,'<i4');T=[l for l in get('models.t').decode().split('\n') if l]
old=[l for l in T if l.split(';')[0] in parts]
if old:       # made before: cut the tail off again, these pieces were added last
    a=min(int(l.split(';')[1].split(':')[0]) for l in old);v=I[a:].min();I=I[:a];P=P[:v];R=R[:,:v];T=[l for l in T if l not in old]
for name,p in parts.items():
    V=finish(p);Q,inv=np.unique(np.round(V,6),axis=0,return_inverse=True);inv=inv.reshape(-1,3);n=len(Q);r=np.zeros((12,n),np.uint8);r[:3]=(np.clip(np.round(Q[:,3:6]*127),-127,127).astype(np.int8).view(np.uint8)).T;r[3]=Q[:,6];q=np.clip(np.round(Q[:,10:12]*32767),0,32767).astype(np.int16).view(np.uint16);r[4],r[5],r[6],r[7]=q[:,0]&255,q[:,0]>>8,q[:,1]&255,q[:,1]>>8;r[8:11]=Q[:,7:10].T;r[11]=255
    pos=Q[:,:3];g=pos[inv];f=np.cross(g[:,1]-g[:,0],g[:,2]-g[:,0]);m=Q[inv[:,0],3:6];flip=(f*m).sum(1)<0;inv[flip]=inv[flip][:,[0,2,1]]
    T.append('%s;%d:%d;400.0;%.3f;%.3f;%.3f;0;0;0;0;0'%(name,len(I),inv.size,math.hypot(abs(pos[:,0]).max(),abs(pos[:,2]).max()),pos[:,1].max(),abs(pos[:,0]).max()));I=np.concatenate([I,(inv.ravel()+len(P)).astype('<i4')]);P=np.concatenate([P,pos.astype('<f4')]);R=np.concatenate([R,r],1);print(name,len(inv),'triangles',n,'corners',pos.min(0).round(3),pos.max(0).round(3))
put('models.p',split(P.T.ravel().astype('<f4')),len(P));put('models.r',R.tobytes(),len(P));put('models.i',split(I.astype('<i4')),len(I));put('models.t','\n'.join(T).encode(),0)
at=12+60*len(E);h=b[:12];t=b'';D=[]
for e in E:t+=e[0]+struct.pack('<IIqI',e[2],len(e[4]),at,e[3])+e[1];D.append(e[4]);at+=len(e[4])
open(OUT,'wb').write(h+t+b''.join(D));print(OUT,at//1000,'KB')
