"""3D model of an electric scooter (FBX from the user, not part of this repository) -> car_scooter.bpk. Same format as porsche.py; indicators and the picture for the display are added here.
Model: metres, x left, y back, z up, ground at -.605. Game: x right, y up, z ahead, zero on the ground in the middle between the wheels."""
import bpy,sys,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(H,'porsche.py')).read();BL,OUT=sys.argv[-2:];sys.path.insert(0,os.path.join(H,'..','pack'))
from bpk import Pak
import etcpak
exec(src[src.index('class Mesh:'):src.index('M={n:Mesh(o)')]);exec(src[src.index('lin=lambda a'):src.index('pk=Pak();k=1;tot=0')])
PLAIN,PAINT,LAMP,DIAL,DECAL,SCREEN,ROUND=range(7);ZF,ZR,HUB,GR=-.473,.437,-.4745,-.605;MID=(ZF+ZR)/2
def G(v,point=True):v=np.asarray(v,float);r=np.stack([-v[...,0],v[...,2],-v[...,1]],-1);return r+np.array([0,-GR,MID]) if point else r
bpy.ops.wm.open_mainfile(filepath=BL);o=[o for o in bpy.data.objects if o.type=='MESH'][0];mt=[s.material.name for s in o.material_slots];o.data.transform(o.matrix_world);m=Mesh(o);o.data.calc_loop_triangles();K=np.array([t.material_index for t in o.data.loop_triangles])
# one little picture with a field for each material: colour, roughness, metal
PAL={'Black Shine':((.006,.006,.006),.32,0),'Dakgrey':((.030,.031,.033),.58,0),'Black':((.020,.020,.020),.88,0),'Red':((.62,.010,.012),.50,0),'Red Light':((.62,.008,.006),.16,0),'Metallic':((.62,.62,.62),.22,.95),'White Reflector':((.70,.70,.70),.12,0),'Orange Reflector':((.72,.16,.010),.14,0),'Light White':((.80,.80,.80),.08,0),'Xiaomi':((.006,.006,.006),.10,0),'Grey':((.085,.087,.090),.80,0)}
names=list(PAL);A=np.zeros((64,64,4),np.uint8);B=np.zeros((64,64,4),np.uint8);B[...,:2]=128
for i,(c,r,me) in enumerate(PAL.values()):y,x=i//4*16,i%4*16;A[y:y+16,x:x+16,:3]=np.round(enc(np.array(c))*255);A[y:y+16,x:x+16,3]=255;B[y:y+16,x:x+16,2]=round(r*255);B[y:y+16,x:x+16,3]=round(me*255)
cell=lambda n:((names.index(n)%4+.5)/4,(names.index(n)//4+.5)/4)
AX=np.array([0,.975,-.2227]);AX/=np.linalg.norm(AX);SA=np.array([0,.355,.417]);piv={'body':np.zeros(3),'steering':SA,'wheelf':G([0,ZF,HUB]),'wheelr':G([0,ZR,HUB]),'stand':G([.065,.235,-.480])};out={}
DT=np.dtype([('p','<f4',3),('n','i1',4),('t','i1',4),('c','u1',4),('u','<f4',2)])
def put(part,cl,P,N,uv,lid=0,right=False):
    r=np.zeros(len(P),DT);n=N/np.maximum(1e-9,np.linalg.norm(N,axis=1))[:,None];t=np.cross(n,[0.,.3,.95]);t/=np.maximum(1e-9,np.linalg.norm(t,axis=1))[:,None];r['p']=P-piv[part];r['n'][:,:3]=np.round(n*127);r['n'][:,3]=127;r['t'][:,:3]=np.round(t*127);r['t'][:,3]=127;r['c'][:,0]=lid;r['c'][:,1]=255 if right else 0;r['c'][:,2]=cl;r['c'][:,3]=255;r['u']=uv;out.setdefault((part,cl),[]).append(r)
for i,lo,hi,v in m.pieces():
    c=(lo+hi)/2;y,z=c[1],c[2]
    def hub(a):return abs(y-a)<.012 and abs(z-HUB)<.012
    part='stand' if hi[2]<-.47 and lo[0]>.03 and .215<y<.255 else 'wheelf' if hub(ZF) and hi[1]-lo[1]>.2 else 'wheelr' if hub(ZR) and hi[1]-lo[1]>.1 else 'steering' if (y<-.24 and z>-.32) or (y<-.39 and z<-.29) else 'body'
    for k in np.unique(K[i]):
        j=i[K[i]==k];n=mt[k];L=m.L[j][:,[0,2,1]].reshape(-1);P=G(m.P[L]);N=G(m.N[L],False);cl,lid,uv=PLAIN,0,np.tile(cell(n),(len(L),1));side=False
        if n=='Xiaomi':q=m.P[L];cl=ROUND;lo2,hi2=q.min(0),q.max(0);uv=np.stack([(P[:,0]-P[:,0].min())/np.ptp(P[:,0]),(q[:,1]-lo2[1])/(hi2[1]-lo2[1])],-1);print('display',lo2,hi2)
        elif n=='Light White':cl,lid=LAMP,1
        elif n=='Red Light' and y>.3:cl,lid=LAMP,6
        elif n=='Orange Reflector':cl,lid,side=LAMP,7,c[0]<0
        put(part,cl,P,N,uv,lid,side)
def box(part,at,half,s):                                               # small lamp with rounded look: six faces
    for a in range(3):
        for d in(-1,1):
            e=[x for x in range(3) if x!=a];q=np.zeros((4,3))
            for w,(f,g) in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))):q[w,a]=d;q[w,e[0]]=f;q[w,e[1]]=g
            n=np.zeros(3);n[a]=d;q=q*half+at;t=q[[0,1,2,0,2,3]];cr=np.cross(t[1]-t[0],t[2]-t[0])
            if (cr@n)<0:t=t[[0,2,1,3,5,4]]
            put(part,LAMP,t,np.tile(n,(6,1)),np.tile(cell('Orange Reflector'),(6,1)),7,s>0)
