"""Draws the browser version once with its own shaders and once with Assets/Shaders/BasdorfSurface.cginc translated by macros,
and compares the pictures. Proves that the Unity materials compile as GLSL and look the same.   python3 shader_check.py <web folder> <out.jpg>"""
import sys,os,re,threading,http.server,functools,numpy as np,cv2
from playwright.sync_api import sync_playwright
web=os.path.abspath(sys.argv[1]);out=sys.argv[2];here=os.path.dirname(os.path.abspath(__file__));inc=open(here+'/../Assets/Shaders/BasdorfSurface.cginc',encoding='utf-8').read()
MAC='''
#define float2 vec2
#define float3 vec3
#define float4 vec4
#define CONST const
#define lerp mix
#define saturate(x) clamp(x,0.,1.)
#define ddx dFdx
#define ddy dFdy
#define rsqrt inversesqrt
#define EYE cam.xyz
#define SUN_DIR sun.xyz
#define LAMP lamp
#define LAMP_DIR lampD
#define SECONDS cam.w
#define PLAIN (1.-opt.x)
#define TILE(uv,l,a,b) textureGrad(tA,vec3((uv),float(l)),a,b).rgb
#define BUMPS(uv,l,a,b) textureGrad(tN,vec3((uv),float(l)),a,b).rgb
#define ATLAS(uv,l,a,b) textureGrad(tX,vec3((uv),float(l)),a,b)
#define NOISE(p) texture(tQ,(p))
#define NOISEG(p,a,b) textureGrad(tQ,(p),a,b)
#define SKY(d,l) textureLod(tE,d,l).rgb
#define AT(p) vec2((p).x+614.4,614.4-(p).y)/1228.8
#define ROOF_MAP(p,a,b) FromSRGB(textureGrad(tR,AT(p),(a)*vec2(1.,-1.)/1228.8,(b)*vec2(1.,-1.)/1228.8).rgb)
#define GROUND_MAP(p) FromSRGB(texture(tB,AT(p)).rgb)
#define CLASSES1(p) texture(t1,AT(p)).rgb
#define CLASSES2(p) texture(t2,AT(p)).rgb
uniform sampler2DArray tA,tN,tX;uniform sampler2D tR,tB,t1,t2;
'''
G='vec3 gam(vec3 c){return pow(c,vec3(.4545));}'
OBJ='''in vec3 vW,vN;in vec2 vU;in vec4 vC;flat in uint vM;flat in vec4 vT;out vec4 o;uniform int uCut;
void main(){vec3 N=normalize(vN);if(uCut==1&&!gl_FrontFacing)N=-N;vec4 c=TownColour(vW,N,vU,vC,int(vM),vT,shadow(vW,N),uCut);if(uCut==1&&c.a<.04)discard;o=vec4(gam(c.rgb),uCut==1?c.a:1.);}'''
GND='''in vec3 vW,vN;flat in float vK;out vec4 o;void main(){vec3 N=normalize(vN);o=vec4(gam(GroundColour(vW,N,vK,shadow(vW,N))),1.);}'''
def patch(js):
    def sub(name,body):
        nonlocal js
        i=js.index('const '+name+'=HEAD+LIGHT+`');j=js.index('`;',i)+2;js=js[:i]+'const '+name+'=HEAD+LIGHT+UNITY+`'+body+'`;'+js[j:]
    code=(MAC+inc+G).replace('\\','\\\\').replace('`','\\`')
    js=js.replace('const VS_OBJ=','const UNITY=`'+code+'`;\nconst VS_OBJ=',1);sub('FS_OBJ',OBJ);sub('FS_GND',GND)
    # leaves and cards keep their own coverage code and only take the lighting from the include
    a='uniform sampler2D tL,tLN;uniform int uA2C;';assert a in js
    i=js.index('const FS_FOL=HEAD+LIGHT+`');j=js.index('`;',i);f=js[i:j];k=f.index(' vec3 alb=t.rgb*mix(');f=f[:k].replace('HEAD+LIGHT+`','HEAD+LIGHT+UNITY+`')+' float sh=shadow(vW,leaf?sun.xyz:normalize(vN));vec2 bd=leaf?texture(tLN,vU).rg*2.-1.:vec2(0.);o=vec4(gam(LeafColour(vW,vN,t.rgb,bd,vC,vT,vF>1.5?vF-1.:0.,sh)),uA2C==1?a:1.);}';js=js[:i]+f+js[j:]
    i=js.index('const FS_IMP=HEAD+LIGHT+`');j=js.index('`;',i);f=js[i:j];k=f.index('vec3 F=vec3(vR.z');f=f[:k].replace('HEAD+LIGHT+`','HEAD+LIGHT+UNITY+`')+'vec3 tx=t.rgb/max(t.a,.05);float sh=distance(vW,cam.xyz)<split.z?shadow(vW+vec3(0.,.4,0.),sun.xyz):1.;o=vec4(gam(CardColour(vW,tx*tx,q,vR.xyz,vT,vH,sh)),uA2C==1?a:1.);}';js=js[:i]+f+js[j:]
    return js
js=open(web+'/src/shaders.js',encoding='utf-8').read();page=open(web+'/view.html',encoding='utf-8').read();new=page.replace('<script src=src/shaders.js></script>','<script src=unity_shaders.js></script>');assert new!=page;JS=patch(js).encode()
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
    def do_GET(s):
        b={'/unity.html':new.encode(),'/unity_shaders.js':JS}.get(s.path)
        if b is None:return super().do_GET()
        s.send_response(200);s.send_header('Content-Type','text/html' if s.path.endswith('html') else 'text/javascript');s.send_header('Content-Length',str(len(b)));s.end_headers();s.wfile.write(b)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=web));threading.Thread(target=srv.serve_forever,daemon=True).start()
V=[(217,-352,340,4),(60,372,20,6),(146,-200,0,4),(-150,318,250,4),(300,60,40,3),(20,300,200,5)];P={}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/google-chrome'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    for n in('view.html','unity.html'):
        pg=b.new_page(viewport={'width':800,'height':450});pg.on('pageerror',lambda e:print('ERR',str(e)[:2500]));pg.goto(f'http://127.0.0.1:{srv.server_port}/{n}');pg.set_default_timeout(300000)
        try:pg.evaluate('boot(2,true)')
        except Exception as e:print('SHADER ERROR',str(e)[:3000]);sys.exit(1)
        P[n]=[]
        for v in V:
            r=pg.evaluate(f'view({v[0]},{v[1]},{v[2]},{v[3]},1.7,62)');P[n].append(cv2.imdecode(np.frombuffer(pg.screenshot(type='png',timeout=120000),np.uint8),1))
            if r['e']:print('GL error',r['e'])
        pg.close()
    b.close()
bad=0
for i,(a,c) in enumerate(zip(P['view.html'],P['unity.html'])):
    d=np.abs(cv2.GaussianBlur(a,(0,0),1.5).astype(float)-cv2.GaussianBlur(c,(0,0),1.5).astype(float)).max(2);m,q=d.mean(),np.percentile(d,99);bad+=m>4;print(f'view {V[i]}: mean difference {m:.2f} of 255, 99 % below {q:.0f}')
cv2.imwrite(out,np.vstack([np.hstack([cv2.resize(x,(640,360),interpolation=3) for x in q]) for q in zip(P['view.html'],P['unity.html'])]),[1,88]);print('PASS' if not bad else 'FAIL');sys.exit(bool(bad))
