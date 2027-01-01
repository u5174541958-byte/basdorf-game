"""Photo textures from Poly Haven and ambientCG (both CC0)."""
import os,sys,subprocess,json,zipfile,glob,numpy as np,cv2
H_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(H_,'..'))
from paths import WORK
D=WORK+'photo/';os.makedirs(D,exist_ok=True);UA='Mozilla/5.0 basdorf';SIZE=json.load(open(os.path.join(H_,'sizes.json')))      # size of the scanned piece in mm
def get(url,out):
    if os.path.exists(out) and os.path.getsize(out)>2000:return True
    t=f'{out}.{os.getpid()}';r=subprocess.run(['curl','-s','-f','-L','-A',UA,'-o',t,url]);ok=r.returncode==0 and os.path.exists(t) and os.path.getsize(t)>2000
    if ok:os.replace(t,out)
    elif os.path.exists(t):os.remove(t)
    return ok
def img(p,g=False,res=None):
    a=cv2.imread(p,cv2.IMREAD_UNCHANGED).astype(np.float32);a/=65535. if a.max()>300 else 255.
    if a.ndim==3:a=a[...,2::-1] if a.shape[2]>=3 else a[...,0]
    if g and a.ndim==3:a=a[...,0]
    if res and a.shape[0]!=res:a=cv2.resize(a,(res,res),interpolation=cv2.INTER_AREA if a.shape[0]>res else cv2.INTER_CUBIC)
    return a
def ph(n,res=1024):
    """colour (as in the file), normal (y up), roughness, height 0..1, shade"""
    k='2k' if res>1024 else '1k';u=f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/{k}/{n}/{n}_';o={}
    for m,l in dict(rgb=('diff','col','col_1'),n=('nor_gl',),r=('rough',),h=('disp',),ao=('ao',)).items():
        for s in l:
            p=f'{D}{n}_{s}_{k}.jpg'
            if get(u+f'{s}_{k}.jpg',p):o[m]=img(p,m in('r','h','ao'),res);break
    if 'h' not in o:
        p=f'{D}{n}_disp_{k}.png'
        if get(f'https://dl.polyhaven.org/file/ph-assets/Textures/png/{k}/{n}/{n}_disp_{k}.png',p):o['h']=img(p,True,res)
    one=np.ones((res,res),np.float32);o.setdefault('r',one*.85);o.setdefault('ao',one);o.setdefault('h',one*.5);o['size']=[x/1000 for x in SIZE.get(n,[2000,2000])];return o
def acg(n,res=1024):
    k='2K' if res>1024 else '1K';z=f'{D}{n}_{k}.zip'
    if not get(f'https://ambientcg.com/get?file={n}_{k}-JPG.zip',z):raise Exception(n)
    d=f'{D}{n}_{k}/'
    if not os.path.isdir(d):
        with zipfile.ZipFile(z) as q:
            for e in q.namelist():
                if e.endswith('.jpg'):q.extract(e,d)
    f=lambda s:(glob.glob(d+'*_'+s+'.jpg')+[None])[0];o=dict(rgb=img(f('Color'),res=res),n=img(f('NormalGL'),res=res));one=np.ones((res,res),np.float32)
    for m,s,v in(('r','Roughness',.85),('h','Displacement',.5),('ao','AmbientOcclusion',1.)):o[m]=img(f(s),True,res) if f(s) else one*v
    o['size']=[2.,2.];return o
