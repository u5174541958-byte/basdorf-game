"""Land cover 0.3 m, 4096 x 4096 (+-614.4 m): vector streets + ortho classes, gaps under crowns closed along the streets."""
from base import *
import facts
from scipy import ndimage as nd
import xml.etree.ElementTree as ET
sys.path.append(RAW)
E_=614.4;N=4096;R=.3
def P(p):p=np.asarray(p,float);return np.round(np.stack([(p[...,0]+E_)/R-.5,(E_-p[...,1])/R-.5],-1)*16).astype(np.int32)
def poly(m,p,v=255):cv2.fillPoly(m,[P(p)],v,cv2.LINE_8,4)
def line(m,p,w,v=255):cv2.polylines(m,[P(p)],False,v,max(1,int(round(w/R))),cv2.LINE_8,4)
def ribbon(m,p,l,r,v=255):
    """variable ribbon: l, r half widths left and right of travel (scalars or per point)"""
    q,d,t=rs(p,1.);n=np.stack([-d[:,1],d[:,0]],1);l=np.interp(t,np.linspace(0,t[-1],np.size(l)),np.atleast_1d(l));r=np.interp(t,np.linspace(0,t[-1],np.size(r)),np.atleast_1d(r))
    a,b=q+n*l[:,None],q-n*r[:,None]
    for i in range(len(q)-1):poly(m,[a[i],a[i+1],b[i+1],b[i]],v)
    for c,w in((q[0],min(l[0],r[0])),(q[-1],min(l[-1],r[-1]))):cv2.circle(m,tuple(int(v) for v in P(c)),int(round(w/R*16)),v,-1,8,4)
def crop(a,inter=cv2.INTER_AREA):
    """0.2 m array on +-HW -> 0.3 m on +-614.4"""
    x=((np.arange(N)+.5)*R-E_+HW)/.2-.5;X,Y=np.meshgrid(x.astype(np.float32),x.astype(np.float32));b=cv2.blur(a,(2,2)) if inter==cv2.INTER_AREA else a
    return cv2.remap(b,X,Y,cv2.INTER_LINEAR if inter==cv2.INTER_AREA else cv2.INTER_NEAREST,borderMode=cv2.BORDER_REPLICATE)
def tags():
    r=ET.parse(GEO+'osm.xml').getroot();return{w.get('id'):{q.get('k'):q.get('v') for q in w.findall('tag')} for w in r.iter('way')}
