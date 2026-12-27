"""Exact neutral evaluated mesh height proof: lower cloth and outer coat must
remain beneath the actual fitted belt top, not appear as an artificial second
belt. Original student pixel rays established visible source root cause.
This is a geometry guard, separate from measured belt-surface triangle checks."""
import sys,numpy as np,json,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
for role in sys.argv[1:]:
 o=root/'output'/role;R=json.load(open(o/'native.json'));q=np.load(o/'native_eval.npz');P=q['p'];N=json.load(open(o/'native_qa.json'))
 assert hashlib.sha256(P.tobytes()+q['tri'].tobytes()).hexdigest()==N['native_eval_SHA']
 ss={n:(a,v)for n,a,v,*_ in R['sections']}
 def part(name):
  a,v=ss[name];return P[a:a+v]
 belt=part('Wardrobe • fitted cloth belt');leg=part('Wardrobe • physically separated leg fabric');tunic=part('Wardrobe • flared continuous woven tunic')
 assert len(belt)==9*96
 belt_upper=float(belt[-96:,2].min());leg_top=float(leg[:,2].max());tunic_top=float(tunic[:,2].max())
 report={'role':role,'actual_native_evaluated_sha256':N['native_eval_SHA'],'belt_top_min_m':belt_upper,'leg_cloth_highest_m':leg_top,'outer_tunic_highest_m':tunic_top,'actual_leg_below_belt_mm':(belt_upper-leg_top)*1000,'actual_outer_tunic_below_belt_mm':(belt_upper-tunic_top)*1000,'pass':belt_upper>max(leg_top,tunic_top),'scope':'actual neutral geometry height margin; independently measured belt/principal surface contacts remain separate.'}
 (o/'waist_tuck_clearance_qa.json').write_text(json.dumps(report,indent=2));print(role,report,flush=True)
