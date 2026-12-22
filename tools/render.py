"""Fixed-step WebGL2 capture through Chromium. Software backend by default."""
from shoot import run
import argparse
a=argparse.ArgumentParser()
a.add_argument('--start',type=int,default=0);a.add_argument('--end',type=int,default=604)
a.add_argument('--width',type=int,default=1080);a.add_argument('--dir',default='film')
a.add_argument('--step',type=int,choices=(1,2),default=1);a.add_argument('--clean',action='store_true')
args=a.parse_args()
h=round(args.width*16/9)
run(args.dir,[('%04d'%(i//args.step),i,dict(mode='film',width=args.width,height=h,effects=not args.clean)) for i in range(args.start,args.end,args.step)])
