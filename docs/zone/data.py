"""Step 1 of a new zone: open data for one zone of 1228.8 x 1228.8 m plus an apron of 25.6 m.   python3 data.py <east> <north>   (0 0 is the first zone, 0 -1 the one south of it)
Sources: GeoBasis-DE/LGB (dl-de/by-2-0): DGM1 terrain, bDOM surface, TrueDOP20 aerial photo, LoD2 houses, ALKIS parcels and land use; OpenStreetMap (ODbL 1.0); KartaView (CC BY-SA 4.0, only to look at).
Result in geo/zones/<east>_<north>/: M.npy g.npy s.npy h.npy d.npy lod2.json alkis.json osm.xml karta.json, all in metres from the middle of the zone, rows from north to south."""
import sys,os,json,math,time,glob,zipfile,urllib.request,urllib.error,numpy as np,cv2,xml.etree.ElementTree as ET
sys.path.insert(0,'/home/claude/geo');from geo import utm
RAW='/home/claude/geo/';Z=1228.8;HALF=640.;UA={'User-Agent':'BasdorfGame/0.10 (open data map project)'}
def frame(a,b):
    """rows: change of (E,N) per metre east, per metre south, (E,N) of the middle"""
    M=np.load(RAW+'M.npy').copy();M[2]=M[2]+M[0]*a*Z-M[1]*b*Z;return M
def tiles(M,h=HALF):
    c=np.array([M[0]*x+M[1]*z+M[2] for x in(-h,h) for z in(-h,h)]);e=c[:,0]/1000;n=c[:,1]/1000
    return [f'33{i}-{j}' for i in range(int(e.min()),int(e.max())+1) for j in range(int(n.min()),int(n.max())+1)]
def fetch(url,to,tries=4):
    if os.path.exists(to) and os.path.getsize(to)>0:return True
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url,headers=UA),timeout=120) as r,open(to+'.part','wb') as f:
                while True:
                    q=r.read(1<<20)
                    if not q:break
                    f.write(q)
            os.replace(to+'.part',to);return True
        except urllib.error.HTTPError as e:
            if e.code==404:print('  not there',url);return False
            err=e
        except Exception as e:err=e
        time.sleep(3*(k+1))
    raise SystemExit(f'cannot load {url}: {err}')
KIND=dict(dgm='dgm/tif/dgm',bdom='bdom/tif/bdom',dop='dop/rgbi_tif/dop',lod2='3d_gebaeude/lod2_gml/lod2')
def raw(T):
    for t in T:
        for k,p in KIND.items():
            os.makedirs(RAW+k,exist_ok=True);z=f'{RAW}{k}_{t}.zip'
            if glob.glob(f'{RAW}{k}/{k}_{t}*.tif') or k=='lod2' and glob.glob(f'{RAW}lod2/*{t}*.*ml'):continue
            if fetch(f'https://data.geobasis-bb.de/geobasis/daten/{p}_{t}.zip',z):zipfile.ZipFile(z).extractall(RAW+k);print('  got',k,t,round(os.path.getsize(z)/1e6,1),'MB',flush=True)
def raster(kind,T,M,res,interp,nd=1,half=HALF):
    """official grid -> rows from north to south in the frame of the zone"""
    n=int(round(2*half/res));v=(np.arange(n)+.5)*res-half;x,z=np.meshgrid(v,v);E=M[0,0]*x+M[1,0]*z+M[2,0];N=M[0,1]*x+M[1,1]*z+M[2,1];del x,z;o=np.zeros((n,n)+((nd,) if nd>1 else ()),np.float32 if nd==1 else np.uint8);full=np.zeros((n,n),bool)
    for t in T:
        for f in glob.glob(f'{RAW}{kind}/{kind}_{t}*.tif'):
            w=[float(q) for q in open(f[:-3]+'tfw').read().split()];sc=w[0];e0,n0=w[4]-sc/2,w[5]+sc/2;a=cv2.imread(f,cv2.IMREAD_UNCHANGED);k=(E>=e0)&(E<e0+a.shape[1]*sc)&(N<=n0)&(N>n0-a.shape[0]*sc)
            if not k.any():continue
            i=np.flatnonzero(k.any(1));j=np.flatnonzero(k.any(0));s=np.s_[i[0]:i[-1]+1,j[0]:j[-1]+1];u=((E[s]-e0)/sc-.5).astype(np.float32);q=((n0-N[s])/sc-.5).astype(np.float32)
            r=cv2.remap(a if a.dtype!=np.float64 else a.astype(np.float32),u,q,interp,borderMode=cv2.BORDER_REPLICATE);r=r[...,:nd] if nd>1 else r;o[s][k[s]]=r[k[s]];full|=k
    print('  raster',kind,o.shape,'covered %.4f'%full.mean(),flush=True);return o
