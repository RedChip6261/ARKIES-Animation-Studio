from pathlib import Path
import subprocess,json,sys
shots=json.load(open('build/locked.json'))
def tiles(samples,cols,w,path):
 expr='+'.join('eq(n\\,'+str(n-1)+')'for n in samples)
 h=round(854*w/480)
 vf=f'select={expr},scale={w}:{h}:flags=lanczos,tile={cols}x{(len(samples)+cols-1)//cols}:padding=2:color=0x17222c'
 subprocess.run(['ffmpeg','-v','error','-threads','3','-i','build/E002_480p_Review.mp4','-vf',vf,'-an','-frames:v','1','-q:v','2','-y',path],check=True)
if __name__=='__main__':
 tiles([(a+b)//2 for n,a,b in shots],11,146,'qa/shot_review.jpg')
 tiles([283,318,321,333,355,381,440,464,529,564,608,627,1924,1964,1984,2000,2261,2278,2294,2307,2322,2338,2369,2399,3154,3183,3207,3226,3234,3249,3256,3277,3290,3308,3323,3563],6,156,'qa/contact_review.jpg')
