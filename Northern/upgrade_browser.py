"""Compile North 1.2 navigation into the standalone browser pages.
Uses the checked-in browser/index.html (latest combined zones / F2) and
preserves the binary world manifest. Can be rerun without duplicating markup.
"""
from pathlib import Path
import json,re
root=Path(__file__).resolve().parents[1];web=root/'Northern/web'
nav=(web/'navigation.js').read_text().rstrip();css=(web/'navigation.css').read_text().rstrip();ui=(web/'navigation.html').read_text().rstrip()
mini='<button id="miniDock" class="hud" aria-label="Открыть карту"><canvas id="mini" aria-hidden="true"></canvas><span id="mapStatus">Басдорф</span></button>'

def markup(s):
 if 'rel="icon"' not in s:s=s.replace('</head>','<link rel="icon" href="data:," /></head>',1)
 s=re.sub(r'<canvas id="mini" class="hud"[^>]*></canvas>|<button id="miniDock".*?</button>',mini,s,count=1,flags=re.S)
 s=re.sub(r'<div id="bigmap" hidden(?:><canvas id="big"></canvas></div>| role="dialog".*?</footer>\s*</div>)',lambda _:ui,s,count=1,flags=re.S)
 s=re.sub(r'/\* North 1\.2: shared map palette.*?\n(?=</style>)','',s,flags=re.S)
 s=s.replace('</style>',css+'\n</style>',1)
 return s

def game(s):
 s=re.sub(r'(?:\/\/ North 1\.2: cartographic navigation[^\n]*\n)?const PLACES=.*?(?=\nlet cv=)',lambda _:nav,s,count=1,flags=re.S)
 s=re.sub(r"\$\('#mini'\)\.onclick=toggleMap;(?:mapZoom\(\);|\$\('#bigmap'\)\.onclick=toggleMap;)","mapControls();",s)
 s=re.sub(r'\nfunction mapZoom\(\).*?(?=\nfunction toggleMap)', '',s,flags=re.S)
 s=re.sub(r'function toggleMap\(\)\{.*?(?=\nfunction marksQ)',"""function toggleMap(){if(!maps||busy)return;bigOpen=!bigOpen;$('#bigmap').hidden=!bigOpen;game.keys.clear();game.stick=[0,0];game.hand=false;if(typeof DEV!='undefined')DEV.k.clear();if(bigOpen){run=false;store.set('live','');maps.drawBig();$('#mapClose').focus()}else{if($('#menu').hidden){run=true;last=performance.now();keep();$('#scene').focus();maps.drawMini(true)}}}""",s,count=1,flags=re.S)
 s=s.replace("if(!run&&!busy)still()})}","if(bigOpen&&maps)maps.drawBig();else if(!run&&!busy)still()})}")
 s=s.replace("maps=null;G.dispose()","if(maps)maps.dispose();maps=null;G.dispose()")
 s=s.replace("maps=new Maps(G,game);marksQ()","maps=new Maps(G,game);await maps.ready;marksQ()")
 s=s.replace("if(fr++%6==0){hud();maps.drawMini()}","maps.drawMini();if(fr++%6==0)hud()")
 s=s.replace("if(fr++%6==0){hud();maps.drawMini();devBox", "maps.drawMini();if(fr++%6==0){hud();devBox")
 s=s.replace("function devToggle(){if(!game||!G)return;", "function devToggle(){if(!game||!G||bigOpen||!run||busy)return;DEV.k.clear();")
 s=s.replace("addEventListener('keyup',e=>DEV.k.delete(e.code));", "addEventListener('keyup',e=>DEV.k.delete(e.code));addEventListener('blur',()=>DEV.k.clear());")
 s=s.replace("else if(game.mode!='car'){const[x,y,z]=DEV.p;game.p.x=x;game.p.z=z;game.p.y=G.ground(x,z)+.05;if('vy'in game.p)game.p.vy=0;game.cp=null}","else if(game.mode!='car'){const[x,y,z]=DEV.p;if(game.inside(x,z,0)&&G.parts.ready(x,z,14)&&!G.solid(x,z)){game.p.x=x;game.p.z=z;game.p.y=G.ground(x,z)+.05;game.p.vx=game.p.vy=game.p.vz=0;game.cp=null}}")
 return s

