"""What is known about streets from pictures: KartaView street photos 2018-2025 (CC BY-SA 4.0, looked at only) and the pictures of the user.
A street that is missing here has not been seen on a picture: it gets a flush edge without a raised kerb and the plain mast lamp, and it is put on the list of photos to ask for."""
import numpy as np
UP=.012                                                    # flush edge
# height of the kerb on one side of a street; (a,b) points from the street to that side (a east, b north)
KERB={
 'Prenzlauer Straße':lambda a,b,x,z:UP if 302<z<314 else .10 if 234<z<352 else UP,          # white edge line and flush grass verge; raised kerb only around the junction (2024-07, 2025-07)
 'Bahnstraße':lambda a,b,x,z:.10 if a<-.3 and z>335 else .07 if z>262.6 else UP if -20<z<=262.6 else .04 if a<-.3 and -230<z<-60 or a>.3 and -90<z<-15 else UP,      # west side with pavers north of the station, old low stones in the south (2020-04, 2022-05)
 'Akazienstraße':lambda a,b,x,z:.08,
 'Birkenstraße':lambda a,b,x,z:.05,
 'Rüsternstraße':lambda a,b,x,z:.05 if b<-.3 else UP,
 'Wacholderweg':lambda a,b,x,z:UP,'Am Parkplatz':lambda a,b,x,z:UP,'Fliederstraße':lambda a,b,x,z:UP,'An der Wildbahn':lambda a,b,x,z:UP,'Mühlenbecker Damm':lambda a,b,x,z:UP,
 'Hortensienstraße':lambda a,b,x,z:.04 if b<-.3 and 225<x<275 else UP,
 'Waldheimstraße':lambda a,b,x,z:.05 if b<-.3 and x<330 else UP,
 'Erlenstraße':lambda a,b,x,z:UP,                                        # walk video 12.2026: asphalt flush with sandy grass verges
 'Tannenstraße':lambda a,b,x,z:.07 if x>130 else UP,                    # pictures of the user: junction at REWE
 'Dimitroffstraße':lambda a,b,x,z:UP,'Fontanestraße':lambda a,b,x,z:.07,'Georges-Brassens-Platz':lambda a,b,x,z:.05 if z>262.6 else UP}       # Dimitroffstrasse and the junction at the station: grass verge flush with the asphalt (IMG_1265 0:30-2:04, IMG_1256 0:14-0:50)
def width(n,g):
    """half widths left and right of the mapped line where a picture shows them (walk video 12.2026); None = keep the measured ones"""
    if n=='Bahnstraße' and -25<g[:,1].min() and g[:,1].max()<256:return (1.0,2.7) if g[0,1]>g[-1,1] else (2.7,1.0)
    if n=='Primelstraße' and g[:,0].max()-g[:,0].min()>150:v=np.where(g[:,0]>206,1.55,2.3).astype(float);return v,v.copy()
    return None
SURFACE={'Rüsternstraße':'A','Rosengarten':'P'}            # map says pavers / cobbles, photos 2020-04 show smooth asphalt / rectangular concrete pavers
# lamps: blue post with a wide hat, grey post with a cylinder lamp under a disc, old mast with an arm
LAMP={'Erlenstraße':'blue','Bahnstraße':'blue','Akazienstraße':'blue','Rüsternstraße':'blue','Wacholderweg':'blue','Hortensienstraße':'blue','Am Parkplatz':'blue','Fliederstraße':'blue','Waldheimstraße':'blue','Dimitroffstraße':'blue','Prenzlauer Straße':'grey','Birkenstraße':'grey'}
LAMP_AT=[(211.9,159.2,3.,'none'),(204.8,182.6,3.,'none'),(131,50,12,'blue'),(131,75,14,'blue'),(130,112,12,'blue'),(126,140,14,'blue'),(-190.8,309.3,5.,'none'),(-169.,327.5,4.5,'none'),(-157,134,45,'arm','Bahnstraße'),(189,121,34,'duo'),(236.02,347.66,3.,'blue'),(238.9,348.4,1.5,'none'),(97,356,22,'globe'),(75.9,321.4,4,'globe')]                              # Bahnstrasse 2020-04: old concrete mast
SETTS=[[(107.5,94.5),(118.,92.),(124.,95.),(124.,107.),(111.,108.5)]]          # Am Markt, natural setts at the entrance (2025-07); the outline is estimated
SEEN=set(KERB)|{'Rosengarten','Am Markt','Primelstraße'}
def kerb(n,a,b,x,z):return KERB[n](a,b,x,z) if n in KERB else UP
# houses built from photos (sites10.py): their ground stays on one level, because the models were made for it. Everywhere else the terrain follows the laser data
LEVEL=((-137.5,297.5),(-14,296),(-140.3,315.7),(-141.1,234.9),(-142,309.5),(-142.4,304.7),(-142.9,329.1),(-36.6,301.2),(-77.9,304.7),(165.7,-62.9),(24,318),(8,312),(87,391))

# trees that the infrared picture took for conifers and the walk video of 12.2026 shows without leaves
LEAFY=((229.5,168.7),(229.5,154.3),(185.9,104.9),(-137.7,268.3))
# trees that stood without leaves when the surface model was made: four limes on the ring of the market square, places from six solved cameras (IMG_1258 0:35-0:48), second trunk at the yard in Dimitroffstrasse (IMG_1265 0:24-0:30); x, z, height, crown radius
TREES=((195.6,133.6,10.8,4.0),(203.5,126.4,11.0,4.1),(204.2,114.6,11.2,3.1),(198.5,107.0,9.2,2.4),(7.7,291.9,11.5,3.6),
 (-139.9,264.4,14.,4.0),(-138.0,265.3,15.,3.6),(-134.2,267.4,16.,2.6),(-135.2,268.9,16.,2.6),(-132.1,268.6,16.,2.8),(-127.9,267.9,17.,3.6),(-138.7,274.4,13.,4.4))     # row of tall trees in the park beside the senior home, trunks crossed from nine frames (IMG_1265 1:45-2:01)
