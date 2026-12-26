"""Tables of the walk videos 12.2026 (see walk11.py). Stations in metres along a street, side L/R seen in its direction."""
from pack import *
STREETS=dict(E=('Erlenstraße',(-150,85),(94,134)),B=('Bahnstraße',(-157,252),(-143,-19)),P=('Prenzlauer Straße',(95,136),(110,35),None,6.5,16.),Q=('Primelstraße',(200,206),(320,278)),W=('Waldheimstraße',(400,398),(90,308)),D=('Dimitroffstraße',(60,305),(-155,262)),X=('Waldheimstraße',(400,398),(500,428)))
WH=(236,236,232);GR=(150,148,142)
HOUSES={}
FENCES=[];PIERS=[];HEDGES=[];OPEN=[];SKIP=set()
# ---------- Erlenstrasse, IMG_1256 2:12-4:44
HOUSES.update(
 cmdt=dict(name='Erlenstrasse 18, Schuppen',kind='shed',wall=((226,222,210),PLASTER),trim=(110,58,42),roof=TILE,w={347:[('timber',(128,66,46))],257:[('timber',(128,66,46))]}),
 cmdN=dict(name='Erlenstrasse 18',wall=((238,236,230),PLASTER),trim=(226,222,214),plinth=(168,164,156),win=[3,1,4],w={347:[(1.1,1.95,1.05,1.25,3),(4.9,1.10,1.05,2.1,52),(6.2,1.95,.75,1.2,3),(9.6,1.95,1.05,1.25,3)]}),
 cme8=dict(name='Erlenstrasse 8',wall=((238,238,234),PLASTER),trim=(96,64,48),plinth=(160,158,152),win=[3,3,4],w={347:[(3.5,1.8,1.1,.97,3),(9.1,1.8,1.0,.95,3)]}),
 cmeK=dict(name='Erlenstrasse 6',skip=('bumps',),sky=[(347,3.4,5.6),(347,7.2,6.1,.9,1.3)],wall=((224,212,190),PLASTER),trim=(70,62,56),plinth=(176,168,150),win=[3,1,4],w={347:[(4.87,1.55,1.15,2.3,52),(8.4,2.45,1.6,1.4,3)],257:[('paint',4.15,99,(238,216,140),PLASTER),(3.7,5.3,.95,1.25,1),(6.3,1.7,.45,1.3,1)]}),
 cmec=dict(name='Erlenstrasse 9',wall=((240,240,236),PLASTER),trim=(150,74,52),plinth=(150,150,146),win=[6,6,15],w={167:[(1.7,2.9,1.05,1.35,6),(2.85,2.9,1.05,1.35,6),('terrace',4.4,-.3,1.15,1.9,'white',(226,226,222)),(5.2,2.25,.95,2.1,6,0),(8.3,2.7,2.0,1.4,6)]}),
 cmeA=dict(name='Erlenstrasse 10',wall=((228,144,64),PLASTER),trim=(236,232,224),plinth=(196,192,184),win=[7,7,1],w={167:[(1.1,2.6,.95,1.3,7),(2.9,2.6,1.15,1.3,7),(1.9,.55,.85,.4,1),('terrace',4.6,8.2,1.2,1.9,'pbrown',(150,96,60)),(6.0,2.3,1.6,2.1,7,0),(9.6,2.6,1.15,1.3,7)]}),
 cmeT=dict(name='Erlenstrasse 11',wall=((198,190,174),PLASTER),trim=(92,66,54),plinth=(142,142,140),win=[1,1,4],w={167:[(2.2,2.6,.95,1.25,1),(-1.75,2.6,.95,1.25,1)],257:[(7.4,2.6,.9,1.25,1)]}),
 cmfa=dict(name='Erlenstrasse 12',wall=((214,226,238),PLASTER),trim=(226,226,222),plinth=(150,152,152),win=[1,1,4],w={167:[(1.9,2.85,.85,1.35,1),(5.4,2.85,.85,1.35,1),(8.9,2.85,.75,1.3,1),(5.2,.62,.9,.5,1)]}),
 cmfl=dict(name='Erlenstrasse 13',wall=((240,208,118),PLASTER),trim=(110,70,54),plinth=(160,96,76),plm=BRICK,win=[6,6,1]),
 cmfs=dict(name='Erlenstrasse 14',wall=((240,232,206),PLASTER),trim=(120,76,58),plinth=(150,148,142),win=[6,15,4],w={167:[(1.5,2.9,1.3,1.25,6),(3.0,2.9,1.1,1.25,6),('terrace',4.6,9.0,1.35,1.4,'pbrown',(156,104,66)),(5.5,2.5,.95,2.1,6,0),(7.6,2.9,1.5,1.25,6)]}),
 cmfE=dict(name='Erlenstrasse 14, Carport',kind='garage',wall=((62,46,38),PLANK),trim=(56,44,38),roof=FELT,open=[167]),
 cmfK=dict(name='Erlenstrasse 15',wall=((204,202,196),PLASTER),trim=(110,70,56),plinth=(140,138,134),win=[0,1,4]),
 cmfS=dict(name='Erlenstrasse 16',wall=((238,230,184),PLASTER),trim=(118,74,72),plinth=(64,66,66),win=[6,6,1],w={167:[(2.2,3.15,.85,1.4,6),(3.45,3.15,.95,1.45,6),(2.7,.75,.8,.45,1),('terrace',4.9,9.6,1.75,1.3,'pbrown',(140,86,56)),(5.7,2.85,.8,2.0,6,0),(9.2,3.1,.85,1.0,6)]}),
 cmf9=dict(name='Erlenstrasse 4',wall=((206,176,146),PLASTER),trim=(70,72,72),plinth=(150,104,86),plm=BRICK,win=[9,10,10],w={347:[(3.1,2.05,.7,.9,10),(6.0,1.95,1.2,1.05,9)]}),
 lU8u=dict(name='Erlenstrasse 3',wall=((236,210,142),PLASTER),trim=(232,232,228),plinth=(150,148,144),win=[1,0,4]),
 cmfv=dict(name='Erlenstrasse 2',wall=((76,58,52),CLINKER),trim=(70,64,62),plinth=(66,50,46),plm=CLINKER,win=[14,3,4],w={347:[(1.6,1.85,.7,1.15,3),(4.6,1.10,1.1,2.1,52),(9.1,1.75,1.9,1.4,3)]}),
 cmfB=dict(name='Erlenstrasse 1',wall=((240,230,206),PLASTER),trim=(196,186,166),plinth=(176,166,148),win=[10,9,10],w={347:[(7.6,1.85,.95,1.2,10),(10.2,1.85,1.0,1.2,10),(12.1,1.85,1.0,1.2,10)]}),
 cmfP=dict(name='Prenzlauer Strasse 50',wall=((236,234,226),PLASTER),trim=(66,62,60),plinth=(120,66,56),win=[6,6,15],w={347:[('slab',0,.35,0,2.6,(158,84,62),BRICK),('slab',-.35,0,0,2.6,(158,84,62),BRICK),(2.4,1.55,1.1,1.2,6),('surr',2.4,1.55,1.1,1.2,(158,84,62)),(5.6,1.55,1.1,1.2,6),('surr',5.6,1.55,1.1,1.2,(158,84,62))]}))
