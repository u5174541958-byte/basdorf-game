# 2.0.6: coloured instances, version
import sys,re
D=sys.argv[1] if len(sys.argv)>1 else '/home/claude/w206/browser-2.0.2/dist/'
s=open(D+'index.html',encoding='utf8').read()
def once(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:160]);s=s.replace(a,b)
# plants of the photo layer may carry a colour of their own (purple-leaved plums, red maple); the others get the same spread as the trees of the map
once("for(let [mi,x,y,z,yaw,sx,sy,sz] of env){","for(let [mi,x,y,z,yaw,sx,sy,sz,tr=1,tg=1,tb=1] of env){")
once("t.push(x,y,z,yaw,sx,sy,sz,1,1,1,0)}","t.push(x,y,z,yaw,sx,sy,sz,tr,tg,tb,0)}")
# four more streets that look like their photos
once("  ['realHall',0,540,440,-34,2,[551,425,-34]]\n","  ['realHall',0,540,440,-34,2,[551,425,-34]],\n  ['realDamm',0,-334.5,17,-58,1,[-329,33,17]],\n  ['realWall',0,-271,246,120,0,[-277,240,17]],\n  ['realRuest',0,13,17,80,1,[23,19,80]],\n  ['realNelk',0,497,-205,257,1,[506,-203,257]],\n  ['realTram',0,-261.5,28,48,1,[-268,20,40]]\n")
i=s.index('<button class="b" id="realHall"');j=s.index('</button>',i)+9
s=s[:j]+''.join(f'<button class="b" id="{k}" style="grid-column:auto">{t}</button>' for k,t in(('realDamm','Mühlenbecker Damm'),('realWall','Стена с граффити'),('realRuest','Rüsternstraße'),('realNelk','Nelkenstraße'),('realTram','Трамваи у депо')))+s[j:]
once("У 261 участка забор такой, как на открытых уличных фото.","У 375 участков из 889 забор или открытый въезд такой, как на открытых уличных фото.")
once("Фасады, вывески и свет: цвета 186 домов и 160 крыш, вывески, баннеры, флаги, ограждения и старый пост NEB перенесены","Фасады, вывески и свет: цвета 272 домов и 245 крыш, вывески, баннеры, флаги, ограждения, кирпичная стена с граффити у вокзала и старый пост NEB перенесены")
once("Недостающие деревья вдоль улиц поставлены по модели высот от 1 мая 2026 года (© GeoBasis-DE/LGB, dl-de/by-2-0, данные изменены).","Недостающие деревья поставлены на всей карте по модели высот от 1 мая 2026 года (© GeoBasis-DE/LGB, dl-de/by-2-0, данные изменены); породы угаданы, кроме тех, что видны на фото. Модели деревьев и кустов сделаны для игры заново.")
once("Модели деревьев и кустов сделаны для игры заново. Придуманы","Модели деревьев и кустов сделаны для игры заново. Около 60 построек, которых на карте не было, и настоящая высота ещё шести домов взяты из той же съёмки: место, размер и крыша измерены, стены, окна и двери придуманы. Старые трамваи у депо стоят на снимке, их раскраска придумана. Придуманы")
once("точные места 302 новых фонарей.","точные места 301 нового фонаря.")
# a part of the map without any house of its own still gets the added buildings, signs and lamps
once("if(!n&&!extra.length)return null;const b=new ArrayBuffer(n*20)","if(!n&&!extra.length&&!Real.has(p.k,!!J.a.wr)&&!Lite.has(p.k,!!J.a.wr))return null;const b=new ArrayBuffer(n*20)")
# a street tree stands at the old viewpoint of the crossing now
once("['roadZebra',107.9,99.2,-53.0,2,","['roadZebra',107.5,104.5,-78,1,")
# houses with a wrong height lose their old body, near and far
once("let ix=inIndex(J.get('si')),buf=b;","let ix=inIndex(J.get('si')),buf=b;Real.hide(p,!!J.a.wr,ix);")
s=s.replace('2.0.5 WEB PREVIEW','2.0.6 WEB PREVIEW').replace('2.0.5 Web Preview','2.0.6 Web Preview').replace('Technical 2.0.5 — Web Preview','Technical 2.0.6 — Web Preview')
s=re.sub(r'\.js\?v=205','.js?v=206',s)
open(D+'index.html','w',encoding='utf8').write(s);print('patched 2.0.6',s.count('2.0.6'),s.count('2.0.5'))
