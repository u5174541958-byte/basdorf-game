# axis of the main road from the dashes of the old map, smooth polyline every metre from south to north; strips of the aerial photo along it
import pickle,numpy as np,cv2,sys
sys.path.insert(0,'/home/claude/rd');from net import *
def l100():
    P=[]
    for w in ways():
        if w.name=='Prenzlauer Straße':P.append(w.P)
    # chain the pieces from south to north
    P=[p if p[0,1]<p[-1,1] or (p[-1,1]>1300 and p[0,0]<p[-1,0]) else p[::-1] for p in P];P.sort(key=lambda p:p[0,1]+max(0,p[0,0]+80)*0 if p[0,1]<1380 else 1380+p[0,0]+200);q=np.concatenate(P);k=np.r_[True,np.hypot(*np.diff(q,axis=0).T)>.05];return resample(q[k],1.)[0]
def refine(A):
    # shift every point to the middle between both edges of the asphalt and to the old dashes
    O=pickle.load(open('oldpaint.pkl','rb'));T=np.concatenate([o[2] for o in O]);c=T.mean(1)[:,[0,2]];e=T[:,1]-T[:,0];f=T[:,2]-T[:,0];ar=np.abs(e[:,0]*f[:,2]-e[:,2]*f[:,0])/2
    from scipy.spatial import cKDTree
    for it in range(3):
        t=tangents(A);n=np.c_[-t[:,1],t[:,0]];K=cKDTree(A);d,i=K.query(c);s=((c-A[i])*n[i]).sum(1);ok=(np.abs(s)<1.3)&(d<3);u=np.arange(len(A));acc=np.zeros(len(A));wt=np.zeros(len(A));np.add.at(acc,i[ok],s[ok]*ar[ok]);np.add.at(wt,i[ok],ar[ok])
        g=cv2.getGaussianKernel(61,14).ravel();a=np.convolve(acc,g,'same');b=np.convolve(wt,g,'same');sh=np.where(b>1e-4,a/np.maximum(b,1e-9),np.nan);v=np.isfinite(sh);sh=np.interp(u,u[v],sh[v]);A=resample(A+n*sh[:,None],1.)[0];k=cv2.getGaussianKernel(9,2).ravel();B=np.c_[np.convolve(np.pad(A[:,0],4,mode='reflect',reflect_type='odd'),k,'valid'),np.convolve(np.pad(A[:,1],4,mode='reflect',reflect_type='odd'),k,'valid')];A=B
    return resample(A,1.)[0]
if __name__=='__main__':
    A=refine(l100());np.save('l100.npy',A);print(A[0],A[-1],len(A))
    RGB=np.load('/home/claude/geo/rgbi.npy',mmap_mode='r');m=(np.abs(A[:,0])<1500)&(A[:,1]>-508)&(A[:,1]<1512);A=A[m];np.save('l100in.npy',A);P,s=resample(A,.2);T=tangents(P);N=np.c_[T[:,1],-T[:,0]]     # right of the way north
    o=np.arange(-9,9.01,.1);X=P[None,:,0]+N[None,:,0]*o[:,None];Z=P[None,:,1]+N[None,:,1]*o[:,None];j=((X+520)*5-.5).astype(np.float32);i=((1520-Z)*5-.5).astype(np.float32);R=[]
    for a in range(0,len(P),1000):
        J,I=j[:,a:a+1000],i[:,a:a+1000];i0,i1,j0,j1=int(I.min())-2,int(I.max())+3,int(J.min())-2,int(J.max())+3;i0=max(0,i0);j0=max(0,j0);q=np.array(RGB[i0:i1,j0:j1,:3])[:,:,::-1];r=cv2.remap(q,J-j0,I-i0,cv2.INTER_CUBIC);r=cv2.resize(r,(r.shape[1]*2,int(r.shape[0]*1.0)));r=np.clip(r.astype(np.float32)*1.35,0,255).astype(np.uint8)
        r=cv2.copyMakeBorder(r,0,0,0,2000-r.shape[1],cv2.BORDER_CONSTANT)
        for t in range(0,200,10):
            if a/5+t<len(A):cv2.line(r,(t*10,0),(t*10,5 if t%50 else 12),(0,255,255),1);cv2.putText(r,str(int(a/5+t)) if t%20==0 else '',(t*10+2,12),0,.34,(0,255,255),1,16)
        R.append(r);R.append(np.zeros((6,2000,3),np.uint8))
    im=np.vstack(R);cv2.imwrite('/tmp/strip.png',im);print(im.shape,len(A));print([(k,A[k].round(1).tolist()) for k in range(0,len(A),200)])
