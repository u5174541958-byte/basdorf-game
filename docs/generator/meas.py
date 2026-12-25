"""lateral colour profiles of every street in the ortho photo -> carriageway edges and pavements"""
from base import *
D=np.array(dop());H=np.array(hgt());off=np.arange(-9,9.01,.15)
F=cv2.GaussianBlur(D,(0,0),.8)
def prof(g,s0=None,s1=None):
    q,d,t=rs(g,.5);n=np.stack([-d[:,1],d[:,0]],1)     # left of travel
    if s0 is not None:k=(t>=s0)&(t<=s1);q,n=q[k],n[k]
    X=q[:,0,None]+n[:,0,None]*off;Z=q[:,1,None]+n[:,1,None]*off
    c=samp(F,X,Z,.2).astype(np.float32);h=samp(H,X,Z,.2);br=c[...,:3].mean(-1);nd=(c[...,3]-c[...,2])/(c[...,3]+c[...,2]+1);rb=c[...,2]-c[...,0];ok=(h<.45)&(br>70)
    return q,br,nd,rb,ok
if __name__=='__main__':
    out={}
    for g,w,k,n,i in roads(('secondary','residential','living_street','service','track')):
        g=smooth(g);q,br,nd,rb,ok=prof(g)
        if (np.abs(q)<520).all(1).sum()<16:continue
        m=(np.abs(q)<540).all(1);L=len(q)*.5;W=[]
        for a in range(0,len(q),20):
            s=slice(max(0,a-30),a+30);o=ok[s]&m[s,None];cnt=o.sum(0)
            if m[s].sum()<16:continue
            f=lambda v:np.array([np.median(v[s][:,j][o[:,j]]) if cnt[j]>5 else np.nan for j in range(len(off))])
            B,N,R=f(br),f(nd),f(rb);c=len(off)//2;e=[]
            for sgn in(1,-1):
                j=c;ref=None;last=None
                while 0<=j<len(off):
                    if not np.isnan(B[j]):
                        if ref is None:ref=[B[j],R[j],N[j]]
                        if N[j]>ref[2]+.085 or abs(B[j]-ref[0])>26 or abs(R[j]-ref[1])>15:break
                        r=.12;ref=[ref[0]*(1-r)+B[j]*r,ref[1]*(1-r)+R[j]*r,ref[2]*(1-r)+N[j]*r];last=j
                    j+=sgn
                e.append(abs(off[last]) if last is not None else np.nan)
            W.append(e)
        W=np.array(W);out[i]=dict(name=n,kind=k,w=w,L=round(L),l=[round(float(v),2) for v in np.nanpercentile(W[:,0],[25,50,75])],r=[round(float(v),2) for v in np.nanpercentile(W[:,1],[25,50,75])])
    json.dump(out,open(DATA+'width.json','w'),ensure_ascii=False)
    for i,o in sorted(out.items(),key=lambda q:(q[1]['kind'],q[1]['name'])):print(i,o['kind'][:6],o['name'][:22],o['w'],'L',o['L'],'left',o['l'],'right',o['r'])
