"""page.html + src/*.js -> web/index.html with everything inline; data files stay separate"""
import os,re,sys
W='/home/claude/v10/web/';h=open(W+'page.html').read();js=[open(W+'src/'+f).read() for f in('shaders.js','inflate.js','engine.js','game.js')]
def slim(s):     # drops comment lines outside of template strings, keeps the rest untouched
    o=[];t=0
    for l in s.split('\n'):
        if not t%2 and re.match(r'\s*//',l):continue
        o.append(l);t+=l.count('`')
    return '\n'.join(o)
f=','.join(f"{{url:'{n}',size:{os.path.getsize(W+n)}}}" for n in('world.bin','tex.bin'))
open(W+'index.html','w').write(h.replace('<!--SCRIPTS-->','<script>\n'+'\n'.join(slim(j) for j in js)+f'\nif(!window.__noboot)start([{f}])\n</script>'));print('index.html',os.path.getsize(W+'index.html'))
