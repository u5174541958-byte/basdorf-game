"""Step 3 of a new zone: the map itself, nothing made up.   ZONE=0_-1 python3 build.py
Measured and therefore built: terrain, streets with their surfaces, rails, outline, height and roof of every house, roof colours, trees and hedges.
Unknown and therefore left out until there are photos: windows, doors, wall colours, signs, fences, lamps, road markings, parked cars."""
import sys,time,os;T0=time.time();sys.path.insert(0,'/home/claude/v11/gen')
from houses import *
import streets as SV,plants as PL,trees as TR,cars as CA,rail,light,split,finish,closing,chunks
assert not HOME,'the first zone is built by gen/build.py';lap=lambda n:print(f'{time.time()-T0:5.0f}s',n,flush=True)
W=World();T=road_table()
TR.models(W);SV.lamp_models(W);CA.models(W);__import__('person').models(W)                # the same library of models in every zone, in the same order
for i,b in enumerate(B):neutral(W,i,b)
lap('houses')
for j,e in [(j,e) for j,e in enumerate(poi['extra']) if not e['train']]+[(10000+k,e) for k,e in enumerate(json.load(open(DATA+'osm_only.json')))]:shed(W,j,e,plain=True)
lap('structures');rail.railway(W);PL.place(W);W.models['wheel']['n0']=0;lap('rails and plants');print({k:round(v,1) for k,v in W.st.items()})
light.sky(W);AO=np.load(DATA+'ao.npy');np.save(DATA+'T2.npy',np.dstack([np.load(DATA+'T2a.npy'),np.clip(AO*255,0,255).astype(np.uint8)]));split.run(W);finish.run(W);lap('finishing pass')
closing.shade(W,AO);closing.export(W,SV.labels());closing.save(W);chunks.run(*ZONE);lap('parts')
