"""Local lexical context compiler, with title indexing and bounded output."""
import sqlite3,re,ast,pathlib,json
class Context:
 def __init__(self,db):
  self.db=sqlite3.connect(db);self.db.execute('create virtual table if not exists chunks using fts5(path,title,body, tokenize="unicode61")')
 def index(self,path,text):
  chunks=[]
  if path.endswith('.py'):
   try:
    lines=text.splitlines();chunks=[(n.name,'\n'.join(lines[n.lineno-1:n.end_lineno])) for n in ast.walk(ast.parse(text)) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))]
   except SyntaxError:pass
  chunks.extend((f'{path}:{i+1}', '\n'.join(text.splitlines()[i:i+40])) for i in range(0,len(text.splitlines()),40))
  with self.db:
   self.db.execute('delete from chunks where path=?',(path,));self.db.executemany('insert into chunks values(?,?,?)',[(path,t,b) for t,b in chunks])
 def retrieve(self,query,budget=2048):
  terms=re.findall(r'\w+',query)[:20];out=[]
  if not terms:return '[]'
  for join in [' AND ',' OR ']:
   rows=self.db.execute('select path,title,body from chunks where chunks match ? order by bm25(chunks,2,4,1) limit 30',(join.join('"'+t+'"' for t in terms),)).fetchall()
   if rows:break
  seen=set()
  for p,t,b in rows:
   if (p,b) in seen:continue
   seen.add((p,b)); item={'path':p,'symbol':t,'text':b}
   while item['text'] and len(json.dumps(out+[item],ensure_ascii=False).encode())>budget:item['text']=item['text'][:len(item['text'])//2]
   if item['text']:out.append(item)
  return json.dumps(out,ensure_ascii=False) if budget>=2 else ''