FENCES+=[('E','R',19.3,29.4,'louvre'),('E','R',29.5,31.,'pdark',dict(h=1.05)),('E','R',31.1,35.,'low'),('E','R',35.3,36.7,'low',dict(tint=(230,240,120),kh=0)),('E','R',37.1,38.9,'low'),('E','R',39.3,42.9,'pbrown',dict(h=1.35,tint=(140,104,72))),
 ('E','R',44.2,48.,'iron',dict(tint=(120,96,90),kh=.05,h=1.25)),('E','R',54.2,55.1,'pbrown'),('E','R',62.,71.3,'jaeger',dict(h=.95,tint=(170,140,130))),('E','R',71.5,78.6,'wood',dict(h=.95)),('E','R',78.9,81.7,'galv'),
 ('E','R',82.3,86.3,'gatea'),('E','R',86.9,89.,'bars',dict(kh=.35)),('E','R',89.7,92.3,'bars',dict(h=1.35,kh=0)),('E','R',92.9,95.3,'bars',dict(kh=.35)),('E','R',96.2,98.8,'bars',dict(kh=.35)),('E','R',99.6,117.6,'jold'),
 ('E','R',120.5,124.7,'bars',dict(kh=.06,kc=(196,150,134))),('E','R',125.3,129.7,'arch'),('E','R',130.3,131.2,'archk',dict(kh=0)),('E','R',131.8,135.8,'bars',dict(kh=.3,kc=(150,92,76),km=BRICK,kw=.22)),('E','R',136.2,138.1,'bars',dict(kh=.06,kc=(196,150,134))),
 ('E','R',143.2,151.2,'flat'),('E','R',151.3,152.4,'flat',dict(kh=0)),('E','R',152.5,166.,'chain',dict(tint=(96,102,98),h=1.25)),('E','R',166.,172.2,'bars',dict(h=1.2,kh=.14)),('E','R',172.4,175.2,'bars',dict(kh=0)),('E','R',175.4,177.6,'bars',dict(kh=.12)),
 ('E','R',178.2,181.3,'bars',dict(kh=0,h=1.2)),('E','R',181.8,194.2,'hslat'),('E','R',195.2,196.6,'hslat',dict(kh=0)),('E','R',197.2,199.,'hslat',dict(kh=0)),('E','R',200.2,237.5,'chain',dict(h=1.35)),
 ('E','L',10.,27.,'chain',dict(off=1.2,tint=(80,96,80),h=1.25)),('E','L',31.4,36.,'mesh',dict(off=1.6,kh=0)),('E','R',83.,84.6,'pblue',dict(off=4.)),('E','R',85.2,86.4,'pblue',dict(off=4.)),('E','L',38.5,41.9,'pgrey',dict(off=1.,h=1.1)),('E','L',42.6,43.6,'pdark',dict(off=1.)),('E','L',43.9,45.1,'iron',dict(off=.5,tint=(190,210,200),kh=0)),
 ('E','L',45.6,48.4,'pdark',dict(off=.4,h=1.0)),('E','L',49.,67.9,'picket',dict(off=.4)),('E','L',68.7,69.4,'grid',dict(off=.2,kh=0,tint=(200,204,204))),('E','L',69.9,71.6,'pdark',dict(off=.2,h=1.)),('E','L',72.2,77.2,'grid',dict(tint=(150,154,154))),('E','L',77.4,80.2,'mesh',dict(kh=0,h=1.1)),
 ('E','L',91.7,94.6,'mesh',dict(kh=0)),('E','L',105.2,108.,'mesh',dict(kh=0,h=1.15)),('E','L',108.,119.6,'mesh'),('E','L',119.8,123.,'bars',dict(kh=0,tint=(48,50,54))),('E','L',123.2,129.4,'grid',dict(tint=(60,62,64),post=(40,42,44))),('E','L',130.,131.1,'bars',dict(kh=0)),
 ('E','L',131.8,141.4,'grid',dict(h=.95,tint=(140,144,144),post=(38,40,42))),('E','L',142.2,143.3,'arcs',dict(kh=0)),('E','L',143.9,147.3,'arcs'),('E','L',147.5,150.5,'arcs',dict(kh=0,h=1.2)),('E','L',151.8,153.,'arcs',dict(kh=0)),('E','L',153.6,169.5,'arcs'),
 ('E','L',169.7,186.4,'archk',dict(tint=(70,76,74))),('E','L',189.4,190.6,'archk',dict(kh=0)),('E','L',191.8,195.,'archk',dict(tint=(70,76,74))),('E','L',195.2,204.,'grid',dict(h=.8,kh=0,tint=(120,124,122))),('E','L',204.,213.6,'grid',dict(h=.9,kh=0,tint=(110,114,112))),('E','L',213.8,217.6,'mesh',dict(kh=0,h=1.2)),
 ('E','L',217.9,232.,'jaeger'),('E','L',232.2,239.,'greys',dict(h=1.5,tint=(210,196,170)))]
PIERS+=[('E','R',[35.1,36.9,39.1,43.1],1.25,'brick'),('E','R',[82.,86.6,95.7],1.6,'stone',dict(w=.5)),('E','R',[89.35],1.6,'stone',dict(w=.6)),('E','R',[92.6,99.2],1.45,'stone',dict(w=.36)),('E','R',[125.,130.,131.5,136.,138.35],1.2,'brick'),
 ('E','R',[194.7,196.9,199.6],1.3,'dbrown',dict(w=.6)),('E','R',[239.5],1.4,'grey',dict(w=.5)),('E','L',[42.25],1.15,'grey',dict(off=1.)),('E','L',[45.35,48.7,68.3,69.65,71.9],1.2,'brick',dict(off=.3)),('E','L',[129.7,131.45,141.8,143.6],1.15,'dbrown'),('E','L',[151.1],1.2,'dbrown',dict(w=1.,d=.36)),('E','L',[153.3],1.2,'dbrown'),
 ('E','L',[188.7,191.2],1.2,'dbrown',dict(w=.4))]
