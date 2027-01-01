"""Four pieces of music for the car radio, calculated from notes: no samples, nothing foreign in them. music.py <folder for .ogg>"""
import numpy as np,sys,os,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
R=44100;rng=np.random.default_rng(7);OUT=sys.argv[1];hz=lambda m:440*2**((m-69)/12)
def table(n,kind):
    x=np.arange(4097)/4096*2*np.pi;k=np.arange(1,n+1)[:,None];a={'saw':1/k,'sq':(k%2)/k,'tri':(k%2)/k**2*np.where(k%4==1,1,-1)}[kind];return (a*np.sin(k*x)).sum(0)*.6
T={}
def osc(f,n,kind='saw',ph=None,vib=0):
    h=int(min(220,max(1,15000/f)));t=T.setdefault((h,kind),table(h,kind));p=(rng.random() if ph is None else ph)+np.arange(n)*f/R
    if vib:p=p+np.sin(np.arange(n)/R*2*np.pi*5.2)*vib*f/R*np.minimum(1,np.arange(n)/R*2)*700
    return np.interp(p%1*4096,np.arange(4097),t)
def env(n,a,d,s,r):
    t=np.arange(n)/R;L=n/R;e=np.minimum(t/max(a,1e-4),1)*(s+(1-s)*np.exp(-np.maximum(0,t-a)/max(d,1e-4)));return e*np.clip((L-t)/max(r,1e-4),0,1)
def flt(x,f,kind='low',o=2):return sosfilt(butter(o,np.clip(f,20,R*.45),kind,fs=R,output='sos'),x,axis=0)
def sweep(x,c):                                                          # low-pass whose corner moves: between ready filtered versions
    F=np.geomspace(140,14000,9);i=np.clip(np.interp(np.log(c),np.log(F),np.arange(9)),0,7.999);o=np.zeros_like(x);Y=[flt(x,f) for f in F]
    for k in range(9):w=np.clip(1-np.abs(i-k),0,1);o+=Y[k]*(w[:,None] if x.ndim>1 else w)
    return o
def room(x,s=2.2,g=.3,lo=250,hi=6000,pre=.02):
    n=int(s*R);t=np.arange(n)/R;h=rng.normal(size=(n,2))*np.exp(-t*6.9/s)[:,None];h=flt(flt(h,hi),lo,'high');h/=np.sqrt((h**2).sum(0));h=np.vstack([np.zeros((int(pre*R),2)),h]);return x+g*np.stack([fftconvolve(x[:,c],h[:,c])[:len(x)] for c in(0,1)],-1)
class Song:
    def __init__(s,bpm,bars):s.b=60/bpm;s.n=int((bars*4*s.b+3)*R);s.bus={};s.hits=[];s.bars=bars
    def put(s,bus,beat,x,g=1,pan=0):
        b=s.bus.setdefault(bus,np.zeros((s.n,2)));i=int(beat*s.b*R);x=x[:max(0,s.n-i)]
        if x.ndim==1:x=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],-1)*1.0
        b[i:i+len(x)]+=x*g
    def duck(s,depth=.7,rel=.22):
        d=np.ones(s.n);n=int(rel*R*1.6);c=1-depth*np.exp(-np.arange(n)/(rel*.38*R))*np.clip(1-np.arange(n)/n,0,1)
        for h in s.hits:i=int(h*s.b*R);m=min(n,s.n-i);d[i:i+m]=np.minimum(d[i:i+m],c[:m])
        return d[:,None]
    def end(s,x,name,loud=.17):
        x=flt(x,28,'high');e=int(3*R);x[-e:]*=np.linspace(1,0,e)[:,None]**1.5;lv=np.sqrt(flt((x**2).mean(1),1.2,'low',1).clip(1e-9));x=x*(loud/np.sqrt((x**2).mean()))*((lv.max()*.5/np.maximum(lv,lv.max()*.25))**.22)[:,None];x=np.tanh(x*1.15)*.93
        wavfile.write('/tmp/mu/t.wav',R,(x*32000).astype(np.int16));subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/mu/t.wav','-c:a','libvorbis','-q:a','4',OUT+name],check=True);print(name,round(len(x)/R),'s',os.path.getsize(OUT+name)//1000,'KB rms %.3f peak %.2f'%(np.sqrt((x**2).mean()),abs(x).max()))
def kick(l=.34,a=150,b=46,c=.9):
    n=int(l*R);t=np.arange(n)/R;f=b+(a-b)*np.exp(-t*34);return np.tanh((np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t*9)+c*.35*rng.normal(size=n)*np.exp(-t*420))*1.5)*np.clip((l-t)*40,0,1)
