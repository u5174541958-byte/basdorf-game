"""how much memory the browser game takes: every texture, buffer and render target, JavaScript heap and array buffers, and the real size of the browser processes.
usage: memory.py [web folder] [levels, e.g. 1 or 0123] [seconds of play]"""
import sys,os,time,threading,http.server,functools,json,subprocess
from playwright.sync_api import sync_playwright
WEB=sys.argv[1] if len(sys.argv)>1 else '/home/claude/v11/publish';LV=[int(c) for c in(sys.argv[2] if len(sys.argv)>2 else '1')];SEC=float(sys.argv[3]) if len(sys.argv)>3 else 20
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory=WEB));threading.Thread(target=srv.serve_forever,daemon=True).start()
HOOK=r"""
(()=>{const P=WebGL2RenderingContext.prototype,M=window.__mem={tex:new Map(),buf:new Map(),rb:new Map(),up:0,peak:0,calls:0};const bpp={};const g=P;
const size=f=>({[g.RGBA8]:4,[g.SRGB8_ALPHA8]:4,[g.RGB565]:2,[g.R11F_G11F_B10F]:4,[g.DEPTH_COMPONENT24]:4,[g.RGBA]:4,[g.RGB]:4,[g.RGBA4]:2,[g.RGB5_A1]:2,[g.R8]:1,[g.RG8]:2,[g.DEPTH_COMPONENT16]:2,[g.RGBA32UI]:16,[g.RG32UI]:8,[g.RGBA32F]:16,
 0x93B0:1,0x93D0:1,0x9274:.5,0x9275:.5,0x9278:1,0x9279:1,0x9272:1,0x9270:.5}[f]||4);
const sum=()=>{let t=0;for(const m of[M.tex,M.buf,M.rb])for(const v of m.values())t+=v.b;M.peak=Math.max(M.peak,t);return t};M.sum=sum;
const cur=(gl,t)=>gl.getParameter({[gl.TEXTURE_2D]:gl.TEXTURE_BINDING_2D,[gl.TEXTURE_2D_ARRAY]:gl.TEXTURE_BINDING_2D_ARRAY,[gl.TEXTURE_CUBE_MAP]:gl.TEXTURE_BINDING_CUBE_MAP}[t]);
const wrap=(n,f)=>{const o=P[n];P[n]=function(...a){const r=o.apply(this,a);try{f(this,a)}catch(e){}return r}};
const mip=(w,h,l,b)=>{let s=0;for(let i=0;i<l;i++){s+=Math.max(1,w>>i)*Math.max(1,h>>i)*b}return s};
wrap('texStorage2D',(gl,[t,l,f,w,h])=>{M.tex.set(cur(gl,t),{b:mip(w,h,l,size(f))*(t==gl.TEXTURE_CUBE_MAP?6:1),n:`${w}x${h} ${t==gl.TEXTURE_CUBE_MAP?'cube':''} 0x${f.toString(16)}`});sum()});
wrap('texStorage3D',(gl,[t,l,f,w,h,d])=>{M.tex.set(cur(gl,t),{b:mip(w,h,l,size(f))*d,n:`${w}x${h}x${d} 0x${f.toString(16)}`});sum()});
wrap('texImage2D',(gl,a)=>{const t=a[0],f=a[2],w=a.length>6?a[3]:a[5].width,h=a.length>6?a[4]:a[5].height;const k=cur(gl,t);M.tex.set(k,{b:w*h*size(f),n:`${w}x${h} 0x${f.toString(16)}`,w,h,f});sum()});
wrap('generateMipmap',(gl,[t])=>{const v=M.tex.get(cur(gl,t));if(v&&v.w&&!v.m){v.b*=4/3;v.m=1}sum()});
wrap('deleteTexture',(gl,[t])=>M.tex.delete(t));wrap('deleteBuffer',(gl,[t])=>M.buf.delete(t));wrap('deleteRenderbuffer',(gl,[t])=>M.rb.delete(t));
wrap('bufferData',(gl,a)=>{const n=typeof a[1]=='number'?a[1]:a[1].byteLength;const k=gl.getParameter({[gl.ARRAY_BUFFER]:gl.ARRAY_BUFFER_BINDING,[gl.ELEMENT_ARRAY_BUFFER]:gl.ELEMENT_ARRAY_BUFFER_BINDING,[gl.UNIFORM_BUFFER]:gl.UNIFORM_BUFFER_BINDING,[gl.PIXEL_PACK_BUFFER]:gl.PIXEL_PACK_BUFFER_BINDING,[gl.PIXEL_UNPACK_BUFFER]:gl.PIXEL_UNPACK_BUFFER_BINDING}[a[0]]);M.buf.set(k,{b:n,n:'buffer'});M.up+=n;M.calls++;sum()});
wrap('bufferSubData',(gl,a)=>{M.up+=a.length>4&&a[4]?a[4]*a[2].BYTES_PER_ELEMENT:a[2].byteLength});
wrap('renderbufferStorageMultisample',(gl,[t,n,f,w,h])=>{M.rb.set(gl.getParameter(gl.RENDERBUFFER_BINDING),{b:w*h*size(f)*n,n:`${w}x${h} rb x${n}`});sum()});
wrap('renderbufferStorage',(gl,[t,f,w,h])=>{M.rb.set(gl.getParameter(gl.RENDERBUFFER_BINDING),{b:w*h*size(f),n:`${w}x${h} rb`});sum()});
})()"""
def procs(root):
    o={}
    try:kids=subprocess.run(['ps','-eo','pid,ppid,args'],capture_output=True,text=True).stdout.split('\n')
    except Exception:return o
    for l in kids:
        if 'chrome' not in l:continue
        k='gpu' if '--type=gpu-process' in l else 'page' if '--type=renderer' in l else None
        if not k:continue
        try:
            s=open(f'/proc/{int(l.split()[0])}/status').read();r=[int(next(x for x in s.split('\n') if x.startswith(n)).split()[1])/1024 for n in('VmRSS:','VmHWM:')];a=o.get(k,(0,0))
            if r[0]>a[0]:o[k]=(round(r[0]),round(r[1]))
        except Exception:pass
    return o
