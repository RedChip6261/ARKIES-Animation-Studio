"""Render the exact corrected packet without regenerating earlier procedural sources."""
from organic_cast import *
role=sys.argv[1];o=OUT/role;g=np.load(o/'geometry.npz');r=json.load(open(o/'native.json'));d=r['design'];m=NativeMesh();m.p=g['p'];m.t=g['tri'];m.c=g['c'];m.obj=r['sections'];m.poly=r['polygons'];P,F,j,morphs=read_body(d);cut=j['joint-neck'][2]+d['height']*.005;bp,bf,bids,angs,ctr=clip_body(P,F,cut);face=Face(d,r['neck_plane'],ctr[1]);face.h=d['height']-r['neck_plane']
if role.startswith('tata'):face.z0-=.021;face.cy-=.064
render_sheets(role,m,d,face,o);print('EXACT_PACKET_RENDER',role,r['geometrySHA'])
