"""What is known about streets from pictures: KartaView street photos 2018-2025 (CC BY-SA 4.0, looked at only) and the pictures of the user.
A street that is missing here has not been seen on a picture: it gets a flush edge without a raised kerb and the plain mast lamp, and it is put on the list of photos to ask for."""
UP=.012                                                    # flush edge
# height of the kerb on one side of a street; (a,b) points from the street to that side (a east, b north)
KERB={
 'Prenzlauer Straße':lambda a,b,x,z:.10 if 234<z<352 else UP,          # white edge line and flush grass verge; raised kerb only around the junction (2024-07, 2025-07)
 'Bahnstraße':lambda a,b,x,z:.10 if a<-.3 and z>335 else .07 if 150<z<=335 else .04 if a<-.3 and -230<z<-60 or a>.3 and -90<z<-15 else UP,      # west side with pavers north of the station, old low stones in the south (2020-04, 2022-05)
 'Akazienstraße':lambda a,b,x,z:.08,
 'Birkenstraße':lambda a,b,x,z:.05,
 'Rüsternstraße':lambda a,b,x,z:.05 if b<-.3 else UP,
 'Wacholderweg':lambda a,b,x,z:UP,'Am Parkplatz':lambda a,b,x,z:UP,'Fliederstraße':lambda a,b,x,z:UP,'An der Wildbahn':lambda a,b,x,z:UP,'Mühlenbecker Damm':lambda a,b,x,z:UP,
 'Hortensienstraße':lambda a,b,x,z:.04 if b<-.3 and 225<x<275 else UP,
 'Waldheimstraße':lambda a,b,x,z:.05 if b<-.3 and x<330 else UP,
 'Tannenstraße':lambda a,b,x,z:.07 if x>130 else UP,                    # pictures of the user: junction at REWE
 'Dimitroffstraße':lambda a,b,x,z:.07,'Fontanestraße':lambda a,b,x,z:.07,'Georges-Brassens-Platz':lambda a,b,x,z:.07}       # pictures of the user
SURFACE={'Rüsternstraße':'A','Rosengarten':'P'}            # map says pavers / cobbles, photos 2020-04 show smooth asphalt / rectangular concrete pavers
# lamps: blue post with a wide hat, grey post with a cylinder lamp under a disc, old mast with an arm
LAMP={'Bahnstraße':'blue','Akazienstraße':'blue','Rüsternstraße':'blue','Wacholderweg':'blue','Hortensienstraße':'blue','Am Parkplatz':'blue','Fliederstraße':'blue','Waldheimstraße':'blue','Dimitroffstraße':'blue','Prenzlauer Straße':'grey','Birkenstraße':'grey'}
LAMP_AT=[(-157,134,45,'arm')]                              # Bahnstrasse 2020-04: old concrete mast
SETTS=[[(107.5,94.5),(118.,92.),(124.,95.),(124.,107.),(111.,108.5)]]          # Am Markt, natural setts at the entrance (2025-07); the outline is estimated
SEEN=set(KERB)|{'Rosengarten','Am Markt'}
def kerb(n,a,b,x,z):return KERB[n](a,b,x,z) if n in KERB else UP
# houses built from photos (sites10.py): their ground stays on one level, because the models were made for it. Everywhere else the terrain follows the laser data
LEVEL=((-137.5,297.5),(-14,296),(-140.3,315.7),(-141.1,234.9),(-142,309.5),(-142.4,304.7),(-142.9,329.1),(-36.6,301.2),(-77.9,304.7),(165.7,-62.9),(24,318),(8,312),(87,391))
