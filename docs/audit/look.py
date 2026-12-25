"""look.py out.jpg "ex,ez,tx,ty,tz[,h[,fov]];..." cols [quality]: pictures from an eye on the ground to a target point"""
import sys,subprocess
sys.path.insert(0,'/home/claude/v11/audit')
from look_ import views
subprocess.run(['python3','/home/claude/v11/shoot.py',sys.argv[1],'520','340',sys.argv[4] if len(sys.argv)>4 else '1',';'.join(','.join(map(str,v)) for v in views(sys.argv[2])),sys.argv[3]],stderr=subprocess.DEVNULL,stdout=subprocess.DEVNULL)