HEDGES+=[('E','R',48.3,54.,1.75,.9),('E','R',55.3,58.,1.6,.9),('E','R',62.,78.4,2.5,.9,.8),('E','L',18.,27.,2.3,1.,2.4),('E','L',80.6,91.4,1.3,.8),('E','L',134.,141.,1.15,.8,2.6),('E','L',205.,231.8,1.5,.9,1.)]
OPEN+=[('E','R',58.,62.),('E','R',138.5,143.),('E','L',186.6,188.4),('E','L',27.5,31.4)]
CARPORTS=[(-116.3,95.8,dict(p=[(-120.1,98.2),(-119.0,92.6),(-112.9,93.9),(-114.1,99.4)],ev=2.45,col=(44,44,46),roof=(176,176,172),n=3,name='Carport Erlenstrasse 9 West')),(-9.3,100.4,dict(ev=2.55,col=(206,204,198),roof=(206,206,204),n=3,mat=SEMI,name='Carport Erlenstrasse 3'))]
THINGS=[('lamps','E','R',[33.1,57.3,89.5,119.,148.5,177.,208.5],3.5,'lamp_blue',1.17)]

# ---------- Bahnstrasse 12-17 and the parking place at the station, IMG_1256 0:26-2:12
GPVC=(150,154,156);WPVC=(230,232,232)
HOUSES.update(
 cmdL=dict(name='Bahnstrasse 12, Gartenhaus',wall=((222,198,178),PLASTER),trim=(96,66,52),plinth=(150,146,140)),
 cmdv=dict(name='Bahnstrasse 13',wall=((228,204,176),PLASTER),trim=(62,62,64),plinth=(150,146,140),win=[0,1,1],w={265:[(1.3,5.2,1.1,1.3,0),(4.4,5.2,.95,1.3,0),(7.6,5.2,1.,1.3,0),(1.3,2.55,1.05,1.25,0),(4.4,2.55,1.,1.2,0),(7.6,2.55,1.,1.2,0)],356:[(4.6,5.2,.95,1.25,1),(6.3,2.45,1.1,.95,0)]}),
 LQxW=dict(name='Bahnstrasse 15',wall=((208,232,214),PLASTER),trim=(44,46,48),plinth=(150,154,150),win=[1,1,4]),
 cmdC=dict(name='Bahnstrasse 17',wall=((200,112,98),PLASTER),trim=(66,56,52),plinth=(150,150,148),win=[1,0,4],w={257:[(2.2,3.45,1.1,1.45,1),(6.9,3.45,1.3,1.45,0),(4.55,6.5,.7,1.2,1)],167:[(3.0,3.45,1.1,1.4,1),(5.6,3.45,1.5,1.4,0),(8.6,3.45,1.1,1.4,1)]}))
HOUSES['0076']=dict(name='Bahnstrasse 14',wall=((226,236,230),PLASTER),trim=(208,212,210),plinth=(150,156,154),win=[1,1,4],w={257:[('slab',0,0,2.72,3.05,(150,158,156),PLASTER),(2.0,4.15,2.6,2.15,12,0),('terrace',.1,4.1,3.05,1.25,'flat',(150,156,160),(52,54,56)),(4.6,4.25,.65,1.05,1),(6.3,4.25,.7,1.05,1),(2.,1.45,2.2,1.9,5,0)]})
FENCES+=[('B','L',31.2,34.1,'bars',dict(h=1.35,kh=0)),('B','L',34.9,39.8,'pdark',dict(h=1.5,tint=(104,92,82))),('B','L',39.9,43.6,'boards',dict(h=1.75,tint=(196,184,170))),('B','L',43.7,47.1,'pdark',dict(h=1.5)),('B','L',47.3,48.9,'pvc',dict(h=1.6,col=WPVC)),
 ('B','L',49.6,54.8,'gabion'),('B','L',54.9,56.6,'pvc',dict(col=WPVC)),('B','L',56.7,69.2,'pvc'),('B','L',69.3,74.2,'pvc',dict(col=WPVC)),('B','L',74.3,79.6,'pvc'),('B','L',83.2,86.3,'boards',dict(tint=(70,120,84),h=1.7,off=3.2)),('B','L',86.5,93.4,'galvg'),
 ('B','L',117.5,136.8,'band'),('B','L',137.,144.,'chain',dict(h=1.05)),('B','L',144.4,145.7,'iron',dict(kh=0,h=1.15)),('B','L',146.2,164.4,'chain',dict(h=1.05,kh=.18))]
PIERS+=[('B','L',[30.9,34.45],1.3,'brick'),('B','L',[144.15,145.95],.75,'grey',dict(w=.5,cap=False)),('B','L',[164.6],1.2,'grey',dict(w=.4))]
HEDGES+=[('B','L',93.8,116.3,2.05,1.2,.6)]
LINES=[('hedge',[(-160.6,195.2),(-171.2,195.0)],2.5,1.3),('blue',[(-162.8,169.4),(-159.3,166.4)]),('blue',[(-162.8,169.6),(-162.4,174.7)],dict(h=1.35,step=5.2,psz=.1))]
THINGS+=[('bollards',[(-159.15,234.6),(-159.15,196.6),(-165.3,196.5)],2.15),('box',-145.9,93.2,1.35,(1.1,1.75,2.1),(226,228,226),(66,124,190)),('post',-161.1,231.3,.16,1.15,(64,110,196))]

# ---------- Prenzlauer Strasse 50-52b, west side, IMG_1256 4:44-5:19
HOUSES.update(cmNa=dict(name='Prenzlauer Strasse 52b',wall=((234,208,134),PLASTER),trim=(70,64,60),plinth=(196,176,160),win=[1,0,1],w={351:[('paint',0,99,(218,224,234),PLASTER),(5.0,5.6,.95,1.2,1)]}))
AF=dict(h=1.4,tint=(56,64,74),post=(46,54,64),psz=.10,kh=.06)
FENCES+=[('P','R',4.5,18.6,'wire'),('P','R',19.4,21.9,'iron',dict(tint=(255,255,255),post=(150,150,146),kh=0,h=1.1)),('P','R',22.6,26.6,'wire',dict(h=1.15,tint=(74,92,84),post=(58,78,70),kh=.1)),('P','R',26.9,43.3,'flat',AF),('P','R',43.6,44.6,'flat',dict(AF,kh=0)),('P','R',45.2,52.,'flat',AF)]
PIERS+=[('P','R',[19.,22.3],1.3,'grey',dict(w=.48))]
HEDGES+=[('P','R',29.,43.,2.3,1.1,.9),('P','R',46.4,52.,2.4,1.1,.9),('P','R',52.6,60.,1.1,.9,.3)]
THINGS+=[('box',92.55,90.9,-8.5,(.32,1.32,.42),(52,60,70),None,'Briefkastenstele')]

