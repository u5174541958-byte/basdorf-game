# puts the yards module into the web edition (index.html of 2.0.2 -> 2.0.3)
import re,sys,shutil
D=sys.argv[1] if len(sys.argv)>1 else '/home/claude/w203/browser-2.0.2/dist/';src=sys.argv[2] if len(sys.argv)>2 else D+'index.html'
s=open(src,encoding='utf8').read()
def once(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:110]);s=s.replace(a,b)
once('<script src="fronts.js?v=1928"></script>','<script src="fronts.js?v=1928"></script><script src="yards.js?v=203"></script>')
# ---- shader: timber, open patterns, slabs, end grain, pool, plain masonry
once(" else if(m>=121&&m<=125){",""" else if(m==151){ // timber, grain along v
  vec2 w=vU*32.;float g=nz(vec2(w.x*19.+vC.r*37.,w.y*1.3+vC.g*11.)).r,k=nz(vec2(w.x*67.,w.y*2.9)).g;
  alb=tint*mix(1.,.76+.30*g+.18*k,1.-smoothstep(20.,70.,dist));ro=.82;
 }
 else if(m==152){ // wire, mesh, nets, pierced blocks: exact share of the pixel that is covered
  int k=int(vC.a*255.+.5);vec2 w=vU*32.,f=max(fwidth(w),vec2(2e-4));float c=1.;ao=1.;ro=.5;me=.22;
  if(k==0)c=1.-(1.-pul(w.x,.05,.0080,f.x))*(1.-pul(w.y,.2,.020,f.y));
  else if(k==1)c=1.-(1.-pul(w.x,.15,.0042,f.x))*(1.-pul(w.y,.17,.0048,f.y));
  else if(k==2)c=1.-(1.-pul(w.x,.05,.0050,f.x))*(1.-pul(w.y,.10,.0050,f.y));
  else if(k==3)c=1.-(1.-pul(w.x,.1,.0062,f.x))*(1.-pul(w.y,.1,.0062,f.y));
  else if(k==4){vec2 d=vec2(w.x+w.y,w.x-w.y);float g=f.x+f.y;c=1.-(1.-pul(d.x,.082,.0066,g))*(1.-pul(d.y,.082,.0066,g));c=max(c,pul(w.y,.49,.007,f.y));}
  else if(k==5||k==6){vec2 q=w/.2;float e=max(f.x,f.y);me=0.;ro=.88;
   if(k==5){vec2 h=abs(fract(q)-.5);float r=length(h)*.2;c=smoothstep(.062-e,.062+e*.3,r);float x=pul(w.x,.2,.02,f.x)*pul(w.y,.2,.02,f.y);c=max(c,x);}
   else{float row=floor(q.y*2.);vec2 h=vec2(fract(q.x+.5*mod(row,2.))-.5,fract(q.y*2.)*.5);float r=length(h)*.2;c=smoothstep(.069-e,.069,r)*(1.-smoothstep(.1,.1+e,r));c=max(c,smoothstep(.1-e,.1+e,r));}
   c=mix(c,.64,smoothstep(.05,.14,e));}
  else if(k==7){vec2 h=fract(w/.032)-.5;float e=max(f.x,f.y);c=mix(smoothstep(.0085-e,.0085+e*.4,length(h)*.032),.78,smoothstep(.006,.018,e));}
  else if(k==8)c=1.-(1.-pul(w.x,.04,.0026,f.x))*(1.-pul(w.y,.04,.0026,f.y));
  else if(k==9)c=1.-(1.-pul(w.x,.1,.0044,f.x))*(1.-pul(w.y,.1,.0044,f.y));
  else if(k==10)c=1.-(1.-pul(w.x,.145,.017,f.x))*(1.-pul(w.y,.166,.017,f.y));
  alb=tint;al=c;
 }
 else if(m==157){ // slabs, clinker, grass grid, exposed gravel; kind and size in the fourth channel
  int q=int(vC.a*255.+.5),k=q>>4;float z=float(q&15)/20.;vec2 w=vU*32.,dx=dFdx(w),dy=dFdy(w);float fw=max(length(dx),length(dy)),fine=1.-smoothstep(.02,.12,fw);ao=1.;ro=.9;
  vec2 u=k==2?w/vec2(z,.072):w/z;if(k==2||(k==1&&z>.45))u.x+=.5*mod(floor(u.y),2.);vec2 id=floor(u),e=min(fract(u),1.-fract(u))*(k==2?vec2(z,.072):vec2(z));float j=1.-smoothstep(k==2?.0035:.004,(k==2?.0035:.004)+fw+.004,min(e.x,e.y));
  float v=textureLod(tQ,(id+.5)/256.,0.).r,g=textureGrad(tA,vec3(w/2.4,6.),dx/2.4,dy/2.4).r*4.,n2=nz(vW.xz*41.).g;
  if(k==4)g=textureGrad(tA,vec3(w/.62,16.),dx/.62,dy/.62).r*3.6;
  alb=tint*g*(.86+.26*v)*(.95+.1*n2);
  if(k==3){vec2 h=abs(fract(w/vec2(z*.5,z*.5*.75))-.5);float hole=smoothstep(.36+fw*2.,.30,max(h.x,h.y));hole=mix(hole,.42,smoothstep(.05,.16,fw));vec3 gr=vec3(.052,.083,.022)*(.7+.7*n2)*(.8+.5*nz(vW.xz*3.).r);alb=mix(tint*g*.95,gr,hole);j=0.;}
  alb=mix(alb,vec3(.075,.068,.054),j*.72*fine);
 }
 else if(m==159){ // stacked logs seen from the end
  vec2 w=vU*32./vec2(.135,.118);w.x+=.5*mod(floor(w.y),2.);vec2 id=floor(w),h=fract(w)-.5;vec4 r=textureLod(tQ,(id+.5)/256.,0.);float d=length(h*vec2(1.,.94)-(r.xy-.5)*.12)/(.40+.10*r.z),e=max(fwidth(w.x),fwidth(w.y));
  float disc=1.-smoothstep(1.-e*1.6,1.,d);vec3 wood=tint*(.74+.42*r.w)*(.92+.10*cos(d*34.)*(1.-smoothstep(.05,.2,e)));alb=mix(vec3(.028,.022,.017),mix(vec3(.105,.078,.058),wood,1.-smoothstep(.84,.9,d)),disc);ro=.9;
 }
 else if(m==162){ // sunk pool: walls and floor are traced behind the water plane
  vec2 sz=vC.rg*12.,p=(vU)*sz;vec3 Px=dFdx(vW),Py=dFdy(vW);vec2 ux=dFdx(vU),uy=dFdy(vU);float det=ux.x*uy.y-ux.y*uy.x;det=abs(det)<1e-12?1e-12:det;vec3 Tx=normalize((Px*uy.y-Py*ux.y)/det+vec3(1e-7,0.,0.)),Bx=normalize((Py*ux.x-Px*uy.x)/det+vec3(0.,0.,1e-7));
  vec3 V=normalize(cam.xyz-vW);vec2 rip=vec2(nz(vW.xz*5.+cam.w*.45).r,nz(vW.zx*5.-cam.w*.38).g)-.5;vec3 rn=normalize(vec3(rip.x*.09,1.,rip.y*.09)),rd=refract(-V,rn,.752);vec3 d=vec3(dot(rd,Tx),dot(rd,Bx),max(-rd.y,.05));float D=1.35;
  float tz=D/d.z,tx=d.x>0.?(sz.x-p.x)/d.x:d.x<0.?-p.x/d.x:1e9,ty=d.y>0.?(sz.y-p.y)/d.y:d.y<0.?-p.y/d.y:1e9,t=min(tz,min(tx,ty));vec3 hit=vec3(p+d.xy*t,d.z*t);vec2 g=t==tz?hit.xy:t==tx?hit.yz:hit.xz;vec2 e=abs(fract(g/.15)-.5);float fw=max(fwidth(p.x),fwidth(p.y));
  float line=smoothstep(.455,.49,max(e.x,e.y))*(1.-smoothstep(.02,.09,fw));vec3 liner=mix(vec3(.23,.56,.66),vec3(.12,.36,.60),step(.7,vC.b)*.6);liner*=(1.-.22*line)*(t==tz?1.:.80);if(t!=tz&&hit.z<.17)liner=mix(liner,vec3(.05,.16,.38),.75);
  float ca=nz(hit.xy*3.1+cam.w*.32).r*nz(hit.xy*2.3-cam.w*.27).g;liner*=.78+.85*ca*step(tz,t+.001);alb=liner*exp(-vec3(.62,.13,.09)*(t*.62));
  float sh0=shadow(vW,N);vec3 cc=alb*(sunC.rgb*max(sun.y,0.)*sh0*.8+amb(vec3(0.,1.,0.))*1.05);float fr=.022+.978*pow(1.-max(dot(V,rn),0.),5.);vec3 R=reflect(-V,rn),rf=opt.y>.5?reflectedStreet(vW,R,.6):textureLod(tE,R,1.).rgb;rf*=mix(1.,.12,darkness());cc=mix(cc,rf,fr);vec3 H=normalize(V+sun.xyz);cc+=sunC.rgb*sh0*pow(max(dot(rn,H),0.),520.)*5.;o=vec4(tone(cc,vW),1.);return;
 }
 else if(m>=163&&m<=165){ // plaster, brick and clinker with their own texture position
  vec2 w=vU*32.;float L=float(m-163);vec3 t=texture(tA,vec3(w,L)).rgb*4.;alb=tint*t*(.93+.12*nz(vW.xz*1.9+vW.y*1.3).r);ro=.88;if(opt.x>.5&&dist<60.){vec3 q=texture(tN,vec3(w,L)).rgb;n=bump(N,vW,w,q.xy*2.-1.,.8*(1.-smoothstep(30.,60.,dist)));}
 }
 else if(m>=121&&m<=125){""")
