"""3D model of a Porsche 911 Carrera S (FBX with pictures, comes from the user, not part of this repository) -> car_911_*.bpk
ready.blend: metres, x left, y back, z up (prep step). Game: x right, y up, z ahead, zero on the ground in the middle between the axles."""
import bpy,sys,os,numpy as np,json,etcpak
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','pack'))
from bpk import Pak,deflate
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
BL,T,OUT=sys.argv[-3:];bpy.ops.wm.open_mainfile(filepath=BL);O={o.name:o for o in bpy.data.objects if o.type=='MESH'};MID=-.043
def G(v,point=True):v=np.asarray(v,float);r=np.stack([-v[...,0],v[...,2],-v[...,1]],-1);return r+np.array([0,0,MID]) if point else r
# ---- materials: name in the model, pictures, size
MAT=[('Body_t','Body_t',2048),('waike_t','waike_t',2048),('Left_door_t','door_Left_t',2048),('Right_door_t','door_Right_t',2048),('L_t','L_t',2048),('E_t','E_t',1024),('yibiao_t','yibiao_t',4096),('fangxiangpan_t','fangxiangpan_t',2048),('zuoyi_t','zuoyi_t',2048),('Wheel_Ft_t','Wheel_Ft_t',2048),('wheel_Bk_t','Wheel_Bk_t',2048),('Belt_t','Belt',1024),('Stich_t','Stich',256),('Interior_Detail_No_transparent','InteriorDetail',1024),('Spoiler_Mechanisem_t','Spoiler_Mechanisem_t',1024),('Dials_Glass_t',None,0)]
MI={m[0]:i for i,m in enumerate(MAT)}
PLAIN,PAINT,LAMP,DIAL,DECAL,SCREEN,ROUND,GLASS,COVER,CLEAR=range(10)
def klass(n):
    if 'Body_Paint' in n or 'Body_paint' in n:return PAINT if 'group' not in n and n!='Body_paint_Jet_black1' and not n.endswith('_paint_Jet_black') else PLAIN
    if n=='Lights':return LAMP
    if n.startswith('yibiao'):return DIAL
    if n=='Display_1':return SCREEN
    if 'Stich' in n or n in('sheng_1','zuoyi_S','Text') or 'Interior_Detail' in n or n=='fangxiangpan_tuan':return DECAL
    if n=='Glass' or 'Window_Glass' in n:return GLASS
    if n=='Dials_Glass':return CLEAR
    return PLAIN
parts={}                                                              # name -> list of (material, class, lamp id, arrays)
def add(part,o,sel,cl,mi,lid=0,uv=None):
    parts.setdefault(part,[]).append((o,sel,cl,mi,lid,uv))