# ---------- Am Markt, IMG_1258 and 1259: facades towards the square
CR=(238,232,204);WM=(236,236,232);DB=(92,70,60);D1=[('arch',0,8.7,1.4,1.55,3)]
def up(*r):return [(u,y,w,h,c) for u,y,w,h,c in r]
DM=((176,184,188),PLASTER)
TOWER=[('gab',1.5,3.0,12.0,12.35,13.8,(),(CR,PLASTER),6.5),('arch',1.45,10.7,2.05,2.9,3),(1.4,7.35,2.0,1.75,11),(1.4,4.7,2.0,1.65,11),(1.45,2.05,1.95,1.6,11)]
HOUSES.update(
 cljD=dict(name='Am Markt 8',kind='house',wall=(CR,PLASTER),trim=DB,plinth=(150,148,142),win=[0,1,1],skip=('bumps',),w={345.1:[(2.55,6.15,1.15,1.5,0),(4.85,6.15,1.35,1.55,0),('gab',4.6,3.0,7.4,8.95,10.15,[('arch',.1,8.65,1.45,1.5,3)],(CR,PLASTER)),('shop',.9,5.7,3.35,4,1)],345.2:TOWER,
   345.3:[('gab',2.4,4.3,7.4,8.8,10.7,[('arch',.25,8.65,1.4,1.55,3)],(CR,PLASTER)),(2.6,6.2,1.5,1.45,0),(5.6,6.1,.85,1.55,1),('shop',1.9,7.1,3.35,4,2)]},sky=[(345,6.0,9.6),(345,7.5,9.6)]),
 cliK=dict(name='Am Markt 6',kind='house',wall=(CR,PLASTER),trim=DB,plinth=(150,148,142),win=[0,1,1],skip=('bumps',),w={345.1:[('gab',4.55,2.5,7.4,9.3,10.25,[('arch',0,8.85,1.75,1.8,3)],(CR,PLASTER)),(2.25,6.1,.85,1.6,1),(4.5,6.1,1.7,1.6,0),('shop',.65,5.4,3.35,4,1)],345.2:TOWER,
   345.3:[('gab',3.55,2.5,7.4,9.3,10.25,[('arch',0,8.85,1.6,1.8,3)],(CR,PLASTER)),(3.3,6.0,1.7,1.6,0),('shop',1.4,4.3,3.35,3),(6.75,1.95,.7,1.4,1)]},sky=[(345,1.95,9.6)]),
 cljk=dict(name='Am Markt 7',kind='house',wall=((230,230,226),PLASTER),trim=DB,plinth=(150,148,142),win=[0,1,1],w={345.1:[(1.3,6.1,2.1,1.55,0),('shop',.15,2.4,3.3,2)],345.2:[(1.23,5.6,1.8,3.0,11),('shop',.35,2.1,3.7,2,0)],345.3:[('slab',.1,-.1,3.5,4.6,(70,78,90),SEMI),('shop',.1,3.15,3.35,3,1)]}),
 clk3=dict(name='Hotel am Markt 9',kind='house',wall=(WM,PLASTER),trim=DB,plinth=(176,176,172),win=[0,1,1],skip=('bumps',),line=[((216.8,143.9),(228.7,100.1),[(1.89,5.75,1.35,1.6,0),(5.26,6.1,.68,1.1,1),(13.9,5.85,1.4,1.6,0),(16.3,6.1,.7,1.2,1),(19.2,6.1,.7,1.2,1),(22.3,5.85,1.4,1.6,0),(25.9,6.1,.65,1.2,1),(28.0,5.85,1.2,1.6,0),
   (32.2,5.75,1.35,1.7,0),(35.6,5.75,1.45,1.7,0),(39.1,5.75,1.3,1.7,0),(43.6,5.75,1.25,1.6,0),('gab',5.2,3.9,7.2,9.4,10.9,[(-.8,8.75,1.35,1.75,0),(.8,8.75,1.35,1.75,0)]),('gab',14.05,1.9,7.4,9.95,10.95,[(0,9.1,1.3,1.75,0)]),('gab',21.07,5.1,7.4,9.9,12.25,[(-1.9,9.3,.75,1.2,1),(1.2,8.9,1.4,1.95,0)]),
   ('gab',26.2,1.9,7.4,9.95,10.95,[(0,9.0,1.25,1.8,0)]),('gab',35.5,3.8,7.4,9.45,11.0,[(-.78,8.7,1.3,1.75,0),(.78,8.7,1.3,1.75,0)]),('shop',30.4,34.9,3.4,4),('shop',36.4,39.6,3.3,3,1),(42.6,2.05,3.0,1.7,12)])]),
 cljV=dict(name='Hotel am Markt 9, Pergola',kind='shed',wall=((62,50,42),PLANK),trim=(54,44,38),roof=FELT,open=[254,343,164]),
 cliN=dict(name='Am Markt 10',kind='house',wall=(CR,PLASTER),trim=DB,plinth=(110,112,110),win=[0,1,1],skip=('bumps',),cut=(182.,154.8,186.8,155.5,.95,8.45),line=[
   ((182.,154.2),(186.9,154.9),[('shop',.6,4.2,2.95,3,1),(2.2,4.75,1.9,2.1,5,0),('gab',2.45,4.9,8.0,8.5,10.6,[(0,7.9-.35,1.8,1.5,5)],(CR,PLASTER)),('balcony',.05,3.85,(3.65,6.5),1.5,((172,182,184),(96,106,114)))]),
   ((186.7,156.),(198.3,157.6),[('shop',.6,4.,2.95,3,1),('shop',4.9,8.3,2.95,3,1),('shop',9.2,11.6,2.95,2),(9.35,5.1,1.0,1.7,1),(1.9,4.75,1.7,2.1,5,0),(4.7,4.75,1.7,2.1,5,0),('gab',4.6,3.8,7.4,8.9,10.15,[(0,7.95,1.8,1.7,5)],(CR,PLASTER)),('balcony',.35,6.4,(3.65,6.5),1.6,((182,188,190),(120,132,140)))]),
   ((198.12,159.12),(200.72,159.51),[(1.3,4.72,1.3,2.1,5,0),(1.3,7.57,1.3,2.1,5,0)])],parts=[(199.5,158.5)]))