import seam
W=json.load(open(DATA+'width.json')) if os.path.exists(DATA+'width.json') else {};TG=tags();_nw,_ns,_nr=seam.ways();W.update(_nw)
HALF={'Prenzlauer Straße':(3.25,3.25),'Dimitroffstraße':(2.9,2.6),'Tannenstraße':(2.9,2.9),'Fontanestraße':(2.7,2.5),'Waldheimstraße':(2.9,2.7),'Weidengasse':(1.8,1.8),'Birkenstraße':(2.9,2.9),'An der Wildbahn':(2.3,2.6),'Mühlenbecker Damm':(2.4,2.9)}
def road_table(walks=True):
    T=[]
    for g,w,k,n,i in roads(('secondary','residential','living_street','service','track')):
        i0=i.rstrip('x');t=TG.get(i0,{});s=t.get('surface','');o=W.get(i0);mat='A'          # x: continuation of a street up to the border
        if s in('cobblestone','sett'):mat='C'
        elif s=='paving_stones':mat='P'
        elif s in('unpaved','dirt','ground','sand','fine_gravel','compacted','gravel'):mat='S'
        elif k=='track':mat='S'
        elif k in('living_street',):mat='P'
        elif k=='service' and not s:mat='?'
        mat=facts.SURFACE.get(n,mat)
        if n in HALF:l,r=HALF[n]
        elif k=='residential' and o:l,r=[float(np.clip(q[1] if q[2]-q[0]<1. else q[0],2.2,3.1)) for q in(o['l'],o['r'])]
        elif k=='living_street':l=r=2.3
        elif k=='track':l=r=1.6
        else:l=r=1.75 if k=='service' else w/2
        if i0 in _nr:l,r,mat=_nr[i0]                                      # the neighbour has this street already
        elif 'width' in t and k!='secondary':
            try:l=r=float(t['width'])/2
            except ValueError:pass
        if n=='Prenzlauer Straße' and HOME:      # measured along the straightened strip of the ortho photo: turning lanes at the junction
            L1=np.load(DATA+'l100.npy');q,_,ta=rs(L1,1.);kk=np.array([int(np.argmin(np.hypot(*(q-p).T))) for p in smooth(g,1)]);e=np.interp(ta[kk],[0,232,262,292,335,352,2000],[3.75,3.75,4.9,5.0,5.0,3.75,3.75]);w_=np.interp(ta[kk],[0,232,262,292,345,365,2000],[3.85,3.85,5.7,5.7,5.3,3.85,3.85]);l,r=(e,w_) if kk[-1]>kk[0] else (w_,e)
        gs=smooth(g,1);kerb=0.;kl=kr=None;wd=facts.width(n,np.asarray(gs)) if HOME else None
        if wd:l,r=wd
        if k in('secondary','residential') and mat in('A','C','P'):
            d=np.gradient(gs,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9;kl=np.array([facts.kerb(n,-v[1],v[0],*p) for v,p in zip(d,gs)]);kr=np.array([facts.kerb(n,v[1],-v[0],*p) for v,p in zip(d,gs)]);kerb=float(max(kl.max(),kr.max()))
        if kl is not None and n in facts.KERB:      # the rule of a street may change along a straight: more points, or the height of the edge is drawn out over 200 m
            s_=np.r_[0,np.cumsum(np.hypot(*np.diff(gs,axis=0).T))];S_=np.unique(np.r_[s_,np.arange(0.,s_[-1],5.)]);S_=S_[np.r_[True,np.diff(S_)>.05]];ip=lambda v:np.interp(S_,s_,v) if np.ndim(v) else v;gs=np.stack([np.interp(S_,s_,gs[:,q]) for q in(0,1)],1);l,r=ip(l),ip(r);d=np.gradient(gs,S_,axis=0);d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9
            kl=np.array([facts.kerb(n,-v[1],v[0],*p) for v,p in zip(d,gs)]);kr=np.array([facts.kerb(n,v[1],-v[0],*p) for v,p in zip(d,gs)]);kerb=float(max(kl.max(),kr.max()))
        T.append(dict(g=gs,l=l,r=r,k=k,n=n,i=i,m=mat,kerb=kerb,kl=kl,kr=kr))
    if walks:T+=sidewalks(T)
    return T
def save_roads(T):
    """half widths and surface of every street where it leaves the zone, for the next one"""
    o={}
    for t in sorted(T,key=lambda t:t['i'][-1]=='x'):
        if not t['i'].startswith(('w','l100')):o[t['i'].rstrip('x')]=[round(float(np.atleast_1d(t['l'])[-1 if np.abs(t['g'][-1]).max()>np.abs(t['g'][0]).max() else 0]),2),round(float(np.atleast_1d(t['r'])[-1 if np.abs(t['g'][-1]).max()>np.abs(t['g'][0]).max() else 0]),2),t['m']]
    json.dump(o,open(DATA+'roads.json','w'))
def side(g,o):
    """line beside a line, o metres to the left of travel"""
    q,d,_=rs(g,1.);return q+np.stack([-d[:,1],d[:,0]],1)*o
def sidewalks(T):
    """pavements that are on the map (sidewalk=...) or were measured: one ribbon along the whole street, trees cannot break it. Distance and width come from the aerial photo"""
    f=DATA+'sidewalk.json';M=json.load(open(f)) if os.path.exists(f) else {};M.update(_ns);o=[]
    for t in T:
        for s in('left','right'):
            m=M.get(t['n']+'|'+t['i'].rstrip('x')+'|'+s)
            if m:g=side(t['g'],m[0] if s=='left' else -m[0]);o.append(dict(g=g,l=m[1]/2,r=m[1]/2,k='path',n='',i='w'+t['i']+s[0],m='P',kerb=0.,kl=None,kr=None,of=t['n']))
    if not HOME:return o
    L1=np.load(DATA+'l100.npy');q,d,s=rs(L1,1.);n=np.stack([-d[:,1],d[:,0]],1);e=1. if n[:,0].mean()>0 else -1.      # e: factor that points east
    for nm,off,w,a,b in(('Ost',lambda v:np.interp(v,[0,297,320,594,640,891,1200],[7.4,7.4,7.5,7.5,8.2,8.2,8.]),2.4,0,1190),('West',lambda v:np.full(len(v),-7.),2.2,0,1190)):
        k=(s>=a)&(s<=b);o.append(dict(g=q[k]+n[k]*(e*off(s[k]))[:,None],l=w/2,r=w/2,k='path',n='',i='l100'+nm,m='P',kerb=0.,kl=None,kr=None,of='Prenzlauer Straße '+nm))
    return o
if __name__=='__main__':
    T=road_table(False);print(collections.Counter((t['k'],t['m']) for t in T));print({t['n'] for t in T if t['m']=='C'},'|',{t['n'] for t in T if t['m']=='S'},'|',{t['n'] for t in T if t['m']=='P'})
    from ground import lod2,osm_only
    D=np.array(dop());h=crop(np.array(hgt()));C=crop(D).astype(np.float32);bl=np.zeros((N,N),np.uint8);ok=C.sum(2)>20;G_={i for i,_ in poi['gone']}
    for b in lod2():
        for q in b['G']:poly(bl,q[:,[0,2]])
    X_=osm_only();json.dump(X_,open(DATA+'osm_only.json','w'));print('osm only',len(X_));[poly(bl,[(a,-c) for a,c in e['p']]) for e in X_]
    ext=np.zeros((N,N),np.uint8)
    for e in poi['extra']:
        if not e.get('bad'):poly(ext,[(a,-b) for a,b in e['p']])
    B=cv2.dilate(bl|ext,np.ones((3,3),np.uint8))>0
    G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
    v=G((C[...,3]-C[...,2])/(C[...,3]+C[...,2]+1),1.1);br=G(C[...,:3].mean(2),1.1);sat=G(C[...,2]-C[...,0],1.4);rg=G(C[...,2]-C[...,1],1.4)
    low=(h<.5)&~B&ok;sh=br<62
    cl=np.zeros((N,N),np.uint8);a=low&~sh
    cl[a&(v>.165)]=1;cl[a&(v<=.165)&(v>.08)]=2;cl[a&(v<=.08)&(sat>26)]=3;cl[a&(v<=.08)&(sat<=26)]=4
    s=low&sh&(br>18);cl[s&(v>.14)]=1;cl[s&(v<=.02)]=4          # shadow: only the clear cases
    red=(cv2.resize((np.load(RAW+'real.npz' if HOME else GEO+'real.npz')['red']*255).astype(np.uint8),(N,N),interpolation=1)>127)&(rg>20);cl[red&(cl>2)]=5
    # ---- pavements of the streets that have one on the map: where are they in the photo
    pv0=((cl==4)|(cl==3)|(cl==5)).astype(np.float32);sn=(cl>0);acc={};OFF=np.arange(.3,6.6,.3)
    for t in T:
        g=TG.get(t['i'],{});b=g.get('sidewalk:both') or '';sw={x for x in('left','right') if g.get('sidewalk') in('both',x) or g.get('sidewalk:'+x)=='yes'}
        if t['n']=='Prenzlauer Straße' and HOME or not sw or t['i'][-1]=='x':continue
        q,d,_=rs(t['g'],.6);n=np.stack([-d[:,1],d[:,0]],1)
        for x in sw:
            sg=1 if x=='left' else -1;w0=float(np.mean(t['l' if sg>0 else 'r']));p_=q[:,None]+sg*n[:,None]*(w0+OFF)[None,:,None];j=np.clip(((p_[...,0]+E_)/R).astype(int),0,N-1);i=np.clip(((E_-p_[...,1])/R).astype(int),0,N-1);k_=(t['n'],'E' if sg*n[:,0].mean()>.3 else 'W' if sg*n[:,0].mean()<-.3 else 'N' if sg*n[:,1].mean()>0 else 'S')
            a=acc.setdefault(k_,[np.zeros(len(OFF)),np.zeros(len(OFF)),[]]);a[0]+=(pv0[i,j]*sn[i,j]).sum(0);a[1]+=sn[i,j].sum(0);a[2].append((t['i'],x,w0))
    SW={}
    for (nm,sd),(a,b,L) in acc.items():
        f=a/np.maximum(b,1);best=max(((f[i:i+w].mean()-.25*abs(w*.3-1.8),i,w) for w in(5,6,7,8) for i in range(len(OFF)-w+1)),key=lambda v:v[0]);f0=float(f[best[1]:best[1]+best[2]].mean());c=float(OFF[best[1]]+(best[2]-1)*.15);w=best[2]*.3
        if f0<.35:c,w=1.1,1.5                                              # hidden by crowns or cars: directly beside the street
        print('pavement',nm,sd,'share seen %.2f centre %.1f width %.1f'%(f0,c,w))
        for i_,x,w0 in L:SW[nm+'|'+i_+'|'+x]=[round(w0+c,2),round(w,2),round(f0,2)]
    json.dump(SW,open(DATA+'sidewalk.json','w'),ensure_ascii=False);T=road_table();save_roads(T)
    # ---- streets
    road=np.zeros((N,N),np.uint8);mat=np.zeros((N,N),np.uint8);kerb=np.zeros((N,N),np.float32)
    order=sorted(T,key=lambda t:({'secondary':3,'residential':2,'living_street':1}.get(t['k'],0)))
    for t in order:
        if t['k']=='service' and t['m']=='?':continue
        ribbon(mat,t['g'],t['l'],t['r'],{'A':1,'C':2,'P':3,'S':4}[t['m']])
        if t['kerb']>0:
            m=np.zeros((N,N),np.uint8);ribbon(m,t['g'],t['l'],t['r']);road|=m;kerb[m>0]=t['kerb']
    # ---- continue pavements under crowns: along every street, per side and offset
    fill=np.zeros((N,N),np.float32);wt=np.zeros((N,N),np.float32);off=np.arange(0,9,.3)
    for t in order:
        if t['k'] not in('secondary','residential') or t['m']=='S':continue
        q,d,_=rs(t['g'],.6);n=np.stack([-d[:,1],d[:,0]],1)
        for sg,w0 in((1,float(np.mean(t['l']))),(-1,float(np.mean(t['r'])))):
            X=q[:,0,None]+sg*n[:,0,None]*(w0+.15+off);Z=q[:,1,None]+sg*n[:,1,None]*(w0+.15+off);j=np.clip(((X+E_)/R).astype(int),0,N-1);i=np.clip(((E_-Z)/R).astype(int),0,N-1)
            k=cl[i,j];va=(k>0)&(mat[i,j]==0);pv=((k==4)|(k==3))&va
            f=lambda a:nd.uniform_filter1d(a.astype(np.float32),41,axis=0,mode='nearest');p=(f(pv)+.02)/(f(va)+.08);u=k==0
            fill[i[u],j[u]]+=p[u];wt[i[u],j[u]]+=1
    p=np.where(wt>0,fill/np.maximum(wt,1),0)
    k=(cl==0)&(wt>0);cl[k&(p>.5)]=4;cl[k&(p<=.5)]=1
    np.savez_compressed(DATA+'cls0.npz',cl=cl,mat=mat,road=road,kerb=(kerb*1000).astype(np.uint8),h=(np.clip(h,0,60)*4).astype(np.uint8),B=B)
    pal=np.array([(40,40,40),(60,160,60),(110,190,190),(140,220,250),(190,190,190),(60,60,220)],np.uint8);o=pal[cl];o[mat>0]=np.array([(0,0,0),(110,90,90),(200,120,90),(170,140,200),(120,190,220)],np.uint8)[mat[mat>0]]
    cv2.imwrite('/tmp/cl.png',o);print('done',np.bincount(cl.ravel()))
