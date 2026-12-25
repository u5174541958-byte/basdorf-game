"""CC0 material library -> two texture arrays: colour ratio (mean = 0.25 linear) and normal xy + roughness. 1024 px per layer."""
import os,json,subprocess,zipfile,io,numpy as np,cv2,concurrent.futures as cf
S='/home/claude/v11/tex/src/';O='/home/claude/v11/tex/'
L=[('Plaster001','plaster'),('Bricks059','brick'),('Bricks092','clinker'),('roof_09','roof tile'),('bitumen','roofing felt'),('box_profile_metal_sheet','metal sheet'),('Concrete034','concrete'),('Planks023A','planks'),('Planks021','boards'),('corrugated_iron_02','corrugated'),
 ('concrete_pavers','interlocking pavers'),('concrete_pavers_02','rectangular pavers'),('cobblestone_square','setts'),('Asphalt031','asphalt'),('Grass004','grass'),('forest_leaves_02','forest floor'),('Gravel041','gravel'),('sandy_gravel','sand'),('pine_bark','bark'),('grey_roof_01','flat tile')]
def curl(u,f):
    if not os.path.exists(f) or os.path.getsize(f)<2000:subprocess.run(['curl','-sL','-m','240','-o',f,u],check=True)
    return f
def fetch(n):
    if n[0].isupper():
        z=zipfile.ZipFile(curl(f'https://ambientcg.com/get?file={n}_1K-JPG.zip',S+n+'.zip'));r={}
        for q in z.namelist():
            for k in('Color','NormalGL','Roughness','AmbientOcclusion'):
                if q.endswith('_'+k+'.jpg'):r[k]=cv2.imdecode(np.frombuffer(z.read(q),np.uint8),1)
        return r
    r={}
    for k,a in(('Color','diff'),('NormalGL','nor_gl'),('Roughness','rough'),('AmbientOcclusion','ao')):
        for e in(a,)+({'diff':('diffuse','col','col_01','color')}.get(a,())):
            try:
                f=curl(f'https://dl.polyhaven.org/file/ph-assets/Textures/jpg/1k/{n}/{n}_{e}_1k.jpg',S+n+'_'+a+'.jpg');i=cv2.imread(f)
                if i is not None:r[k]=i;break
                os.remove(f)
            except subprocess.CalledProcessError:pass
    return r
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,None)**(1/2.4)-.055)
if __name__=='__main__':
    with cf.ThreadPoolExecutor(6) as p:R=list(p.map(lambda q:fetch(q[0]),L))
    for i,((n,d),r) in enumerate(zip(L,R)):
        c=cv2.resize(r['Color'],(1024,1024),interpolation=3).astype(np.float32)/255;c=lin(c);
        # remove large blotches so tiling does not show
        lo=np.stack([cv2.GaussianBlur(np.pad(c[...,k],256,mode='wrap'),(0,0),110)[256:-256,256:-256] for k in range(3)],-1);m=c.mean((0,1));c=c/np.maximum(lo,1e-3)**.85*m**.85;m=c.mean((0,1));ao=cv2.resize(r['AmbientOcclusion'],(1024,1024),interpolation=3)[...,:1].astype(np.float32)/255 if 'AmbientOcclusion' in r else 1.
        q=c/m*.25*(ao**.7)
        if i==5:g_=q.mean(2,keepdims=True);q=np.minimum(g_+(q-g_)*.12,.46)                   # steel: neutral screws and scratches
        cv2.imwrite(O+f'a{i:02d}.png',cv2.flip(np.clip(srgb(np.clip(q,0,1))*255+.5,0,255).astype(np.uint8),0))
        nm=cv2.resize(r['NormalGL'],(1024,1024),interpolation=3);ro=cv2.resize(r['Roughness'],(1024,1024),interpolation=3)[...,0];cv2.imwrite(O+f'n{i:02d}.png',cv2.flip(np.stack([ro,nm[...,1],nm[...,2]],-1),0));print(i,n,d,'mean',(srgb(m)[::-1]*255).round().tolist(),'rough',ro.mean().round())
    s=lambda k:np.vstack([np.hstack([cv2.resize(cv2.imread(O+f'{k}{i:02d}.png'),(200,200)) for i in range(j,j+10)]) for j in(0,10)]);cv2.imwrite('/tmp/tex.jpg',np.vstack([s('a'),s('n')]),[1,85])
