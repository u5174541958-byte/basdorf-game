"""one common floor level for buildings that belong together (row houses, shops, station)"""
from ground import *
G=dict(nordzeile=[(28,462),(88,470),(95,400),(70,345),(45,345),(20,440)],suedzeile=[(62,372),(112,345),(134,310),(94,304),(60,352)],rewe=[(165,-300),(300,-250),(310,-330),(180,-372)],bahnhof=[(-186,340),(-158,340),(-160,240),(-190,240)],vorplatz11=[(-150,300),(-95,325),(-95,345),(-152,340)]) if HOME else {}
if __name__=='__main__':
    g=np.load(RASTER+'g.npy')-H0;o=[]
    for n,p in G.items():
        y=[]
        for b in lod2():
            if cv2.pointPolygonTest(np.array(p,np.float32),tuple(map(float,b['c'])),False)>0:
                for q in b['G']:r,_,_=rs(np.vstack([q,q[:1]])[:,[0,2]],1.);y+=[g[int((HW-c)/.5),int((a+HW)/.5)] for a,c in r]
        if y:o.append(dict(n=n,p=p,y=float(np.median(y))));print(n,len(y),np.percentile(y,[5,50,95]).round(2))
    json.dump(o,open(DATA+'groups.json','w'))