def snare(l=.24,f=188,tone=.5,br=1.):n=int(l*R);t=np.arange(n)/R;return tone*np.sin(2*np.pi*f*t*(1+.5*np.exp(-t*50)))*np.exp(-t*24)+br*flt(rng.normal(size=n),1500,'high')*np.exp(-t*17)*.42
def clap():n=int(.3*R);t=np.arange(n)/R;e=sum(np.exp(-np.maximum(0,t-d)*210)*(t>=d) for d in(0,.011,.022))+.7*np.exp(-np.maximum(0,t-.03)*17)*(t>=.03);return flt(flt(rng.normal(size=n),900,'high'),7000)*e*.36
def hat(l=.05,g=1.):n=int((l*4+.02)*R);t=np.arange(n)/R;return flt(rng.normal(size=n),7600,'high')*np.exp(-t/l)*.30*g
def pad(ch,L,v=5,br=1.):
    n=int(L*R);o=np.zeros((n,2))
    for m in ch:
        for k in range(v):d=(k-(v-1)/2)*.085;w=osc(hz(m+d),n);p=(k/(v-1)*2-1)*.8;o+=np.stack([w*np.sqrt((1-p)/2),w*np.sqrt((1+p)/2)],-1)
    return o*env(n,.25,2,.8,.5)[:,None]/len(ch)/v**.5
def keys(m,L,v=1.):                                                     # electric piano: two bells
    n=int((L+.9)*R);t=np.arange(n)/R;f=hz(m);x=np.sin(2*np.pi*f*t+1.5*v*np.exp(-t*3.2)*np.sin(2*np.pi*f*t))+.22*np.sin(2*np.pi*f*t+.9*np.exp(-t*12)*np.sin(2*np.pi*f*14*t));return x*np.exp(-t*(1.5+f/900))*np.minimum(1,t*300)*np.clip((L+.9-t)/.5,0,1)*v*.5
on=lambda b,*r:any(x<=b<y for x,y in r)
# ---- 1: night road, 104 beats a minute
def one():
    s=Song(104,52);ch=[(57,[57,60,64,69]),(53,[57,60,65,69]),(48,[55,60,64,67]),(55,[55,59,62,67])];B=s.b;mel=[(0,76,1.5),(1.5,74,.5),(2,72,1),(3,69,1),(4,72,1.5),(5.5,74,.5),(6,76,2),(8,79,1.5),(9.5,76,.5),(10,74,1),(11,72,1),(12,74,3),(15,71,1)]
    for b in range(52):
        r,c=ch[b%4];s.put('pad',b*4,pad(c,4*B+.4),.9)
        for k in range(16):s.put('arp',b*4+k/4,osc(hz([c[0],c[1],c[2],c[3],c[2]+12,c[3],c[2],c[1]][k%8]+12),int(.20*R),'sq')*env(int(.20*R),.003,.07,.1,.03),.34,.55*(1 if k%2 else -1))
        if on(b,(8,36),(40,50)):
            for k in range(8):s.put('bass',b*4+k/2,osc(hz(r-24+(12 if k%4==3 else 0)),int(.27*R))*env(int(.27*R),.004,.16,.45,.03)+.6*np.sin(2*np.pi*hz(r-24)*np.arange(int(.27*R))/R)*env(int(.27*R),.004,.3,.6,.03),.8)
            for k in range(4):s.put('dr',b*4+k,kick(),.95);s.hits.append(b*4+k)
        if on(b,(16,36),(40,50)):
            for k in(1,3):s.put('sn',b*4+k,snare(.3,182,.6),.85)
            for k in range(8):s.put('dr',b*4+k/2+.0,hat(.03 if k%2==0 else .07,.8 if k%2 else .5),1,.2)
        if b in(35,39):
            for k in range(8):s.put('sn',b*4+2+k/4,snare(.16,170+k*9,.8),.35+.07*k)
    for st,tr in((16,0),(20,0),(24,0),(28,0),(40,12),(44,12)):
        for o,m,l in mel:
            n=int((l*B+.1)*R);w=(osc(hz(m+tr+.05),n,vib=.004)+osc(hz(m+tr-.05),n,vib=.004))*env(n,.02,.5,.7,.12);s.put('lead',st*4+o,w,.30)
    t=np.arange(s.n)/R/(4*B);cut=np.interp(t,[0,8,16,35,36,40,41,52],[350,1600,3800,5200,900,2600,6000,700]);g=s.duck(.62);lead=s.bus['lead'];d=int(.75*B*R);ec=np.zeros_like(lead)
    for k in(1,2,3):ec[d*k:]+=np.roll(lead,k%2,1)[:-d*k]*.42**k
    x=room(sweep(s.bus['pad'],cut)*.62*g+sweep(s.bus['arp'],cut*1.3)*.55*g,2.8,.5)+room(flt(lead+ec,5200),2.4,.35)*.85+flt(s.bus['bass'],950)*.62*g+s.bus['dr']*.62+room(s.bus['sn'],1.1,.55,400,7000,.0)*.5;s.end(x,'01.ogg')