once("vec3 lin(vec3 c){return c*c*(c*.305+.68)+c*.0125;}\nvoid main(){\n int m=int(vM+.5);","""vec3 lin(vec3 c){return c*c*(c*.305+.68)+c*.0125;}
// share of a pixel of width f that lines of width w at distance p cover
float pul(float x,float p,float w,float f){float a=x-f*.5+w*.5,b=a+f;return clamp((floor(b/p)*w+min(mod(b,p),w)-floor(a/p)*w-min(mod(a,p),w))/f,0.,1.);}
void main(){
 int m=int(vM+.5);""")
once("if(uCut==1){float w=fwidth(al);if(m!=76)al=clamp((al-.42)/max(w,.02)+.5,0.,1.);if(al<.04)discard;}","if(uCut==1){float w=fwidth(al);if(m!=76&&m!=152)al=clamp((al-.42)/max(w,.02)+.5,0.,1.);if(m==152){float h=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));if(opt.x<.5){ivec2 q=ivec2(gl_FragCoord.xy)&3;int k=q.x^q.y;h=(float(((k&1)<<3)|((q.y&1)<<2)|((k&2))|((q.y&2)>>1))+.5)/16.;if(al<h)discard;al=1.;}else al=clamp(al+(h-.5)*.24,0.,1.);}if(al<.04)discard;}")
once("int m=int(vM+.5);if(m==76)discard;float l=","int m=int(vM+.5);if(m==76||m==152)discard;float l=")
# ---- engine hooks
once("await loadFronts(this,map);this.alive();tick(\"Фасады и скейт-парк\");","await loadFronts(this,map);this.alive();tick(\"Фасады и скейт-парк\");\n  await Yards.load(this,map);this.alive();tick(\"Дворы и заборы\");")
once("for(const c of N.cells)if(boxIn(P,c.b))o.push(c)}return o}","for(const c of N.cells)if(boxIn(P,c.b))o.push(c)}if(!f&&this.yard)Yards.cells(this,P,o,boxIn);return o}")
once("  const t=performance.now();while(this.jobs.length){const j=this.jobs[0];","  if(!this.jobs.length&&typeof Yards!=='undefined')Yards.tick(this.G,x,z);\n  const t=performance.now();while(this.jobs.length){const j=this.jobs[0];")
once("patchFronts(b,ix,G.facades?.[p.k]?.[J.a.wr?'near':'far']);","if(J.a.wr&&typeof Yards!=='undefined')Yards.hide(p,ix);patchFronts(b,ix,G.facades?.[p.k]?.[J.a.wr?'near':'far']);")
once("    L.push({b:[x-12,a-1,z-12,x+CS+12,b+1,z+CS+12],l,D:new Float32Array(rows)})}}\n  return L}","    L.push({b:[x-12,a-1,z-12,x+CS+12,b+1,z+CS+12],l,D:new Float32Array(rows)})}}\n  if(J.a.wr&&typeof Yards!=='undefined')Yards.props(this.G,p,L);\n  return L}")
once("  N.s=G.phys?G.phys.add(J,p):null;const old=p.n;p.n=N;p.sn=3;","  if(typeof Yards!=='undefined')Yards.mask(G,p);N.s=G.phys?G.phys.add(J,p):null;const old=p.n;p.n=N;p.sn=3;")
once("if(this.err>8)throw Error('Карта не загружается. Проверь интернет');await nap(this.jobs.length?0:12)}}","if(this.err>8)throw Error('Карта не загружается. Проверь интернет');await nap(this.jobs.length?0:12)}if(typeof Yards!=='undefined')await Yards.fill(G,x,z)}")
once("dropNear(p){if(p.n){","dropNear(p){if(p.ym)Yards.drop(this.G,p);if(p.n){")
once("clear(){for(const p of this.list){","clear(){for(const p of this.list){if(p.ym)Yards.drop(this.G,p);")
once("  for(const w of J.oldWalls||[])seg(...w);","  const yards=typeof Yards!=='undefined',gone=yards?Yards.gone(p.k):null;if(yards)Yards.solid(G,p,put,seg,flat);\n  for(const w of J.oldWalls||[])seg(...w);")
once("for(let i=0;i<W.length;i+=7){const x0=W[i]+X,","for(let i=0;i<W.length;i+=7){if(gone&&gone.has(i/7)){ring=[];continue}const x0=W[i]+X,")
once("  const corrected=(id,i)=>{\n","  const corrected=(id,i)=>{\n   if(id>29&&id<36&&typeof Yards!=='undefined'&&Yards.noCar(p.k,D[i],D[i+2]))return false;\n")
once("for(let i=0;i<B.length;i+=7){const x=B[i]+X,y=B[i+1]+Y,z=B[i+2]+Z,","for(let i=0;i<B.length;i+=7){const x=B[i]+X,y=B[i+1]+Y,z=B[i+2]+Z;if(yards&&Yards.noCar(p.k,x,z))continue;const ")
# ---- skate park: asphalt instead of roofing felt, thin ends of the ramps just above the ground
once("alb=texture(tA,vec3(st,m==119?6.:4.)).rgb*4.*tint;","alb=texture(tA,vec3(st,m==119?6.:13.)).rgb*4.*tint;")
import json
t='if(!window.__noboot)start(';i=s.index(t)+len(t);m,n=json.JSONDecoder().raw_decode(s[i:]);raw=s[i:i+n]
slab=[tr[7:16] for k in ('-1,4','-1,5') for h in m['surveyBuildings'][k] if 'skate_asphalt' in h['id'] for tr in h['tri'] if tr[5]>.5]
def top(x,z):
    for a,b,c,d,e,f,g,h,j in slab:
        q=(e*0)+((d-a)*(j-c)-(g-a)*(f-c))
        if abs(q)<1e-9:continue
        u=((x-a)*(j-c)-(g-a)*(z-c))/q;v=((d-a)*(z-c)-(x-a)*(f-c))/q
        if u>-1e-4 and v>-1e-4 and u+v<1.0002:return b+u*(e-b)+v*(h-b)