# ---------- Primelstrasse and nursery school, IMG_1259 0:44-2:16
HOUSES.update(
 clkn=dict(name='Primelstrasse 7',wall=((240,226,168),PLASTER),trim=(214,204,184),plinth=(150,148,142),win=[3,3,4],w={165:[(5.4,1.45,1.25,2.2,52),(7.9,1.85,1.15,1.25,3),(2.4,1.85,1.15,1.25,3),('canopy',5.4,2.75,2.6,1.6,(232,232,226))]}),
 clkM=dict(name='Primelstrasse 8',wall=((94,60,53),BRICK),trim=(62,56,54),plinth=(74,48,44),plm=BRICK,win=[3,3,4],w={159:[(1.4,1.85,1.6,1.3,14),(4.4,1.85,1.0,1.4,3),(7.4,1.85,.95,1.4,3)]}),
 clke=dict(name='Kindertagesstaette Am Markt 13',kind='hall',wall=((238,238,232),PLASTER),trim=(214,140,60),plinth=(170,168,162),w={345:[(1.9,2.0,2.7,.85,24),(4.6,4.9,.8,1.2,15),(9.3,1.15,1.05,2.15,47)]}))
TER=dict(kc=(178,106,84),km=PLASTER,kh=.32,kw=.26,h=1.25,tint=(178,186,190),post=(150,158,162),off=.85)
FENCES+=[('Q','R',6.,16.4,'matg',dict(h=1.25,kh=.06)),('Q','R',22.8,24.4,'galvg',dict(h=1.3)),('Q','R',24.6,38.6,'galvg',dict(h=1.15,kh=.10,step=2.5)),('Q','R',38.8,73.4,'chain',dict(h=1.6,tint=(80,104,88),post=(140,146,148))),
 ('Q','L',8.,20.6,'bars',dict(off=.9,kh=.45,kc=(146,140,128),km=SETT,kw=.3,h=1.25,tint=(70,66,62))),('Q','L',21.6,26.1,'bars',TER),('Q','L',26.2,27.6,'arch',dict(TER,kh=0,h=1.4)),('Q','L',27.8,37.4,'bars',TER),('Q','L',38.2,41.2,'galvg',dict(off=2.6,h=1.4)),('Q','L',41.4,44.3,'bars',dict(TER,off=1.2)),
 ('Q','L',45.,51.3,'pbrown',dict(off=1.2,tint=(112,66,58),post=(84,50,44))),('Q','L',58.3,60.1,'pbrown',dict(off=1.2,tint=(112,66,58))),('Q','L',66.2,71.,'mesh',dict(off=.7,h=1.4)),('Q','L',71.2,74.4,'pvc',dict(off=.7,h=1.8,col=(206,210,212))),('Q','L',98.,101.,'pvc',dict(off=.7,h=1.7,col=(40,74,62))),('Q','L',112.,116.,'galvg',dict(off=.8,h=1.3))]
HEDGES+=[('Q','R',39.,73.2,1.75,.8,.65),('Q','L',51.6,58.,1.2,.9,1.3),('Q','L',60.3,66.,1.3,.9,1.3),('Q','L',75.,97.6,2.3,1.2,.9),('Q','L',101.4,107.5,1.9,.8,.7),('Q','L',107.8,111.8,1.7,1.,1.),('Q','L',116.2,130.,2.1,1.2,1.2)]
OPEN+=[('Q','R',16.5,22.7)]
THINGS+=[('binstore','Q','R',17.,21.6,1.5,2.6,2.3),('planters','Q',[(33.2,'L',-1.0),(33.4,'R',-1.0)]),('posts','Q','R',[75.6,76.5],1.6,.95,(120,92,66))]

# ---------- school (IMG_1259, 1260), garages and blocks (1261, 1262), Waldheimstrasse (1262-1264)
OR=(226,120,44);LO=(238,192,134);GN=(74,160,58);LG=(150,204,112);BL=(122,152,212);LB=(172,194,226);SC=(236,235,228)
SW=[[LO,None,OR],[LB,GN,OR],[LG,None,None],None,[LB,None,LB],[GN,OR,LG],None,[OR,LB,None],[LO,None,LG]]
HOUSES.update(
 clmA=dict(name='Grundschule Basdorf',kind='block',wall=(SC,PLASTER),trim=(150,154,156),plinth=(176,174,168),win=[0,1,4],line=[
  ((342.5,287.6),(337.5,281.5),[('slab',1.75,2.85,4.3,12.9,(242,196,140),PLASTER),('vsign',2.3,8.6,.8,8.0,'grundschule'),('slab',1.45,6.6,3.0,4.25,(136,164,214),PLASTER),('sign',4.7,3.62,3.4,.85,'basdorf')]),
  ((362.9,272.3),(342.5,287.6),[('panels',0,None,4,3.35,[[LG,None,BL],[None,LG,None],None,[BL,None,LG],[OR,BL,LO]])]),
  ((337.5,281.5),(357.5,265.3),[('panels',0,None,4,3.35,SW[:5])]),((363.1,260.7),(383.,244.5),[('panels',0,None,4,3.35,SW[4:])]),
  ((370.6,295.5),(361.1,284.1),[('panels',0,None,3,3.35,[[LG,OR],[LO,GN]])]),((367.8,278.9),(362.9,272.3),[('paint',0,99,LB,PLASTER),('panels',0,None,3,3.35,[[None,None]])])]),
 clno=dict(name='Garagen Waldheimstrasse',kind='shed',wall=((230,222,194),PLASTER),trim=(196,198,196),roof=FELT,w={253:[('garage',11,((64,40,36),(150,86,52),(146,82,48),(148,88,56),(138,78,50),(150,92,62),(72,42,38),(66,40,36),(150,86,52),(140,80,50),(64,40,36)))]}),
 clns=dict(name='Waldheimstrasse 10a',kind='block',wall=((226,220,198),PLASTER),trim=(196,196,190),plinth=(186,182,170),win=[0,1,4],w={343:[('block',4,3.25,(158,204,222),5,(.45,))],254:[('paint',0,2.6,(196,196,214),PLASTER)]}),
 clmi=dict(name='Heinrich-Heine-Ring 1',kind='block',wall=((232,190,96),PLASTER),trim=(196,196,190),plinth=(100,186,204),win=[0,1,4],w={161:[('paint',0,2.75,(104,190,208),PLASTER),('block',4,3.2,(150,206,226),4,(.5,))],251:[('paint',0,2.75,(104,190,208),PLASTER)]}),
 clmN=dict(name='Heizwerk Waldheimstrasse',kind='hall',wall=((232,234,234),PLASTER),trim=(176,180,182),plinth=(196,196,192)),
 clmn=dict(name='Waldheimstrasse 11',kind='hall',wall=((226,218,190),PLASTER),trim=(110,104,96),plinth=(120,150,110),w={253:[('paint',0,2.75,(84,150,78),PLASTER),('paint',0,.7,(74,130,190),PLASTER,.02),(4.4,1.7,1.4,.9,15),(8.6,1.7,1.4,.9,15)]}),
 cllS=dict(name='Waldheimstrasse 9',kind='house',wall=((236,208,132),PLASTER),trim=(196,186,166),plinth=(170,164,150),win=[0,1,4]),
 clk4=dict(name='Waldheimstrasse 12',kind='house',wall=((214,226,152),PLASTER),trim=(120,60,64),plinth=(150,152,146),win=[1,0,4],rcol=((160,76,66),TILE)),
 cljA=dict(name='Waldheimstrasse 13',kind='house',wall=((240,236,204),PLASTER),trim=(110,108,122),plinth=(150,150,146),win=[6,15,4],skip=('bumps',),rcol=((118,114,126),TILE),w={344:[(1.6,1.9,1.0,1.2,6),(4.6,1.9,1.1,1.2,6),(7.7,1.9,1.0,1.2,6)]}))