def houses(T,M):
    Mi=np.linalg.inv(np.r_[M.T,[[0,0,1]]]);tag=lambda e:e.tag.split('}')[1];out=[];seen=set()
    for f in sorted(q for t in T for q in glob.glob(f'{RAW}lod2/*{t}*.gml')+glob.glob(f'{RAW}lod2/*{t}*.xml')):
        try:r=ET.parse(f).getroot()
        except ET.ParseError:continue
        for b in r.iter():
            if tag(b)!='Building':continue
            i=b.get('{http://www.opengis.net/gml}id');fn=mh='';sf=[]
            if i in seen:continue
            for e in b.iter():
                q=tag(e)
                if q=='function' and not fn:fn=e.text
                elif q=='measuredHeight' and not mh:mh=e.text
                elif q in('RoofSurface','WallSurface','GroundSurface'):
                    for p in e.iter():
                        if tag(p)=='Polygon':
                            ps=[x for x in p.iter() if tag(x) in('posList','pos')];v=np.array(' '.join(x.text for x in ps[:1] if tag(x)=='posList').split() or ' '.join(x.text for x in ps).split(),float).reshape(-1,3);g=(Mi@np.c_[v[:,:2],np.ones(len(v))].T).T;sf.append((q[0],np.c_[g[:,0],g[:,1],v[:,2]].round(3).tolist()))
            if not sf:continue
            c=np.concatenate([np.array(p)[:,:2] for k,p in sf])
            if np.abs((c.min(0)+c.max(0))/2).max()<HALF+30:seen.add(i);out.append(dict(id=i,fn=fn or '',h=float(mh or 0),s=sf))
    print('  LoD2 houses',len(out));return out
def cadastre(G,M):
    """parcels with address and land use, simplified ALKIS"""
    c=np.array([M[0]*x+M[1]*z+M[2] for x in(-HALF,HALF) for z in(-HALF,HALF)]);e0,n0=c.min(0);e1,n1=c.max(0);tg=lambda e:e.tag.split('}')[1];Mi=np.linalg.inv(np.r_[M.T,[[0,0,1]]]);o={}
    for k in('Flurstueck','Nutzung'):
        fetch(f'https://isk.geobasis-bb.de/ows/alkis_vereinf_wfs?service=WFS&version=2.0.0&request=GetFeature&typeNames=ave:{k}&bbox={e0:.0f},{n0:.0f},{e1:.0f},{n1:.0f},urn:ogc:def:crs:EPSG::25833',G+k+'.xml');r=ET.parse(G+k+'.xml').getroot();assert r.get('numberMatched')==r.get('numberReturned'),'the service cut the list'
        L=[]
        for m in r.iter():
            if tg(m)!=k:continue
            at={tg(e):e.text for e in m if e.text and e.text.strip()};R=[]
            for p in m.iter():
                if tg(p) in('exterior','interior'):v=np.array(' '.join(x.text for x in p.iter() if tg(x) in('posList','pos')).split(),float).reshape(-1,2);R.append([tg(p)[0],(Mi@np.c_[v,np.ones(len(v))].T)[:2].T.round(2).tolist()])
            L.append((at,R))
        o[k]=L
    print('  parcels',len(o['Flurstueck']),'land use',len(o['Nutzung']));json.dump(dict(F=[[a.get('flstkennz'),r] for a,r in o['Flurstueck']],N=[[a.get('nutzart'),a.get('bez'),r] for a,r in o['Nutzung']]),open(G+'alkis.json','w'),ensure_ascii=False)
