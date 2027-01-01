"""Photo textures of streets, paving, lawns, forest floor -> ground_*.bpk: colour + height, normal + roughness + shade, and the way the paving lies."""
import sys,os,numpy as np,cv2,multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import *
sys.path.insert(0,os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'pack'))
from bpk import *
from raw import load
from sources import ph,acg
import etcpak
# name, size in metres, mean colour (linear), share of the own colours, contrast
L=[('a:Asphalt031',2.3,(.102,.100,.097),.3,1.),('a:Asphalt025B',3.4,(.066,.065,.063),.4,1.2),('a:Asphalt021',1.85,(.094,.092,.089),.5,1.),('a:PavingStones072',.95,(.185,.182,.172),.6,.9),('p:concrete_pavers',1.92,(.190,.182,.167),.7,1.),('a:PavingStones081',.82,(.190,.187,.180),.6,.9),('p:concrete_pavers_02',2.,(.180,.168,.148),.6,1.),('a:PavingStones070',1.15,(.152,.142,.128),.8,1.),
 ('p:brick_pavement_04',2.,(.172,.080,.058),.8,1.),('a:Gravel035',1.9,(.200,.190,.172),.7,1.),('a:Ground062S',1.6,(.205,.156,.102),.7,1.),('a:Grass004',1.4,(.058,.082,.024),.8,1.),('p:forrest_ground_01',2.,(.098,.098,.046),.9,1.),('a:Ground023',2.2,(.082,.060,.040),.9,1.1),('a:Ground068',2.2,(.060,.062,.027),.9,1.),('a:Gravel022',1.5,(.158,.145,.128),.7,1.),('p:concrete_floor_worn_001',3.,(.240,.232,.216),.5,1.)]
def lin(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def enc(a):return np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055)
def half(f):return (f[0::2,0::2]+f[1::2,0::2]+f[0::2,1::2]+f[1::2,1::2])*.25
def chain(f,srgb):
    o=[];n=0
    while True:
        q=f.copy()
        if srgb:q[...,:3]=enc(np.clip(q[...,:3],0,1))
        b=np.clip(np.round(q*255),0,255).astype(np.uint8);h,w=b.shape[:2]
        if h<4:b=np.pad(b,((0,4-h),(0,4-w),(0,0)),'edge')
        o.append(etcpak.compress_bc7(np.ascontiguousarray(b).tobytes(),b.shape[1],b.shape[0]));n+=1
        if h==1:break
        f=half(f)
    return b''.join(o),n
def tuned(src,mean,own,con,res=1024):
    """Colours with the wanted mean: own = how much of the hues of the photo stays."""
    o=(acg if src[0]=='a' else ph)(src[2:],res);c=lin(o['rgb']).astype(np.float32)
    big=cv2.resize(cv2.blur(cv2.resize(c,(128,128),interpolation=cv2.INTER_AREA),(63,63),borderType=cv2.BORDER_REFLECT),(res,res),interpolation=cv2.INTER_CUBIC);l=c@np.array([.2126,.7152,.0722],np.float32);lb=big@np.array([.2126,.7152,.0722],np.float32);c=c*(lb.mean()/np.maximum(lb,1e-4))[...,None]**.6            # no large light and dark patches, they would repeat
    m=c.mean((0,1));l=(c@np.array([.2126,.7152,.0722],np.float32))[...,None];l=l/l.mean();t=np.array(mean,np.float32);c=(c/m*t)*own+l*t*(1-own)
    if con!=1:g=c@np.array([.2126,.7152,.0722],np.float32);c=c*((np.maximum(g,1e-4)/g.mean())**(con-1))[...,None]
    c*=(t/c.mean((0,1)));h=o['h'];a,b=np.percentile(h,[.5,99.5]);o['h']=np.clip((h-a)/max(b-a,1e-4),0,1);o['rgb']=np.clip(c,0,1);return o
def one(j):
    i,w=j;s,size,mean,own,con=L[i];o=tuned(s,mean,own,con)
    if w=='A':d,n=chain(np.concatenate([o['rgb'],o['h'][...,None]],-1).astype(np.float32)[::-1],True)
    else:v=o['n'].copy();d,n=chain(np.stack([v[...,0],v[...,1],o['r'],o['ao']],-1).astype(np.float32)[::-1],False)
    p=deflate(d);return f'tGround{w}.{i}',len(d),p,(1024,1024,n,(3 if w=='A' else 2)|1<<8|16<<16)
