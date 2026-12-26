"""Combine the original page and new BDC2 parts without touching the old distribution."""
from get import *
import shutil,gzip
from PIL import Image
web=root/'browser';data=cache/'work0_1000';folder=data/'map'
s=(web/'index.html').read_text();i=s.index('if(!window.__noboot)start(')+len('if(!window.__noboot)start(')
m,n=json.JSONDecoder().raw_decode(s[i:]);q=json.loads((folder/'map.json').read_text())
assert not set(m['chunks']).intersection(q['chunks']) and q['zone']==[[0,1]]
assert gzip.decompress((web/m['core'][0]).read_bytes())==gzip.decompress((folder/'core.bin').read_bytes())
for r in q['chunks'].values():
 for file in (r[0],r[3]):
  src=folder/file;dst=web/file
  assert not dst.exists() or src.read_bytes()==dst.read_bytes()
  if not dst.exists():shutil.copyfile(src,dst)
m['chunks'].update(q['chunks']);m['streets']+=q['streets'];m['zone']+=[[0,1]];m['limits']+=[[-500,500,500,1500]]
Image.open(data/'map.png').save(web/'north.webp',quality=88)
m['pics']=[[0,1,'north.webp']]
s=s[:i]+json.dumps(m,ensure_ascii=False,separators=(',',':'))+s[i+n:]
s=s.replace('ALPHA 0.11.0','NORTH 1.1 RC').replace('Alpha 0.11.0','North 1.1 RC').replace('Участок 1 × 1 км.','Участок 1 × 2 км. Северные фасады приблизительные.')
s=s.replace("gl.getExtension('WEBGL_compressed_texture_astc')","(()=>{const e=gl.getExtension('WEBGL_debug_renderer_info');return e&&/SwiftShader|llvmpipe|softpipe/i.test(gl.getParameter(e.UNMASKED_RENDERER_WEBGL))?null:gl.getExtension('WEBGL_compressed_texture_astc')})()")
(web/'north.html').write_text(s)
