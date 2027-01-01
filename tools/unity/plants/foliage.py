"""The picture of leaves on the bodies of hedges that belong to the houses: layer 14 of tStreet, same brightness as the old one."""
import sys,os,pickle;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','photo'));from ground import *
RT=WORK+'rawtex/';w=768;a=np.fromfile(RT+'tex_11.raw',np.uint8,w*w*4,offset=w*w*4*14).reshape(w,w,4);m=lin(a[...,:3].astype(np.float32)/255).mean((0,1));q=pickle.load(open(WORK+'plants/sheets.pkl','rb'))['wallprivet'];c=q['rgb']*(.45+.55*q['ao'][...,None]);c=cv2.resize(c,(w,w),interpolation=cv2.INTER_AREA);c=c/c.mean((0,1))*m;f=np.concatenate([np.clip(c,0,1),np.ones((w,w,1),np.float32)],-1).astype(np.float32)
o=[];n=0
while True:
    q=f.copy();q[...,:3]=enc(np.clip(q[...,:3],0,1));b=np.clip(np.round(q*255),0,255).astype(np.uint8);h=b.shape[0];p=(h+3)//4*4;b=np.pad(b,((0,p-h),(0,p-h),(0,0)),'edge');o.append(etcpak.compress_bc7(np.ascontiguousarray(b).tobytes(),p,p));n+=1
    if h==1:break
    k=max(1,h//2);f=cv2.resize(f,(k,k),interpolation=cv2.INTER_AREA).reshape(k,k,4)
pk=Pak();pk.add('tStreet.14',b''.join(o),(w,w,n,3|1<<8|8<<16));print('town',pk.write(sys.argv[1]+'town.bpk'),n,'mean',m)