def geo_of(M,x,z):
    """map frame (z south) -> latitude, longitude"""
    E,N=M[0]*x+M[1]*z+M[2];a=6378137.;f=1/298.257222101;k0=.9996;n=f/(2-f);A=a/(1+n)*(1+n*n/4+n**4/64);xi,et=N/(k0*A),(E-500000)/(k0*A);b=[n/2-2*n*n/3+37*n**3/96,n*n/48+n**3/15,17*n**3/480];d=[2*n-2*n*n/3-2*n**3,7*n*n/3-8*n**3/5,56*n**3/15]
    X=xi-sum(b[j]*math.sin(2*(j+1)*xi)*math.cosh(2*(j+1)*et) for j in range(3));H=et-sum(b[j]*math.cos(2*(j+1)*xi)*math.sinh(2*(j+1)*et) for j in range(3));c=math.asin(math.sin(X)/math.cosh(H));return math.degrees(c+sum(d[j]*math.sin(2*(j+1)*c) for j in range(3))),15+math.degrees(math.atan2(math.sinh(H),math.cos(X)))
WIDTH=dict(rail=3.2,residential=5.5,unclassified=5.5,tertiary=6.,secondary=7.,primary=7.,living_street=4.,service=3.7,track=3.,footway=1.7,path=1.7,steps=1.7,cycleway=2.,pedestrian=3.)
def streets(G,M):
    """ways of OpenStreetMap as the generator wants them; whole ways, not cut at the border, so that both zones get the same line"""
    from geo import osm
    c=[geo_of(M,x,z) for x in(-HALF,HALF) for z in(-HALF,HALF)];la=[q[0] for q in c];lo=[q[1] for q in c];fetch(f'https://api.openstreetmap.org/api/0.6/map?bbox={min(lo):.6f},{min(la):.6f},{max(lo):.6f},{max(la):.6f}',G+'osm.xml')
    nd,nt,W,R=osm(G+'osm.xml');Mi=np.linalg.inv(np.r_[M.T,[[0,0,1]]]);q=lambda p:(Mi@[*p,1])[:2].round(2).tolist();L=[]
    for i,(n,t) in W.items():
        k=t.get('highway') or (t.get('railway') if t.get('railway')=='rail' else None);p=[q(nd[r]) for r in n if r in nd]
        if k not in WIDTH or len(p)<2 or t.get('area')=='yes' or t.get('tunnel') in('yes','building_passage') or not (np.abs(np.array(p))<HALF+5).all(1).any():continue
        L.append([p,WIDTH[k],{'unclassified':'residential','tertiary':'residential','primary':'secondary','cycleway':'path','pedestrian':'footway'}.get(k,k),t.get('name',''),i])
    lamp=[q(nd[i]) for i,t in nt.items() if t.get('highway')=='street_lamp'];B=[[ [q(nd[r]) for r in n if r in nd],t['building'],t.get('building:levels',''),i] for i,(n,t) in W.items() if 'building' in t and len(n)>3]
    json.dump(dict(R=L,L=lamp,B=B,D=[],P=[],T=[]),open(G+'city.json','w'),ensure_ascii=False);print('  ways',len(L),'lamps',len(lamp),'OSM buildings',len(B))
    return [dict(id='n'+i,p=q(nd[i]),t=t) for i,t in nt.items() if t],[dict(id='w'+i,p=[q(nd[k]) for k in n if k in nd],t=t) for i,(n,t) in W.items() if t],L,B