def paving():
    """Direction of the paving: along the nearest edge of a street, in steps of 5 degrees, so that the stones of one street lie alike."""
    from scipy import ndimage as nd
    import glob
    n=4096;A=np.zeros((n,n),np.uint8)
    for f in glob.glob(WORK+'raw/part_*_*.bin'):
        J,b=load(f);m=b['mk'].reshape(256,256,4)[...,0];x=int(round((J['x']-76.8+614.4)/153.6))*256;y=int(round((1843.2-(J['z']+76.8))/153.6))*256
        if 0<=x<=n-256 and 0<=y<=n-256:A[y:y+256,x:x+256]=m
    a=(A>127).astype(np.float32);g=nd.gaussian_filter(a,2.2);gy,gx=np.gradient(g);s=9.;xx=nd.gaussian_filter(gx*gx,s);yy=nd.gaussian_filter(gy*gy,s);xy=nd.gaussian_filter(gx*gy,s);th=.5*np.arctan2(2*xy,xx-yy)                 # direction across the edge, x right, y down
    edge=(gx*gx+gy*gy)>.0035;_,idx=nd.distance_transform_edt(~edge,return_indices=True);q=th[idx[0],idx[1]];q=-q[::2,::2]                                                                       # as an angle with north up
    k=np.round((q%(np.pi/2))/np.radians(5)).astype(int)%18;v=np.exp(1j*k*np.radians(20));v=nd.uniform_filter(v.real,9)+1j*nd.uniform_filter(v.imag,9);k=np.round((np.angle(v)%(2*np.pi))/np.radians(20)).astype(int)%18;print('paving: share of each direction',np.bincount(k.ravel(),minlength=18)*100//k.size);return k.astype(np.uint8)
def stones(red,nd):
    """1 red clinker, 2 running track. Cells that are not wholly paved are like the next one that is: borders then lie only between two kinds of paving, never along a kerb or a lawn."""
    import glob
    r,K,_=red(WORK+'raw/');lab,n=nd.label(r,np.ones((3,3)));z=nd.sum(r,lab,range(n+1));code=np.where(z[lab]>1400,2,1)*r;V=np.zeros((4096,4096),bool)
    for f in glob.glob(WORK+'raw/part_*_*.bin'):
        J,b=load(f);m=b['mk'].reshape(256,256,4);x=int(round((J['x']-76.8+614.4)/153.6))*256;y=int(round((1843.2-(J['z']+76.8))/153.6))*256
        if 0<=x<=3840 and 0<=y<=3840:V[y:y+256,x:x+256]=(m[...,1]>127)&(m[...,0]<=127)&(m[...,3]<=127)
    V=V.reshape(2048,2,2048,2).all((1,3))|((code==2)&(K>=1)&(K<=3));d,(i,j)=nd.distance_transform_edt(~V,return_indices=True);return np.where(d<8,code[i,j],0)
def paved(p,code,nd):
    """four bytes per cell: direction of the stones; signed distance to the border of the red clinker and of the running track, +-3 m. The steps of the cells are smoothed into straight lines."""
    o=np.zeros((2048,2048,4),np.uint8);o[...,0]=p*4;o[...,3]=255
    for c in(1,2):
        m=cv2.resize(nd.gaussian_filter((code==c).astype(np.float32),1.5),(8192,8192),interpolation=cv2.INTER_CUBIC)>.5;d=np.where(m,cv2.distanceTransform(m.astype(np.uint8),cv2.DIST_L2,5)-.5,.5-cv2.distanceTransform((~m).astype(np.uint8),cv2.DIST_L2,5))*.3
        o[...,c]=np.clip(np.round((cv2.resize(d,(2048,2048),interpolation=cv2.INTER_AREA)/6+.5)*255),0,255)
    print('red clinker',int((code==1).sum()),'running track',int((code==2).sum()));return o
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else PACKS
    with mp.Pool(2) as P:R=P.map(one,[(i,w) for i in range(len(L)) for w in 'AB'],chunksize=1)
    k=0;pk=Pak()
    for n,rs,d,m in R:
        if pk.n+len(d)>21e6:print('ground',k,pk.write(out+f'ground_{k}.bpk'));k+=1;pk=Pak()
        pk.E.append((n,rs,len(d),pk.n,1,m));pk.D.append(d);pk.n+=len(d);e=-pk.n%8;pk.D.append(b'\0'*e);pk.n+=e
    p=paving().astype(int)
    from red import red
    from scipy import ndimage as nd
    pk.add('tPave.0',paved(p,stones(red,nd)[:p.shape[0],:p.shape[1]],nd),(2048,2048,1,0));print('ground',k,pk.write(out+f'ground_{k}.bpk'))
