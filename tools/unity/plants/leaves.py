"""Single leaves, twigs and blades cut out of the scans of ambientCG (CC0). Every one stands upright: base below, tip above."""
import glob,os,sys,zipfile,numpy as np,cv2
from scipy import ndimage as nd
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(H,'..'),os.path.join(H,'..','photo')]
from paths import WORK
from sources import get
A=WORK+'leaves/'
def scan(name):
    """folder of a scan, loaded from ambientCG when it is not there yet: ls02 is LeafSet002"""
    d=A+name;n='LeafSet0'+name[2:] if name.startswith('ls') else name
    if not glob.glob(d+'/*_Color.jpg'):
        z=f'{A}{name}.zip';os.makedirs(d,exist_ok=True)
        if not get(f'https://ambientcg.com/get?file={n}_2K-JPG.zip',z):raise Exception(n)
        zipfile.ZipFile(z).extractall(d)
    return d
ROT={'ls23':1,'ls19':3,'ls29':1,'ls12':1,'ls26':1,'Foliage005':1,'Foliage008':1,'PineNeedles001':3}      # quarter turns counter-clockwise until the tip points upwards
def lin(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def enc(a):return np.where(a<=.0031308,a*12.92,1.055*np.maximum(a,1e-9)**(1/2.4)-.055)
def crops(name,minarea=.004):
    d_=scan(name);f=lambda k:glob.glob(d_+'/*_'+k+'.jpg')[0]
    c=cv2.imread(f('Color'))[...,::-1].astype(np.float32)/255;o=cv2.imread(f('Opacity'),0).astype(np.float32)/255;n=cv2.imread(f('NormalGL'))[...,::-1].astype(np.float32)/127.5-1
    try:r=cv2.imread(f('Roughness'),0).astype(np.float32)/255
    except IndexError:r=np.full(o.shape,.6,np.float32)
    k=ROT.get(name,0);c,o,r=[np.rot90(x,k).copy() for x in(c,o,r)];n=np.rot90(n,k).copy()
    for _ in range(k):n=np.stack([-n[...,1],n[...,0],n[...,2]],-1)
    lab,m=nd.label(nd.binary_dilation(o>.4,iterations=2));L=[]
    for i,s in enumerate(nd.find_objects(lab)):
        a=(lab[s]==i+1)
        if a.sum()<minarea*o.size:continue
        y0,y1,x0,x1=s[0].start,s[0].stop,s[1].start,s[1].stop;p=3;y0=max(0,y0-p);x0=max(0,x0-p);y1=min(o.shape[0],y1+p);x1=min(o.shape[1],x1+p);S=(slice(y0,y1),slice(x0,x1))
        al=o[S]*nd.binary_dilation(lab[S]==i+1,iterations=2);col=lin(c[S]);w=(al>.6)
        if w.sum()<20:continue
        idx=nd.distance_transform_edt(~w,return_distances=False,return_indices=True);col=col[idx[0],idx[1]];nn=n[S][idx[0],idx[1]]
        L.append(dict(rgb=col.astype(np.float32),a=al.astype(np.float32),n=nn.astype(np.float32),r=r[S].astype(np.float32),name=name))
    return L
if __name__=='__main__':
    from PIL import Image,ImageDraw
    N=['ls01','ls02','ls04','ls10','ls13','ls14','ls16','ls17','ls19','ls22','ls23','ls24','ls26','ls29','Foliage001','Foliage006','Foliage007','Foliage002','Foliage003'];w=150;o=Image.new('RGB',(12*w,len(N)*w),(60,70,90));D=ImageDraw.Draw(o)
    for j,n in enumerate(N):
        L=crops(n,.0006 if 'Fol' in n else .004);D.text((4,j*w+4),f'{n} {len(L)}',fill=(255,255,0))
        for i,l in enumerate(L[:12]):
            h,ww=l['a'].shape;s=(w-10)/max(h,ww);im=Image.fromarray((enc(l['rgb'])*255).clip(0,255).astype(np.uint8)).resize((max(1,int(ww*s)),max(1,int(h*s))));m=Image.fromarray((l['a']*255).astype(np.uint8)).resize(im.size);o.paste(im,(i*w+(w-im.size[0])//2,j*w+5),m)
    o.save(WORK+'crops.jpg',quality=85)
