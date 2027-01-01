"""Where things are. Change with environment variables: BASDORF_DIST (browser edition), BASDORF_WORK (raw data, a few GB), CHROME."""
import os
ROOT=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..'))
DIST=os.environ.get('BASDORF_DIST',ROOT+'/browser-2.0.2/dist').rstrip('/')+'/'
WORK=os.environ.get('BASDORF_WORK',ROOT+'/tools/unity/work').rstrip('/')+'/'
PACKS=ROOT+'/Assets/StreamingAssets/basdorf/'
SHADERS=ROOT+'/Assets/Basdorf/Resources/Shaders/'
CHROME=os.environ.get('CHROME','/usr/bin/google-chrome')
for d in('raw','rawtex','rawmisc','glsl'):os.makedirs(WORK+d,exist_ok=True)
