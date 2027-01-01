"""models, lamps, shops, map data -> base.bpk"""
import sys,os,json,struct,gzip,numpy as np,io
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import *
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from raw import load
from bpk import *
from textures import etcpak,half,lin,enc
from PIL import Image
RAW=WORK+'raw/';RM=WORK+'rawmisc/';OUT=sys.argv[1] if len(sys.argv)>1 else PACKS
pk=Pak()
# ---- models: 24 byte vertices, one index list, a table as text
M,a=load(RAW+'models.bin');v=a['b'].reshape(-1,24);n=len(v);p=v[:,:12].copy().view('<f4').reshape(-1,3);pk.add('models.p',planes4(p.T),(n,));pk.add('models.r',v[:,12:].T.tobytes(),(n,))
ix=a['i'].astype('<u4');pk.add('models.i',planes4(ix),(len(ix),))
g=lambda x:repr(round(float(x),4))
T='\n'.join(';'.join([m['name'],','.join(f'{s}:{c}' for s,c in m['lod']),','.join(g(d) for d in m['dist']),g(m['r']),g(m['h']),g(m['w']),str(int(bool(m.get('leaf')))),str(int(bool(m.get('tree')))),str(int(bool(m.get('noshadow')))),str(int(m.get('sl') or 0)),str(int(bool(m.get('scale'))))]) for m in M)
pk.add('models.t',T.encode())
# ---- lamps of the town: tiles and lists for the shader, strongest ones for the shine on the ground
c=load(RAW+'city.bin')[1]['p'];pk.add('city',planes4(c.astype('<f4')),(256,len(c)//1024));L,_=load(RM+'lights.bin')
big=np.array([list(map(float,q)) for q in L['big']],'<f4');pk.add('lamps',planes4(big.T),big.shape);print('city',len(c)//1024,'lamps',big.shape)
# ---- points of light: lamps of the streets, doors, strings of lights, signs
KIND={0:[255,226,196,1.9,.6],1:[255,170,84,2.4,.8],2:[255,226,196,2.5,.8],3:[255,214,160,2.3,.85],4:[255,226,196,2.2,.8],5:[255,172,88,3.0,.95],6:[255,176,92,2.0,.7],7:[232,240,255,3.0,.9],8:[255,206,150,.8,.42]}
pts=[]
for i,q in enumerate([q for q in L['list'] if int(q[3]) in KIND and q[3]==int(q[3])]):
    k=KIND[int(q[3])];pts.append((q[0],q[1],q[2],k[3],*[int(x) for x in k[:3]],255,0,(i*37)&255,int(k[4]*255),0))
street=len(pts);b=open(DIST+'lite.bin','rb').read();b=gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b;n=struct.unpack('<I',b[:4])[0];H=json.loads(b[4:4+n]);O=[x+4+n for x in H['o']];CS=51.2
for k,q in H['p'].items():
    i,j=map(int,k.split(','))
    for z in range(q[1]):
        o=O[0]+(q[0]+z)*14;x,zz,y=struct.unpack_from('<HHh',b,o);r=b[o+6:o+13];pts.append((i*CS+x/100,y/100,j*CS+zz/100,r[3]/50,r[0],r[1],r[2],255,r[4],r[5],r[6],0))
# nearest first inside tiles of 51.2 m, so that a tile is one range
E=614.4;key=lambda p:(int((p[0]+E)//CS),int((p[2]+E)//CS));pts=[p for p in pts];pts.sort(key=key);tab={}
for i,p in enumerate(pts):
    k=key(p);tab.setdefault(k,[i,0]);tab[k][1]+=1
A=np.array([p[:4] for p in pts],'<f4');B=np.array([p[4:] for p in pts],np.uint8);pk.add('halo.p',planes4(A.T),(len(A),));pk.add('halo.c',B.T.tobytes(),(len(A),));pk.add('halo.t',np.array([[k[0],k[1],*v] for k,v in sorted(tab.items())],'<i4').tobytes(),(len(tab),));print('points of light',len(pts),'street',street,'tiles',len(tab))
# ---- shops: 13 numbers per corner, four corners per face
for s in('rewe','dm'):
    m,a=load(RM+s+'.bin');v=a['v'].reshape(-1,13).astype(np.float64);v=np.round(v*8192)/8192;pk.add(s+'.v',planes4(v.T.astype('<f4')),(len(v),));pk.add(s+'.r',np.array([m['hall'],m['solid'],m['all'],m['stock']],'<i4').tobytes());print(s,len(v),m['hall'],m['solid'],m['all'],m['stock'])
# ---- raised road surfaces (platforms, level crossings), wooden decks
P,_=load(RM+'pads.bin');F=[];I=[];D=[]
for p in P:
    n=p['nx']*p['nz'];F+=[p['x'],p['z'],p['c'],p['s'],p['d']];I+=[p['nx'],p['nz'],len(D)];assert len(p['Y'])==n and len(p['H'])==n,(len(p['Y']),len(p['H']),n);D+=p['Y'];D+=p['H']
pk.add('pads.f',np.array(F,'<f4').tobytes(),(len(P),));pk.add('pads.i',np.array(I,'<i4').tobytes());pk.add('pads.d',np.array(D,'<i2').tobytes());D,_=load(RM+'deck.bin');pk.add('deck',np.array([q[2:10] for q in D],'<f4').tobytes(),(len(D),))
# ---- start, border, street names, map pictures, roads for the car and the navigation
J,_=load(RM+'info.bin');nums=[*J['start'],*J['car']];print('start',J['start'],'car',J['car'],'limits',J['limits'],'pics',J['pics'],J['mapAtlas'],'push',J['push'],'radar',J['radar'])
pk.add('start',np.array(nums,'<f4').tobytes());pk.add('limits',np.array(J['limits'],'<f4').tobytes(),(len(J['limits']),));pk.add('streets','\n'.join(';'.join([s[0],*(g(x) for x in s[1:4])]) for s in J['streets']).encode());pk.add('push',np.array(J['push'],'<f4').tobytes(),(len(J['push']),));pk.add('radar',np.array(J['radar'],'<f4').tobytes())
def pic(f,name,size=None):
    im=Image.open(DIST+f).convert('RGBA');w,h=im.size
    if size:im=im.resize(size,Image.LANCZOS)
    elif w%4 or h%4:im=im.resize((w//4*4,h//4*4),Image.LANCZOS)
    w,h=im.size;a=np.asarray(im);f_=a.astype(np.float32)/255;f_[...,:3]=lin(f_[...,:3]);o=[];k=0;W,Hh=w,h
    while True:
        b=a if k==0 else np.clip(np.round(np.concatenate([enc(f_[...,:3]),f_[...,3:]],-1)*255),0,255).astype(np.uint8);b=b[::-1]          # first row is the lower edge
        pw,ph=(W+3)//4*4,(Hh+3)//4*4;q=np.pad(b,((0,ph-Hh),(0,pw-W),(0,0)),'edge') if (pw,ph)!=(W,Hh) else b;o.append(etcpak.compress_bc7(np.ascontiguousarray(q).tobytes(),pw,ph));k+=1
        if W<=4 or Hh<=4:break
        f_=half(f_,W//2,Hh//2);W//=2;Hh//=2
    pk.add(name,b''.join(o),(w,h,k,3|1<<16));print(name,w,h,k)
for i,(x,z,f) in enumerate(J['pics']):pic(f,f'map.{i}')
pk.add('lanes',open(DIST+'lanes.bin','rb').read());b=open(DIST+'nav-roads.bin','rb').read();pk.add('nav',b)
print('base.bpk',pk.write(OUT+'base.bpk'))
