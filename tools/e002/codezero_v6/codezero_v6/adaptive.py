"""Lossless transport, critical-path planning, bounded adaptive retrieval."""
import zlib,json,collections,math,heapq,time
from context import Context

def pack(data):
    compressed=zlib.compress(data,6)
    return b'Z'+compressed if len(compressed)<len(data) else b'R'+data

def unpack(data):
    if data[:1]==b'Z': return zlib.decompress(data[1:])
    if data[:1]==b'R': return data[1:]
    raise ValueError('invalid packet')

def entropy(data):
    return -sum((n/len(data))*math.log2(n/len(data)) for n in collections.Counter(data).values()) if data else 0

def plan(tasks, durations):
    children={n:[] for n in tasks}; degree={n:0 for n in tasks}
    for n,t in tasks.items():
        for d in t.get('deps',[]): children[d].append(n);degree[n]+=1
    q=collections.deque(n for n in tasks if not degree[n]); order=[]
    while q:
        n=q.popleft();order.append(n)
        for c in children[n]:
            degree[c]-=1
            if not degree[c]:q.append(c)
    if len(order)!=len(tasks):raise ValueError('cycle')
    score={}
    for n in reversed(order):score[n]=max(0,durations.get(n,1))+max((score[c] for c in children[n]),default=0)
    return sorted(order,key=lambda n:-score[n])

class AdaptiveContext(Context):
    def __init__(self,db,capacity=128):
        super().__init__(db);self.cache={};self.capacity=max(1,capacity);self.hits=0
    def index(self,path,text):
        super().index(path,text);self.cache.clear()
    def retrieve(self,query,budget=2048):
        key=(query,budget)
        if key in self.cache:
            self.hits+=1;v,n=self.cache[key];self.cache[key]=(v,n+1);return v
        v=super().retrieve(query,budget)
        if len(self.cache)>=self.capacity:del self.cache[min(self.cache,key=lambda k:self.cache[k][1])]
        self.cache[key]=(v,1);return v
