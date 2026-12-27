"""One-file offline demo for desktop WebGL 2, built entirely from the distributed parts."""
import json,base64,sys
from pathlib import Path
w=Path(__file__).resolve().parents[1]/'browser'
s=(w/'north.html').read_text();i=s.index('if(!window.__noboot)start(')+len('if(!window.__noboot)start(')
m,n=json.JSONDecoder().raw_decode(s[i:])
files=[m['tex'][0],m['core'][0],*[p[2] for p in m['pics']]]+[v[t] for v in m['chunks'].values() for t in (0,3)]
m.update(start=[-155.35,950,-11],car=[-158.75,950,-11])
s=s[:i]+json.dumps(m,ensure_ascii=False,separators=(',',':'))+s[i+n:]
s=s.replace("'basdorf.'+k","'basdorf.north.offline.'+k")
parts=json.dumps({f:base64.b64encode((w/f).read_bytes()).decode() for f in files},separators=(',',':'))
script=r"""<script>
(()=>{const assets=ASSETS;window.fetch=async input=>{
 const k=String(input).replace(/^\.\//,'');if(!Object.hasOwn(assets,k))throw Error(k);
 const data=assets[k];let a;if(Uint8Array.fromBase64)a=Uint8Array.fromBase64(data);else{let b=atob(data);a=new Uint8Array(b.length);for(let i=0;i<b.length;i++)a[i]=b.charCodeAt(i)}
 return new Response(a,{headers:{'Content-Type':k.endsWith('.webp')?'image/webp':'application/octet-stream'}})
}})();
</script>""".replace('ASSETS',parts)
Path(sys.argv[1]).write_text(s.replace('<script>',script+'<script>',1))