class Mesh:
    def __init__(s,o):
        m=o.data;s.name=o.name
        m.calc_loop_triangles();n=len(m.loop_triangles);s.L=np.empty(n*3,np.int32);m.loop_triangles.foreach_get('loops',s.L);s.L=s.L.reshape(-1,3)
        vi=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',vi);co=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',co);s.P=co.reshape(-1,3)[vi].astype(float)
        nr=np.empty(len(m.loops)*3,np.float32);m.corner_normals.foreach_get('vector',nr);s.N=nr.reshape(-1,3)
        u=np.empty(len(m.loops)*2,np.float32);m.uv_layers[0].data.foreach_get('uv',u);s.U=u.reshape(-1,2);s.V=vi
        # direction in which the picture runs to the right, one mean value for each corner and place in the picture
        l=s.L;e1=s.P[l[:,1]]-s.P[l[:,0]];e2=s.P[l[:,2]]-s.P[l[:,0]];d1=s.U[l[:,1]]-s.U[l[:,0]];d2=s.U[l[:,2]]-s.U[l[:,0]];dt=d1[:,0]*d2[:,1]-d2[:,0]*d1[:,1];sg=np.where(dt<0,-1.,1.);tt=(e1*d2[:,1:2]-e2*d1[:,1:2])*sg[:,None]
        ky=np.concatenate([s.V[:,None],np.round(s.U*8192).astype(np.int64),np.zeros((len(vi),1),np.int64)],1);ky[l.reshape(-1),3]=np.repeat(sg>0,3);_,g=np.unique(ky,axis=0,return_inverse=True);g=g.reshape(-1);ac=np.zeros((g.max()+1,3));
        for q in range(3):np.add.at(ac,g[l[:,q]],tt)
        t=ac[g];t-=s.N*(t*s.N).sum(1,keepdims=True);ln=np.linalg.norm(t,axis=1);bad=ln<1e-12;t[bad]=np.cross(s.N[bad],[0,.31,.95]);s.T=t/np.maximum(1e-12,np.linalg.norm(t,axis=1))[:,None];s.B=np.where(ky[:,3]>0,1.,-1.)
        # connected pieces
        k=np.round(s.P*20000).astype(np.int64);_,w=np.unique(k,axis=0,return_inverse=True);w=w.reshape(-1);p=np.arange(w.max()+1)
        def f(a):
            while p[a]!=a:p[a]=p[p[a]];a=p[a]
            return a
        for a,b2,c in w[s.L]:
            x,y,z=f(a),f(b2),f(c);r=min(x,y,z);p[x]=p[y]=p[z]=r
        s.R=np.array([f(a) for a in w[s.L][:,0]])
    def pieces(s):
        for r in np.unique(s.R):
            i=np.nonzero(s.R==r)[0];v=s.P[s.L[i].reshape(-1)];yield i,v.min(0),v.max(0),v
M={n:Mesh(o) for n,o in O.items() if len(o.data.loops)}
mat=lambda n:MI.get(O[n].material_slots[0].material.name if O[n].material_slots and O[n].material_slots[0].material else 'Spoiler_Mechanisem_t',14)
rig=[];hand=[]
deg=np.degrees
# ---- wheels: what turns, what only steers (brake calipers)
WN={'wheel_Ft_L':'fl','wheel_Ft_R':'fr','wheel_Bk_L':'bl','wheel_Bk_R':'br'};WC={}
for w,s in WN.items():
    v=M[w+'.001'].P;c=(v.min(0)+v.max(0))/2;WC[s]=c
    tag=w.replace('wheel_','');used={w+'.001','Rim_'+tag.replace('Bk','BK'),'wheelbrake_Rotor_'+tag}
    for n in used:
        for i,lo,hi,q in M[n].pieces():
            still='Rotor' in n and np.hypot(*(((lo+hi)/2-c)[1:]))>.03;add(('hub_' if still else 'wheel_')+s,n,i,PLAIN,mat(n))
# ---- instruments: hands out, the round display gets its own picture
gauges={'speed':(.4245,.8045),'rpm':(.3365,.8265),'oil':(.4915,.7985),'press':(.484,.7805),'water':(.1785,.7985),'fuel':(.1895,.7805)}
SC={'rpm':((.3365,.8265,.048),[(0,-133.9),(1000,-98.6),(2000,-64.6),(3000,-31.2),(4000,1.2),(5000,34),(6000,66),(7000,98.6),(8000,132)]),'speed':((.4245,.8045,.0381),[(0,-130.5),(50,-102.3),(100,-76.2),(150,-50.2),(200,-24.5),(250,-.4),(300,23.6),(330,38.4)]),
 'oil':((.4848,.7911,.0278),[(60,-75.2),(90,-47.6),(120,-21.5),(150,7.1)]),'press':((.4820,.7897,.0299),[(0,-140.7),(1,-158.7),(2,-174.1),(3,-187.9),(4,-202.2),(5,-219.3)]),'fuel':((.1886,.7886,.0294),[(0,-139.5),(.5,-179.2),(1,-220.6)]),'water':((.1859,.7909,.0281),[(60,75.3),(90,34.5),(120,-7)])}
