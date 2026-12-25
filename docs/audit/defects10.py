"""DEFECTS.csv of 0.10: what the second inspection found, one line for every place that has a position.   defects10.py out.csv
Lists come from the tools: roof2026_log.json (roofs), pipes_first.json (downpipes), orient.py (gates and furniture); places that only have a number are described in QA_REPORT.md"""
import sys,json,csv,math;sys.path[:0]=['/home/claude/v11/gen'];import numpy as np
from base import *
import orient,survey
D='/home/claude/v11/data/';rows=[];put=lambda k,x,z,what,why,fix,now:rows.append([k,round(float(x),1),round(float(z),1),what,why,fix,now])
RF=json.load(open(D+'roof2026.json'));L=json.load(open(D+'roof2026_log.json'));pos={r[0]:(r[1],r[2]) for r in L};now={r[0].split()[-1]:r for r in json.load(open(D+'roofshape.json'))}
for r in L:
    if r[8]:put('Крыша неверной формы',r[1],r[2],f'дом {r[0]}: {r[3]:.0f} м² крыши отличались от съёмки больше чем на 1 м','официальная модель LoD2 старше дома или упрощает его','крыша построена по bDOM 2026',f'осталось {r[4]:.0f} м²')
from ground import lod2_raw
P={b['id'][-9:]:b['c'] for b in lod2_raw()}
for i,m in RF['shift'].items():put('Крыша не на своей высоте',*P.get(i,(0,0)),f'дом {i}: {-m:+.2f} м к съёмке','неточность LoD2','крыша сдвинута целиком','в пределах 0,3 м')
for j,q in RF['shed'].items():
    e=poi['extra'][int(j)] if int(j)<10000 else json.load(open(DATA+'osm_only.json'))[int(j)-10000];put('Сарай: высота или форма',e['c'][0],-e['c'][1],f'сарай {j}','высота считалась над землёй в середине','измерен заново' if 'R' in q else f"сдвинут на {q['dy']:+.2f} м",'')
for j in(308,334):e=poi['extra'][j];put('Сарай на месте поезда',e['c'][0],-e['c'][1],f'сарай {j} длиной {e["L"]:.0f} м','поезд снят дважды: как поезд и как сарай','сарай удалён','нет')
for n,x,y,z,h in json.load(open(D+'pipes_first.json')):
    if n!='Netto':put('Обрезок водосточной трубы',x,z,n,'труба ниже скрыта крышей пристройки','труба кончается на крыше ниже или убрана','нет')
orient.GATES.clear();old=poi['poi'];new=orient.run(old)
for x,z,t in orient.GATES:
    if max(abs(x),abs(z))<498:put('Ворота посреди проезда',x,z,'ворота из OpenStreetMap','угол был случайным, забора рядом нет','убраны, в списке фото','ждёт фото')
o={p['p'][0]*1e4+p['p'][1]:p for p in old}
for p in new:
    q=o[p['p'][0]*1e4+p['p'][1]]
    if q['id']!=p['id'] and p['t'].get('amenity') not in('waste_basket','clock') and max(map(abs,p['p']))<498:put('Предмет под случайным углом',p['p'][0],-p['p'][1],next(p['t'][k] for k in('amenity','barrier','information','highway') if k in p['t']),'угол брался из номера объекта','повёрнут к дорожке или фонтану','нет')
left={r[0]:r for r in json.load(open(D+'slits_now.json'))}
for n,a,l,w,p in json.load(open(D+'slits_first.json')):
    if max(abs(p[0]),abs(p[2]))<520:put('Щель на углу дома',p[0],p[2],f'{n}: до {w*1000:.0f} мм, длина {l:.1f} м','при устранении мерцания стена сдвигалась на 2 см, соседняя не шла следом','соседние стены идут следом, торцы закрыты',f'до {left[n][3]*1000:.0f} мм, длина {left[n][2]:.1f} м' if n in left else 'нет')
rows.sort(key=lambda r:(r[0],r[2],r[1]))
with open(sys.argv[1],'w',newline='',encoding='utf-8-sig') as f:w=csv.writer(f,delimiter=';');w.writerow(['№','дефект','X','Z','где и что','причина','исправление','осталось']);w.writerows([[i+1,*r] for i,r in enumerate(rows)])
import collections;c=collections.Counter(r[0] for r in rows);print(len(rows),dict(c));json.dump(dict(c),open(D+'defects10.json','w'),ensure_ascii=False)