def colors(s):
 # Calibrate the newer, brighter northern source to the same diffuse palette.
 # In linear color space. Keep the original data, materials, road markings and terrain geometry unchanged.
 if 'NORTH_PALETTE' not in s:
  s=s.replace('vec3 N2;float RO;', '''vec3 N2;float RO;
// NORTH_PALETTE — original southern palette, smoothly fade across the existing 614.4 m seam.
float northFade(vec2 p){return smoothstep(614.4,642.4,p.y);}
float northGain(float a,float c,float v,float l,float w,vec2 p){return mix(1.,a*.66+c*.66+v*.54+l*.57+w*.66,northFade(p));}''',1)
  s=s.replace('b=b*b*(b*.305+.68)+b*.0125;o=vec4(tone(light(b,N,vW', 'b=b*b*(b*.305+.68)+b*.0125;b*=mix(1.,.66,northFade(p));o=vec4(tone(light(b,N,vW',1)
  s=s.replace('float w=1.-a-c-v-l,ao=d2.g;', 'float w=1.-a-c-v-l,ao=d2.g;base*=northGain(a,c,v,l,w,p);',1)
  s=s.replace('b=b*b*(b*.305+.68)+b*.0125;vT=b*iT.rgb;', 'b=b*b*(b*.305+.68)+b*.0125;b*=mix(1.,.66,smoothstep(614.4,642.4,iP.z));vT=b*iT.rgb;',1)
 return s

def assemble():
 p=root/'browser/index.html';s=p.read_text();
 if '"mapAtlas"' in s:raise SystemExit('BASDORF 1.3 already assembled; use Northern/unify.py for its atlas.')
 i=s.index('if(!window.__noboot)start(')+len('if(!window.__noboot)start(');m,n=json.JSONDecoder().raw_decode(s[i:]);m['pics']=[[0,0,'nav-0.webp'],[0,1,'nav-1.webp']];m['build']='North 1.2 RC';s=s[:i]+json.dumps(m,ensure_ascii=False,separators=(',',':'))+s[i+n:]
 s=colors(game(markup(s)))
 s=re.sub(r'<title>.*?</title>','<title>BASDORF North 1.2 RC</title>',s,count=1)
 s=re.sub(r'БАСДОРФ, БРАНДЕНБУРГ / (?:ALPHA [^<]+|NORTH [^<]+|1\.0 ALPHA)','БАСДОРФ, БРАНДЕНБУРГ / NORTH 1.2 RC',s)
 s=s.replace('квадрат 1 на 1 км','участок 1 на 2 км').replace('Участок 1 × 1 км.','Участок 1 × 2 км. Северные фасады приблизительные.')
 s=s.replace('M карта, Esc пауза.','M карта, F2 свободный полёт, Esc пауза.') if 'F2 свободный полёт' not in s else s
 # Browser software renderer cannot reliably use ASTC despite advertising it.
 if 'SwiftShader|llvmpipe|softpipe' not in s:
  s=s.replace("gl.getExtension('WEBGL_compressed_texture_astc')","(()=>{const e=gl.getExtension('WEBGL_debug_renderer_info');return e&&/SwiftShader|llvmpipe|softpipe/i.test(gl.getParameter(e.UNMASKED_RENDERER_WEBGL))?null:gl.getExtension('WEBGL_compressed_texture_astc')})()")
 for name in ('index.html','north.html'):(root/'browser'/name).write_text(s)
 # Keep editable, unbundled upstream sources in sync with navigation and shader.
 p=root/'docs/web/page.html';p.write_text(markup(p.read_text()));p=root/'docs/web/src/game.js';p.write_text(game(p.read_text()));p=root/'docs/web/src/shaders.js';p.write_text(colors(p.read_text()))
if __name__=='__main__':assemble()
