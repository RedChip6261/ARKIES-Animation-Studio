"""Place the illustrated references on individual PDF panels for the reader."""
from sheets import *
os.makedirs('plates',exist_ok=True)
for tag,w,h in [('front',330,680),('back',330,680),('expression',418,444)]:
 c=Canvas('test/'+tag+'.pdf',pagesize=(w,h),pageCompression=1)
 for r in roles:
  i,j=lookup(r);n=len(boards[i])
  key={'front':'','back':'b','expression':'f'}[tag]+str(i)
  panel=analyze(key)[j]
  place(c,panel,10,14,w-20,h-28)
  c.showPage()
 c.save()
 subprocess.run(['pdftoppm','-r','72','-jpeg','-jpegopt','quality=88','test/'+tag+'.pdf','plates/'+tag],check=True)
 print(tag,flush=True)
