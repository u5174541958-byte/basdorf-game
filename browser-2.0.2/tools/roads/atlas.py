# renders the atlas in Chrome and writes road-signs.webp and cells.json
import base64,json,sys,cv2,numpy as np
from playwright.sync_api import sync_playwright
D='/home/claude/rd/';NAMES=json.load(open(D+'names.json'));F=D+'font/node_modules/@fontsource/'
css=''.join(f"@font-face{{font-family:'{n}';font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(open(F+p+f'/files/{p}-latin-{w}-normal.woff2','rb').read()).decode()}) format('woff2')}}" for n,p in(('DINish','dinish'),('DINish Condensed','dinish-condensed')) for w in(500,600,700,800))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);g=b.new_page();er=[];g.on('pageerror',lambda e:er.append(str(e)))
    g.set_content(f"<style>{css}</style><script>window.NAMES={json.dumps(NAMES)}</script><p style=\"font-family:'DINish'\">a<b style=\"font-family:'DINish Condensed'\">a</b>");g.evaluate("async()=>{for(const f of['DINish','DINish Condensed'])for(const w of[500,600,700,800])await document.fonts.load(`${w} 20px \"${f}\"`,'ßäöü–1')}");g.add_script_tag(content=open(D+'js/atlas.js').read())
    if er:print(er);sys.exit(1)
    r=g.evaluate('()=>window.go()');b.close()
a=cv2.imdecode(np.frombuffer(base64.b64decode(r['url'].split(',')[1]),np.uint8),1);cv2.imwrite(D+'road-signs.png',a);cv2.imwrite(D+'road-signs.webp',a,[cv2.IMWRITE_WEBP_QUALITY,92]);json.dump(r['cells'],open(D+'cells.json','w'));import os;print('height used',r['used'],'cells',len(r['cells']),'webp',os.path.getsize(D+'road-signs.webp'))