# ---- 2: fog over the field, slow, 78
def two():
    s=Song(78,38);ch=[(50,[65,69,72,76]),(43,[65,69,71,76]),(48,[64,67,71,74]),(45,[64,67,71,72])];B=s.b;sw=.085;pen=[72,74,76,79,81,84]
    for b in range(38):
        r,c=ch[b%4]
        for i,m in enumerate(c):s.put('k',b*4+i*.03,keys(m,3.2*B,.75),.5,(i-1.5)*.25);s.put('k',b*4+2.5+sw+i*.02,keys(m,1.2*B,.5),.36,(i-1.5)*.25)
        if b>=2:
            for o,l,m in((0,1.4,r-12),(1.5+sw,.5,r-12),(2.5+sw,1.2,r-5)):n=int(l*B*R);t=np.arange(n)/R;s.put('b',b*4+o,(np.sin(2*np.pi*hz(m)*t)+.25*osc(hz(m),n,'tri'))*env(n,.01,.9,.55,.06),.6)
        if b>=4 and not on(b,(20,22)):
            for o in(0,2.5+sw,*((3.5+sw,) if b%4==3 else ())):s.put('d',b*4+o,kick(.3,110,50,.4),.72);s.hits.append(b*4+o)
            for o in(1,3):s.put('d',b*4+o+.012,snare(.2,205,.45,.8),.50)
            for k in range(8):s.put('d',b*4+k/2+(sw if k%2 else 0),hat(.028,.35+.3*rng.random()),.8,.25)
        if b>=8 and b%2==0 and b<36:
            o=0
            while o<6.5:
                m=pen[rng.integers(0,6)];l=rng.choice([.5,.5,1,1.5]);s.put('m',b*4+o+(sw if o%1 else 0),keys(m+12*(rng.random()<.2),l*B,.7),.34,.3*np.sin(o));o+=l+(1 if rng.random()<.25 else 0)
    n=s.n;nz=flt(rng.normal(size=(n,2)),5200)*.006;cr=np.zeros((n,2));i=rng.integers(0,n,int(n/R*7));cr[i,rng.integers(0,2,len(i))]=rng.normal(size=len(i))*.10;k=s.bus['k'];t=np.arange(n);w=(np.sin(t/R*2*np.pi*.55)*.0016*R).astype(int);k=k[np.clip(t-60-w,0,n-1)];g=s.duck(.28,.3)
    s.end(flt(room(k*g,2.,.30)*.9+s.bus['b']*.62+s.bus['d']*.62+room(s.bus['m'],3.2,.6)*.8,6800)+nz+flt(cr,2500,'high'),'02.ogg',.15)
