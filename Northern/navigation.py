"""Build the two matching navigation tiles from the existing game's geometry.
No external data, no synthetic road links. North is up; 0.6 m/pixel, tile
centres (0,0) and (0,1228.8). Ground and building masks are the Unity data.
Rail lines are rasterized from the actual rail meshes, not inferred from photos.
"""
from pathlib import Path
import gzip, json, struct
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
ROOT=Path(__file__).resolve().parents[1]
E=614.4; SIZE=2048; STEP=.6
PALETTE=np.array([
    (59,73,66), (221,222,210), (182,184,174), (148,156,147),
    (117,131,119), (39,58,50), (63,73,69), (99,105,109),
], dtype=np.uint8)
def world(zone):
    folder=ROOT/'Assets/Data/Zones'/f'0_{zone}'
    if zone==0: packed=(folder/'world.bytes').read_bytes()
    else: packed=b''.join((ROOT/'Northern/Binary'/f'north{i}.bin').read_bytes() for i in range(4))
    r=gzip.decompress(packed); n=struct.unpack_from('<I',r,4)[0]; j=json.loads(r[8:8+n]); start=(8+n+3)&~3
    def get(k):
        o,c,t=j['a'][k]; return np.frombuffer(r,dtype='<'+t,count=c,offset=start+o)
    return j,get

def rail_mask(zone):
    j,get=world(zone); sp=get('sp').reshape(-1,3); si=get('si'); im=Image.new('L',(SIZE,SIZE)); draw=ImageDraw.Draw(im)
    for o in j['objs']:
        if o[1]!='rail' or o[4]<0:continue
        base,ox,oz=j['cells'][o[4]][:3]
        at,n=o[5][0]
        if not n:continue
        tris=sp[si[at:at+n].reshape(-1,3)+base][:,:,[0,2]].astype(float)/200+[ox,oz]
        pix=np.rint((tris*[1,-1]+E)/STEP).astype(int)
        for p in pix:draw.polygon([tuple(v) for v in p],fill=255)
    return np.asarray(im.filter(ImageFilter.MaxFilter(5)))>0

def tile(zone):
    d=ROOT/'Assets/Data/Zones'/f'0_{zone}'
    a=np.fromfile(d/'surface.bytes',dtype='u1').reshape(SIZE,SIZE)&15
    if a.max()>7:raise ValueError('unknown surface code')
    rgb=PALETTE[a].copy()
    # Road casings and building outlines give legibility even at 180 px.
    road=Image.fromarray(np.uint8(a==1)*255); casing=np.asarray(road.filter(ImageFilter.MaxFilter(5)))>0
    rgb[casing&(a!=7)&(a!=1)]=(78,87,86)
    buildings=Image.fromarray(np.uint8(a==7)*255)
    edge=(a==7)&(np.asarray(buildings.filter(ImageFilter.MinFilter(3)))==0)
    rgb[edge]=(74,80,83)
    rail=rail_mask(zone); rgb[rail]=(169,147,107)
    # Keep road crossings visible above tracks, houses above all road surfaces.
    rgb[a==1]=PALETTE[1];rgb[a==7]=PALETTE[7];rgb[edge]=(74,80,83)
    # Technical buffers are not playable. Do not display phantom raster stripes.
    x=(np.arange(SIZE)+.5)*STEP-E; z=E-(np.arange(SIZE)+.5)*STEP+zone*2*E
    valid=((abs(x[None,:])<=505)&(z[:,None]>=-505)&(z[:,None]<=505))|((abs(x[None,:])<=500)&(z[:,None]>=500)&(z[:,None]<=1500))
    rgb[~valid]=(26,36,35)
    im=Image.fromarray(rgb)
    target=ROOT/'browser'/f'nav-{zone}.webp';im.save(target,format='WEBP',lossless=True,method=6)
    # Existing Unity importer reads map.jpg from the zone. Keep its file path.
    im.resize((1024,1024),Image.Resampling.LANCZOS).save(d/'map.jpg',quality=85,optimize=True)
    print(target.name,target.stat().st_size,'rail pixels',int(rail.sum()))
if __name__=='__main__':
    for z in (0,1):tile(z)