def plants_and_sheds(G,h,D,L,B,R):
    """trees, hedges and small structures that the surface model and the aerial photo show"""
    from scipy import ndimage as nd
    N=h.shape[0];w=lambda i:i/5-HALF+.1;P=lambda p:np.round((np.asarray(p,float)+HALF)*5*16).astype(np.int32).reshape(-1,1,2);F=D.astype(np.float32);v=(F[...,3]-F[...,2])/(F[...,3]+F[...,2]+1);bl=np.zeros((N,N),np.uint8)
    for b in L:
        for k,p in b['s']:
            if k=='G':cv2.fillPoly(bl,[P(np.array(p)[:,:2])],255,8,4)
    for q in B:cv2.fillPoly(bl,[P(q[0])],255,8,4)
    dil=lambda a:cv2.dilate(a,np.ones((5,5),np.uint8))>0;Bd=dil(bl);veg=cv2.GaussianBlur(v,(0,0),2.5);can=(h>2.3)&~Bd&((veg>.10)|(h>14));can=cv2.morphologyEx(can.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8))>0;hs=cv2.GaussianBlur(np.clip(h,0,35)*can,(0,0),4.)
    k=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1));pk=can&(hs>1.6)&np.where(hs<6,hs>=cv2.dilate(hs,k(6)),np.where(hs<12,hs>=cv2.dilate(hs,k(9)),hs>=cv2.dilate(hs,k(12))));lab,nl=nd.label(pk,np.ones((3,3)));mk=lab.astype(np.int32)+1;mk[(lab==0)&can]=0;mk[~can]=1;im=np.clip(255-hs*8,0,255).astype(np.uint8);cv2.watershed(cv2.merge([im]*3),mk)
    ids=np.arange(2,nl+2);ar=nd.sum_labels(np.ones_like(hs),mk,ids)*.04;top=nd.maximum(h*can,mk,ids);cen=nd.center_of_mass(pk,lab,ids-1);re=nd.mean(F[...,2],mk,ids);ge=nd.mean(F[...,1],mk,ids);vv=nd.mean(v,mk,ids)
    # roads and rails as masks
    rl,cw=np.zeros((N,N),np.uint8),np.zeros((N,N),np.uint8);[cv2.polylines(rl if kd=='rail' else cw,[P(g)],False,255,max(1,int(wd*5)),8,4) for g,wd,kd,*_ in R];rd=cv2.distanceTransform(255-rl,cv2.DIST_L2,5)/5
    # structures that are missing in the official model: straight edges, level tops
    q=(h>2.)&(cv2.GaussianBlur(v,(0,0),1.6)<.07)&~Bd;h1=cv2.GaussianBlur(h,(0,0),1.2);q&=np.sqrt(np.maximum(0,cv2.GaussianBlur((h-h1)**2,(0,0),2.5)))<.55;q=nd.binary_fill_holes(cv2.morphologyEx(q.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8))).astype(np.uint8);n_,lb,s,ce=cv2.connectedComponentsWithStats(q);X=[];ext=np.zeros((N,N),np.uint8)
    for i in range(1,n_):
        a=s[i,4]*.04
        if a<7:continue
        x0,y0,ww,hh=s[i,:4];m=(lb[y0:y0+hh,x0:x0+ww]==i).astype(np.uint8);qh=h[y0:y0+hh,x0:x0+ww][m>0];ct=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=cv2.contourArea);r=cv2.minAreaRect(ct);fill=s[i,4]/max(1,r[1][0]*r[1][1]);el=max(r[1])/max(1,min(r[1]))
        if fill<.62 or a<14 and fill<.74:continue
        ang=r[2] if r[1][0]>=r[1][1] else r[2]+90;l_,b_=max(r[1])/5+.2,min(r[1])/5+.2;yy,xx=np.nonzero(m);t=((xx-r[0][0])*-math.sin(math.radians(ang))+(yy-r[0][1])*math.cos(math.radians(ang)))/5;mid=float(np.median(qh[np.abs(t)<b_*.12])) if (np.abs(t)<b_*.12).any() else float(np.median(qh));ed=float(np.median(qh[np.abs(t)>b_*.38])) if (np.abs(t)>b_*.38).any() else mid
        poly=cv2.approxPolyDP(ct,3.2,True).reshape(-1,2)+(x0,y0) if fill<.86 and a>60 else cv2.boxPoints(((r[0][0]+x0,r[0][1]+y0),(r[1][0]+1,r[1][1]+1),r[2]))
        X.append(dict(p=np.round(w(np.asarray(poly,float)),2).tolist(),c=[round(w(r[0][0]+x0),2),round(w(r[0][1]+y0),2)],L=round(l_,2),W=round(b_,2),a=round(ang,2),h=round(float(np.percentile(qh,60)),2),ridge=round(mid,2),eave=round(ed,2),area=round(a,1),fill=round(float(fill),2),rect=bool(fill>=.86 or a<=60),col=[int(z) for z in np.median(D[y0:y0+hh,x0:x0+ww,:3][m>0],0)[::-1]],train=bool(rd[int(ce[i][1]),int(ce[i][0])]<3.2 and el>3 and np.median(qh)>2.4)));cv2.drawContours(ext,[np.asarray(poly).astype(np.int32)],-1,255,-1)
    be=dil(bl|ext);T=[]
    for a,H,(i,j),r_,g_,vd in zip(ar,top,cen,re,ge,vv):
        if a<1.2 or H<2.3 or i!=i:continue
        ii,jj=min(N-1,int(i)),min(N-1,int(j));r=min(float(np.sqrt(a/np.pi)),8);H=min(float(H),32)
        if ext[ii,jj] or cw[ii,jj] and H<6 or rd[ii,jj]<1.6 or vd<.12 and H<14:continue
        q_=r/H;br=g_-r_>=11.5 and g_>84;kd=3 if br else 0 if H>13.5 else 2 if q_<.24 and H>5 else 3 if H<7.5 or q_>.36 else 0;kd=1 if br and q_<.17 and H>9 else kd;T.append((w(j),w(i),H,r,kd,g_/110))
    can=cv2.dilate(((h>2.7)&~be).astype(np.uint8),np.ones((5,5),np.uint8))>0;lo=(h>.62)&(h<2.7)&(cv2.GaussianBlur(v,(0,0),1.5)>.17)&~be&~can&(cw==0)&(rd>2);lo=cv2.morphologyEx(lo.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3),np.uint8));Hd=[]
    for a in range(0,N-15,15):
        for b in range(0,N-15,15):
            m=lo[a:a+15,b:b+15];n=int(m.sum())
            if n<16:continue
            y,x=np.nonzero(m);c=np.cov(np.stack([x,y]))+np.eye(2)*.08;e,V=np.linalg.eigh(c);Hd.append((w(b+x.mean()),w(a+y.mean()),math.atan2(V[1,1],V[0,1]),3.46*math.sqrt(e[1])/5,3.46*math.sqrt(e[0])/5,float(np.percentile(h[a:a+15,b:b+15][m>0],70)),n*.04))
    print('  trees',len(T),'low hedges and shrubs',len(Hd),'structures',len(X),'of them trains',sum(x['train'] for x in X));np.savez_compressed(G+'real.npz',T=np.array(T,np.float32),H=np.array(Hd,np.float32),red=np.zeros((1200,1200),np.uint8));return X
