# readiness of the four zones: how the percentages in AUDIT-2.0.6.md are made
import json,re,subprocess
A=json.load(open('/home/claude/ad/audit206.json'));A={int(k):v for k,v in A.items()};roof=[float(x) for x in re.findall(r'covered ([\d.]+) %',subprocess.run(['python3','/home/claude/ad/cover206.py'],capture_output=True,text=True).stdout)]
for k in range(4):
    a=A[k];seen=a['street m on a photo']/a['street m'];fac=a['houses with photo colours']/a['houses'];fen=a['plots with the fence of a photo']/a['plots'];tree=a['crown cells with a tree']/a['crown cells']
    p=[roof[k]/100,.7+.3*seen,.5+.5*fac,.5+.5*fen,tree];w=[20,20,25,20,15];r=sum(x*y for x,y in zip(p,w));print(k,'ready',round(r,1),'%  parts',[round(100*x) for x in p],' seen on photos: streets',round(100*seen),'facades',round(100*fac),'fences',round(100*fen),' mean',round(100*(seen+fac+fen)/3))
