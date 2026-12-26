"""roof colours without the shadows of the aerial photograph: one reference colour per building and covering, a little of the real variation on top"""
from ground import *
import sys
def clean(C,debug=None):
    """C: photo BGR float, N x N. Returns the picture with every roof plane cleaned, the roof mask and the list of planes"""
    out=C.copy();msk=np.zeros((N,N),np.uint8);lum=C@np.array((.114,.587,.299),np.float32);PL=[]
    px=lambda p:np.stack([(p[:,0]+E_)/R,(E_-p[:,2])/R],1)
    G_=[dict(R=b['R']) for b in lod2()]+[dict(R=[np.array([(a,0.,-c) for a,c in e['p']])]) for e in poi['extra'] if not e.get('bad') and not e['train'] and len(e['p'])>2]
    for bi,b in enumerate(G_):
        S=[]
        for p in b['R']:
            p=np.asarray(p,float);q=px(p);x0,y0=np.floor(q.min(0)).astype(int)-1;x1,y1=np.ceil(q.max(0)).astype(int)+2;x0,y0=max(x0,0),max(y0,0);x1,y1=min(x1,N),min(y1,N)
            if x1-x0<2 or y1-y0<2:continue
            m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.fillPoly(m,[np.round((q-(x0,y0)-.5)*16).astype(np.int32)],1,8,4)
            if m.sum()<4:continue
            n=np.zeros(3)
            for i in range(1,len(p)-1):n+=np.cross(p[i]-p[0],p[i+1]-p[0])
            n=n/(np.linalg.norm(n)+1e-9);sl=math.degrees(math.acos(min(1,abs(n[1]))));e=cv2.erode(np.pad(m,1),np.ones((3,3),np.uint8),iterations=2)[1:-1,1:-1];e=e if e.sum()>=12 else m
            c=C[y0:y1,x0:x1][e>0];l=lum[y0:y1,x0:x1][e>0];S.append(dict(box=(x0,y0,x1,y1),m=m,sl=sl,c=c,l=l,A=int(m.sum())))
        if not S:continue
        steep=[s for s in S if s['sl']>=8];flat=[s for s in S if s['sl']<8]
        for grp in(steep,flat):
            if not grp:continue
            b_=max(grp,key=lambda s:s['A']*float(np.percentile(s['l'],80))**.5);l,c=b_['l'],b_['c'];hi=np.percentile(l,88);      # the large sunny plane, not the brightest little annex
            k=l>=(.80 if grp is steep else .74)*hi;ref=np.median(c[k],0)*(.90 if grp is steep else .97);rl=float(ref@np.array((.114,.587,.299)))
            for s in grp:
                x0,y0,x1,y1=s['box'];m=s['m']>0;c_=C[y0:y1,x0:x1];l_=lum[y0:y1,x0:x1];r=ref
                # a plane that is brighter or has clearly another hue in the sun keeps its own colour (sheet metal, felt, gravel next to tiles)
                h=np.percentile(s['l'],80);own=np.median(s['c'][s['l']>=.85*h],0)*(.90 if grp is steep else .97);ol=float(own@np.array((.114,.587,.299)));a=own/ol;q=ref/rl;hue=float(np.abs(a-q).max());shade=ol<.80*rl and a[0]>q[0]-.02
                if s['A']>60 and not shade and (hue>.13 or ol>1.18*rl):r=own
                y_=float(r@np.array((.114,.587,.299)))
                if y_<74:                                                  # roof entirely in the shadow of trees or a house: lift it, take the blue out
                    r=r/max(y_,1.)*74;m_=float(r.mean());r=np.array((min(r[0],m_*1.02),r[1],max(r[2],m_*.98)),np.float32)
                s['ref']=r;s['shade']=shade;rl_=float(r@np.array((.114,.587,.299)));t=l_/rl_;cr=c_/np.maximum(l_,1)[...,None];blue=cr[...,0]-(r/rl_)[0]
                sh=np.clip((.78-t)/.16,0,1)*np.clip((blue+.02)/.08,0,1);sh=np.maximum(sh,np.clip((.58-t)/.12,0,1))      # share of shadow
                d=np.clip(t,.80,1.14)**.7;w=(1-sh)[...,None];x=r*(d[...,None]*w+(.97)*(1-w))+(cr*rl_-r)*.30*w*np.clip(d,.8,1.1)[...,None];out[y0:y1,x0:x1][m]=x[m];msk[y0:y1,x0:x1][m]=1
                PL.append((bi,s['A']*R*R,round(s['sl']),tuple(int(v) for v in r),bool(shade)))
    b_=cv2.GaussianBlur(out*msk[...,None],(0,0),1.1)/np.maximum(cv2.GaussianBlur(msk.astype(np.float32),(0,0),1.1),1e-3)[...,None];out=np.where(msk[...,None]>0,b_,C);return out,msk,PL
lin=lambda a:np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4);srgb=lambda a:np.where(a<=.0031308,a*12.92,1.055*np.clip(a,0,None)**(1/2.4)-.055)
def albedo(a,k=.68,s=1.12):
    x=lin(np.clip(a/255.,0,1).astype(np.float32));y=x@np.array((.07,.72,.21),np.float32);t=np.clip((x[...,2]-x[...,0])/np.maximum(x[...,2],1e-3)*2.6-.35,0,1);s=s+.42*t;k=k-.09*t;x=y[...,None]+(x-y[...,None])*s[...,None];return np.clip(srgb(np.clip(x*k[...,None],0,1)),0,1)*255      # red tiles: the hazy aerial photograph takes their colour, the walk videos show it
def write(C):
    """roof.png: 2048 px, the colour of every roof runs on beyond its edge so that overhangs do not pick up the ground"""
    o,m,_=clean(C);r=albedo(o);M=2048;w=cv2.resize(m.astype(np.float32),(M,M),interpolation=cv2.INTER_AREA);rf=cv2.resize(r*m[...,None],(M,M),interpolation=cv2.INTER_AREA)/np.maximum(w,1e-3)[...,None];k=(w>.35).astype(np.uint8)
    d,l=cv2.distanceTransformWithLabels(1-k,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);iy,ix=np.nonzero(k);t=np.zeros((l.max()+1,3),np.float32);t[l[iy,ix]]=rf[iy,ix];g=t[l];b=cv2.GaussianBlur(g,(0,0),1.2);g=np.where((d>2.2)[...,None],b,g);cv2.imwrite(DATA+'roof.png',np.clip(g,0,255).astype(np.uint8));return r,m
if __name__=='__main__':write(crop(np.array(dop())).astype(np.float32)[...,:3]);print('roof.png')