HOUSES['0078']=dict(name='Dahlienweg 2a',kind='house',wall=((198,216,236),PLASTER),trim=(120,126,134),plinth=(150,156,162),win=[1,0,4])
HOUSES['3gqu']=dict(name='Waldheimstrasse 17',kind='house',wall=((238,240,240),PLASTER),trim=(70,74,78),plinth=(150,152,152),win=[9,10,10],line=[                    # IMG_1264 0:58
 ((139.3,284.7),(134.9,300.1),[('slab',13.55,14.95,3.9,6.7,(128,134,142),PLASTER),(9.45,5.3,1.9,.55,27),(12.2,5.3,2.2,.55,27),(14.25,5.3,.42,2.1,27),(10.6,1.75,1.6,.8,15),(15.1,1.75,1.6,.8,15)]),
 ((134.9,300.1),(124.0,297.0),[(.95,1.75,1.6,.8,15),(3.3,5.0,1.6,1.9,27),(6.0,5.0,1.8,1.9,27),(9.7,5.0,1.2,1.9,27)])])
TW=dict(kind='house',wall=((52,43,40),PLANK),trim=(64,50,42),plinth=(150,146,138),win=[3,3,4],skip=('bumps',))
_g=[(2.3,1.65,1.1,1.15,3),(6.1,1.65,1.1,1.15,3),(3.65,4.55,.98,1.15,3),(4.75,4.55,.98,1.15,3),(4.25,6.75,.4,.55,1)]
_s=[(1.5,1.6,1.05,1.1,3),(4.2,1.6,1.05,1.1,3),(6.9,1.6,1.05,1.1,3)]
for _k,_n,_e in(('cll2','8',253),('cll8','7',74),('clk6','6',253),('clko','5',73),('cljb','4',253),('cljp','3',74),('clig','2',253),('cliw','1',73)):HOUSES[_k]=dict(TW,name='Waldheimstrasse '+_n,w={163:_s,_e:_g},sky=())
# stations from cameras adjusted over the corners of the timber houses (IMG_1264 0:00-1:10, IMG_1263 0:11-0:41)
FENCES+=[('W','L',189.3,206.3,'pblack',dict(off=.35,h=1.15,tint=(15,15,17))),('W','L',206.6,211.3,'boards',dict(off=.35,h=1.35,tint=(170,112,92),post=(168,172,174))),('W','L',211.7,232.8,'pbrown',dict(off=.35,h=1.25,tint=(82,58,44))),('W','L',232.9,234.1,'grid',dict(off=.35,h=1.35,tint=(120,128,122),post=(90,70,56),kh=0)),
 ('W','L',234.2,240.6,'pbrown',dict(off=.35,h=1.25,tint=(82,58,44))),('W','L',240.7,242.2,'split',dict(off=.35)),('W','L',242.6,260.2,'split',dict(off=1.75)),('W','L',262.4,269.9,'boards',dict(off=1.2,h=1.2,tint=(92,78,66),post=(58,48,40))),('W','R',191.2,196.6,'boards',dict(off=4.6,h=1.35,tint=(84,80,84))),('W','R',196.9,220.2,'pdark',dict(off=4.5,h=.95)),
 ('W','L',108.4,112.8,'grid',dict(h=1.9,tint=(170,176,180),kh=0,post=(150,156,160)))]
PIERS+=[('W','L',[187.7],1.1,'conc',dict(w=3.0,d=.3,cap=False,off=.35)),('W','L',[261.3],1.15,'grey',dict(w=1.9,d=.3,cap=False,off=1.5))]
HEDGES+=[('W','R',167.6,184.4,1.85,1.15,.3),('W','R',220.6,231.4,1.9,1.2,4.3),('W','R',259.4,276.,1.5,1.1,3.2),('W','L',9.,48.,2.0,1.1,.9)]
THINGS+=[('zebra','W',288.2,368.4),('timber_rail','W','L',[(9.,60.)],3.35),('timber_rail','W','L',[(188.8,201.8),(212.6,242.2),(244.6,271.5)],2.55),('shell',)]
CARPORTS+=[(449,435,None)]

# ---------- station: library hall south of the station building, IMG_1255, 1256 0:00-0:12, 1265 2:10-2:50
HOUSES['cmdn']=dict(name='Bibliothek am Bahnhof',kind='hall',wall=((238,222,180),PLASTER),trim=(70,54,46),plinth=(204,178,132),plm=BRICK,over=.7,style='house')
THINGS+=[('racks',-169.55,281.9,90.,5,(150,40,44))]