mine=set()
def turn(name,piv,pieces,n):                                           # hand: own part, drawn around its pivot, points straight up at angle 0
    v=np.concatenate([M[n].P[M[n].L[i].reshape(-1)] for i in pieces]);f=max(v,key=lambda a:np.hypot(a[0]-piv[0],(a[2]-piv[1])/.965));a=np.arctan2(-(f[0]-piv[0]),(f[2]-piv[1])/.965);y=v[:,1].mean();return a,y
y2=M['yibiao_2_1'];red=[];hubs=[]
for i,lo,hi,v in y2.pieces():
    (red if len(i)==20 else hubs).append((i,lo,hi))
def near(l,c):return min(l,key=lambda q:np.hypot(*(((q[1]+q[2])/2)[[0,2]]-c)))
ax=G(np.array([0,.9656,.26]),False);ax/=np.linalg.norm(ax)
for k,c in gauges.items():
    h=near([q for q in hubs if len(q[0])==130],c);c=((h[1]+h[2])/2)[[0,2]];r=min(red,key=lambda q:min(np.hypot(q[1][0]-c[0],q[1][2]-c[1]),np.hypot(q[2][0]-c[0],q[2][2]-c[1]),np.hypot(q[1][0]-c[0],q[2][2]-c[1]),np.hypot(q[2][0]-c[0],q[1][2]-c[1])));red=[q for q in red if q is not r];hubs=[q for q in hubs if q is not h]
    a,y=turn(k,c,[r[0]],'yibiao_2_1');mine.update(r[0]);mine.update(h[0]);hand.append((k,c,y,a,[r[0],h[0]]))
    (x0,z0,rr),t=SC[k];marks=[]
    last=None
    for val,d in t:
        d=np.radians(d);p=np.array([-x0+rr*np.sin(d),z0/.965+rr*np.cos(d)])-np.array([-c[0],c[1]/.965]);w=np.arctan2(p[0],p[1])
        if last is not None:w=last+((w-last+np.pi)%(2*np.pi)-np.pi)
        last=w;marks.append((val,w))
    sh=round((a-marks[0][1])/(2*np.pi))*2*np.pi;rig.append(f"dial;porsche_{k};{k};"+';'.join('%.5f'%x for x in (*G([c[0],y,c[1]]),*ax))+';'+' '.join('%g:%.4f'%(v,w+sh-a) for v,w in marks))
for i,lo,hi in hubs:                                                   # clock on the dashboard: seconds, hours
    big=hi[2]>.87;c=(0,.8669) if big else (0,.8564);a,y=turn('',c,[i],'yibiao_2_1');k='clocks' if big else 'clockh';mine.update(i);hand.append((k,np.array(c),y,a,[i]));full=60 if big else 12
    rig.append(f"dial;porsche_{k};{k};"+';'.join('%.5f'%x for x in (*G([c[0],y,c[1]]),*ax))+';'+f"0:{-a:.4f} {full}:{2*np.pi-a:.4f}")
for k,c,y,a,ii in hand:
    for i in ii:add(k,'yibiao_2_1',i,DIAL,6)
rest=np.array([i for i in range(len(y2.L)) if i not in mine]);
if len(rest):add('body','yibiao_2_1',rest,DIAL,6)
for i,lo,hi,v in M['yibiao_3_1'].pieces():
    c=(lo+hi)/2
    if .2<lo[0] and hi[0]<.29:cc=np.array([.2475,.806]);r=.0385;P=M['yibiao_3_1'].P;uv=np.stack([.5-(P[:,0]-cc[0])/(2*r),.5-(P[:,2]-cc[1])/.965/(2*r)],-1);add('body','yibiao_3_1',i,ROUND,6,0,uv);continue
    add('body','yibiao_3_1',i,DIAL,6)