with sync_playwright() as p:
    for q in LV:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
        cx=b.new_context(viewport={'width':1180,'height':820},device_scale_factor=2,has_touch=True,is_mobile=True,user_agent='Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1');pg=cx.new_page();pg.set_default_timeout(600000);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:200]))
        pg.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',%d)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}"%q+';'+(open('/home/claude/v11/audit/astc_emu.js').read() if os.environ.get('EMU') else '')+HOOK);cd=cx.new_cdp_session(pg);t=time.time();pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html');pg.wait_for_function("document.querySelector('#load').hidden||document.querySelector('#again')",polling=200);print(f'== level {q}: loaded in {time.time()-t:.1f} s',pg.evaluate("document.querySelector('#again')?document.querySelector('#msg').textContent:''"))
        def show(w):
            h=cd.send('Runtime.getHeapUsage');m=pg.evaluate("(()=>{const M=__mem,g=[...M.tex.values()].sort((a,b)=>b.b-a.b);const s=m=>[...m.values()].reduce((a,v)=>a+v.b,0)/1048576;return{tex:s(M.tex),buf:s(M.buf),rb:s(M.rb),peak:M.peak/1048576,up:M.up/1048576,calls:M.calls,list:g.map(v=>[v.n,+(v.b/1048576).toFixed(1)]),cv:[document.querySelector('#c').width,document.querySelector('#c').height],at:G.gl.getContextAttributes()}})()")
            w_,h_=m['cv'];at=m['at'];fb=w_*h_*(12+(36 if at['antialias'] else 4 if at['depth'] else 0))/1048576      # three pictures for the display, plus smooth edges and depth if the browser keeps them
            print(f"  {w}: textures {m['tex']:.0f} + buffers {m['buf']:.0f} + screen {w_}x{h_} {fb:.0f} = {m['tex']+m['buf']+m['rb']+fb:.0f} MB graphics (peak {m['peak']+fb:.0f}); JS heap {h['usedSize']/1048576:.0f} + arrays {h.get('backingStorageSize',0)/1048576:.0f} MB; processes rss/peak {procs(0)}; uploaded {m['up']:.0f} MB in {m['calls']} calls");return m
        m=show('after loading');print('   ',[f'{n} {b}' for n,b in m['list'] if b>=2])
        if not SEC:print('  errors',er);b.close();continue
        pg.evaluate("document.querySelector('#go').click()")
        t=time.time();n=pg.evaluate("""(S=>{let n=0;const p=game.p;let k=0;const T=performance.now();while(performance.now()-T<S*1000){game.keys.add('KeyW');game.keys.add('ShiftLeft');for(let i=0;i<30;i++)game.step(1/60);game.keys.clear();game.pose();if(n%8==0){const a=n*.7,r=180+120*Math.sin(n*.13);p.x=Math.cos(a)*r;p.z=Math.sin(a)*r;p.y=G.ground(p.x,p.z)+.3;game.yaw=a}G.resize(.25);G.frame(game.camera(.5),.5);G.gl.readPixels(0,0,1,1,G.gl.RGBA,G.gl.UNSIGNED_BYTE,new Uint8Array(4));n++}return n})""",SEC) if SEC else 0;m=show(f'after {n} frames')
        print('  errors',er);b.close()
