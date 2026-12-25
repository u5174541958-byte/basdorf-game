"""The pedestrian: smooth jointed parts, each around its own joint. Clothing is plain, no brand."""
from pack import *
def loft(W,R,col,mat=MATT,k=16,cap=True):
    """R: rings (centre x,y,z, half width, half depth[, exponent]); closed smooth tube along the rings"""
    A=np.arange(k)*math.tau/k;V=[]
    for q in R:
        x,y,z,a,b=q[:5];e=q[5] if len(q)>5 else 2.;c,s=np.cos(A),np.sin(A);V.append(np.stack([x+a*np.sign(c)*np.abs(c)**(2/e),np.full(k,y),z+b*np.sign(s)*np.abs(s)**(2/e)],1))
    V=np.array(V);n=len(R);N=np.zeros_like(V)
    for i in range(n):
        for j in range(k):
            t=V[i][(j+1)%k]-V[i][j-1];u=V[min(i+1,n-1)][j]-V[max(i-1,0)][j];q=np.cross(u,t);o=V[i][j]-np.array(R[i][:3]);q=q if q@o>=-1e-9 else -q;N[i][j]=nrm(q)
    f=col if callable(col) else (lambda i,j:col)
    for i in range(n-1):
        for j in range(k):
            l=(j+1)%k;P=[V[i][j],V[i][l],V[i+1][l],V[i+1][j]];q=np.array([N[i][j],N[i][l],N[i+1][l],N[i+1][j]]);m=q.mean(0);o=outward(P,m);z=[0,1,2,3] if np.allclose(o[0],P[0]) else [3,2,1,0];W.poly([P[a] for a in z],[(0,0)]*4,f(i,j),mat,0,q[z])
    if cap:
        for i,s in((0,-1),(n-1,1)):W.poly(outward(list(V[i]),Y*s),[(0,0)]*k,f(min(i,n-2),0),mat,0,Y*s)
def ball(W,c,r,col,mat=MATT,k=14,m=9,cut=(-90,90)):
    R=[(c[0],c[1]+r[1]*math.sin(t),c[2],r[0]*max(.02,math.cos(t)),r[2]*max(.02,math.cos(t))) for t in np.radians(np.linspace(*cut,m))];loft(W,R,col,mat,k)