# ---- screen in the middle
d=M['Display_1'];lo,hi=d.P.min(0),d.P.max(0);front=[i for i,a,b,v in d.pieces()];P=d.P;nn=d.N;f=nn[:,1]>.8;q=P[f];a=np.polyfit(q[:,2],q[:,1],1)[0];tilt=np.arctan(-a) if a<0 else -np.arctan(a);c=(q.min(0)+q.max(0))/2;W,H=q[:,0].max()-q[:,0].min(),(q[:,2].max()-q[:,2].min())/np.cos(tilt)
add('body','Display_1',np.arange(len(d.L)),SCREEN,6,0,np.stack([.5-(P[:,0]-c[0])/W,.5-(P[:,2]-c[2])/np.cos(tilt)/H],-1))
rig.append('screen;;'+';'.join('%.5f'%x for x in (*G([c[0],q[:,1].max()-.0 if False else np.polyval(np.polyfit(q[:,2],q[:,1],1),c[2]),c[2]]),0,abs(tilt),0,W,H)));print('screen',c,W,H,'tilt',deg(tilt))
# ---- steering wheel
n='fangxiangpan1';v=M[n].P;c=(v.min(0)+v.max(0))/2;
big=max(M[n].pieces(),key=lambda q:len(q[0]));bv=big[3];c=bv.mean(0);u,s,vt=np.linalg.svd(bv[::7]-bv[::7].mean(0),full_matrices=False);na=vt[2]*(1 if vt[2][1]>0 else -1);e1=np.array([1,0,0]);e2=np.cross(na,e1);e2/=np.linalg.norm(e2)
pr=np.stack([(v-c)@e1,(v-c)@e2],-1);c=c+e1*(pr[:,0].max()+pr[:,0].min())/2+e2*(pr[:,1].max()+pr[:,1].min())/2;rad=(pr[:,0].max()-pr[:,0].min())/2;ga=G(-na,False);print('steering',c,'axis',na,'radius',rad)
for m in('fangxiangpan1','fangxiangpan_tuan','sheng_1'):add('steering',m,np.arange(len(M[m].L)),klass(m),mat(m))
SW=c;rig.append('steering;porsche_steering;'+';'.join('%.5f'%x for x in (*G(c),*ga,15.5,7.6,rad-.014,float(np.arcsin(na[2])))))
# ---- lamps: what each piece is for
L=M['Lights'];lens=[]
for i,lo,hi,v in L.pieces():
    c=(lo+hi)/2;x=abs(c[0]);t=len(i);lid=0
    if t==50:lid=9
    elif t==30:lid=10
    elif t in(21,23,14,6) and c[1]<0:lid=3
    elif t==99:lid=4
    elif t==100:lid=5
    elif t==691:lid=6
    elif t==181:lid=11
    elif t in(32,34) and c[1]>0:lid=7
    elif t==38:lid=8
    side=16 if c[0]<0 else 0
    if t in(314,353):                                                   # projector: the glass ball in front
        cen=v.mean(0);fr=v[v[:,1]<lo[1]+.035];cc=np.array([(fr[:,0].min()+fr[:,0].max())/2,0,(fr[:,2].min()+fr[:,2].max())/2]);tri=L.P[L.L[i]].mean(1);nn=L.N[L.L[i]].mean(1);ok=(np.hypot(tri[:,0]-cc[0],tri[:,2]-cc[2])<.030)&(nn[:,1]<-.25)&(tri[:,1]<lo[1]+.05);k=1 if t==314 else 2
        add('body','Lights',i[ok],LAMP,4,k+side);add('body','Lights',i[~ok],LAMP,4,0);p=G([cc[0],lo[1]-.01,cc[2]]);lens.append((k,side,p));rig.append(f"lamp;{'low' if k==1 else 'high'};{1 if side else -1};"+';'.join('%.4f'%x for x in (*p,0,0,1)));print('lens',k,side,cc,ok.sum());continue
    add('body','Lights',i,LAMP,4,(lid+side) if lid else 0)
    nm={3:'day',4:'blinkf',5:'blinks',6:'tail',7:'blinkr',8:'back',9:'stop',10:'plate'}.get(lid)
    if nm:fw={'blinks':(1 if side else -1,0,0)}.get(nm,(0,0,1 if c[1]<0 else -1));rig.append(f"lamp;{nm};{0 if abs(c[0])<.05 else 1 if side else -1};"+';'.join('%.4f'%x for x in (*G(c),*fw)))