BAR=G([0,-.2855,.578]);FEN=G([0,.588,-.398])
for s in(-1,1):box('steering',BAR+[s*.250,0,0],np.array([.0095,.0115,.0115]),s);box('body',FEN+[s*.048,0,-.001],np.array([.017,.011,.009]),s)
VV=[];II=[];TT=[];nv=ni=0
for (part,cl),l in sorted(out.items()):
    r=np.concatenate(l);u,inv=np.unique(r,return_inverse=True);inv=inv.reshape(-1);VV.append(u);II.append(inv+nv);TT.append(f'scooter_{part};{cl};0;{ni};{len(inv)}');nv+=len(u);ni+=len(inv)
V=np.concatenate(VV);I=np.concatenate(II).astype('<u4');p=lambda *v:';'.join('%.5f'%x for x in v);LA=G([0,-.326,.575])
rig=['body;scooter_body','steering;scooter_steering;'+p(*SA,*AX,1,.75,.17,0),'wheel;scooter_wheelf;'+p(*piv['wheelf']),'wheel;;'+p(*piv['wheelf']),'wheel;scooter_wheelr;'+p(*piv['wheelr']),'wheel;;'+p(*piv['wheelr'])]
rig+=[f'lamp;low;{s};'+p(*LA,0,-.05,1) for s in(-1,1)]+['lamp;tail;0;'+p(*FEN,0,0,-1)]+[f'lamp;blinkf;{s};'+p(*(BAR+[s*.25,0,0]),s*.45,0,.9) for s in(-1,1)]+[f'lamp;blinkr;{s};'+p(*(FEN+[s*.048,0,0]),s*.3,0,-.95) for s in(-1,1)]
rig+=['stand;scooter_stand;'+p(*piv['stand']),'eye;0;1.63;-.30;14','look;1.20;1.50;1.95','seat;0;1.055;-.07;.05;0;0']
pk=Pak();pk.add('scooter.v',V.tobytes(),(len(V),32,0,0));pk.add('scooter.i',I.tobytes());pk.add('scooter.t','\n'.join(TT).encode());pk.add('scooter.rig','\n'.join(rig).encode())
for t,(im,sr) in {'a':(A,True),'b':(B,False)}.items():d,n=chain(im,sr);pk.add(f'scooter.{t}.0',d,(64,64,n,(3 if sr else 2)|256|8<<16))
print('vertices',len(V),'triangles',len(I)//3,TT,pk.write(OUT+'car_scooter.bpk')//1000,'KB');print('\n'.join(rig))
