"""Local MCP stdio server. No remote deployment or arbitrary command tool."""
import json,sys,os
from runtime import Runtime
r=Runtime(os.environ.get('CODEZERO_DB','codezero.sqlite'))
TOOLS=[{'name':'index','description':'Index a source document','inputSchema':{'type':'object','properties':{'path':{'type':'string'},'text':{'type':'string'}},'required':['path','text']}},{'name':'retrieve','description':'Retrieve bounded source context','inputSchema':{'type':'object','properties':{'query':{'type':'string'},'budget':{'type':'integer'}},'required':['query']}},{'name':'batch','description':'Retrieve multiple queries within shared byte budget','inputSchema':{'type':'object','properties':{'queries':{'type':'array','items':{'type':'string'}},'budget':{'type':'integer'}},'required':['queries']}}]
for line in sys.stdin:
 try:
  m=json.loads(line);method=m['method'];p=m.get('params',{});i=m.get('id')
  if i is None:continue
  if method=='initialize':result={'protocolVersion':p.get('protocolVersion','2024-11-05'),'capabilities':{'tools':{}},'serverInfo':{'name':'codezero-v6','version':'6.0'}}
  elif method=='ping':result={}
  elif method=='tools/list':result={'tools':TOOLS}
  elif method=='tools/call':
   a=p.get('arguments',{});name=p['name']
   if name=='index':r.context.index(a['path'],a['text']);v={'indexed':True}
   elif name=='retrieve':v=json.loads(r.retrieve(**a))
   elif name=='batch':v=r.batch(**a)
   else:raise ValueError('unknown tool')
   result={'content':[{'type':'text','text':json.dumps(v,ensure_ascii=False)}]}
  else:raise ValueError('unknown method')
  print(json.dumps({'jsonrpc':'2.0','id':i,'result':result}),flush=True)
 except Exception as e:print(json.dumps({'jsonrpc':'2.0','id':locals().get('i'),'error':{'code':-32603,'message':str(e)}}),flush=True)