lift={}
for k in ('-1,4','-1,5'):
    for h in m['surveyBuildings'][k]:
        if not re.search('landmark_(funbox|bank_)',h['id']):continue
        tops=[[tuple(tr[o:o+3]) for o in (7,10,13)] for tr in h['tri'] if tr[5]>=.24]
        Y={p:p[1] for T in tops for p in T}
        for p in Y:
            g=top(p[0],p[2])
            if g is not None:Y[p]=max(Y[p],g+.03)
        # the ground bulges between the corners: raise them until the whole face is clear
        N=14;W=[(i/N,j/N,1-(i+j)/N) for i in range(N+1) for j in range(N+1-i)]
        for turn in range(60):
            worst=0
            for T in tops:
                for w in W:
                    x=sum(c*p[0] for c,p in zip(w,T));z=sum(c*p[2] for c,p in zip(w,T));g=top(x,z)
                    if g is None:continue
                    d=g+.012-sum(c*Y[p] for c,p in zip(w,T))
                    if d>1e-4:
                        worst=max(worst,d);q=sum(c*c for c in w)
                        for c,p in zip(w,T):Y[p]+=d*c/q
            if worst<5e-4:break
        new={p:round(y,3) for p,y in Y.items() if y>p[1]+1e-4}
        if not new:continue
        for tr in h['tri']:
            for o in (7,10,13):
                q=tuple(tr[o:o+3])
                if q in new:tr[o+1]=new[q]
        for r in h.get('roofs',[]):
            for o in (0,3,6):
                q=tuple(r[o:o+3])
                if q in new:r[o+1]=new[q]
        lift[h['id']]=(len(new),'max lift m',round(max(v-p[1] for p,v in new.items()),3),'turns',turn)
