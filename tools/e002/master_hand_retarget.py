"""Engine-retargeted hand rig: preserve real MakeHuman bone roots, use actual
source phalange endpoints for distal direction, solve pinching tips to their
world guides while preserving measured link lengths. No geometry replacements.
"""
from mathutils import Vector
import math

def _world(p):return Vector((p[0]*.003,-p[2]*.003,p[1]*.003))

def _fabrik(root, initial, lengths, target):
    # Deterministic three-link anchored solver. If unreachable, return
    # the maximum natural extension; use measured residual rather than
    # moving/deforming skin or overextending a chain to fake contact.
    pts=[root.copy(),*[p.copy() for p in initial[1:]]]
    reach=sum(lengths);d=(target-root).length
    if d>reach-.0001:
        direction=(target-root).normalized()
        for i,length in enumerate(lengths):pts[i+1]=pts[i]+direction*length
    else:
        for _ in range(14):
            pts[-1]=target.copy()
            for i in range(2,-1,-1):
                diff=pts[i]-pts[i+1]
                if diff.length<1e-7:diff=Vector((0,-1,0))
                pts[i]=pts[i+1]+diff.normalized()*lengths[i]
            pts[0]=root.copy()
            for i,length in enumerate(lengths):
                diff=pts[i+1]-pts[i]
                if diff.length<1e-7:diff=Vector((0,1,0))
                pts[i+1]=pts[i]+diff.normalized()*length
            if (pts[-1]-target).length<.00015:break
    return pts

def solve_hand(B, matrices, handR, side, prefix, source, aim, data=None, frame_contacts=None):
    # Source includes five actual mesh centerline points (base, knuckle,
    # middle, DIP, fleshy tip), not only three bone head positions.
    digits=(data or {}).get('digits');prof=(data or {}).get('profile','relax');weight=float((data or {}).get('weight',0))
    if not digits or len(digits)!=5:return False
    report=[]
    for finger,native in [(1,4),(2,0),(3,1),(4,2),(5,3)]:
        ids=[f'{side}-finger-{finger}-{i}' for i in range(1,4)]
        if not all(k in B for k in ids):continue
        bones=[B[k] for k in ids];parent=bones[0].parent
        root=matrices[parent.name]@parent.matrix_local.inverted()@bones[0].head_local
        marks=[_world(x) for x in digits[native]]
        # Distal direction spans the real remaining two segments. Original
        # target_pose's last markers were identical, causing straight tails.
        dirs=[marks[1]-marks[0],marks[2]-marks[1],marks[4]-marks[2]]
        lengths=[max(.001,b.length) for b in bones]
        initial=[root]
        for b,d,l in zip(bones,dirs,lengths):
            if d.length<.00001:d=handR@(b.tail_local-b.head_local)
            initial.append(initial[-1]+d.normalized()*l)
        pts=initial
        if prof=='pinch' and native in (0,4) and weight>.85:
            # Match measured real source contact endpoints for opposing tips.
            # Preserve all lengths; blend rather than pop at transition.
            target=initial[-1].lerp(marks[-1],min(1,max(0,(weight-.85)/.15)))
            pts=_fabrik(root,initial,lengths,target)
            if __import__("os").environ.get("ARKIES_HAND_DEBUG"):print("HAND_TARGET",side,native,tuple(root),tuple(target),tuple(pts[-1]),(pts[-1]-target).length,flush=True)
        for i,bone in enumerate(bones):matrices[bone.name]=aim(bone,pts[i],pts[i+1],handR)
    return True