# ---- 3: last train, house, 122
def three():
    s=Song(122,60);ch=[(41,[56,60,63,67]),(37,[56,60,61,65]),(46,[56,61,65,68]),(36,[55,58,63,65])];B=s.b;hit=[0,.75,1.5,2.5,3.25];bl=[(0,0),(.75,0),(1.5,12),(2.25,0),(2.75,7),(3.5,12)]
    for b in range(60):
        r,c=ch[b//2%4]
        if on(b,(0,28),(34,60)):
            for k in range(4):
                if b<56 or k<4:s.put('dr',b*4+k,kick(.30,165,49),1);s.hits.append(b*4+k)
        if on(b,(4,28),(36,58)):
            for k in range(4):s.put('dr',b*4+k+.5,hat(.075,1.),.75,-.1)
            for k in range(16):s.put('dr',b*4+k/4,hat(.016,.35+.3*(k%4==2)),.7,.35)
        if on(b,(8,28),(36,58)):
            for k in(1,3):s.put('cl',b*4+k,clap(),1)
            for o,m in bl:n=int(.30*B*1.7*R);s.put('ba',b*4+o,(osc(hz(r+m-12 if r>40 else r+m),n,'sq')*.6+np.sin(2*np.pi*hz(r+m-12 if r>40 else r+m)*np.arange(n)/R))*env(n,.004,.13,.35,.03),.55)
        if on(b,(6,60)):
            for o in hit:
                x=pad(c,.30,5);s.put('st',b*4+o,x*np.exp(-np.arange(len(x))/R*9)[:,None]*3,.62)
        if on(b,(0,12),(26,44),(54,60)) and b%2==0:s.put('pd',b*4,pad([m+12 for m in c]+[c[0]],8*B+.5),.8)
        if on(b,(18,28),(40,56)):
            for o,m in((0,c[3]+12),(.75,c[2]+12),(1.5,c[3]+12),(2.75,c[1]+24),(3.5,c[2]+12)):
                if (b+int(o))%3!=2:s.put('pl',b*4+o,keys(m,.3,.9),.42,.5*np.cos(o*2+b))
    t=np.arange(s.n)/R/(4*B);g=s.duck(.78,.26);cs=np.interp(t,[0,6,16,27,28,34,36,60],[300,700,2600,5200,600,5000,3000,900]);d=int(.75*B*R);pl=s.bus['pl'];e=np.zeros_like(pl)
    for k in(1,2,3,4):e[d*k:]+=np.roll(pl,k%2,1)[:-d*k]*.5**k
    s.end(s.bus['dr']*.60+room(s.bus['cl'],.9,.35,500,8000,0)*.55+flt(s.bus['ba'],720)*.66*g+room(sweep(s.bus['st'],cs)*.8+(pl+e)*.55,2.2,.42)*g*.95+room(sweep(s.bus['pd'],cs*.8),3.5,.6)*g*.45,'03.ogg',.18)
# ---- 4: wet asphalt, drum and bass, 172
def four():
    s=Song(172,84);ch=[(38,[62,65,69,72]),(34,[62,65,70,74]),(31,[62,67,70,74]),(33,[61,64,69,73])];B=s.b
    for b in range(84):
        r,c=ch[b//4%4]
        if b%4==0:s.put('pd',b*4,pad(c,16*B+.8,7),.95)
        if on(b,(16,48),(56,80)):
            for o in(0,2.5)if b%2==0 else(0,1.5,2.75):s.put('dr',b*4+o,kick(.24,175,54),.95);s.hits.append(b*4+o)
            for o in(1,3):s.put('sn',b*4+o,snare(.20,212,.7),.95)
            for o in(1.75,2.25,3.75):
                if rng.random()<.6:s.put('sn',b*4+o,snare(.09,232,.35,.6),.24)
        if on(b,(8,48),(52,82)):
            for k in range(8):s.put('hh',b*4+k/2,hat(.03 if k%2 else .05,.7),.8,.2*(-1)**k)
            for k in range(16):s.put('hh',b*4+k/4,hat(.012,.3+.25*rng.random()),.6,.4)
        if on(b,(16,48),(56,80)):
            for o,l in(((0,1.4),(1.5,.9),(2.5,1.4)) if b%2==0 else ((0,2.4),(2.75,.6),(3.5,.45))):
                n=int(l*B*R);f=r if o!=3.5 else r+3;w=sum(osc(hz(f+d),n) for d in(-.16,-.05,.07,.18))*.35;w=sweep(w,260+520*(1+np.sin(np.arange(n)/R*2*np.pi*(1.45 if b%4<2 else 2.9)))*.9);s.put('ba',b*4+o,(np.tanh(w*1.8)*.7+np.sin(2*np.pi*hz(f)*np.arange(n)/R)*.9)*env(n,.006,2,.9,.03),.55)
        if on(b,(0,16),(24,48),(48,56),(64,84)):
            for k,m in enumerate((c[3]+12,c[1]+12,c[2]+12)):
                if b%2==0:s.put('pl',b*4+k*1.5+(.5 if k==2 else 0),keys(m,1.,.8),.5,(k-1)*.6)
    t=np.arange(s.n)/R/(4*B);g=s.duck(.5,.14);cp=np.interp(t,[0,14,16,46,48,55,57,84],[380,2600,1500,2400,700,4200,1800,500]);pl=s.bus['pl'];d=int(1.5*B*R);e=np.zeros_like(pl)
    for k in(1,2,3,4):e[d*k:]+=np.roll(pl,k%2,1)[:-d*k]*.52**k
    s.end(room(sweep(s.bus['pd'],cp),4,.6)*.62*g+room(pl+e,3.5,.55)*.62+s.bus['ba']*.56*g+s.bus['dr']*.66+room(s.bus['sn'],.7,.28,500,9000,0)*.70+flt(s.bus['hh'],6000,'high')*.62,'04.ogg',.18)
for f in(one,two,three,four):f()
