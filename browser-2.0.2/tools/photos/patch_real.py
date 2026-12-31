# 2.0.5: colours, window dressing and things from the street photos
import sys
D=sys.argv[1] if len(sys.argv)>1 else '/home/claude/w205/browser-2.0.2/dist/'
s=open(D+'index.html',encoding='utf8').read()
def once(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:160]);s=s.replace(a,b)
once('<script src="lite.js?v=205"></script>','<script src="lite.js?v=205"></script><script src="real.js?v=205"></script>')
once("Lite.prep(map)]);","Lite.prep(map),Real.prep(map)]);")
once("Lite.seed(p,!!J.a.wr,b,n);","Lite.seed(p,!!J.a.wr,b,n,J.y);")
once("if(lit)extra.push(lit);\n","if(lit)extra.push(lit);\n  const real=Real.tris(p,!!J.a.wr);p.win=null;if(real)extra.push(real);\n")
once("  Fix.shift(p,!!J.a.wr,buf,buf.byteLength/20-(mend?mend.tri.length*3:0)-(lit?lit.tri.length*3:0),ix);","  const own_=buf.byteLength/20-(mend?mend.tri.length*3:0)-(lit?lit.tri.length*3:0)-(real?real.tri.length*3:0);Fix.shift(p,!!J.a.wr,buf,own_,ix);Real.paint(p,!!J.a.wr,buf,own_);")
once("  if(typeof Lite!=='undefined')Lite.solid(p.k,put);\n","  if(typeof Lite!=='undefined')Lite.solid(p.k,put);\n  if(typeof Real!=='undefined')Real.solid(p.k,put,seg);\n")
once("...Lite.inst(p.k),","...Lite.inst(p.k),...Real.inst(p.k),")
once("if(corrected(mi,i*11)&&","if(corrected(mi,i*11)&&!Real.gone(p.k,mi,D[i*11],D[i*11+2])&&")
once("Yards.noCar(p.k,D[i],D[i+2]))return false;\n","Yards.noCar(p.k,D[i],D[i+2]))return false;\n   if(id>29&&id<36){const v=Real.move(p.k,D[i],D[i+2]);if(v){if(v[0]>99)return false;D[i]+=v[0];D[i+2]+=v[1]}return true}\n")
once("const x=B[i]+X,y=B[i+1]+Y,z=B[i+2]+Z;if(yards&&Yards.noCar(p.k,x,z))continue;","let x=B[i]+X,z=B[i+2]+Z;const y=B[i+1]+Y;if(yards&&Yards.noCar(p.k,x,z))continue;const mv=typeof Real==='undefined'?null:Real.move(p.k,x,z);if(mv){if(mv[0]>99)continue;x+=mv[0];z+=mv[1]}")
once("Вид заборов, калиток, веранд, балконов и вещей во дворах придуман для игры, это не съёмка настоящих дворов.</p>","У 261 участка забор такой, как на открытых уличных фото. Остальные заборы, калитки, веранды, балконы и вещи во дворах придуманы для игры, это не съёмка настоящих дворов.</p><p>Фасады, вывески и свет: цвета 186 домов и 160 крыш, вывески, баннеры, флаги, ограждения и старый пост NEB перенесены с открытых уличных фото KartaView и Mapillary (CC BY-SA 4.0). Снимки только просмотрены, в игру они не вошли; надписи набраны простым шрифтом. Недостающие деревья вдоль улиц поставлены по модели высот от 1 мая 2026 года (© GeoBasis-DE/LGB, dl-de/by-2-0, данные изменены). Придуманы для игры: какие окна горят, неон, гирлянды, ставни и цветы у домов без фото, точные места 302 новых фонарей.</p>")
grid='<div class="shopLinks" style="grid-template-columns:1fr 1fr">';bt=lambda i,t:f'<button class="b" id="{i}" style="grid-column:auto">{t}</button>'
once('</div></fieldset><button id="driveDemo" class="b">','</div></fieldset><fieldset><legend>Ночные огни</legend>'+grid+bt('nightMarket','Рынок')+bt('nightNetto','Вывески')+bt('nightHomes','Гирлянды')+bt('nightLamps','Фонари')+'</div></fieldset><fieldset><legend>Дома как на фото</legend>'+grid+bt('realBuchen','Buchenstraße')+bt('realErlen','Erlenstraße')+bt('realWald','Waldheimstraße')+bt('realHall','Старый цех')+'</div></fieldset><button id="driveDemo" class="b">')
once(" window.basdorfSunset=()=>set(1);\n"," window.basdorfSunset=()=>set(1);\n window.basdorfTime=k=>set(k);\n")
once(" $('#sunsetVilla').onclick="," for(const [id,time,x,z,yaw,up,car] of [\n  ['nightMarket',2,176.5,102.5,48,3,[113,114,80]],\n  ['nightNetto',2,60,376,34,4,[70.2,258.6,-16.7]],\n  ['nightHomes',2,51.1,125.2,18,4,[28,120.5,76]],\n  ['nightLamps',2,152.6,390.7,-19,3,[158.4,373.9,-19]],\n  ['realBuchen',0,-5.6,-404,-3,1,[-4.6,-424,-3]],\n  ['realErlen',0,22,122.2,76,1,[2,116.6,76]],\n  ['realWald',0,262,361,-59,2,[280,351.5,-62]],\n  ['realHall',0,540,440,-34,2,[551,425,-34]]\n ])$('#'+id).onclick=()=>{if(!busy){window.basdorfTime(time);travelTo(x,z,yaw,car,true,up)}};\n $('#sunsetVilla').onclick=")
open(D+'index.html','w',encoding='utf8').write(s);print('photo layer patched')
