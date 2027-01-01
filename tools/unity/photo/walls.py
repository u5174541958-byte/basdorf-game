"""Photo textures of walls, roofs, wood and metal -> walls_*.bpk. tA: every layer has the mean 1/4, the colour of a house comes from the map; tN: normal, roughness, shade; tRoof: roof tiles."""
import sys,os,numpy as np,multiprocessing as mp
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ground import *
W=['a:Plaster002','p:red_brick_03','p:brick_wall_10','a:RoofingTiles012B','p:bitumen','p:box_profile_metal_sheet','a:Concrete034','p:wood_plank_wall','a:WoodSiding009','p:corrugated_iron_02','p:concrete_pavers','p:concrete_pavers_02','a:PavingStones070','a:Asphalt031','a:Grass004','a:Ground023','a:Gravel035','a:Ground062S','p:pine_bark','p:roof_slates_03']
CON={0:.55,3:1.,6:.7,7:.8,8:.8}
R=[('a:RoofingTiles012B',.75),('a:RoofingTiles013B',.45),('a:RoofingTiles015B',.5),('p:clay_roof_tiles_03',.7)]
def wall(j):
    kind,i,w=j;s=W[i] if kind=='w' else R[i][0];own=1. if kind=='w' else R[i][1];o=tuned(s,(.25,.25,.25),1.,CON.get(i,1.) if kind=='w' else 1.)
    if kind=='r':
        l=(o['rgb']@np.array([.2126,.7152,.0722],np.float32))[...,None];o['rgb']=o['rgb']*own+l*(1-own)
    if w=='A':d,n=chain(np.concatenate([np.clip(o['rgb'],0,1),o['h'][...,None]],-1).astype(np.float32)[::-1],True)
    else:d,n=chain(np.stack([o['n'][...,0],o['n'][...,1],o['r'],o['ao']],-1).astype(np.float32)[::-1],False)
    p=deflate(d);name=('tA' if w=='A' else 'tN') if kind=='w' else 'tRoof'+w;return f'{name}.{i}',len(d),p,(1024,1024,n,(3 if w=='A' else 2)|1<<8|16<<16)
if __name__=='__main__':
    out=sys.argv[1] if len(sys.argv)>1 else PACKS
    with mp.Pool(2) as P:Q=P.map(wall,[('w',i,w) for i in range(len(W)) for w in 'AB']+[('r',i,w) for i in range(len(R)) for w in 'AB'],chunksize=1)
    k=0;pk=Pak()
    for n,rs,d,m in Q:
        if pk.n+len(d)>21e6:print('walls',k,pk.write(out+f'walls_{k}.bpk'));k+=1;pk=Pak()
        pk.E.append((n,rs,len(d),pk.n,1,m));pk.D.append(d);pk.n+=len(d);e=-pk.n%8;pk.D.append(b'\0'*e);pk.n+=e
    print('walls',k,pk.write(out+f'walls_{k}.bpk'))
