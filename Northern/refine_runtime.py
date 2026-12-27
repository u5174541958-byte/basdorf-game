"""Install the browser detail renderer and patch loader into bundled and source scripts."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
def shaders(s):
 if 'uniform sampler2D tDetail;' in s:return s
 # Same high-quality material atlas, with an additional continuous world climate/height/detail texture.
 sample='''uniform sampler2D tDetail;
vec2 detailCoord(vec2 p){return clamp(vec2((p.x+614.4)/1228.8,(1843.2-p.y)/2457.6),vec2(.001,.001),vec2(.999,.999));}
vec3 worldDetail(vec2 p,float band){vec2 q=detailCoord(p);return textureLod(tDetail,vec2(q.x,(q.y+band)/3.),0.).rgb;}
'''
 s=s.replace('uniform sampler2D tR;uniform int uCut,uFar;','uniform sampler2D tR;uniform int uCut,uFar;\n'+sample,1)
 s=s.replace('if(m<32&&uFar==1){ro=LAY[m].y;me=LAY[m].z;}','if(m<32&&uFar==1){int k=m<20?m:m==20?3:m==21?4:m==22?5:m==23?9:19;ro=LAY[k].y;me=LAY[k].z;}',1)
 # Physical planar UVs for the estimated northern shell, independent of triangulation.
 s=s.replace('vec2 uv=vU*32.;bool ort=m>=20;', '''vec2 uv=vU*32.;bool detailNorth=vW.z>614.35;int original=m;bool ort=m>=20;
  if(detailNorth&&(m<3||ort)){vec3 T=abs(N.y)<.98?normalize(vec3(-N.z,0.,N.x)):vec3(1.,0.,0.);vec3 U=normalize(cross(N,T));float scale=m==0?2.4:m==1?1.05:m==2?1.15:m==20?2.2:m==21?4.:m==22?2.2:m==23?1.6:2.4;uv=vec2(dot(vW,T),dot(vW,U))/scale;}''',1)
 s=s.replace('if(m<3){alb*=mix(vec3(1.),vec3(.78,.76,.70),(1.-vC.a)*.45+.10*smoothstep(.55,.9,b));}', '''if(m<3){alb*=mix(vec3(1.),vec3(.78,.76,.70),(1.-vC.a)*.45+.10*smoothstep(.55,.9,b));
   if(detailNorth&&abs(N.y)<.25){float gy=worldDetail(vW.xz,1.).b*22.-10.;float wallY=vW.y-gy;
    float foot=1.-smoothstep(.20,.62,wallY);float splash=exp(-max(0.,wallY)*1.5);
    float streak=nz(vec2((vW.x+vW.z)*4.,vW.y*.18)).r;
    float grain=nz(vec2(vW.x+vW.z,vW.y)*32.).g;
    alb*=mix(vec3(1.),vec3(.76,.71,.64),splash*(.18+.16*streak));alb*=(.90+.13*grain)*(.89+.16*nz(vW.xz*.55+vW.y*.22).g);
    vec3 concrete=texture(tA,vec3(vec2(vW.x+vW.z,vW.y)/2.6,6.)).rgb*4.*vec3(.17,.165,.155);
    alb=mix(alb,concrete,foot*.86);ro=mix(ro,.92,foot);
   }
  }else if(detailNorth&&ort){float streak=nz(vW.xz*.87+vec2(vW.y*.9,2.)).r;alb*=.87+.24*streak;ro=mix(ro,.78,.18);}''',1)
 # Retain exact window atlas and openings; improve trim/recess and glass contrast near.
 s=s.replace('float D=id<40?.11:.05;vec2 e=fwidth(vU);','float D=id<40?(vW.z>614.35?.145:.11):.05;vec2 e=fwidth(vU);',1)
 s=s.replace('float gl=1.-t.a;alb=t.rgb;ro=mix(.45,.06,gl);f0=mix(.04,.09,gl);ao*=mix(.80,1.,gl);','''float gl=1.-t.a;alb=t.rgb;ro=mix(.45,.06,gl);f0=mix(.04,.09,gl);ao*=mix(.80,1.,gl);
  if(vW.z>614.35){vec2 edge=min(q,1.-q)*sz;float trim=1.-smoothstep(.025,.065,min(edge.x,edge.y));alb*=mix(1.,.65,trim);alb=mix(alb,alb*vec3(.92,.97,1.04),gl*.45);ao*=mix(1.,.85,trim);}''',1)
 s=s.replace('uniform float uFar;\nvec3 N2;float RO;', 'uniform float uFar;\n'+sample+'vec3 N2;float RO;',1)
 old='if(uFar>0.){vec3 b=texture(tG,vec2(p.x,-p.y)/uFar).rgb;b=b*b*(b*.305+.68)+b*.0125;b*=mix(1.,.66,northFade(p));o=vec4(tone(light(b,N,vW,.86,.035,1.,0.,shadow(vW,N)),vW),1.);return;}'
 new='''vec3 eco=worldDetail(p,1.);float meadow=eco.r;
 if(uFar>0.){vec3 b=worldDetail(p,0.);b=b*b*(b*.305+.68)+b*.0125;
  float variation=nz(p*.12).r*.6+nz(p*.42).g*.4;b*=mix(1.,.85+.30*variation,meadow);
  o=vec4(tone(light(b,N,vW,.86,.035,1.,0.,shadow(vW,N)),vW),1.);return;}'''
 assert old in s;s=s.replace(old,new,1)
 s=s.replace('if(w>.004){float f=smoothstep(.35,.72,d2.r*smoothstep(.15,.8,-d1.g)+(n1.b-.5)*.5);','''if(w>.004){float f=smoothstep(.35,.72,max(d2.r,eco.g*.77)*smoothstep(.15,.8,-d1.g)+(n1.b-.5)*.5);''',1)
 s=s.replace('vec3 fo=mix(vec3(.105,.078,.045),base*.8,.30)*s;alb+=w*mix(gr,fo,f);}', '''// Distinct grass species/tones across large open parcels; no fabricated crop rows.
  float meadowNoise=nz(p*.12).r*.6+nz(p*.42).g*.4;
  gr*=mix(vec3(1.),mix(vec3(.80,.91,.72),vec3(1.13,1.06,.87),meadowNoise),meadow);
  vec3 fo=mix(vec3(.105,.078,.045),base*.8,.30)*s;fo*=.85+.30*n1.g;
  alb+=w*mix(gr,fo,f);}
 // Edge paint on the measured two-lane main-road corridor. No paint at side-road mouths.
 vec3 markings=worldDetail(p,2.);float roadD=markings.b*8.;float paintAA=clamp(fwidth(roadD)*.65,.018,.095);float edgePaint=(1.-smoothstep(.05,.05+paintAA,abs(roadD-3.13)))*a*markings.r*northFade(p);
 alb=mix(alb,vec3(.53,.53,.50)*(.72+.28*n3.g),edgePaint*.92);''',1)
 # Reproducible near terrain skirt (outside surveyed boundary only).
 s=s.replace('float w=1.-a-c-v-l,ao=d2.g;base*=northGain(a,c,v,l,w,p);', '''float skirt=smoothstep(0.,24.,max(abs(p.x)-500.,max(-505.-p.y,p.y-1500.)));
 a*=1.-skirt;c*=1.-skirt;v*=1.-skirt;l*=1.-skirt;
 float w=1.-a-c-v-l,ao=d2.g;base*=northGain(a,c,v,l,w,p);
 base=mix(base,vec3(.11,.156,.056)*(.92+.16*n2.g),skirt);''',1)
 return s

def engine(s):
 if 'tDetail:17' in s:return s
 s=s.replace('tG:16};','tG:16,tDetail:17};',1)
 s=s.replace("this.mapImg=await this.img(blob('map'));","""this.mapImg=await this.img(blob('map'));
  if(!map.detailAtlas)throw Error('Не найдена карта материалов');
  const db=await fetch(map.dir+map.detailAtlas);if(!db.ok)throw Error('Карта материалов');const di=await this.img(await db.blob());this.tex(17,gl.TEXTURE_2D,{clamp:1,nomip:1});gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,gl.RGBA,gl.UNSIGNED_BYTE,di);this.drop(di);""",1)
 return s

def parts(s):
 if 'surfaceFixes' in s:return s
 s=s.replace("const p=a[k],q=a[k+n2],l=a[k+n2*2],c=a[k+n2*3],f=sm(t);","const p=a[k],q=a[k+n2],l=a[k+n2*2],c=a[k+n2*3],f=sm(t);",1)
 s=s.replace("const gl=this.G.gl,n=256,a=inGrid(J.get('mk')),s=inGrid(J.get('ms')),n2=n*n,A=new Uint8Array(n2*4),B=new Uint8Array(n2*2),K=this.kind,E_=this.edge;yield;", """const gl=this.G.gl,n=256,a=inGrid(J.get('mk')),s=inGrid(J.get('ms')),n2=n*n,A=new Uint8Array(n2*4),B=new Uint8Array(n2*2),K=this.kind,E_=this.edge;
  for(const [at,values] of this.map.surfaceFixes?.[J.c.join(',')]||[])for(let i=0;i<values.length;i++)a[2*n2+at+i]=Math.max(a[2*n2+at+i],values[i]);yield;""",1)
 s=s.replace("const M=this.G.models,D=J.get('id').slice(),y=J.y,C=new Map();", """const M=this.G.models,D=J.get('id').slice(),y=J.y,C=new Map();
  const runs=this.map.surfaceFixes?.[p.k];let patch=null;if(runs){patch=new Uint8Array(65536);for(const [at,v] of runs)patch.set(v,at)}
  const onPath=(x,z)=>{if(!patch)return false;const i=Math.floor((x-p.x+PS/2)/.6),j=Math.floor((p.z+PS/2-z)/.6);return i>=0&&i<256&&j>=0&&j<256&&patch[j*256+i]>128};""",1)
 s=s.replace("for(let i=s;i<s+n;i++){const o=i*11;e.push(","for(let i=s;i<s+n;i++){const o=i*11;if(m.name.startsWith('shrub')&&onPath(D[o],D[o+2]))continue;e.push(",1)
 return s

if __name__=='__main__':
 p=ROOT/'browser/index.html';s=p.read_text();i=s.index('if(!window.__noboot)start(');code=s[:i];rest=s[i:]
 code=parts(engine(shaders(code))).replace('БАСДОРФ, БРАНДЕНБУРГ / 1.3','БАСДОРФ, БРАНДЕНБУРГ / 1.4')
 p.write_text(code+rest)
 for name,fn in [('shaders.js',shaders),('engine.js',engine),('parts.js',parts)]:
  p=ROOT/'docs/web/src'/name;p.write_text(fn(p.read_text()))
 p=ROOT/'docs/web/page.html';p.write_text(p.read_text().replace('БАСДОРФ, БРАНДЕНБУРГ / 1.3','БАСДОРФ, БРАНДЕНБУРГ / 1.4'))
 p=ROOT/'Northern/offline.py';s=p.read_text();s=s.replace("m['core'][0],*[p[2]","m['core'][0],*([m['detailAtlas']] if 'detailAtlas' in m else []),*[p[2]");p.write_text(s)