def main(a,b,M,T):
    G=f'{RAW}zones/{a}_{b}/';os.makedirs(G,exist_ok=True);np.save(G+'M.npy',M);t0=time.time()
    g=raster('dgm',T,M,.5,cv2.INTER_LINEAR);np.save(G+'g.npy',g);s=raster('bdom',T,M,.2,cv2.INTER_LINEAR);np.save(G+'s.npy',s);D=raster('dop',T,M,.2,cv2.INTER_LINEAR,4);np.save(G+'d.npy',D)
    h=(s-cv2.resize(g,s.shape[::-1],interpolation=cv2.INTER_LINEAR)).astype(np.float32);np.save(G+'h.npy',h);del s;L=houses(T,M);json.dump(L,open(G+'lod2.json','w'));cadastre(G,M);poi,way,R,B=streets(G,M);X=plants_and_sheds(G,h,D,L,B,R)
    json.dump(dict(poi=poi,way=way,extra=X,gone=[]),open(G+'poi.json','w'),ensure_ascii=False);cv2.imwrite(G+'dop.jpg',D[::4,::4,:3],[1,88]);print('zone data ready after %.0f s'%(time.time()-t0))
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2]);M=frame(a,b);T=tiles(M);print('zone',a,b,'middle E %.1f N %.1f'%tuple(M[2]),'tiles',T);raw(T)
    main(a,b,M,T)
