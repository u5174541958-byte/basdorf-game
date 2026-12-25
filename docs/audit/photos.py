"""chooses openly licensed street photos (KartaView, CC BY-SA 4.0) over the map, loads them and puts the game view from the same place beside them.
photos.py pick [spacing]   -> data/photo_pick.json      photos.py load      photos.py pairs from to out.jpg cols"""
import json,sys,base64,os,urllib.request,math,time,threading,http.server,functools,numpy as np,cv2
K='/home/claude/geo/karta/';R='/home/claude/v11/'
def cdn(p,k='lth'):return 'https://cdn.kartaview.org/pr:sharp/'+base64.urlsafe_b64encode(p['u'].replace('{{sizeprefix}}',k).encode()).decode().rstrip('=')
def fetch(p,k='lth'):
    f=f"{K}img/{p['id']}_{k}.jpg"
    if os.path.exists(f):return f
    for t in range(3):
        try:
            b=urllib.request.urlopen(urllib.request.Request(cdn(p,k),headers={'User-Agent':'BasdorfGame/0.10 (open data map project)'}),timeout=40).read();open(f,'wb').write(b);return f
        except Exception as e:err=e;time.sleep(1+t)
    print('fail',p['id'],str(err)[:80]);return None
if __name__=='__main__':
    c=sys.argv[1]
    if c=='pick':
        s=float(sys.argv[2]) if len(sys.argv)>2 else 18.;P=json.load(open(K+'photos.json'));B={}
        for p in P:
            if p['proj']!='PLANE' or abs(p['x'])>505 or abs(p['z'])>505:continue
            k=(round(p['x']/s),round(p['z']/s),int(((p['h']+22.5)%360)//90));v=(p['d'],int(p['w']))
            if k not in B or v>(B[k]['d'],int(B[k]['w'])):B[k]=p
        L=sorted(B.values(),key=lambda p:(p['s'],p['i']));json.dump(L,open(R+'data/photo_pick.json','w'));print(len(L),'photos');import collections;print(collections.Counter(p['d'][:4] for p in L))
    if c=='load':
        from concurrent.futures import ThreadPoolExecutor
        L=json.load(open(R+'data/photo_pick.json'))
        with ThreadPoolExecutor(6) as ex:r=list(ex.map(fetch,L))
        print(sum(x is not None for x in r),'of',len(L))
