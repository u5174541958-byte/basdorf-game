"""Icon of the game: letter B, two streets and the arrow of the map, 256 pixels.   python3 icon.py Assets/Basdorf/Icon.png Assets/Basdorf/Resources/Fonts/Inter-Bold.otf"""
import sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
S=1024;im=Image.new('RGBA',(S,S),(0,0,0,0));g=Image.new('RGB',(S,S));p=g.load()
for y in range(S):
    k=y/S;c=tuple(round(a+(b-a)*k) for a,b in zip((38,78,66),(16,36,32)))
    for x in range(S):p[x,y]=c
d=ImageDraw.Draw(g)
def road(a,w):
    d.line(a,fill=(58,104,90),width=w,joint='curve')
road([(-60,800),(330,690),(1100,470)],120);road([(690,-60),(620,420),(760,1100)],120)
m=Image.new('L',(S,S),0);ImageDraw.Draw(m).rounded_rectangle((16,16,S-16,S-16),220,fill=255);im.paste(g,(0,0),m)
f=ImageFont.truetype(sys.argv[2],820);b=f.getbbox('B');w,h=b[2]-b[0],b[3]-b[1];x,y=(S-w)/2-b[0]-60,(S-h)/2-b[1]
sh=Image.new('RGBA',(S,S),(0,0,0,0));ImageDraw.Draw(sh).text((x+10,y+16),'B',font=f,fill=(6,16,14,190));sh=sh.filter(ImageFilter.GaussianBlur(18));im.alpha_composite(sh);D=ImageDraw.Draw(im);D.text((x,y),'B',font=f,fill=(244,248,244,255))
def arrow(cx,cy,k,c):D.polygon([(cx,cy-150*k),(cx+112*k,cy+118*k),(cx,cy+58*k),(cx-112*k,cy+118*k)],fill=c)
arrow(800,770,1.3,(16,36,32,255));arrow(800,770,1,(115,233,197,255))
im.resize((256,256),Image.LANCZOS).save(sys.argv[1])
