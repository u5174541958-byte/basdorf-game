"""pictures of the largest places where the back of a face is visible: contact sheet /tmp/spots_N.jpg.   spots.py [from] [count]"""
import re,sys,os,math,subprocess,cv2,numpy as np
sys.path.insert(0,'/home/claude/v11/audit');from look_ import gy
a=int(sys.argv[1]) if len(sys.argv)>1 else 0;n=int(sys.argv[2]) if len(sys.argv)>2 else 24;L=[]
for l in open(sys.argv[3] if len(sys.argv)>3 else '/tmp/final/holes.txt'):
    m=re.match(r'\s*([\d.]+) (.{44}) (\S+)\s+at (\S+) (\S+) (\S+) from ([-\d.]+)/([-\d.]+) dist (\S+)',l)
    if m:L.append((m[2].strip(),*[float(m[i]) for i in(4,5,6,7,8,9)]))
L=L[a:a+n];V=[];W,H=460,330
for nm,x,y,z,ex,ez,d in L:
    d=math.hypot(x-ex,z-ez);V.append(','.join(f'{k:.3f}' for k in(ex,ez,math.degrees(math.atan2(x-ex,z-ez)),math.degrees(math.atan2(gy(ex,ez)+1.65-y,d)),1.65,min(70,max(6,2*math.degrees(math.atan(3.2/d)))))))
r=subprocess.run(['python3','/home/claude/v11/shoot.py','/tmp/spots.png',str(W),str(H),'2',';'.join(V),'1'],env=dict(os.environ,WEB='/home/claude/v11/web'),capture_output=True,text=True)
if r.returncode or 'ERR' in r.stdout:print(r.stdout[-500:],r.stderr[-500:])
I=cv2.imread('/tmp/spots.png');T=[]
for i,(nm,x,y,z,ex,ez,d) in enumerate(L):
    t=I[i*H:(i+1)*H].copy();cv2.drawMarker(t,(W//2,H//2),(0,0,255),cv2.MARKER_CROSS,26,1);cv2.rectangle(t,(0,H-20),(W,H),(20,20,20),-1);cv2.putText(t,f'{a+i} {nm[:30]} {x:.0f}/{z:.0f} y{y:.1f}'.encode('ascii','replace').decode(),(4,H-6),0,.42,(255,255,255),1,cv2.LINE_AA);T.append(t)
while len(T)%4:T.append(np.zeros((H,W,3),np.uint8))
cv2.imwrite(f'/tmp/spots_{a}.jpg',np.vstack([np.hstack(T[k:k+4]) for k in range(0,len(T),4)]),[1,85]);print(len(L))
