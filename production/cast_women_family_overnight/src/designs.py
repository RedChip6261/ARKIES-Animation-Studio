import json
from pathlib import Path
profile_path=Path(__file__).resolve().parents[1]/'data/profiles.json'
if not profile_path.exists():profile_path=Path(__file__).resolve().parents[2]/'cast_latest/cast_repo/production/review_render_catalog/profiles.json'
P={p['id']:p for p in json.load(open(profile_path))}
# Role-specific facial volumes, hair silhouette, expression, and dress structures.
# Unknown age/appearance remains provisional as the canonical role records require.
R={
 'ila':('Ila · seer', 'female','young',.72,.78,.73,1.15,.76,.85,1.10,.09,-.10,.87,1.0,'silver_braid','movement_sari',.94,1.02,'16 canon; long silver-thread braid, kohl, pale-blue movement wrap, hip scroll case'),
 'tata':('Tata Rudrayya · hidden mentor','male','elder',.80,.81,.96,.72,.92,1.28,.78,-.10,.10,1.06,.75,'receding','ascetic',.89,.85,'70s canon; stooped temple keeper, white stubble, dusty ivory dhoti, faded blue shoulder bundle, old burn scars'),
 'elder':('Prithvigiri elder','male','elder',.70,1.09,1.18,.83,.99,1.35,.70,-.16,.20,1.24,.75,'bald_fringe','mountain',.91,.88,'70s proposal; broad lower jaw, bald crown, silver side hair and squared beard, layered mountain cloth'),
 'mother':('Village mother · E030','female','adult',.80,.95,.86,1.12,.84,.93,1.06,-.035,.12,1.01,1.05,'mother_braid','sari',.98,1.09,'30s proposal; worried warm gaze, dark braid, earthy drape'),
 'sister':('Vishakha’s sister','female','young',.78,.87,.70,1.04,.76,.84,1.09,-.13,.15,.91,1.15,'loose_braid','patient',.87,.94,'Young adult proposal; tired gentle eyes, pale modest wrap and loose braid'),
 'vishakha':('Vishakha · general','female','adult',.80,1.04,1.12,1.02,.86,1.11,.96,.14,-.25,.91,.86,'battle_braid','armor',1.10,1.03,'30s canon; darker armored layers, snake-scale motif, veil, antidote vial'),
 'healer':('Healer','male','mature',.68,1.10,.91,1.16,.98,.96,.88,.01,.16,1.10,.94,'healer_bun','healer',1.04,1.06,'40–55 proposal; Telugu male healer, compact bun, pale work tunic and herb shawl'),
 'family_a':('Courtyard family · adult A','female','adult',.76,1.06,1.08,1.18,.91,1.07,.99,.03,.22,1.15,1.03,'low_bun','sari',1.08,1.14,'Background adult woman proposal, round calm face and olive cotton wrap'),
 'family_b':('Courtyard family · adult B','male','mature',.77,1.19,1.19,.93,1.05,1.21,.83,-.04,.08,1.14,.84,'part','farmer',1.12,1.02,'Background mature man, ample shoulders, moustache, dusty work clothes'),
 'family_c':('Courtyard family · elder C','female','elder',.73,1.00,.84,.89,.83,1.05,.85,-.06,.18,.93,.70,'silver_bun','sari',.88,.94,'Background older woman, silver low bun, plum-violet sari, aged but distinct from Lakshmi'),
 'family_d':('Courtyard family · child D','male','child',.83,.99,.78,1.18,.75,.73,1.20,.015,.11,.98,1.1,'tuft','child_tunic',.89,.91,'Background child, proposal 9–11; plain brown green short tunic and curled tuft'),
}
D={}
for id,(label,sex,stage,eth,width,jaw,cheek,chin,nose,eye,slope,brow,mouth,lip,hair,costume,build,hips,note) in R.items():
 p=P[id];a=p['anatomy'];g=p['design'];sk=a['skull'];head=a['heightM']/sk['lengthM']
 D[id]=dict(label=label,height=a['heightM'],heads=head,age=g['age'],sex=sex,stage=stage,eth=eth,muscle=.2 if sex=='male' else 0,weight=0,build=build,hips=hips,skin=g['skin'].lstrip('#'),hair=g['hairc'].lstrip('#'),hair_style=hair,face=dict(width=sk['widthM']*(.95+.18*width),depth=sk['depthM'],jaw=jaw,chin=chin,cheek=cheek,nose=nose,nosew=sk['noseWidthM']/.032,eye=eye,eyeslope=slope,brow=brow,mouth=mouth,lip=lip),costume=costume,palette=[c.lstrip('#') for c in g['colors']]+['6f5444'],note=note)
