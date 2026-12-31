# heat maps of flick.py as pictures: flicksheet.py DIR OUT.jpg cols name,name..
import sys,json,numpy as np
from PIL import Image,ImageDraw
D,O,c=sys.argv[1],sys.argv[2],int(sys.argv[3]);R={r[0]:r for r in json.load(open(D+'/res.json'))} if __import__('os').path.exists(D+'/res.json') else {};L=sys.argv[4].split(',') if len(sys.argv)>4 else [r[0] for r in sorted(R.values(),key=lambda r:-r[2])[:12]];I=[]
for n in L:
    w,h=(R[n][3],R[n][4]) if n in R else (760,470);a=np.fromfile(f'{D}/{n}.raw',np.uint8).reshape(h,w,4)[::-1,:,:3].astype(float);e=np.fromfile(f'{D}/{n}.er',np.uint8).reshape(h,w)[::-1].astype(float);k=np.clip((e-14)/60,0,1)[...,None];b=a*.55*(1-k)+np.array([255,40,20])*k;q=Image.fromarray(np.concatenate([a,b],1).astype(np.uint8));ImageDraw.Draw(q).text((5,5),n+f' {R.get(n,[0,0])[1]}',fill=(255,255,0));I.append(q)
W,H=I[0].size;S=Image.new('RGB',(W*c,H*((len(I)+c-1)//c)))
for i,q in enumerate(I):S.paste(q,(i%c*W,i//c*H))
s=min(1,2000/S.width);S.resize((int(S.width*s),int(S.height*s)),Image.LANCZOS).save(O,quality=88);print(S.size)