# ---- everything else
done={'Lights','Display_1','yibiao_2_1','yibiao_3_1','fangxiangpan1','fangxiangpan_tuan','sheng_1'}
for n,m in M.items():
    if n in done or 'heel' in n or n.startswith('Rim_'):continue
    k=klass(n);a=np.arange(len(m.L))
    if n.startswith('Spoiler'):add('spoiler' if n=='Spoiler' else 'lift',n,a,PAINT if n=='Spoiler' and False else k,mat(n));continue
    if k==GLASS and n=='Glass':
        for i,lo,hi,v in m.pieces():
            c=(lo+hi)/2;add('body',n,i,GLASS if lo[2]>.80 and hi[2]>.9 and not (c[1]<-1.4) else COVER,15)
        continue
    if k==PAINT and 'door' in n:                                        # glass of the door mirrors has the colour of the car in the model
        t=m.P[m.L];c=t.mean(1);q=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);q/=np.maximum(1e-12,np.linalg.norm(q,axis=1))[:,None];g=(abs(c[:,0])>.79)&(c[:,2]>.755)&(c[:,1]<-.2)&(c[:,1]>-.85)&(q[:,1]>.80);print(n,'mirror',g.sum());add('body',n,a[g],10,mat(n));a=a[~g]
    add('body',n,a,k,mat(n))
# ---- write: one vertex list, one index list, groups by part, class, material
VV=[];II=[];TT=[];nv=0;ni=0
piv={'body':np.zeros(3),'spoiler':np.zeros(3),'lift':np.zeros(3),'steering':G(SW)}
for s,c in WC.items():piv['wheel_'+s]=piv['hub_'+s]=G(c);rig.append(f"{'wheel'};porsche_wheel_{s};"+';'.join('%.5f'%x for x in G(c))+f";porsche_hub_{s}")
for k,c,y,a,ii in hand:piv[k]=G([c[0],y,c[1]])
rig.sort(key=lambda l:['wheel_fl','wheel_fr','wheel_bl','wheel_br'].index(l.split(';')[1][8:]) if l.startswith('wheel') else -1)
for part,l in parts.items():
    groups={}
    for q in l:groups.setdefault((q[2],q[3]),[]).append(q)
    for (cl,mi),g in sorted(groups.items()):
        raw=[]
        for n,sel,_,_,lid,uv in g:
            m=M[n];k=m.L[sel][:,[0,2,1]].reshape(-1);U=(uv[k] if uv is not None else np.stack([m.U[k,0],1-m.U[k,1]],-1));r=np.zeros(len(k),[('p','<f4',3),('n','i1',4),('t','i1',4),('c','u1',4),('u','<f4',2)])
            r['p']=G(m.P[k])-piv[part];nn=G(m.N[k],False);nn/=np.maximum(1e-6,np.linalg.norm(nn,axis=1))[:,None];tt=G(m.T[k],False);r['n'][:,:3]=np.round(nn*127);r['n'][:,3]=127;r['t'][:,:3]=np.round(np.clip(tt,-1,1)*127);r['t'][:,3]=np.where(m.B[k]>0,-127,127);r['c'][:,0]=lid&15;r['c'][:,1]=255 if lid>=16 else 0;r['c'][:,2]=cl;r['c'][:,3]=255;r['u']=U;raw.append(r)
        r=np.concatenate(raw);u,inv=np.unique(r,return_inverse=True);inv=inv.reshape(-1);o,fst=np.unique(inv,return_index=True);ordr=np.argsort(fst);rk=np.empty(len(u),np.int64);rk[o[ordr]]=np.arange(len(u));u=u[o[ordr]];inv=rk[inv];tri=inv.reshape(-1,3);tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])]
        VV.append(u);II.append(tri.reshape(-1)+nv);TT.append(f'porsche_{part};{cl};{mi};{ni};{tri.size}');nv+=len(u);ni+=tri.size