print('skate park points lifted',lift)
new_=json.dumps(m,ensure_ascii=False,separators=(',',':'))
s=s[:i]+new_+s[i+n:]
# ---- credits
once("</p><p>На Prenzlauer Straße обновлены дом № 24","</p><p>Частный сектор: у каждого дома свой забор, ворота с калиткой, дорожка к двери, контейнеры и почтовый ящик. Границы участков взяты из открытого кадастра, живые изгороди, пристройки и бассейны — с аэрофото и модели высот от 1 мая 2026 года (© GeoBasis-DE/LGB, dl-de/by-2-0, данные изменены). Вид заборов, калиток, веранд, балконов и вещей во дворах придуман для игры, это не съёмка настоящих дворов.</p><p>На Prenzlauer Straße обновлены дом № 24")
# ---- three places in the private sector for the menu
once('</div></fieldset><button id="driveDemo" class="b">','</div></fieldset><fieldset><legend>Частный сектор</legend><div class="shopLinks"><button class="b" id="yardStreet">Заборы</button><button class="b" id="yardPool">Двор с бассейном</button><button class="b" id="yardHedge">Живые изгороди</button></div></fieldset><button id="driveDemo" class="b">')
once("  ['fire19',-98.8,1391,-31,7,[-110,1378,32]]\n","  ['fire19',-98.8,1391,-31,7,[-110,1378,32]],\n  ['yardStreet',157.3,379.6,-19.6,-1,[160.0,372.0,-19.6]],\n  ['yardPool',599.4,239.1,-60,-3,[597.3,219.5,74.3]],\n  ['yardHedge',66.6,-113.6,171.3,-1,[65.4,-105.7,171.3]]\n")
s=s.replace('2.0.2 WEB PREVIEW','2.0.3 WEB PREVIEW').replace('2.0.2 Web Preview','2.0.3 Web Preview').replace('Technical 2.0.2 — Web Preview','Technical 2.0.3 — Web Preview')
open(D+'index.html','w',encoding='utf8').write(s);print('patched',D)
