# pair.py OUT.jpg WIDTH y0 y1 id ... : photo band above, the same view in the game below
import sys,json,os,subprocess,math;A=sys.argv;sys.argv=['x'];sys.path.insert(0,'/home/claude/rd')
import cv2,numpy as np,concurrent.futures as cf,kvs
sys.path.insert(0,'/home/claude/rl')
from photo import cam
out,W,y0,y1=A[1],int(A[2]),float(A[3]),float(A[4]);ids=A[5:];HF=float(os.environ.get('HF','78'));ROOT=os.environ.get('ROOT','/home/claude/w205/browser-2.0.2/dist')
vf=math.degrees(2*math.atan(math.tan(math.radians(HF/2))*.75));V=[]
for i in ids:
    p=kvs.D[i];(cx,cz),h=cam(i);V.append([i,round(float(cx),2),round(float(cz),2),1.5,round(float(cx)+30*math.sin(h),2),round(float(cz)+30*math.cos(h),2),1.5+float(os.environ.get('TILT','-1.6')),vf])
json.dump(V,open('/tmp/pair.json','w'));os.system('rm -rf /tmp/pair');e=dict(os.environ,TOD='0');subprocess.run(['timeout','280','python3','/home/claude/au/shot.py',ROOT,'/tmp/pair','2','/tmp/pair.json','1280x960'],env=e,stdout=subprocess.DEVNULL)
def photo(i):
    p=kvs.D[i];a=cv2.imread(kvs.fetch(p,'imageProcUrl'));h=a.shape[0];a=a[int(y0*h):int(y1*h)];a=cv2.resize(a,(W,int(W*a.shape[0]/a.shape[1])),interpolation=cv2.INTER_AREA);cv2.putText(a,f"{i} {p['x']:.0f}/{p['z']:.0f} h{float(p['heading'] or 0):.0f} {p['shotDate'][:7]}",(3,15),0,.46,(0,255,255),1,16);return a
with cf.ThreadPoolExecutor(6) as ex:R=list(ex.map(photo,ids))
T=[]
for i,a in zip(ids,R):
    T.append(a);g=cv2.imread(f'/tmp/pair/{i}.png')
    if g is not None:h=g.shape[0];g=g[int(y0*h):int(y1*h)];T.append(cv2.resize(g,(W,a.shape[0]),interpolation=cv2.INTER_AREA))
a=np.vstack(T);cv2.imwrite(out,a,[cv2.IMWRITE_JPEG_QUALITY,86]);print(a.shape)