V=np.concatenate(VV);I=np.concatenate(II).astype('<u4');print('vertices',len(V),'triangles',len(I)//3,'groups',len(TT))
sw=G(SW);x=sw[0];rig+=['body;porsche_body','spoiler;porsche_spoiler;porsche_lift','eye;%.4f;1.045;-.265;13'%x,'look;.03;1.05;.28','seat;%.4f;.43;-.235;-.30;-1.50;-.42'%x]
pk=Pak();pk.add('porsche.v',V.tobytes(),(len(V),32,0,0));pk.add('porsche.i',I.tobytes());pk.add('porsche.t','\n'.join(TT).encode());pk.add('porsche.rig','\n'.join(rig).encode());open('/tmp/porsche.rig','w').write('\n'.join(rig)+'\n'+'\n'.join(TT));print('geometry',pk.write(OUT+'car_911_0.bpk')//1000,'KB')
if os.environ.get('GEO'):sys.exit()
# ---- pictures: a = colour + openness (or how solid), b = normal, roughness, metal
files={f.lower():f for f in os.listdir(T)}
def pic(b,k,s,mode):
    f=files.get(f'{b}_{k}.png'.lower()) or (files.get('stitch_normal.png') if b=='Stich' and k=='Normal' else None)
    return None if not f else np.asarray(Image.open(T+f).convert(mode).resize((s,s),Image.LANCZOS))
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);enc=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055)
def chain(a,srgb):
    f=a.astype(np.float32)/255;f[...,:3]=lin(f[...,:3]) if srgb else f[...,:3];o=[];n=0
    while True:
        q=np.concatenate([enc(f[...,:3]),f[...,3:]],-1) if srgb else f;b=np.clip(np.round(q*255),0,255).astype(np.uint8);h,w=b.shape[:2];p=np.pad(b,((0,-h%4),(0,-w%4),(0,0)),'edge');o.append(etcpak.compress_bc7(np.ascontiguousarray(p).tobytes(),p.shape[1],p.shape[0]));n+=1
        if w==1:break
        f=(f[0::2,0::2]+f[1::2,0::2]+f[0::2,1::2]+f[1::2,1::2])*.25
    return b''.join(o),n
pk=Pak();k=1;tot=0
for i,(nm,b,s) in enumerate(MAT):
    if not b:continue
    c=pic(b,'BaseColor',s,'RGBA');ao=pic(b,'AmbientOcclusion',s,'L');al=c[...,3] if b in('InteriorDetail','Stich') else None
    if b=='InteriorDetail':al=np.maximum(al,0)
    w=al if al is not None else (np.clip((ao/255.)**.6*255,38,255) if ao is not None else np.full((s,s),255.))
    A=np.dstack([c[...,:3],np.round(w).astype(np.uint8)]);N=pic(b,'Normal',s,'RGB');r=pic(b,'Roughness',s,'L');m=pic(b,'Metallic',s,'L');z=np.full((s,s),128,np.uint8)
    B=np.dstack([N[...,0] if N is not None else z,N[...,1] if N is not None else z,r if r is not None else z,m if m is not None else z*0])
    for t,(im,sr) in {'a':(A,True),'b':(B,False)}.items():
        if t=='b' and s==4096:im=np.asarray(Image.fromarray(im).resize((1024,1024),Image.BOX))
        d,n=chain(im,sr)
        if pk.n+len(d)*.8>20e6:print('pack',k,pk.write(OUT+f'car_911_{k}.bpk')//1000,'KB');pk=Pak();k+=1
        pk.add(f'porsche.{t}.{i}',d,(im.shape[1],im.shape[0],n,(3 if sr else 2)|256|8<<16))
print('pack',k,pk.write(OUT+f'car_911_{k}.bpk')//1000,'KB')
