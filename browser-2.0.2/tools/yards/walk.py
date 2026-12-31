# in the real game: from the street through the gate to the door on foot, and with the car to the end of the drive
import functools,http.server,json,threading,sys,os,pickle,math,collections
from playwright.sync_api import sync_playwright
import plan2 as B
from shapely.geometry import LineString
ROOT=sys.argv[1];Z=pickle.load(open('plan2b.pkl','rb'));J=collections.defaultdict(list)
bx=lambda L:[min(v[0] for v in L),min(v[1] for v in L),max(v[0] for v in L),max(v[1] for v in L)]
for z in Z:
    q=B.Q1[z['n']];w=q.get('walk');d=q.get('drv');dr=q.get('door');k=(math.floor(z['c'][0]/153.6),math.floor(z['c'][1]/153.6));t=dict(n=z['n'],a=z['adr'],r=z['c'])
    if w and dr:
        p=w['p'];c=w['c'];L=[tuple(map(float,v)) for v in z['wl']];t['w']=[c[0]+p['o'][0]*.85,c[1]+p['o'][1]*.85,dr[0]+dr[2]*.62,dr[1]+dr[3]*.62,*bx(L)]
        t['m']=[[c[0]+p['o'][0]*.85,c[1]+p['o'][1]*.85,m[-2][0],m[-2][1],*bx(L+m+(z.get('dl') or []))] for m in q.get('more',[]) if len(m)>1]
    if d:
        p=d['p'];c=d['c'];L=z['dl'];tot=sum(math.dist(a,b) for a,b in zip(L,L[1:]));tg=max(1.5,tot-3.0 if d.get('door') else tot-.6);s=0;e=L[-1]
        for a,b in zip(L,L[1:]):
            l=math.dist(a,b)
            if s+l>=tg:f=(tg-s)/max(l,.01);e=(a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f);break
            s+=l
        t['d']=[c[0]+p['o'][0]*2.4,c[1]+p['o'][1]*2.4,e[0],e[1],*bx(L)]
    for n_,_,co in B.CO:
        if n_==z['n']:
            l=co['line'];q_=LineString(l)
            for k_,e_ in(('w',1.3),('d',2.4)):
                if k_ in t:v=q_.interpolate(min(e_,q_.length));t[k_][:2]=[v.x,v.y]
            t['k']=[*l[-1],*l[1],*bx(l),co['w']]
    J[k].append(t)
bad_=None
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
JS="""async ([X,Zc,T])=>{await G.parts.settle(X,Zc,185,()=>{});const S=G.phys,out=[];
 const run=(a,r,y0,y1,step,up)=>{const M=6,x0=Math.min(a[0],a[2],a[4])-M,z0=Math.min(a[1],a[3],a[5])-M,w=Math.ceil((Math.max(a[0],a[2],a[6])+M-x0)/step),h=Math.ceil((Math.max(a[1],a[3],a[7])+M-z0)/step),I=(x,z)=>[Math.round((x-x0)/step),Math.round((z-z0)/step)],Y=new Float32Array(w*h).fill(NaN),ok=(x,z,y)=>S.free(x,z,r,y+y0,y+y1);
  let[i,j]=I(a[0],a[1]),q=[],best=null;for(let e=0;e<(r>.5?5:3)&&!q.length;e++)for(let u=-e;u<=e;u++)for(let v=-e;v<=e;v++){const x=x0+(i+u)*step,z=z0+(j+v)*step,y=G.ground(x,z);if(ok(x,z,y)){q.push((j+v)*w+i+u);Y[(j+v)*w+i+u]=y}}
  if(!q.length)return 'start blocked';const[gi,gj]=I(a[2],a[3]);let near=1e9;
  for(let h0=0;h0<q.length;h0++){const c=q[h0],ci=c%w,cj=c/w|0,d=Math.hypot(ci-gi,cj-gj)*step;if(d<near)near=d;if(d<(r>.5?1.:step*1.8))return 'ok';for(const[u,v]of[[1,0],[-1,0],[0,1],[0,-1]]){const ni=ci+u,nj=cj+v;if(ni<0||nj<0||ni>=w||nj>=h)continue;const n=nj*w+ni;if(Y[n]===Y[n])continue;const x=x0+ni*step,z=z0+nj*step,y=S.floor(x,z,Y[c]+up);if(!ok(x,z,y))continue;Y[n]=y;q.push(n)}}
  const o=[];let B=null;for(const c of q){const d=Math.hypot(c%w-gi,(c/w|0)-gj);if(!B||d<B[0])B=[d,c]}{const x=x0+B[1]%w*step,z=z0+(B[1]/w|0)*step,y=Y[B[1]];S.near(x,z,r+step*1.5,s=>{if(s.t>1||s.y1<=y+y0||s.y0>=y+y1)return;o.push(s.t===1?['o',+s.x.toFixed(2),+s.z.toFixed(2),+s.r.toFixed(2)]:['l',+s.x0.toFixed(2),+s.z0.toFixed(2),+s.x1.toFixed(2),+s.z1.toFixed(2),+(s.y1-y).toFixed(1)])})}return 'stops '+near.toFixed(1)+' m away '+JSON.stringify(o.slice(0,4))};
 for(const t of T)out.push([t.n,t.w?run(t.w,.24,.4,1.65,.2,.4):null,t.d?run(t.d,.92,.3,1.4,.3,.3):null,(t.m||[]).map(m=>run(m,.24,.4,1.65,.2,.4)),t.k?(t.k[8]>2?run(t.k,.92,.3,1.4,.3,.3):run(t.k,.24,.4,1.65,.2,.4)):null]);return out}"""
bad=[];C=collections.Counter()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':500,'height':300});g.set_default_timeout(280000);g.on('pageerror',lambda e:print('PAGE',str(e)[:300]))
    g.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',0)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}")
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);g.evaluate("()=>setPause(false)");A={t['n']:t for l in J.values() for t in l}
    for k in sorted(J):
        for n,w,d,m,ko in g.evaluate(JS,[(k[0]+.5)*153.6,(k[1]+.5)*153.6,J[k]]):
            for nm,r in(('walk',w),('car',d),*(('second house',v) for v in m),('way over other land',ko)):
                if r:C[(nm,'ok' if r=='ok' else 'BLOCKED')]+=1
                if r and r!='ok':bad.append((nm,A[n]['a'],n,r,[round(v) for v in A[n]['r']]))
    b.close()
print(dict(C));json.dump(bad,open('walkbad.json','w'))
print(len(bad),'blocked')
for q in bad[:int(sys.argv[2]) if len(sys.argv)>2 else 60]:print(q)
