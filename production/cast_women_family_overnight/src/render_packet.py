"""Render the exact corrected packet without regenerating earlier procedural sources."""
from organic_cast import *
role=sys.argv[1];o=OUT/role;g=np.load(o/'geometry.npz');r=json.load(open(o/'native.json'));d=r['design'];m=NativeMesh();m.p=g['p'];m.t=g['tri'];m.c=g['c'];m.obj=r['sections'];m.poly=r['polygons'];face=Face(d,r['neck_plane'],0);face.h=d['height']-r['neck_plane']
render_sheets(role,m,d,face,o);print('EXACT_PACKET_RENDER',role,r['geometrySHA'])
