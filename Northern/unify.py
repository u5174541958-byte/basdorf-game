"""One world presentation: one map atlas and common material standard.
Preserve existing geometry, collisions and road alignments."""
import gzip, hashlib, json, re, struct
from pathlib import Path
import numpy as np
from PIL import Image
from navigation import world
ROOT=Path(__file__).resolve().parents[1]
B=ROOT/'browser'
TOKEN='if(!window.__noboot)start('

def atlas():
    im=Image.new('RGB',(2048,4096))
    for z in (0,1):
        p=B/f'nav-{z}.webp'
        if not p.exists():
            from navigation import tile
            tile(z)
        im.paste(Image.open(p),(0,(1-z)*2048))
    im.save(B/'basdorf-map.webp',lossless=True,method=6)

def paint(m):
    j,get=world(1);sp=get('sp').reshape(-1,3);sn=get('sn').reshape(-1,4);si=get('si')
    # Exact original road-paint vertices, by part in the common world coordinate system.
    targets={}
    for o in j['objs']:
        if o[1]!='paint' or o[4]<0:continue
        base,x,z=j['cells'][o[4]][:3]
        ix=np.unique(np.concatenate([si[a:a+n] for a,n in o[5] if n]))+base
        ix=ix[sn[ix,3]==64]
        coords=sp[ix].astype('i4')+np.rint([x*200,0,z*200]).astype('i4')
        k=(o[4]//24//3-4,(o[4]%24)//3+4)
        targets.setdefault(k,set()).update(map(tuple,coords))
    total=0;changes=[]
    for (x,z),points in targets.items():
        key=f'{x},{z}';r=m['chunks'][key];old=B/r[0];raw=bytearray(gzip.decompress(old.read_bytes()))
        n=struct.unpack_from('<I',raw,4)[0];h=json.loads(raw[8:8+n]);base=(8+n+3)&~3
        o,c,_,_,w=h['a']['sp'];N=c//w;d=np.frombuffer(raw,dtype='u1',count=c*2,offset=base+o).astype('i4');d=d[:c]|(d[c:]<<8)
        xyz=np.cumsum(((d>>1)^-(d&1)).reshape(3,N),axis=1).T
        xyz=(xyz.astype('i2').astype('i4')+np.rint([(x+.5)*153.6*200,h['y']*200,(z-8+.5)*153.6*200]).astype('i4'))
        o,c,_,_,w=h['a']['sn'];assert c//w==N;mat=np.frombuffer(raw,dtype='u1',count=N,offset=base+o+3*N)
        sel=np.array([i for i,v in enumerate(xyz) if tuple(v) in points and mat[i] in (64,75)],dtype=int)
        found=set(map(tuple,xyz[sel]));assert found==points,(key,len(found),len(points),list(points-found)[:3])
        if np.all(mat[sel]==75):continue
        mat[sel]=75;total+=len(sel)
        packed=gzip.compress(raw,9,mtime=0);name=f'c/n{x}_{z}-{hashlib.sha256(packed).hexdigest()[:8]}.bin'
        (B/name).write_bytes(packed);r[0]=name;r[1]=len(packed);r[2]=len(raw);changes.append(key)
    print('Paint vertices unified:',total,'parts:',changes)

if __name__=='__main__':
    atlas()
    p=B/'index.html';s=p.read_text();i=s.index(TOKEN)+len(TOKEN);m,n=json.JSONDecoder().raw_decode(s[i:])
    paint(m);m['pics']=[[0,0,'basdorf-map.webp']];m['mapAtlas']=[-614.4,-614.4,614.4,1843.2];m['build']='BASDORF 1.3'
    p.write_text(s[:i]+json.dumps(m,ensure_ascii=False,separators=(',',':'))+s[i+n:])
