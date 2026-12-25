"""the same views in the old and the new version, side by side.
pair.py out.jpg W H quality "ex,ez,tx,tz,dy[,h[,fov]];..."   dy = height of the target above the ground, h = height of the eye"""
import sys,os,subprocess,math,cv2,numpy as np
sys.path.insert(0,'/home/claude/v11/audit');from look_ import gy
from PIL import Image,ImageDraw,ImageFont
out,W,H,q,t=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5];V=[]
for v in t.split(';'):
    a=[float(k) for k in v.split(',')];ex,ez,tx,tz,dy=a[:5];h=a[5] if len(a)>5 else 1.7;fov=a[6] if len(a)>6 else 55;d=math.hypot(tx-ex,tz-ez)
    V.append(','.join(f'{k:.3f}' for k in(ex,ez,math.degrees(math.atan2(tx-ex,tz-ez)),math.degrees(math.atan2(gy(ex,ez)+h-gy(tx,tz)-dy,d)),h,fov)))
for n,web in(('a','/home/claude/v10/web'),('b','/home/claude/v11/web')):
    r=subprocess.run(['python3','/home/claude/v11/shoot.py',f'/tmp/pair_{n}.png',str(W),str(H),q,';'.join(V),'1'],env=dict(os.environ,WEB=web),capture_output=True,text=True)
    if r.returncode or 'ERR' in r.stdout:print(n,r.stdout[-600:],r.stderr[-600:])
A,B=(cv2.imread(f'/tmp/pair_{n}.png') for n in'ab');n=len(V);rows=[]
for i in range(n):rows.append(np.hstack([A[i*H:(i+1)*H],np.full((H,6,3),255,np.uint8),B[i*H:(i+1)*H]]))
cv2.imwrite(out,np.vstack(rows),[1,88]);print(out,np.vstack(rows).shape)