JK,JK2,TS,JE,SK,HR,SH,SO=(47,62,72),(38,50,59),(214,212,204),(48,58,80),(206,164,138),(66,48,36),(222,222,218),(120,116,110)
def models(W):
    def part(n,f):X=World();X.begin(n,'person');f(X);W.models[n]=dict(lod=[np.concatenate(X.o.tri[0])],dist=[400])
    def body(X):       # origin: hip centre, 0.93 m above the ground
        loft(X,[(0,-.10,0,.150,.105,2.3),(0,-.03,0,.172,.122,2.4),(0,.05,0,.166,.118,2.4),(0,.10,0,.158,.112,2.4)],JE)
        loft(X,[(0,-.055,0,.181,.131,2.4),(0,-.045,0,.187,.137,2.4),(0,.05,.002,.180,.132,2.4),(0,.16,.006,.170,.124,2.4),(0,.27,.008,.184,.130,2.5),(0,.38,.006,.203,.132,2.6),(0,.46,0,.205,.120,2.6),(0,.515,-.004,.168,.098,2.4),(0,.55,-.006,.105,.078,2.2),(0,.575,-.004,.070,.070,2.),(0,.605,.002,.067,.068,2.)],lambda i,j:JK2 if i in(0,9) else JK)
        X.box((0,.24,.1345),0,(.012,.50,.006),(150,154,156),SEMI)                                # zip
        for s in(1,-1):X.box((s*.095,.08,.129),0,(.09,.010,.008),(26,34,40),MATT)
        loft(X,[(0,.54,.0,.056,.058),(0,.66,.012,.052,.056)],SK)                                 # neck
        loft(X,[(0,.615,.030,.020,.030),(0,.635,.028,.046,.056),(0,.665,.020,.062,.074),(0,.71,.012,.073,.088),(0,.76,.006,.077,.095),(0,.80,.0,.075,.094),(0,.835,-.004,.064,.080),(0,.857,-.006,.040,.050),(0,.866,-.006,.010,.012)],SK,k=18)
        loft(X,[(0,.672,-.052,.052,.040),(0,.70,-.040,.070,.062),(0,.745,-.024,.081,.080),(0,.785,-.012,.083,.092),(0,.822,-.006,.078,.094),(0,.855,-.006,.060,.075),(0,.876,-.006,.034,.044),(0,.884,-.006,.008,.010)],HR,k=18)
        loft(X,[(0,.725,.094,.013,.012),(0,.745,.100,.010,.012),(0,.768,.094,.007,.008)],SK,k=8)  # nose
        for s in(1,-1):
            loft(X,[(s*.079,.725,.0,.006,.012),(s*.083,.748,-.002,.009,.019),(s*.082,.772,-.004,.007,.014)],SK,k=8)
            X.box((s*.030,.773,.0945),0,(.022,.009,.006),(44,34,30),MATT);X.box((s*.030,.791,.0945),0,(.030,.005,.006),HR,MATT)
        X.box((0,.700,.0985),0,(.038,.007,.005),(158,98,88),MATT)
    def ua(X):loft(X,[(0,.035,0,.030,.034),(0,.015,0,.054,.056),(0,-.03,0,.057,.058),(0,-.14,0,.050,.052),(0,-.26,0,.044,.046),(0,-.29,0,.042,.044),(0,-.315,0,.028,.030)],JK)
    def fa(X):
        loft(X,[(0,.025,0,.028,.030),(0,0,0,.043,.045),(0,-.10,.0,.041,.042),(0,-.215,0,.035,.037),(0,-.232,0,.037,.039)],lambda i,j:JK2 if i==3 else JK)
        loft(X,[(0,-.225,0,.024,.029),(0,-.26,.0,.022,.036),(0,-.31,.004,.021,.042),(0,-.355,.006,.018,.036),(0,-.395,.008,.013,.026),(0,-.41,.008,.006,.012)],SK,k=12);loft(X,[(0,-.262,.034,.011,.012),(0,-.30,.050,.011,.013),(0,-.335,.054,.008,.010)],SK,k=8)
    def th(X):loft(X,[(0,.06,0,.060,.070),(0,.02,0,.086,.096),(0,-.06,0,.088,.098),(0,-.20,0,.077,.084),(0,-.36,0,.064,.068),(0,-.43,0,.060,.064),(0,-.465,0,.040,.044)],JE)
    def sh(X):
        loft(X,[(0,.035,0,.040,.044),(0,0,0,.060,.064),(0,-.10,-.006,.059,.066),(0,-.24,-.006,.053,.058),(0,-.36,0,.050,.054),(0,-.375,0,.052,.057)],JE);loft(X,[(0,-.35,0,.036,.038),(0,-.41,0,.036,.040)],(230,230,228))
        for y0,y1,c,g in((-.470,-.447,(236,236,232),0),(-.447,-.385,SH,1)):   # shoe: sole and upper, toe towards +z
            z=np.linspace(-.075,.195,9);w=[.030,.039,.041,.040,.043,.048,.049,.043,.022];V=[]
            for a,b in zip(z,w):h=y1 if not g else y1-(0 if a<.05 else (a-.05)*.32);V.append([(-b,y0,a),(b,y0,a),(b*(1 if not g else .72),h,a),(-b*(1 if not g else .72),h,a)])
            for p,q in zip(V,V[1:]):
                for i in range(4):j=(i+1)%4;P=[np.array(p[i],float),np.array(p[j],float),np.array(q[j],float),np.array(q[i],float)];m=np.mean(P,0)-np.array((0,(y0+y1)/2-.0,np.mean([p[0][2],q[0][2]])));X.poly(outward(P,m),[(0,0)]*4,c,MATT if g else SEMI,0)
            X.poly(outward([np.array(a,float) for a in V[0]],(0,0,-1)),[(0,0)]*4,c,MATT,0);X.poly(outward([np.array(a,float) for a in V[-1]],(0,0,1)),[(0,0)]*4,c,MATT,0)
    for n,f in(('p_body',body),('p_uarm',ua),('p_farm',fa),('p_thigh',th),('p_shin',sh)):part(n,f)
if __name__=='__main__':
    W=World();models(W)
    for n,m in W.models.items():a=m['lod'][0];print(n,len(a)//3,a['p'].min(0).round(2),a['p'].max(0).round(2))
