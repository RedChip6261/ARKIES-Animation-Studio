"""Independent exact raw mesh and vertex-color regeneration of selected
NaturalWardrobe V14 or royal candidates. Does not rerender diagnostics or
modify the existing candidate. Compare actual original source packet arrays."""
from pathlib import Path
import os,sys,json,hashlib,numpy as np
root=Path(__file__).resolve().parents[1]
existing=root/'output'
fresh=root/'work'/'exact_source_reproduction'
os.environ['CAST_OUT']=str(fresh)
from organic_cast import build_character,write_asset
for role in sys.argv[1:]:
 src=existing/role;M,d,j,m,c,f=build_character(role);p,rec=write_asset(role,M,d,j,m,c,f)
 a=np.load(src/'geometry.npz');b=np.load(p/'geometry.npz')
 exact={k:bool(np.array_equal(a[k],b[k]))for k in ['p','tri','c']}
 original=json.load(open(src/'native.json'))['geometrySHA']
 proof={'role':role,'raw_original_geometry_sha256':original,'raw_reproduced_geometry_sha256':rec['geometrySHA'],'positions_triangles_vertex_colors_exact':exact,'raw_packet_sha256_with_color':hashlib.sha256(a['p'].tobytes()+a['tri'].tobytes()+a['c'].tobytes()).hexdigest(),'pass':original==rec['geometrySHA'] and all(exact.values())}
 (src/'source_reproduction_qa.json').write_text(json.dumps(proof,indent=2));print(role,proof,flush=True)
 if not proof['pass']:raise RuntimeError('Source regeneration changed '+role)
