# lab3.py OUT.jpg NAME:LAT/LNG:n|s[+m]:HFOV ... : full browser pictures (viewer 906 x 674 at 12,78) with plot and building numbers
import sys,glob,os,math,numpy as np,cv2
sys.argv,A=['x'],sys.argv;sys.path.insert(0,'/home/claude/sv')
from pano import look
D='/tmp/claude-tool-results/729042af-a8c1-5045-b59d-9c0042e7d155/';R=[];COL=[(80,255,255),(120,255,120),(255,200,90),(210,150,255),(120,190,255),(255,255,255)]
for q in A[2:]:
    k,pt,md,hf=q.split(':');p=[p for p in glob.glob(D+'*') if os.path.splitext(p)[0].endswith(k)][0];a=cv2.imread(p)[78:640,12:918];F=453/math.tan(math.radians(float(hf)/2));xx,zz,nm,h,o=look(pt,md)
    P=np.zeros((a.shape[0]+60,a.shape[1],3),np.uint8);P[26:26+a.shape[0]]=a;last=[-99,-99,-99,-99]
    for u,v,t,ad,n,d,s in o:
        b0,b1=(u-937)/5.12,(v-937)/5.12
        if b1<-60 or b0>60:continue
        l,r=453+F*math.tan(math.radians(max(-60,b0))),453+F*math.tan(math.radians(min(60,b1)));l,r=max(0,l),min(905,r)
        if r-l<10:continue
        col=COL[n%6];tx=f'{n} {ad}{s} {d:.0f}m' if t=='P' else f"b{n}/{ad} {d:.0f} {s}"[:44];w=cv2.getTextSize(tx,0,.42,1)[0][0];X=int(max(0,min(905-w,(l+r)/2-w/2)));i=0 if t=='P' else 2;row=0 if X>last[i] else 1
        y=(P.shape[0]-19+15*row) if t=='P' else (11+12*row);cv2.line(P,(int(l),y+2),(int(r),y+2),col,1);cv2.putText(P,tx,(X,y),0,.42,(0,0,0),3,16);cv2.putText(P,tx,(X,y),0,.42,col,1,16);last[i+row]=X+w+3
    cv2.putText(P,f'{k} {nm} {md}',(3,44),0,.5,(0,0,0),3,16);cv2.putText(P,f'{k} {nm} {md}',(3,44),0,.5,(0,255,255),1,16);R.append(P)
if len(R)%2:R.append(np.zeros_like(R[0]))
cv2.imwrite(A[1],np.vstack([np.hstack(R[i:i+2]) for i in range(0,len(R),2)]),[1,86])
