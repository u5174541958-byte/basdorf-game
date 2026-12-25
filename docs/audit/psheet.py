"""psheet.py out.jpg "i,j,.." cols w : photos of data/photo_pick.json (or id:<kartaview id>) as a sheet"""
import sys,json,cv2,numpy as np
sys.path.insert(0,'/home/claude/v11/audit');from photos import fetch
L=json.load(open('/home/claude/v11/data/photo_pick.json'));A={p['id']:p for p in json.load(open('/home/claude/geo/karta/photos.json'))};c=int(sys.argv[3]);w=int(sys.argv[4]);T=[]
for x in sys.argv[2].split(','):
    p=A[x[3:]] if x.startswith('id:') else L[int(x)];f=cv2.imread(fetch(p));h=int(w*f.shape[0]/f.shape[1]);f=cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA);g=f.astype(np.float32)
    if g.mean()<95:g=255*(g/255)**(np.log(.42)/np.log(max(.05,g.mean()/255)))      # dark pictures: lighter, only to look at
    f=np.clip(g,0,255).astype(np.uint8);cv2.rectangle(f,(0,0),(250,18),(0,0,0),-1);cv2.putText(f,f"{x} {p['x']:.0f}/{p['z']:.0f} h{p['h']:.0f} {p['d'][:4]}",(3,14),0,.46,(0,255,255),1,16);T.append(f)
h=max(t.shape[0] for t in T);T=[cv2.copyMakeBorder(t,0,h-t.shape[0],0,0,cv2.BORDER_CONSTANT) for t in T]
while len(T)%c:T.append(T[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(T[k:k+c]) for k in range(0,len(T),c)]),[cv2.IMWRITE_JPEG_QUALITY,82])