# ---------- Dimitroffstrasse, south side seen from the north footway, IMG_1265 0:42-1:18; houses told apart by cameras adjusted over roof corners, fences and lamps of the aerial photograph
CW=((246,226,168),PLASTER)
HOUSES.update(
 cmf3=dict(name='Dimitroffstrasse 9, Haus mit Blechdach',kind='house',wall=((236,234,226),PLASTER),trim=(196,200,200),plinth=(160,158,152),win=[0,1,4],rcol=((122,158,156),SHEET),w={350:[(2.6,4.4,.5,.6,1),(6.6,1.6,.9,1.1,1)]}),
 cmeP=dict(name='Dimitroffstrasse 8',kind='house',wall=((238,238,234),PLASTER),trim=(104,74,62),plinth=(168,166,160),win=[6,6,15],rcol=((84,60,60),TILE),w={80:[(5.2,4.25,.95,1.0,6),(3.9,1.6,.75,.95,1),(5.95,1.6,.75,.95,1),('box',4.95,2.72,.28,(3.7,.34,.62),(74,62,62),TILE)]},line=[
   ((-47.7,256.6),(-59.8,254.3),[(2.15,1.6,1.3,1.1,6),(4.15,1.5,.6,1.2,1),(8.35,1.45,.65,1.35,1),(11.05,1.6,1.5,1.25,32)]),((-52.0,256.45),(-55.0,255.85),[('slab',.05,2.95,.02,2.3,(70,50,44),PLANK),(1.5,1.12,1.0,2.05,41)])],sky=[(350,4.6,3.75),(350,8.2,3.75)]),
 cmez=dict(name='Dimitroffstrasse 7',kind='house',wall=CW,trim=(92,76,66),plinth=(160,156,146),win=[6,6,15],rcol=((92,102,112),TILE),line=[((-66.2,245.6),(-67.1,250.4),[(1.0,4.3,.85,.95,1),(2.1,1.6,1.0,1.05,1)]),((-67.1,250.5),(-77.6,248.4),[(2.6,1.6,1.3,1.1,6),(5.6,1.65,.6,1.0,6),(7.1,1.15,.95,2.1,41)])],
   sky=[(350,2.4,4.0),(350,6.0,4.0),(350,7.4,4.0),(350,3.6,6.0),(350,5.2,6.0)]))
LINES+=[('matg',[(-24.4,270.0),(-28.8,269.15)],dict(h=1.2,kh=0)),('pvc',[(-33.0,268.35),(-46.3,266.1)],dict(h=1.42,col=(34,78,72))),('boards',[(-46.65,266.0),(-62.9,262.75)],dict(h=1.42,tint=(226,150,184),post=(104,54,46))),('bars',[(-63.35,262.7),(-65.95,262.3)],dict(h=1.25,kh=0,tint=(96,58,52),post=(104,54,46))),
 ('mesh',[(-6.0,288.55),(-16.,286.4),(-39.8,281.95)],dict(h=1.2,post=(46,54,68),kh=0)),('mesh',[(-39.8,281.95),(-40.8,285.6)],dict(h=1.2,post=(46,54,68),kh=0)),('mesh',[(-42.75,281.5),(-43.2,283.3)],dict(h=1.15,post=(46,54,68),kh=0)),
 ('boards',[(-5.75,293.0),(-7.2,302.4)],dict(h=1.55,tint=(74,78,86),post=(42,44,50))),('matg',[(-54.2,278.75),(-84.3,273.1),(-123.6,265.4),(-136.,263.2),(-141.5,263.6)],dict(h=1.2,kh=0,tint=(30,84,66)))]
THINGS+=[('gum',-38.7,281.65,-11.),('dimitroff',),('crossing',),('waldheim',)]
THINGS+=[('thicket','B','R',87.,166.,-1.2,1.6,1.0,1.2,2.6),('thicket','B','R',96.,164.,1.8,5.5,1.5,1.6,3.4)]

# ---------- Fontanestrasse yards, crossing, garage lane, IMG_1261 and 1264
HOUSES['clhn']=dict(name='Prenzlauer Strasse 85, blaues Haeuschen',kind='shed',wall=((150,194,222),PLASTER),trim=(92,58,50),plinth=(120,126,130),roof=TILE,rcol=((132,62,50),TILE),w={345:[('slab',2.3,6.1,0,2.35,(44,96,168),SEMI),('slab',4.16,4.24,0,2.35,(30,70,128),SEMI)]})
LINES+=[('hedge',[(67.8,347.7),(73.1,331.6)],1.25,1.1),('hedge',[(103.5,321.3),(113.6,324.9)],1.25,1.3),('hedge',[(374.,403.),(391.,407.6)],1.35,1.2)]
THINGS+=[('yards',),('binyard',),('ironfence',(402.4,366.5),(394.9,390.4)),('timber_rail','X','R',[(9.,78.)],3.35),('timber_rail','X','L',[(17.,78.)],3.35),('shopsign','hoer11',16.7,3.12,3.3,4.4,.80)]

# ---------- station: platform, ramp, fence of the station yard on its low wall, IMG_1253, 1254, 1265, 1266
THINGS+=[('platform',)]
LINES+=[('blue',[(-181.9,253.),(-181.9,317.),(-182.3,328.8)],dict(h=1.75,kh=.42,kc=(168,165,156),kw=.26))]

# ---------- northern end of Fontanestrasse, IMG_1264 2:58-3:34: two open carports, board fence, guard rail
CARPORTS+=[(76.4,463.6,dict(p=[(72.9,466.1),(78.3,469.4),(82.,463.3),(76.9,459.7)],ev=2.4,col=(112,80,56),roof=(204,206,204),n=3,back=(1,),name='Carport Fontanestrasse Nord')),(87.,446.,dict(p=[(83.0,447.4),(87.9,450.5),(92.2,445.4),(87.5,442.1)],ev=2.4,col=(112,80,56),roof=(204,206,204),n=3,back=(1,),name='Carport Fontanestrasse Sued'))]
LINES+=[('boards',[(77.7,459.),(82.0,447.8)],dict(h=1.7,tint=(170,112,76)))]
THINGS+=[('guardrail',[(70.6,473.2),(66.6,476.9),(53.4,484.),(40.,480.4),(22.,474.4)])]

# ---------- speed display in Waldheimstrasse (IMG_1264 0:36)
THINGS+=[('speedsign',183.5,331.37,75.)]

# ---------- northern house of the row (IMG_1256 4:46 from the main street, IMG_1258 0:30 from the square); terraces and lean-to roof: rowam11.north_block
HOUSES.update(clhH=dict(name='Am Markt, Haus 5 (Nord)',kind='house',wall=(WM,PLASTER),trim=DB,plinth=(110,112,110),win=[0,1,1],skip=('bumps',),line=[
 ((119.53,174.5),(122.88,150.37),[(14.55,7.8,1.1,1.65,3),(17.15,7.8,1.1,1.65,3),(14.55,5.1,1.1,1.55,3),(17.15,5.1,1.1,1.55,3),(21.4,5.45,4.2,2.0,30),(9.9,5.45,4.4,2.0,30),('shop',21.4,24.1,3.1,3),
   ('balcony',18.7,24.2,(4.2,6.75),1.15,((214,216,216),(66,76,108)),False),('balcony',7.0,12.9,(4.2,6.6),1.1,((206,208,208),(196,200,202)),False),(15.9,1.55,2.4,2.5,27),(6.3,1.6,1.3,2.2,40)]),
 ((136.55,159.53),(161.6,163.0),[('gab',u,2.5,5.9,8.1,9.5,[('arch',0,7.45,1.35,1.7,3)]) for u in(5.0,9.4,13.8,18.2,22.6)])]))
