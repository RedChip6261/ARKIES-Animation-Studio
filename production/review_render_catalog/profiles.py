"""Create explicit independent construction targets for pending roles.
Existing anatomy JSON entries reused unchanged (except rendering tags).
New values derived solely from each WIP concept's authored dimensions; not production anatomy or approved models.
"""
import sys,json,math
from pathlib import Path
sys.path.insert(0,'production/cast_review_v1')
from design_profiles import PROFILES,FAMILIES
raw={p['id']:p['anatomy'] for p in json.load(open('production/cast/anatomy.json'))['identities']}
hair={'silver_bun':'bun','elder_stubble':'elder-crop','braid':'braid','prince':'neat','iron_crown':'crown','veil':'veil','warrior_beard':'warrior','silver_crop':'silver-crop','teacher_knot':'small-knot','short_tuft':'tuft','part_moustache':'part','hood':'hood','child_pigtails':'pigtails','guard_wrap':'wrap','delegate_turban':'turban','festival_wave':'wave','scribe_part':'part','loose_long':'braid','royal_crown':'crown','wind_wrap':'longwrap','attendant_crop':'crop','healer_bun':'bun','elder_bald':'elder-crop','competitor_sidecrop':'crop','student_flat':'short','traveller_wrap':'wrap','boatman_headband':'band','follower_quiff':'wave','mother_braid':'braid','gate_shave':'elder-crop','spy_hood':'hood'}
cloth={'sari':'sari','ascetic':'bare-shoulder-dhoti','movement_sari':'movement-wrap','royal_armor':'gold-armour-tunic','hollow_robe':'long-hollow-robe','scale_armor':'scale-armor','war_cloak':'war-cloak','grey_robe':'stiff-robe','teacher':'plain-teacher','short_tunic':'short-tunic','farmer':'farmer-dhoti','messenger':'messenger','child_frock':'frock','guard_armor':'guard-armour','delegate':'delegate-robe','festival':'festival','scribe':'scribe-robe','patient':'patient-robe','king_robe':'king-robe','wind_robe':'wind-robe','attendant':'attendant','healer':'healer-robe','mountain_elder':'mountain-robe','competitor':'competitor','student':'academy-tunic','traveller':'traveller-robe','boatman':'boatman-dhoti','follower':'follower','mother_sari':'sari','gatekeeper':'gatekeeper-robe','spy':'spy-robe'}
def gen(k,d):
 h=d['cm']/100;H=h/d['heads'];w=d['width'];female=d.get('female',False);child=d.get('child',False);elder=d.get('elder',False)
 leg=h*(.49 if child else .53);neck=H*(.20 if child else .23);L=h-H-neck-leg
 sw=h*(.19 if female else .213)*w;hip=h*(.175 if female else .157)*(1+.40*(w-1))
 skullw=H*.69*(.96+.16*(w-1));fdepth=H*(.83+.045*(d['nose']-1))
 mass=round(h*h*(17.0 if child else 21.1)*(w if not female else .92*w),1)
 return dict(basis='Independent provisional targets derived from exact authored WIP concept record, not approved',heightM=h,weightKg=mass,physique=d['cue'],skull=dict(lengthM=H,widthM=skullw,depthM=fdepth,jawWidthM=skullw*d['jaw']*.96,chinM=H*.22,browRidgeM=H*(.018 if female else .027),noseLengthM=H*.223*d['nose'],noseWidthM=H*.137*d['nose'],eyeSpacingM=H*.292*d['eye']),neck=dict(lengthM=neck,widthM=sw*(.25 if female else .26)),torso=dict(shoulderWidthM=sw,chestDepthM=h*(.103 if female else .114)*w,waistWidthM=sw*(.70 if female else .77),hipWidthM=hip,lengthM=L,belly=.25 if elder else .08,muscle=.20 if child or female or elder else max(.2,min(.92,.35+(w-1)*1.5))),limbs=dict(armLengthM=h*.389,upperArmM=h*.172,forearmM=h*.145,handLengthM=h*.097,handWidthM=h*(.045 if female else .048)*w,legLengthM=leg,thighM=leg*.48,shinM=leg*.45,footLengthM=h*.138,footWidthM=h*.052*w),ageMarks=dict(stoopDeg=7 if elder else 2,skinSag=.35 if elder else 0),hair=d['hair'],costume=d['cue'],props=[d['prop']])
people={k:v for k,v in PROFILES.items() if k not in ('lakshmi','chinni')}
people.update({d['id']:d for d in FAMILIES})
rows=[]
for k,d in people.items():
 a=raw.get(k) or gen(k,d)
 # explicit, only for our isolated review branch
 a=dict(a,castId=k,hairShape=hair[d['hair']],clothStyle=cloth[d['style']],designStyle=d['style'])
 rows.append(dict(id=k,anatomy=a,design=d,source='exact prior numeric anatomy' if k in raw else 'independent WIP concept-derived numerical draft',status='DRAFT ONLY — RED, not approved for animation'))
Path('production/review_render_catalog/profiles.json').write_text(json.dumps(rows,indent=2))
