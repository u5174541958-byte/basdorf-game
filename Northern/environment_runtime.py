"""Install environmental detail renderer and collision support without changing base chunks."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
def patch(s):
 if any(k in s for k in ('ENVIRONMENT_1_5','G.J.environmentCollision','float fiss=','h=(.055+.065*r1')):return s
 # Same instancing path and distance/frustum checks as native scenery, per streamed chunk.
 old='L.push({b:[x-6,a-1,z-6,x+CS+6,b+1,z+CS+6],l,D})}return L}'
 new='''L.push({b:[x-6,a-1,z-6,x+CS+6,b+1,z+CS+6],l,D})}
  // ENVIRONMENT_1_5: one set per part, grouped in 51.2m cells and by reusable model.
  const env=this.map.environment?.[p.k];if(env?.length){const groups=new Map();
   for(const [mi,x,y,z,yaw,sx,sy,sz] of env){const c=clamp(Math.floor((x-p.x+PS/2)/CS),0,2)*3+clamp(Math.floor((z-p.z+PS/2)/CS),0,2);let g=groups.get(c);if(!g)groups.set(c,g=new Map());let t=g.get(mi);if(!t)g.set(mi,t=[]);t.push(x,y,z,yaw,sx,sy,sz,1,1,1,0)}
   for(const[c,g]of groups){const x=p.x-PS/2+(c/3|0)*CS,z=p.z-PS/2+c%3*CS;let a=1e9,b=-1e9,at=0;const rows=[],l=[];
    for(const[mi,t]of g){const m=M[mi];if(!m)continue;for(let i=0;i<t.length;i+=11){a=Math.min(a,t[i+1]);b=Math.max(b,t[i+1]+m.h*t[i+5])}l.push([m,at,t.length/11]);at+=t.length/11;rows.push(...t)}
    L.push({b:[x-12,a-1,z-12,x+CS+12,b+1,z+CS+12],l,D:new Float32Array(rows)})}}
  return L}'''
 if old in s:s=s.replace(old,new,1)
 # Physical solid objects included in normal chunk collision lifecycle, removed on unload.
 old='  return S}\n remove(S)'
 new='''  for(const [x,z,r,y0,y1] of G.J.environmentCollision?.[p.k]||[])put({t:1,x,z,r,y0,y1},x-r,z-r,x+r,z+r);
  return S}
 remove(S)'''
 if old in s:s=s.replace(old,new,1)
 # Roof/wood/zinc micro relief applied to existing materials only, anti-aliased with distance.
 old='if(m==3||m==19){alb=tint*mix(vec3(dot(t,vec3(.333))),t,.45);}else alb=tint*t;'
 new=old+'''
  if(m==3&&N.y>.20&&N.y<.985){
   vec3 tangent=normalize(vec3(-N.z,0.,N.x));vec3 slope=normalize(cross(N,tangent));
   vec2 tile=vec2(dot(vW,tangent)/.30,dot(vW,slope)/.36);float row=floor(tile.y);
   float seamX=abs(fract(tile.x+mod(row,2.)*.5)-.5),seamY=abs(fract(tile.y)-.5);
   float edge=max(smoothstep(.43,.49,seamX),smoothstep(.435,.49,seamY));float tFade=(1.-smoothstep(20.,57.,dist))*(1.-smoothstep(.12,.45,max(fwidth(tile.x),fwidth(tile.y))));
   float shift=nz(vec2(floor(tile.x+mod(row,2.)*.5),row)*.11).r;
   alb*=mix(1.,(.94+.14*shift)*(1.-edge*.24),tFade);
  }
  if(m==7||m==8){float grain=nz(vec2((vW.x+vW.z)*29.,vW.y*.8)).g;alb*=mix(1.,.86+.25*grain,1.-smoothstep(16.,65.,dist));}
 '''
 if old in s:s=s.replace(old,new,1)
 old='else if(m==66){ro=.45;me=.75;alb*=.9+.2*nz(vW.xz*9.+vW.y*7.).g;}'
 new='''else if(m==66){ro=.48;me=.66;float pat=nz(vW.xz*9.+vW.y*7.).g;alb*=.78+.34*pat;ro+=.13*nz(vW.xz*31.+vW.y*11.).r;}'''
 if old in s:s=s.replace(old,new,1)
 old='float ck=abs(nz(p*2.2).r-.5)+abs(nz(p*.35).b-.5)*.8;q*=mix(.50,1.,smoothstep(.0,.028,ck));'
 new='''float ck=abs(nz(p*2.2).r-.5)+abs(nz(p*.35).b-.5)*.8;q*=mix(.58,1.,smoothstep(.0,.028,ck));
  // Fine irregular fissures and repaired asphalt, restrained to aged patches.
  float fiss=abs(nz(p*vec2(1.7,2.4)+nz(p*.33).rg*.32).r-.5);float crack=(1.-smoothstep(.007,.026+fwidth(fiss),fiss))*smoothstep(.48,.72,n2.b)*(1.-far);
  q*=1.-crack*.27;'''
 if old in s:s=s.replace(old,new,1)
 old='alb=mix(alb,vec3(.53,.53,.50)*(.72+.28*n3.g),edgePaint*.92);'
 new=old+'''
 // Concrete curb edging only where mapped asphalt actually meets mapped paving.
 // Visual edge on existing terrain; original 3D curb meshes remain intact.
 float kerb=(1.-smoothstep(.08,.18+e*.55,abs(d1.r+.09)))*smoothstep(-.04,.24,d1.g)*(1.-far*.9);
 float kJoint=smoothstep(.46,.49,abs(fract((p.x+p.y)*2.)-.5));
 alb=mix(alb,vec3(.29,.284,.266)*(.83+.22*n1.g)*(1.-.19*kJoint),kerb*.82);
 // Leaf litter, moss and sparse grassy edge variations on natural ground only.
 float moss=smoothstep(.61,.85,nz(p*.66).g)*eco.g*w*(1.-far*.65);
 alb=mix(alb,alb*vec3(.81,1.12,.64),moss*.68);
 '''
 if old in s:s=s.replace(old,new,1)
 # Vary grass height gently: keep existing grass exclusion and density adaptation.
 old='h=(.045+.05*r1+wild*(.07+.18*r2))*e*(kd==5?1.7:1)'
 new='h=(.055+.065*r1+wild*(.08+.22*r2))*e*(kd==5?1.65:1)'
 if old in s:s=s.replace(old,new,1)
 return s
def polish(s):
 if 'ENVIRONMENT_DECK_EXCLUSION' in s:return s
 # Deck rectangles use the same local yaw and dimensions as the instanced model.
 old="this.P.set(k,p);this.list.push(p)}}"
 new="""this.P.set(k,p);this.list.push(p)}
  // ENVIRONMENT_DECK_EXCLUSION
  this.deck=new Map();const mi=G.models.find(m=>m.name==='env_deck')?.i;for(const [k,rows] of Object.entries(map.environment||{})){const a=rows.filter(r=>r[0]===mi);if(a.length)this.deck.set(k,a)}
 }"""
 if old in s:s=s.replace(old,new,1)
 old="||this.solid&&this.solid(px,pz))continue;"
 new="||this.solid&&this.solid(px,pz)||this.deckCover(px,pz))continue;"
 if old in s:s=s.replace(old,new,1)
 old=" grass(x,z){const q=this.q"
 new=""" deckCover(x,z){const a=Math.floor(x/PS),b=Math.floor(z/PS),u=x-a*PS,v=z-b*PS,X=u<2?[-1,0]:u>PS-2?[0,1]:[0],Z=v<2?[-1,0]:v>PS-2?[0,1]:[0];for(const i of X)for(const j of Z)for(const r of this.parts.deck?.get((a+i)+','+(b+j))||[]){const d=x-r[1],e=z-r[3],c=Math.cos(r[4]),s=Math.sin(r[4]);if(Math.abs(d*c-e*s)<r[5]*.5+.06&&Math.abs(d*s+e*c)<r[7]*.5+.06)return true}return false}
 grass(x,z){const q=this.q"""
 if old in s:s=s.replace(old,new,1)
 old="if(m==7||m==8){float grain="
 new="""if((m==5||m==9)&&abs(N.y)<.22){float ridge=abs(fract(vW.y/.24)-.5);alb*=mix(1.,1.-smoothstep(.42,.49,ridge)*.18,1.-smoothstep(15.,55.,dist));}
  if(m==7||m==8){float grain="""
 if old in s:s=s.replace(old,new,1)
 return s

if __name__=='__main__':
 p=ROOT/'browser/index.html';s=p.read_text();i=s.index('if(!window.__noboot)start(');code=polish(patch(s[:i]));assert 'ENVIRONMENT_1_5' in code and 'G.J.environmentCollision' in code
 code=code.replace('БАСДОРФ, БРАНДЕНБУРГ / 1.4','БАСДОРФ, БРАНДЕНБУРГ / 1.5');code=re.sub(r'<title>.*?</title>','<title>BASDORF 1.5 — Environment</title>',code,count=1)
 p.write_text(code+s[i:])
 for f in ('parts.js','game.js','engine.js','shaders.js'):
  p=ROOT/'docs/web/src'/f;p.write_text(polish(patch(p.read_text())))