THINGS+=[('station_extras',)]

# ---------- coverings of the timber houses: every half has its own tiles (IMG_1263 0:24, IMG_1264 0:03, 0:17, 0:38)
for k_,c_ in dict(cljb=(176,80,68),cljp=(94,94,92),clig=(126,108,100),cliw=(170,110,88),clk6=(182,96,86),clko=(152,104,90),cll2=(152,106,92),cll8=(112,94,86)).items():HOUSES[k_]['rcol']=(c_,TILE)
FENCES+=[('E','R',14.8,19.2,'louvre')]                                   # high gate beside the corner shed (IMG_1256 2:17)
# ---------- cars in the bays beside Am Markt 10, as they stand on the aerial photograph of 05.2026 (the videos show the same bays in use)
r_=math.radians
CARS_MORE=[(205.2,176.0,r_(60),4.8),(207.6,171.0,r_(56),4.5),(208.4,166.9,r_(60),4.4),(209.3,164.1,r_(62),4.4),(204.3,180.2,r_(52),4.3),(201.2,183.2,r_(-18),4.7),(196.6,183.0,r_(-12),4.5),(191.1,182.1,r_(-10),4.4),(190.0,151.8,r_(-20),4.4),(193.5,151.0,r_(-16),4.9),(196.0,152.0,r_(-16),4.3),(198.6,152.3,r_(-17),4.6),(183.8,149.6,r_(-12),4.3),(-120.6,243.7,r_(170),4.1)]
THINGS+=[('small_things',)]
# weathered board fence with concrete posts and the footway south of Fuchsienstrasse (IMG_1257 0:02)
LINES+=[('oldb',[(118.4,30.6),(123.1,31.85)],dict(h=1.5,new=True)),('oldb',[(123.1,31.85),(131.,33.95),(142.,37.0),(152.6,39.85)],dict(h=1.5))]
HOUSES['cli5']=dict(name='Garage Fuchsienstrasse',kind='shed',wall=((222,214,196),PLASTER),trim=(120,136,152),plinth=(168,164,154),win=[0,0,1])
# ---------- northern side of Am Markt 10 with two cross gables, eastern gable of the northern house (IMG_1259 0:40-0:43)
HOUSES['cliN']['line']+=[((199.0,172.1),(176.3,168.9),[('gab',7.7,5.2,8.6,9.2,10.9,[(-1.3,8.15,.9,1.35,1),(1.45,7.75,.9,1.9,1)],(CR,PLASTER)),('gab',14.7,5.2,8.6,9.2,10.9,[(-1.3,8.15,.9,1.35,1),(1.45,7.75,.9,1.9,1)],(CR,PLASTER)),
  (1.3,8.0,1.2,1.7,5),(1.3,5.1,1.2,1.7,5),(1.3,2.1,1.2,1.7,5),(6.3,5.2,1.2,1.9,5),(6.3,2.0,1.0,1.3,1),(8.2,5.2,.8,1.1,1),(9.4,5.0,.9,1.9,1),(9.4,2.0,.9,1.3,1),(13.3,5.2,1.2,1.9,5),(13.3,2.0,1.0,1.3,1),(16.4,5.0,.9,1.9,1),(16.4,2.0,.9,1.3,1)])]
HOUSES['clhH']['line']+=[((161.6,163.0),(160.0,175.0),[(3.4,7.1,.9,2.0,1),(5.4,7.4,.7,1.3,1),(6.4,4.4,.7,1.3,1)])]
# the two vans in the bays at the shop row (IMG_1257 0:07-0:20)
CARS_MORE+=[(132.30,57.63,r_(82.1),5.4),(129.06,80.25,r_(82.1),5.6)]

# ---------- corner at the nursery school (IMG_1259 0:00-0:50), built in kita11.py; the small survey box is the southern end of the carport, two boxes of the surface model are the carport and the edge of the eastern wing
HOUSES['clkH']=dict(name='Carport Hotel, Suedteil',drop=True)
HOUSES['clke']['w'].update({252.1:[('slab',.02,-.02,0,.30,(170,168,162),PLASTER)],252.2:[('slab',.02,-.02,0,.30,(170,168,162),PLASTER)]})
for k_,c_ in dict(cliN=(158,84,70),clk3=(142,82,70),cliK=(126,90,78),cljD=(126,90,78),cljk=(120,86,78),clhH=(122,88,78)).items():HOUSES[k_]['rcol']=(c_,TILE)      # tiles as the walk videos show them; the aerial photograph was taken against the sun
CARS_MORE+=[(218.8,170.5,1.289,3.7),(218.1,172.9,1.289,3.8),(217.4,175.3,1.289,4.1),(216.75,177.7,1.289,4.4),(216.05,180.0,1.289,3.8)]      # bays beside the nursery school, all taken on the video
CARPORTS+=[(253.9,178.2,None),(236.2,148.8,None),(-120.1,243.4,None)]          # the last one: dimi11.garage_row
THINGS+=[('corner',)]

# garages between Bahnstrasse 12 and Dimitroffstrasse (IMG_1265 1:45-1:57): brown door between clinker piers and light blue door in a white wall under one tiled strip; low building with open car port behind
HOUSES['cmdH']=dict(name='Garagen Bahnstrasse 12',kind='garage',wall=((204,154,92),CLINKER),trim=(62,46,38),plinth=(150,112,74),win=[0,0,1],w={350:[('paint',0,99,(236,236,232),PLASTER,.012,0.,4.95),('slab',1.15,4.1,.05,2.2,(150,186,214),SHEET),('slab',5.6,8.1,.05,2.2,(78,52,46),PLANK),('box',4.2,2.62,.42,(8.6,.10,.95),(92,66,56),TILE),('box',4.2,2.86,.20,(8.6,.42,.42),(104,72,60),TILE)],
 80:[('paint',0,99,(236,236,232),PLASTER),(-2.8,1.6,1.5,1.0,15)]})
HOUSES['cmdP']=dict(name='Garage Dimitroffstrasse',kind='garage',wall=((234,234,230),PLASTER),trim=(70,64,60),plinth=(170,168,162),win=[0,0,1])
