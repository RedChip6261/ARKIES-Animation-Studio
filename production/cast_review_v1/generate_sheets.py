#!/usr/bin/env python3
"""Create original editable VECTOR DESIGN PROPOSALS, never animation-ready 3D.
Locked Krishna/Shiva images are referenced byte-for-byte; existing assets are never modified.
"""
import json, math, hashlib, textwrap
from pathlib import Path
from html import escape
from design_profiles import PROFILES, LOCKED, AUDIO_ONLY, FAMILIES
D=Path(__file__).resolve().parent
canon=json.loads((D/'canonical_cast.json').read_text())
BB=canon['bible']; R={r['id']:r for r in BB['characters']}
OUT=D/'sheets'; OUT.mkdir(exist_ok=True)
INK='#342D31'; BG='#191B27'; PAPER='#F0E4CB'
A=[]
def E(t): return escape(str(t),quote=True)
def P(d,fill='none',stroke=INK,sw=1.65,**kw): return '<path d="'+d+'" fill="'+fill+'" stroke="'+stroke+'" stroke-width="'+str(sw)+'" stroke-linecap="round" stroke-linejoin="round" '+ ' '.join(k.replace('_','-')+'="'+E(v)+'"' for k,v in kw.items())+'/>'
def O(cx,cy,rx,ry,fill,stroke=INK,sw=1.3):return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def L(x1,y1,x2,y2,c=INK,w=1.1):return f'<path d="M{x1} {y1}L{x2} {y2}" stroke="{c}" stroke-width="{w}" stroke-linecap="round" fill="none"/>'
def G(a,x=0,y=0,sx=1,sy=None,rot=0):return f'<g transform="translate({x} {y}) rotate({rot}) scale({sx} {sx if sy is None else sy})">'+a+'</g>'
def T(x,y,t,size=16,fill='#EFE5D0',cls='',weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" font-family="DejaVu Sans, Noto Sans Telugu, sans-serif" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" class="{cls}">{E(t)}</text>'
def txtwrap(x,y,t,width=90,size=16,space=22,fill='#D9CEBC',weight=400):
    return ''.join(T(x,y+i*space,l,size,fill,weight=weight) for i,l in enumerate(textwrap.wrap(t,width=width,break_long_words=False,break_on_hyphens=False)))
def dark(hex,k=.76):
    c=tuple(int(hex[i:i+2],16) for i in (1,3,5));return '#'+''.join(f'{max(0,min(255,round(v*k))):02x}' for v in c)
def lighten(hex,k=.28):
    c=tuple(int(hex[i:i+2],16) for i in (1,3,5));return '#'+''.join(f'{round(v+(255-v)*k):02x}' for v in c)
def hair_back(p,view):
    hc=p['hairc']; h=p['hair']; c=dark(hc,.75); q=lighten(hc,.22)
    if h in ['braid','mother_braid','loose_long','veil']:
        # tapered interlocking plait following nape; each has different length & swing
        length={'braid':178,'mother_braid':133,'loose_long':161,'veil':112}[h]
        xx=20 if view=='profile' else (14 if view=='threequarter' else 0)
        out=P(f'M{xx-15} 89 Q{xx-20} 119 {xx-12} 140 Q{xx-17} {length-6} {xx+3} {length+28} Q{xx+16} {length+18} {xx+14} {length-1} L{xx+13} 99Z',hc)
        for k in range(int((length-91)/11)+1):
            y=101+k*11; w=max(5,15-k*.65)
            out+=P(f'M{xx-w} {y}Q{xx-2} {y+6} {xx+w} {y+1}Q{xx+3} {y+9} {xx} {y+13}Q{xx-6} {y+9} {xx-w} {y}',dark(hc,.9),c,.8)
        out+=P(f'M{xx-8} {length+11} L{xx+8} {length+10} L{xx+7} {length+16} L{xx-8} {length+17}Z','#CEB773' if h!='braid' else '#C8D7D9',c,.9)
        return out
    if h in ['silver_bun','healer_bun','teacher_knot']:
        x=29 if view=='profile' else 23 if view=='threequarter' else 0
        y=75 if h=='silver_bun' else 53 if h=='healer_bun' else 18
        out=O(x,y,25,23,hc,c,1.6)
        for j in range(6):out+=P(f'M{x-18+j*3} {y-16}Q{x-10+j*5} {y+4} {x-13+j*5} {y+17}','none',q,.9)
        return out
    if h=='child_pigtails':
        return P('M-31 63Q-60 76 -45 124Q-27 137 -24 108L-13 77Z',hc)+P('M30 65Q59 80 45 127Q25 139 27 107L13 78Z',hc)+P('M-49 92l17 -5 -3 11 -14 3z','#AC6647')+P('M39 87l14 6 -4 8 -12 -7z','#AC6647')
    return ''
def hairstyle(p,view):
    h=p['hair'];hc=p['hairc'];c=dark(hc,.58);l=lighten(hc,.23);q=lighten(hc,.11)
    if view=='rear':
        crown={'elder_bald':'M-40 49Q-46 3 -17 -9 Q0 -19 16 -9Q46 3 40 49L29 91Q0 114 -31 90Z','guard_wrap':'M-53 45Q-62 13 -36 -2Q0 -27 39 -2Q58 9 52 54L38 87L-39 90Z','iron_crown':'M-50 50L-52 -9L-26 8L-10 -27L0 0L20 -25L32 6L54 -10L51 51L40 90Q0 112 -40 90Z'}.get(h,'M-44 47Q-52 -2 -18 -16Q17 -23 44 0Q55 19 43 54L34 90Q0 106 -34 90Z')
        out=P(crown,hc,c,1.7)
        for j in [-36,-27,-16,-6,6,17,28,36]:out+=P(f'M{j*.7} -7 Q{j*1.2} 28 {j} 62 Q{j*.8} 82 {j*.4} 92','none',l,1.15)
        if h in ['silver_bun','healer_bun','teacher_knot','braid','mother_braid','loose_long','veil','child_pigtails']:out+=hair_back(p,view)
        return out
    if view=='profile':
        if h in ['elder_bald','gate_shave']:
            return P('M-39 47 Q-52 20 -34 4L-24 10Q-22 32 -17 41L-21 81L-38 87Z',hc,c,1.5)
        if h in ['guard_wrap','delegate_turban','traveller_wrap','boatman_headband','wind_wrap','hood','spy_hood','veil']:
            out=P('M-46 51Q-62 13 -35 -7Q6 -27 38 -2L44 22L31 30Q-3 20 -20 40L-21 78L-42 84Z',hc,c,1.5)
            out+=P('M-50 29Q-23 18 38 16L43 27Q-10 31 -45 49Z',q,c,1.1)
            if h in ['hood','spy_hood','veil']:out+=P('M-46 14Q-57 47 -37 104L-12 112L-24 74L-21 41Z',q,c,1.2)
            return out
        out=P('M-47 48Q-55 10 -29 -6Q3 -25 31 -7Q46 6 40 28L30 35Q20 16 6 21Q-11 28 -17 42L-20 73Q-33 94 -45 89Z',hc,c,1.6)
        for j in range(7):out+=P(f'M{-31+j*7} {-6+1.2*j}Q{-23+j*6} 17 {-31+j*4} 49Q{-28+j*2} 71 -39 82','none',l,1.05)
        return out
    # Front and 3/4: authored separate silhouettes per identity's hair type
    paths={
    'silver_bun':'M-44 53Q-50 11 -32 -5Q-17 -24 0 -13Q13 -22 34 -4Q51 15 44 54L36 77L31 42Q15 24 0 3Q-18 23 -33 43L-36 79Z',
    'healer_bun':'M-44 48Q-44 8 -24 -2Q0 -28 31 -6Q48 11 44 48L32 72L29 37Q13 32 0 14L-29 37L-34 70Z',
    'teacher_knot':'M-44 54Q-52 8 -28 -11Q-7 -22 15 -9Q40 -13 45 27L40 52L29 67L26 34Q-3 13 -32 40L-37 70Z',
    'elder_stubble':'M-42 54Q-50 26 -29 4Q-12 -7 -7 5L-21 25L-20 47L-32 73Z M21 20Q39 22 43 55L34 77L26 54Z',
    'elder_bald':'M-42 55Q-45 40 -38 29L-28 35L-30 68L-39 82Z M32 32L41 28Q50 58 39 83L28 68Z',
    'braid':'M-47 58Q-58 17 -26 -9Q-11 -20 3 -13Q20 -22 42 -3Q55 16 45 54L33 82L32 40Q16 26 3 8Q-10 26 -32 39L-36 80Z',
    'mother_braid':'M-46 54Q-54 21 -33 1Q-21 -21 -3 -13Q17 -20 35 0Q50 14 44 58L35 75L29 39Q12 25 -1 10Q-22 31 -33 42L-37 74Z',
    'loose_long':'M-45 56Q-59 20 -32 -10Q-7 -23 19 -12Q46 -9 51 18Q53 58 43 107L30 111L34 66L27 35Q0 20 -13 10L-34 42L-35 109L-48 105Z',
    'prince':'M-44 45Q-50 10 -28 -12Q-10 -21 9 -13Q34 -23 44 5L49 37L35 61L30 27Q-3 3 -30 33L-36 59Z',
    'iron_crown':'M-44 57L-54 4L-40 9L-40 -19L-22 1L-13 -28L0 -6L14 -28L25 0L42 -18L44 10L54 3L44 59L32 73L28 35L-28 35L-32 73Z',
    'veil':'M-47 64Q-59 13 -21 -12Q14 -29 43 -10Q57 18 51 59L48 105L34 108L32 33Q-5 13 -32 39L-37 100L-50 109Z',
    'warrior_beard':'M-44 54Q-55 7 -28 -7Q-19 -17 -8 -13L3 -22L15 -12Q38 -20 47 8L46 61L35 77L28 31Q7 20 -10 25L-33 41L-36 80Z',
    'silver_crop':'M-43 50Q-52 16 -31 0L-21 -9L-12 -5L3 -16L15 -8Q41 -17 48 15L45 54L34 68L30 35Q2 15 -31 36L-36 66Z',
    'short_tuft':'M-43 48Q-50 9 -29 -7L-15 -7L-5 -17L3 -5L22 -14L29 -3L44 3L49 31L39 62L30 28L19 39L3 23L-9 37L-34 39L-36 63Z',
    'part_moustache':'M-43 51Q-53 7 -24 -10Q-1 -19 17 -11Q39 -13 45 14L46 52L35 69L28 35Q-6 18 -31 39L-36 67Z',
    'hood':'M-49 64Q-58 11 -25 -8Q15 -27 45 0L53 53L48 106L33 113L32 41Q-1 20 -30 43L-33 111L-48 105Z',
    'child_pigtails':'M-44 52Q-54 13 -25 -6Q-8 -17 0 -12Q17 -20 38 2L46 45L37 68L29 38Q11 25 0 12Q-15 31 -34 39L-36 71Z',
    'guard_wrap':'M-51 52Q-62 14 -35 -6Q-1 -23 36 -5Q57 8 52 47L43 61L29 36L-29 34L-40 61Z',
    'delegate_turban':'M-56 53Q-64 5 -35 -14Q-1 -36 34 -9L47 1L58 28L52 56L36 66L31 36L-31 37L-36 68Z',
    'festival_wave':'M-42 55Q-53 16 -22 -12Q-6 -31 11 -18L18 -9Q47 -21 51 10L45 54L32 64L26 29Q7 21 -7 14Q-17 33 -36 38Z',
    'scribe_part':'M-42 53Q-44 -2 -15 -9L4 -16L23 -10L39 2L43 50L34 64L29 31Q9 19 -13 25L-34 40L-38 64Z',
    'royal_crown':'M-43 57Q-50 19 -29 -2L-31 -18L-14 -4L-6 -26L7 -7L26 -20L30 -1Q49 9 44 56L36 72L29 35L-29 35L-36 72Z',
    'wind_wrap':'M-47 48Q-54 7 -28 -8L-8 -17L17 -12L39 4L50 36L41 64L29 38L-31 38L-37 68Z',
    'attendant_crop':'M-43 50Q-49 15 -30 1L-23 -5L-2 -9L18 -11L31 -6L43 11L45 52L34 65L27 33Q7 18 -26 38L-35 65Z',
    'competitor_sidecrop':'M-45 54Q-53 6 -28 -7L-12 -18L11 -14L38 -4L49 13L44 51L31 65L29 27Q17 20 4 11Q-14 28 -32 30L-37 65Z',
    'student_flat':'M-43 53Q-48 10 -25 -4Q-7 -12 15 -8L41 4L46 46L36 64L31 34L7 24L-13 32L-34 37L-37 67Z',
    'traveller_wrap':'M-53 58Q-57 13 -30 -6Q9 -17 45 3L55 39L49 92L36 101L31 37L-31 37L-35 84Z',
    'boatman_headband':'M-44 55Q-52 10 -25 -8Q-6 -22 15 -9L38 -4L49 25L43 54L30 66L27 32L-32 37L-36 69Z',
    'follower_quiff':'M-45 51Q-49 5 -23 -9L-2 -16L17 -24L36 -9L45 7L44 49L32 66L29 30Q8 22 -1 11Q-22 36 -34 38Z',
    'gate_shave':'M-42 55L-38 12L-29 7L-23 18L-25 50L-35 72Z M29 12L41 18L44 54L35 71L26 49Z',
    'spy_hood':'M-55 65Q-59 7 -25 -9L-3 -22Q28 -20 49 9L58 62L49 114L32 118L34 45Q1 18 -33 45L-35 120L-54 114Z'
    }
    out=P(paths.get(h,paths['student_flat']),hc,c,1.6)
    if h in ['guard_wrap','delegate_turban','traveller_wrap','wind_wrap','boatman_headband','hood','spy_hood','veil']:
        out+=P('M-48 24Q-9 2 42 13L48 26Q-3 14 -47 42Z',q,c,1.3)+P('M-45 34Q-8 14 47 24','none',l,1.3)
        if h=='delegate_turban':out+=O(4,11,5,8,'#D2AE70',c,1)
        if h=='wind_wrap':out+=P('M41 21Q59 25 65 54L50 82L42 56Z',q,c,1)
    elif h not in ['elder_bald','gate_shave','elder_stubble','iron_crown','royal_crown']:
        # stroke paths follow the part and hairline, not horizontal helmet ribs
        if h in ['silver_bun','braid','mother_braid','loose_long','child_pigtails','veil','healer_bun']:
            for i in range(6):
                v=4+i*5
                out+=P(f'M{-3-v*.23} {-11+i*1.6}Q{-17-v*.27} {10+i*1.5} {-29-i*1.8} {36+i*1.4}','none',l,.95)+P(f'M{3+v*.22} {-11+i*1.6}Q{17+v*.28} {10+i*1.5} {29+i*1.8} {36+i*1.4}','none',l,.95)
        else:
            for i in range(7):out+=P(f'M{-29+i*9} {-7+(i%2)*2}Q{-18+i*7} {8+i*.6} {-34+i*10} {31+i*.4}','none',l,1.0)
    if h in ['royal_crown','iron_crown']:
        trim='#D5AA54' if h=='royal_crown' else '#67636A'
        out+=P('M-38 11L-31 -14L-13 5L0 -18L11 5L29 -13L39 11L35 27L-35 27Z',trim,c,1.4)+O(0,9,5,7,'#AA623C' if h=='royal_crown' else '#9EA1A1',c,1)
    return out

def head(p,view='front',emotion='neutral'):
    sc=p['skin']; d=dark(sc,.77); blush=dark(sc,.88); hl=lighten(sc,.18); hair=p['hairc'];j=p['jaw'];e=p['eye'];nose=p['nose'];older=p.get('elder',False)
    fem=p.get('female',False); emo={'neutral':0,'concern':-1,'warm':1,'resolve':-2,'listen':.3}.get(emotion,0)
    style=p['face']; bshift={'strict':-2,'stern':-2,'focused':-1,'smirk':1,'wise':1,'warm':1,'worried':2,'cold':-3,'cheerful':2,'guarded':-1,'shy':1}.get(style,0)+emo
    if view=='rear':
        base=O(0,45,42,58,sc,INK,1.7)+O(-43,56,5,11,sc)+O(43,56,5,11,sc)
        return base+hairstyle(p,view)
    if view=='profile':
        # profile faces actor left to right on page; no squashed front.
        out=hair_back(p,view)+P(f'M-37 24Q-22 -3 12 1Q38 3 39 32L37 45L{48+nose*8:.1f} 62L40 67L41 79L43 84L39 90Q37 109 16 116L-12 112Q-33 93 -36 70Q-47 64 -42 53Z',sc,INK,1.6)
        out+=P('M-31 36Q-10 33 12 44Q26 62 17 80Q11 102 19 115L-12 112Q-34 92 -34 68Z',d,'none',0)
        out+=O(-20,62,8,13,sc,INK,1.35)+P('M-23 57Q-16 50 -15 60Q-20 60 -18 68','none',d,1)
        cy=49+bshift*.35
        out+=P(f'M15 {cy}Q25 {cy-7*e} 35 {cy-2}Q28 {cy+6*e} 15 {cy}Z','#F4E8D6',INK,1.35)+O(28,cy,3.8*e,4.8*e,'#553D2A',INK,.65)+O(30,cy-1.5,1.3,1.5,'#FFF1D4','none',0)
        out+=P(f'M14 {cy-9}Q25 {cy-14+bshift} 36 {cy-9}','none',dark(hair,.5),2.7)
        out+=P('M40 68L34 69','none',d,1.4)+P(f'M38 85Q26 {84+emo*2} 21 87','none',dark(sc,.54),1.5)
        if older: out+=P('M10 60l-8 2M6 65l-7 4M17 82Q18 94 12 99','none',d,1.15)
        if p['hair'] in ['warrior_beard','elder_bald','elder_stubble']:out+=P('M25 91Q38 91 38 97Q37 115 18 121L-5 114L5 97Z',hair,INK,1.2)
        return out+hairstyle(p,view)
    shift=12 if view=='threequarter' else 0
    x=shift
    out=hair_back(p,view)
    # individual jaw and cheek contours are shaped by authored proportions, not copied geometry.
    Lx=-43+(4 if shift else 0); Rx=43
    out+=P(f'M{Lx} 48Q{Lx-5} 24 -31 12Q0 -3 31 12Q{Rx+5} 25 {Rx} 48L{Rx-2} 78Q{34*j+x*.2:.1f} 103 {13+x:.1f} 116Q{x} 122 {-13+x:.1f} 116Q{-34*j+x*.25:.1f} 103 {Lx+3} 78Z',sc,INK,1.7)
    out+=P(f'M{Lx} 43Q{Lx+13} 41 {Lx+17} 64L{Lx+9} 86Q{-18+x} 108 {x} 116Q{-28+x} 119 {-34*j+x*.25:.1f} 103Q{Lx+3} 86 {Lx} 43Z',d,'none',0)
    out+=P(f'M{x+6} 20Q{x+26} 24 {x+28} 50Q{x+18} 53 {x+10} 40Z',hl,'none',0)
    out+=O(Lx,57,6,13,sc,INK,1.2)+O(Rx,57,6,13,sc,INK,1.2)
    for u in [Lx,Rx]:out+=P(f'M{u-2} 51q8 -4 3 10','none',d,1)
    if fem and not p.get('child'):out+=O(Lx,69,2.6,3.3,'#C9A250',INK,.75)+O(Rx,69,2.6,3.3,'#C9A250',INK,.75)
    # Eyes: angular upper lid with iris, lower lid facial structure and brow.
    for side in [-1,1]:
        xx=x+side*20; ew=(13.0 if side==1 or not shift else 8.0)*e; ey=51+side*(1 if shift else 0)+bshift*.25
        upper=4.2*e+(1.3 if style in ['shy','cheerful','warm'] else 0)
        lower=4*e
        if emotion=='warm': upper*=.72; lower*=.80
        out+=P(f'M{xx-ew:.1f} {ey:.1f}Q{xx-6:.1f} {ey-upper:.1f} {xx:.1f} {ey-upper:.1f}Q{xx+6:.1f} {ey-upper+1:.1f} {xx+ew:.1f} {ey+.2:.1f}Q{xx+6:.1f} {ey+lower:.1f} {xx-1:.1f} {ey+lower:.1f}Q{xx-8:.1f} {ey+lower-1:.1f} {xx-ew:.1f} {ey:.1f}Z','#F5ECDD',INK,1.15)
        iris='#615245' if style=='cold' else '#573D2E'
        out+=O(xx+1.6*(1 if shift else 0),ey-.6,4.0*e,4.4*e,iris,INK,.75)+O(xx+1.9*(1 if shift else 0),ey-.6,2.1*e,2.6*e,'#28252B','none',0)+O(xx+1,ey-2.1,1.25,1.2,'#FFF4DA','none',0)
        out+=P(f'M{xx-ew:.1f} {ey:.1f}Q{xx:.1f} {ey-upper-1.4:.1f} {xx+ew:.1f} {ey+.2:.1f}','none','#392D30',2.15 if fem else 1.65)
        bc=dark(hair,.66) if older else dark(hair,.58)
        out+=P(f'M{xx-ew-1:.1f} {ey-10+bshift*side*.38:.1f}Q{xx} {ey-16+bshift:.1f} {xx+ew+1:.1f} {ey-10-bshift*side*.35:.1f}','none',bc,2.55 if older else 3.1)
        if older:out+=P(f'M{xx-ew-1} {ey+7}Q{xx} {ey+10} {xx+ew} {ey+7}M{xx+side*ew} {ey+4}l{side*6} 3M{xx+side*ew} {ey+7}l{side*5} 4','none',dark(sc,.76),.9)
    # Nose bridge, tip and lips
    out+=P(f'M{x+1} 56Q{x+nose*2:.1f} 68 {x+5*nose:.1f} 76Q{x} 81 {x-5*nose:.1f} 77','none',d,1.45)+P(f'M{x+1} 81q4 0 5 2','none',dark(sc,.62),1.0)
    lipw=13 if fem else 12; ly=96; sm=3 if emotion=='warm' or style in ['warm','cheerful','smirk'] else -2 if emotion=='concern' or style=='worried' else 0
    out+=P(f'M{x-lipw:.1f} {ly-sm:.1f}Q{x-5} {ly-1} {x} {ly}Q{x+5} {ly-1} {x+lipw:.1f} {ly-sm:.1f}Q{x+6} {ly+5} {x} {ly+5}Q{x-6} {ly+5} {x-lipw:.1f} {ly-sm:.1f}',dark(sc,.86),dark(sc,.65),1.0)
    out+=P(f'M{x-lipw} {ly-sm}Q{x} {ly+1} {x+lipw} {ly-sm}','none',dark(sc,.54),1.2)
    if older:
        out+=P(f'M{x-15} 78Q{x-22} 85 {x-20} 94M{x+15} 78Q{x+20} 85 {x+18} 94M{x-19} 26Q{x} 22 {x+18} 26','none',dark(sc,.83),1.1)
    if p['hair'] in ['warrior_beard','elder_bald','elder_stubble','part_moustache','teacher_knot','royal_crown']:
        if p['hair'] in ['part_moustache','teacher_knot','royal_crown']:
            out+=P(f'M{x-17} 86Q{x-2} 80 {x} 86Q{x+3} 80 {x+17} 86Q{x+10} 91 {x} 88Q{x-10} 91 {x-17} 86Z',hair,INK,1.0)
        else:
            beardheight=15 if p['hair']=='elder_stubble' else 23
            out+=P(f'M{x-30} 86Q{x-14} 102 {x} 101Q{x+15} 102 {x+30} 86Q{x+27} 116 {x+12} {116+beardheight}Q{x} {121+beardheight} {x-12} {116+beardheight}Q{x-27} 116 {x-30} 86Z',hair,INK,1.2)
            for k in range(-3,4):out+=P(f'M{x+7*k} 108q-2 9 {k*.2} 15','none',lighten(hair,.22),.8)
    if fem and p['hair'] in ['silver_bun','mother_braid']:out+=O(x,29,2.4,3,'#A84137','none',0)
    return out+hairstyle(p,view)

def hand(sc,side=1):
    st=dark(sc,.72)
    a=P('M-12 -12Q-14 -2 -14 8L-13 23Q-12 28 -9 26Q-7 24 -8 20L-8 12L-6 31Q-5 36 -2 34Q1 33 0 29L-1 11L3 33Q4 37 7 34L7 29L5 10L11 28Q13 32 16 29L16 25L10 6Q11 3 14 6L21 15Q25 16 25 12L17 0Q14 -7 9 -9L3 -10Q-3 -7 -6 -12Z',sc,INK,1.2)
    a+=P('M-7 1Q-4 9 5 11M-5 12L-4 20M2 13L4 23M9 10L12 19','none',st,.7)
    return G(a,sx=side)

def torso_props(p,view,sh,hip,sy,wy,hy):
    # distinctive material and costume construction. Three-quarter uses set-forward drape.
    c,d,t=p['colors']; ds=dark(c,.77); ls=lighten(c,.15); dt=dark(t,.70); z=0 if view!='threequarter' else 7
    is_sari=p['style'] in ['sari','movement_sari','mother_sari']
    longrobe=p['style'] in ['hollow_robe','grey_robe','war_cloak','king_robe','delegate','wind_robe','spy','patient','healer','gatekeeper']
    st=p['style']
    if is_sari:
        # Continuous skirt with waist pleats and asymmetrically draped pallu.
        out=P(f'M{-hip*.94:.1f} {wy} Q{-hip*1.20:.1f} {hy+22} {-hip*1.17:.1f} 594L{-hip*.95:.1f} 663Q0 672 {hip*.99:.1f} 661Q{hip*1.28:.1f} 527 {hip*.99:.1f} {wy}Z',c)
        out+=P(f'M{-hip*.72:.1f} {wy+8}Q{-hip*.65:.1f} 493 {-hip*.80:.1f} 660L{-hip*.48:.1f} 664Q{-hip*.36:.1f} 507 {-hip*.30:.1f} {wy+12}Z',ds,'none',0)
        out+=P(f'M{-hip*.9} 650Q0 663 {hip*1.00} 651L{hip*.99} 661Q0 675 {-hip*.95} 663Z',t,dt,1)
        for k in [-2,-1,0,1,2]:out+=P(f'M{k*hip*.19:.1f} {wy+9}Q{k*hip*.26-4:.1f} 507 {k*hip*.32-4:.1f} 651','none',dt,.9)
        out+=P(f'M{-sh} {sy+13}Q{-sh*.72} {sy-4} {-sh*.24} {sy+2}L{sh*.25} {sy+2}Q{sh*.75} {sy-4} {sh} {sy+13}L{sh*.75} {wy-14}Q0 {wy+1} {-sh*.78} {wy-14}Z',d)
        if view=='rear':
            out+=P(f'M{-sh*.82} {sy+7}Q{-sh*.35} {sy-9} {sh*.2} {sy+6}Q{sh*.50} 348 {sh*.7} 500L{sh*.12} 515Q{-sh*.1} 379 {-sh*.9} 314Z',c)+P(f'M{-sh*.82} {sy+12}Q{-sh*.3} 320 {sh*.12} 515L{sh*.22} 513Q{-sh*.2} 330 {-sh*.74} {sy+6}Z',t,dt,1.0)
        else:
            out+=P(f'M{sh*.64} {sy+3}Q{sh*.4} {sy-4} {sh*.25} {sy+3}Q{-sh*.28} 290 {-hip*.98} {wy+9}L{-hip*.58} {wy+26}Q{sh*.50} 326 {sh*.90} {sy+15}Z',c)
            out+=P(f'M{sh*.64} {sy+3}Q{sh*.4} {sy-4} {sh*.25} {sy+3}Q{-sh*.28} 290 {-hip*.98} {wy+9}L{-hip*.88} {wy+14}Q{-sh*.16} 296 {sh*.47} {sy+5}Z',t,dt,1)
            out+=P(f'M{sh*.78} {sy+16}Q{sh*.30} 326 {-hip*.65} {wy+23}','none',dark(c,.64),2.2)
            out+=P(f'M{sh*.53} {sy+23}Q{-sh*.14} 319 {-hip*.77} {wy+12}','none',ls,2.0)
        # fitted cotton sleeve borders; never pasted floating overlay.
        out+=P(f'M{-sh*.96} {sy+11}Q{-sh*1.15} {sy+8} {-sh*1.1} {sy+49}L{-sh*.70} {sy+59}L{-sh*.62} {sy+21}Z',d)+P(f'M{sh*.96} {sy+11}Q{sh*1.15} {sy+8} {sh*1.1} {sy+49}L{sh*.70} {sy+59}L{sh*.62} {sy+21}Z',d)
        if st=='movement_sari':out+=P(f'M{hip*.72} {wy+8}l14 9 -9 60 -23 -5z',d)
        return out
    if longrobe:
        hem={'hollow_robe':676,'grey_robe':646,'war_cloak':662,'king_robe':655,'delegate':648,'wind_robe':625,'spy':636,'patient':658,'healer':602,'gatekeeper':619}[st]
        spread={'hollow_robe':1.56,'grey_robe':1.08,'war_cloak':1.57,'king_robe':1.38,'delegate':1.28,'wind_robe':1.22,'spy':1.12,'patient':1.01,'healer':.91,'gatekeeper':1.03}[st]
        # garment front stays connected to collar, falls through waist into full length folds.
        out=P(f'M{-sh} {sy+9}Q{-sh*.55} {sy-13} 0 {sy+2}Q{sh*.55} {sy-13} {sh} {sy+9}Q{sh*.86} {wy-25} {hip*.83} {wy+10}Q{hip*spread:.1f} 522 {hip*spread:.1f} {hem}Q0 {hem+13} {-hip*spread:.1f} {hem}Q{-hip*spread:.1f} 517 {-hip*.83} {wy+10}Q{-sh*.86} {wy-25} {-sh} {sy+9}Z',c)
        out+=P(f'M{-sh*.73} {sy+13}Q{-sh*.63} {wy-10} {-hip*.67} {wy+12}Q{-hip*spread*.82:.1f} 516 {-hip*spread*.97:.1f} {hem-3}L{-hip*spread*.65:.1f} {hem+2}Q{-hip*.32} 493 {-hip*.35} {wy+12}Z',ds,'none',0)
        out+=P(f'M{-sh*.4} {sy+2}Q0 {sy+25} {sh*.3} {sy+2}L{sh*.15} {sy+43}L{-sh*.07} {sy+54}Z',d)
        if view!='rear':
            out+=P(f'M{-sh*.26} {sy+6}Q{z} {sy+52} {hip*.25} {wy+2}L{hip*.10} {hem-2}Q{hip*.03:.1f} 491 {-hip*.1} {wy+2}L{-sh*.42} {sy+8}Z',d)
        else:
            out+=P(f'M0 {sy+8}Q{-hip*.12} {wy} 0 {hem-3}','none',ds,1.8)
        out+=P(f'M{-hip*.84} {wy-13}Q0 {wy-3} {hip*.85} {wy-13}L{hip*.84} {wy+9}Q0 {wy+20} {-hip*.84} {wy+9}Z',t,dt,1.5)
        for k in [-.74,-.42,.40,.73]:out+=P(f'M{hip*k:.1f} {wy+18}Q{hip*k*1.1:.1f} 509 {hip*k*spread:.1f} {hem-8}','none',dark(c,.60),1.25)
        out+=P(f'M{-hip*spread:.1f} {hem-10}Q0 {hem+4} {hip*spread:.1f} {hem-10}L{hip*spread:.1f} {hem}Q0 {hem+15} {-hip*spread:.1f} {hem}Z',d,INK,1.2)
        if st in ['war_cloak','hollow_robe','king_robe','delegate','wind_robe','spy']:
            # unique over-body cape/mantle, not a recolored tunic.
            wide=sh*({'war_cloak':1.48,'hollow_robe':1.52,'king_robe':1.34,'delegate':1.12,'wind_robe':1.16,'spy':1.02}[st])
            out+=P(f'M{-sh*.45} {sy-2}Q{-wide} {sy+8} {-wide} {sy+75}L{-hip*1.22} {hem-30}Q{-hip*.35} 406 {-hip*.2} {wy+2}L{-sh*.1} {sy+30}Z',d,INK,1.8)
            if st in ['war_cloak','hollow_robe','king_robe']:
                out+=P(f'M{sh*.45} {sy-2}Q{wide} {sy+8} {wide} {sy+75}L{hip*1.16} {hem-22}Q{hip*.43} 408 {hip*.2} {wy+4}L{sh*.12} {sy+30}Z',d,INK,1.8)
            if st=='hollow_robe' and view!='rear':out+=O(0,sy+78,22,30,'#29252B',t,1.6)+O(0,sy+78,11,17,'#15141A','none',0)
            if st=='king_robe' and view!='rear':
                for yi in [sy+54,sy+76,sy+98]:out+=P(f'M-27 {yi}l27 -7 27 7 -27 7z',t,dt,.9)
        if st in ['healer','patient']:out+=P(f'M{sh*.6} {sy+3}Q{sh*.17} 271 {-hip*.7} {wy+12}L{-hip*.45} {wy+24}Q{sh*.5} 312 {sh*.95} {sy+15}Z',d,INK,1.4)
        return out
    # two independent cloth leg silhouettes; working wrapped dhotis, trousers, short attire.
    if st=='child_frock':
        out=P(f'M{-sh} {sy+6}Q{-sh*.58} {sy-2} {-sh*.22} {sy+2}L{sh*.22} {sy+2}Q{sh*.6} {sy-2} {sh} {sy+6}Q{sh*.45} {wy-2} {hip*.62} {wy+2}L{hip*1.52} 601Q0 619 {-hip*1.52} 601L{-hip*.62} {wy+2}Q{-sh*.45} {wy-2} {-sh} {sy+6}Z',c)
        for k in [-.7,-.35,.35,.7]:out+=P(f'M{hip*k*.6} {wy+2}Q{hip*k} 516 {hip*k*1.4} 598','none',ds,1.3)
        out+=P(f'M{-hip*1.52} 590Q0 611 {hip*1.52} 590L{hip*1.52} 601Q0 619 {-hip*1.52} 601Z',d)
        out+=P(f'M{-hip*.65} {wy-7}Q0 {wy+5} {hip*.65} {wy-7}L{hip*.62} {wy+4}Q0 {wy+13} {-hip*.62} {wy+4}Z',t)
        return out
    loose=1.11 if st in ['farmer','boatman','ascetic','mountain_elder'] else .93 if st in ['competitor','student','guard_armor','scale_armor'] else 1.0
    cuff=610 if st in ['boatman','farmer','ascetic'] else 637 if st in ['teacher','festival','attendant','short_tunic','scribe','follower'] else 650
    for side in [-1,1]:
        s=side; h=hip*loose
        outleg=P(f'M{s*h*.04:.1f} {hy-18}Q{s*h*.6:.1f} {hy-21} {s*h:.1f} {hy-9}Q{s*h*1.17:.1f} 478 {s*h*.90:.1f} 530Q{s*h*.78:.1f} 585 {s*h*.72:.1f} {cuff}Q{s*h*.53:.1f} {cuff+8} {s*h*.30:.1f} {cuff}Q{s*h*.12:.1f} 580 {s*h*.21:.1f} 532Q{s*h*.02:.1f} 469 {s*h*.04:.1f} {hy-18}Z',c)
        outleg+=P(f'M{s*h*.19:.1f} {hy-5}Q{s*h*.48:.1f} 466 {s*h*.38:.1f} 519Q{s*h*.25:.1f} 577 {s*h*.32:.1f} {cuff-2}L{s*h*.48:.1f} {cuff+3}Q{s*h*.47:.1f} 579 {s*h*.53:.1f} 528Q{s*h*.54:.1f} 482 {s*h*.42:.1f} {hy-12}Z',ds,'none',0)
        outleg+=P(f'M{s*h*.31} {cuff-7}Q{s*h*.55} {cuff+3} {s*h*.76} {cuff-6}L{s*h*.72} {cuff}Q{s*h*.55} {cuff+8} {s*h*.30} {cuff}Z',t,dt,1)
        outleg+=P(f'M{s*h*.72} {hy}Q{s*h*.88} 486 {s*h*.60} 526Q{s*h*.8} 573 {s*h*.65} {cuff-15}','none',dark(c,.58),1.15)
        if side==-1:out=outleg
        else:out+=outleg
    # upper garment: differentiated silhouettes by actual role.
    tuniccol=d
    tuniclen=wy+18 if st in ['royal_armor','scale_armor','guard_armor','competitor','festival'] else wy+45 if st in ['messenger','traveller','scribe','attendant','follower'] else wy-12
    out+=P(f'M{-sh} {sy+10}Q{-sh*.72} {sy-5} {-sh*.23} {sy+3}Q0 {sy+30} {sh*.23} {sy+3}Q{sh*.72} {sy-5} {sh} {sy+10}Q{sh*.63} 289 {hip*.84} {tuniclen}Q0 {tuniclen+9} {-hip*.84} {tuniclen}Q{-sh*.63} 289 {-sh} {sy+10}Z',tuniccol)
    out+=P(f'M{-sh*.82} {sy+15}Q{-sh*.63} 259 {-hip*.75} {tuniclen-1}L{-hip*.47} {tuniclen+4}Q{-sh*.42} 280 {-sh*.50} {sy+13}Z',dark(tuniccol,.77),'none',0)
    if st in ['royal_armor','scale_armor','guard_armor']:
        out+=P(f'M{-sh*.86} {sy+12}L{-sh*.50} {sy-3}L{-sh*.25} {sy+20}L{-sh*.36} {sy+80}L{-sh*.8} {sy+66}Z',t,dt,1.3)+P(f'M{sh*.86} {sy+12}L{sh*.50} {sy-3}L{sh*.25} {sy+20}L{sh*.36} {sy+80}L{sh*.8} {sy+66}Z',t,dt,1.3)
        for y in [sy+65,sy+94,sy+123]:
            out+=P(f'M{-sh*.54} {y}Q0 {y+19} {sh*.54} {y}L{sh*.50} {y+17}Q0 {y+32} {-sh*.50} {y+17}Z',t,dt,1)
        if st=='royal_armor' and view!='rear':out+=O(0,sy+71,14,14,'#D9AC55',dt,1.5)+P('M-9 0L-4 -5L4 -5L9 0L4 7L0 10L-4 7Z',d,dt,1.1,transform=f'translate(0 {sy+71})')
    if st in ['farmer','ascetic','teacher','mountain_elder','boatman','festival','follower','messenger','traveller'] and view!='rear':
        out+=P(f'M{-sh*.80} {sy+5}Q{-sh*.33} {sy-3} {-sh*.22} {sy+5}Q{sh*.05} 292 {hip*.95} {wy+9}L{hip*.65} {wy+25}Q{-sh*.55} 308 {-sh*.96} {sy+21}Z',c)
        out+=P(f'M{-sh*.76} {sy+6}Q{-sh*.07} 303 {hip*.84} {wy+14}','none',t,3.4)
        if st in ['ascetic','boatman']:out+=P(f'M{-sh*.18} {sy+18}Q{sh*.2} {sy+38} {sh*.52} {sy+16}L{sh*.4} {wy-26}L{-sh*.3} {wy-25}Z',p['skin'],INK,1.4)
    if st in ['messenger','traveller','scribe','attendant','follower']:out+=P(f'M{-hip*.7} {wy+2}l28 9 -9 42 -28 -7z',dark(t,.74),INK,1.3)
    if st in ['competitor','student']:out+=P(f'M{-hip*.83} {wy-6}Q0 {wy+8} {hip*.83} {wy-6}L{hip*.79} {wy+8}Q0 {wy+18} {-hip*.79} {wy+8}Z',t,dt,1.1)
    else: out+=P(f'M{-hip*.87} {wy-9}Q0 {wy+5} {hip*.87} {wy-9}L{hip*.84} {wy+9}Q0 {wy+21} {-hip*.84} {wy+9}Z',t,dt,1.1)
    if view=='rear' and st in ['teacher','farmer','ascetic','boatman','festival','messenger','traveller','follower']:
        out+=P(f'M{-sh*.76} {sy+5}L{-sh*.23} {sy+3}Q{-sh*.08} 318 {-sh*.08} 520L{-sh*.48} 525Q{-sh*.62} 304 {-sh*.76} {sy+5}Z',c)
    return out

def figure_profile(p):
    H=700; h=H/p['heads']; sy=h*1.19; wy=H*.46; hip=H*.515
    sc=p['skin']; ds=dark(sc,.76); c,d,t=p['colors']; dc=dark(c,.76)
    depth=(h*.46)*p['width']; dx=8
    long=p['style'] in ['sari','mother_sari','movement_sari','hollow_robe','war_cloak','grey_robe','king_robe','delegate','wind_robe','spy','patient','healer','gatekeeper','child_frock']
    hem=663 if p['style'] in ['sari','mother_sari','movement_sari','hollow_robe','war_cloak','king_robe','delegate','patient'] else 623 if long else 640
    # foot behind, then near foot aligned vertically with knee.
    out=P('M-18 577Q-27 626 -17 679Q-22 695 -12 699L24 699Q38 699 33 692L7 680Q4 618 5 577Z',ds,INK,1.4)
    out+=P('M-11 578Q-16 632 -9 678Q-14 690 -11 699L46 699Q52 692 41 689L12 681Q11 630 17 577Z',sc)
    out+=P(f'M{-h*.22} {h*.91}Q{-h*.21} {sy-13} {-depth*.9} {sy+3}Q{-depth*1.38} {sy+20} {-depth*1.25} {sy+62}Q{-depth*.67} {wy-12} {-depth*.80} {hip-8}Q{-depth*.95} {hip+16} {-depth*.51} {hip+20}Q{depth*1.14} {hip+22} {depth*.79} {wy+3}Q{depth*.40} {wy-15} {depth*.94} {sy+50}Q{depth*1.24} {sy+20} {depth*.36} {sy+3}L{h*.21} {h*.91}Z',sc,INK,1.6)
    # garment construction from side; front drape and back fall are shaped separately.
    if long:
        spread=1.33 if p['style'] in ['hollow_robe','war_cloak','king_robe','delegate'] else 1.11
        out+=P(f'M{-depth} {sy+8}Q{-depth*1.45} {sy+58} {-depth*.96} {wy-10}Q{-depth*1.17} {hip+27} {-depth*spread} {hem}Q{-depth*.2} {hem+11} {depth*spread} {hem}Q{depth*1.0} 520 {depth*.82} {hip+20}Q{depth*.68} {wy-10} {depth*1.08} {sy+56}Q{depth*1.26} {sy+14} {depth*.39} {sy+6}L{-depth*.15} {sy+15}Z',c)
        out+=P(f'M{-depth*.79} {sy+17}Q{-depth*.9} 330 {-depth*.84} {hip+20}Q{-depth*.64} 569 {-depth*.95} {hem-4}L{-depth*.46} {hem+3}Q{-depth*.21} 529 {-depth*.47} {hip+23}Z',dc,'none',0)
        out+=P(f'M{-depth*spread} {hem-11}Q0 {hem} {depth*spread} {hem-10}L{depth*spread} {hem}Q0 {hem+11} {-depth*spread} {hem}Z',t)
        if p['style'] in ['sari','movement_sari','mother_sari']:
            out+=P(f'M{-depth*.83} {sy+4}Q{-depth*.14} {sy-4} {depth*.32} {sy+10}Q{depth*.68} {sy+52} {depth*.7} {wy+3}L{depth*.28} {wy+14}Q{depth*.17} {sy+73} {-depth*.83} {sy+26}Z',c)
            out+=P(f'M{-depth*.83} {sy+4}Q{-depth*.14} {sy-4} {depth*.32} {sy+10}Q{depth*.68} {sy+52} {depth*.7} {wy+3}L{depth*.60} {wy+8}Q{depth*.55} {sy+47} {depth*.24} {sy+13}Q{-depth*.13} {sy+2} {-depth*.78} {sy+10}Z',t)
        for k in [-.6,0,.6]:out+=P(f'M{depth*k} {hip+10}Q{depth*k*.9} 514 {depth*k*1.10} {hem-10}','none',dc,1.2)
    else:
        out+=P(f'M{-depth*.85} {hip-19}Q{-depth*1.06} 477 {-depth*.88} 546L{-depth*.62} {hem}Q0 {hem+9} {depth*.61} {hem}Q{depth*.84} 569 {depth*.87} 533Q{depth*1.20} 459 {depth*.78} {hip-20}Z',c)
        out+=P(f'M{-depth*.61} {hem-8}Q0 {hem+2} {depth*.7} {hem-9}L{depth*.61} {hem}Q0 {hem+9} {-depth*.62} {hem}Z',t)
        out+=P(f'M{-depth*.95} {sy+8}Q{-depth*1.24} {sy+27} {-depth*.92} {sy+74}L{-depth*.75} {wy+12}Q0 {wy+20} {depth*.78} {wy+12}Q{depth*.61} {wy-23} {depth*1.0} {sy+54}Q{depth*1.2} {sy+24} {depth*.37} {sy+4}Z',d)
        if p['style'] in ['royal_armor','scale_armor','guard_armor']:
            out+=P(f'M{-depth*.87} {sy+9}Q0 {sy-3} {depth*.80} {sy+17}L{depth*.5} {sy+79}L{-depth*.5} {sy+72}Z',t)
    out+=P(f'M{-depth*.81} {wy-9}Q0 {wy+1} {depth*.78} {wy-7}L{depth*.78} {wy+8}Q0 {wy+18} {-depth*.83} {wy+7}Z',t)
    # arm genuinely projected in profile, bent slightly at elbow and wrist.
    ax=-depth*.31; elbow=-depth*.42; wrist=depth*.06; ey=H*.354; wy2=H*.52
    out+=P(f'M{ax-14} {sy+9}Q{ax-27} {sy+27} {ax-20} {sy+65}L{elbow-9} {ey-5}Q{elbow-11} {ey+14} {elbow-2} {ey+22}L{wrist-7} {wy2-5}Q{wrist+1} {wy2+5} {wrist+9} {wy2-5}L{elbow+13} {ey+15}Q{elbow+6} {ey+6} {elbow+9} {ey-5}Q{ax+23} {sy+46} {ax+17} {sy+20}Q{ax+10} {sy+5} {ax-14} {sy+9}Z',sc)
    out+=P(f'M{ax-14} {sy+9}Q{ax-27} {sy+27} {ax-20} {sy+65}L{elbow-9} {ey-5}Q{elbow-11} {ey+14} {elbow-2} {ey+22}L{wrist-7} {wy2-5}L{wrist+1} {wy2}L{elbow+4} {ey+13}L{ax-6} {sy+17}Z',ds,'none',0)
    if p['style'] in ['sari','mother_sari','movement_sari','healer','healer_bun','grey_robe','guard_armor']:
        out+=P(f'M{ax-19} {sy+8}Q{ax+4} {sy-3} {ax+22} {sy+22}L{ax+17} {sy+66}Q{ax-1} {sy+75} {ax-19} {sy+65}Z',d)
    out+=G(hand(sc),wrist,wy2+h*.05,h*.0091)
    out+=G(head(p,'profile'),0,h*.04,h/125)
    return out

def figure(p,view='front'):
    # Native visual concept scale: axis remains consistent between manually authored views.
    if view=='profile':return figure_profile(p)
    H=700; h=H/p['heads']; W=.88*h*p['width']; hip=W*(.79 if p.get('female') else .71)
    fview={'front':1,'threequarter':.85,'profile':.61,'rear':1}[view]; sh=W*fview; hip*=fview
    sy=h*1.18; wy=H*.46; hy=H*.515
    sc=p['skin'];d=dark(sc,.76);c,t,b=p['colors']; out=''
    # floor-contact foot path and fitted visible shins underneath cloth
    for si in ([-1,1] if view!='profile' else [-1,1]):
        x=si*hip*.5
        ox=x+(8 if view=='threequarter' else 0)
        shape=P(f'M{ox-hip*.20} 574Q{ox-hip*.24} 613 {ox-hip*.18} 665L{ox-hip*.30} 692Q{ox-hip*.25} 703 {ox+hip*.34} 701Q{ox+hip*.44} 694 {ox+hip*.17} 682L{ox+hip*.12} 626Q{ox+hip*.24} 600 {ox+hip*.22} 574Z',sc)
        shape+=P(f'M{ox-hip*.18} 663Q{ox-hip*.03} 677 {ox+hip*.12} 684L{ox-hip*.12} 699L{ox-hip*.30} 692Z',d,'none',0)
        out+=shape
    # neck and adjustable torso connection, natural proportions, arms as individual smooth paths.
    neckw=.23*h
    out+=P(f'M{-neckw} {h*.91}Q{-neckw*.93} {sy-12} {-sh*.62} {sy-1}Q{-sh*.95} {sy+2} {-sh} {sy+25}Q{-sh*.78} 280 {-hip*.77} {wy-10}Q{-hip*.91} {hy-7} {-hip*.64} {hy+19}Q0 {hy+33} {hip*.64} {hy+19}Q{hip*.91} {hy-7} {hip*.77} {wy-10}Q{sh*.78} 280 {sh} {sy+25}Q{sh*.95} {sy+2} {sh*.62} {sy-1}Q{neckw*.93} {sy-12} {neckw} {h*.91}Z',sc)
    out+=P(f'M{-neckw} {h*.98}L{-neckw*.93} {sy-20}L{-sh*.36} {sy+4}L{-neckw*.35} {sy+18}L{-neckw*.24} {h*.98}Z',d,'none',0)
    for k in [-1,1]:
        yel=H*.35; yw=H*.527; x0=k*sh*.9; x1=k*(sh+13); x2=k*(sh+3)
        arm=P(f'M{x0} {sy+7}Q{k*(sh+18)} {sy+4} {k*(sh+20)} {sy+36}Q{k*(sh+25)} {yel-52} {x1} {yel-3}Q{k*(sh+17)} {yel+40} {x2+7*k} {yw-4}Q{x2} {yw+9} {x2-7*k} {yw-2}Q{k*(sh-2)} {yel+37} {k*(sh-6)} {yel-3}Q{k*(sh-13)} {sy+53} {x0} {sy+7}Z',sc)
        arm+=P(f'M{k*(sh+20)} {sy+29}Q{k*(sh+21)} {yel-25} {x1} {yel-3}Q{k*(sh+17)} {yel+42} {x2+7*k} {yw-4}L{x2} {yw-3}Q{k*(sh+6)} {yel+24} {k*(sh+9)} {yel-9}Q{k*(sh+10)} {sy+43} {k*(sh+10)} {sy+21}Z',d,'none',0)
        out+=arm+G(hand(sc,k),x2,yw+h*.05,h*.0096)
        if p['style'] in ['scale_armor','royal_armor','guard_armor','competitor','war_cloak']:
            out+=P(f'M{k*(sh+12)} {yel+17}L{k*(sh+4)} {yw-9}L{k*(sh-10)} {yw-12}L{k*(sh-7)} {yel+19}Z',dark(t,.71),INK,1.2)
        if p['style'] in ['sari','mother_sari','movement_sari','healer']:
            for off in [0,5]:out+=L(x2-7,yw-13-off,x2+7,yw-13-off,b,3.1)
    out+=torso_props(p,view,sh,hip,sy,wy,hy)
    hs=h/125
    # Head placement, no duplicate front face on rear.
    out+=G(head(p,view),3 if view=='threequarter' else 0,h*.04,hs)
    return out
def monkey(p,view):
    # distinct non-human animal form, expressive curled tail, cream chest.
    h=p['hairc']; cream=p['skin']; darkfur=dark(h,.71); x=15 if view=='threequarter' else 0
    tail=P('M54 503C120 481 178 404 138 351C111 324 84 341 94 363C112 374 126 354 133 368C154 412 110 463 57 459Z',h,darkfur,2.4)
    torso=O(0,358,75,106,h,darkfur,2.4)+O(0,366,46,70,cream,'none',0)
    for s in [-1,1]:
        torso+=P(f'M{s*58} 294Q{s*107} 318 {s*99} 399L{s*85} 468L{s*66} 463Q{s*51} 410 {s*53} 365Z',h,darkfur,2)+P(f'M{s*32} 445Q{s*79} 472 {s*65} 520L{s*89} 541Q{s*96} 555 {s*61} 560L{s*26} 553Q{s*15} 531 {s*24} 495Z',h,darkfur,2)
        torso+=O(s*80,472,17,27,cream,darkfur,1.5)
    hh=O(x,220,88,82,h,darkfur,2.4)+O(x-83,218,28,33,h,darkfur,2)+O(x+83,218,28,33,h,darkfur,2)
    hh+=O(x-82,219,15,20,cream,darkfur,1.4)+O(x+82,219,15,20,cream,darkfur,1.4)
    if view!='rear':
        hh+=P(f'M{x-59} 209Q{x-58} 173 {x-29} 183Q{x} 161 {x+28} 183Q{x+58} 174 {x+60} 212Q{x+62} 278 {x} 286Q{x-63} 278 {x-59} 209Z',cream,darkfur,1.7)
        for s in [-1,1]:
            hh+=O(x+s*27,215,14,19,'#F8E8D0',INK,1.5)+O(x+s*27+3,218,7,11,'#483729',INK,1)+O(x+s*27+5,213,2.6,4,'#FFF6D9','none',0)
        hh+=O(x,243,17,10,darkfur,INK,1.0)+P(f'M{x-20} 259Q{x} 273 {x+20} 259','none',INK,2)
    else:
        for k in range(-3,4):hh+=P(f'M{x+k*13} 145Q{x+k*19} 200 {x+k*13} 277','none',lighten(h,.25),1.5)
    hh+=P(f'M{x-43} 158L{x-31} 125L{x-5} 150L{x+10} 120L{x+27} 149L{x+42} 135L{x+59} 168Q{x+5} 169 {x-43} 158Z',h,darkfur,1.9)
    if view=='profile':return G(tail+torso+hh,sx=.76)
    if view=='rear':return torso+hh+tail
    return tail+torso+hh

def prop_art(prop,colors):
    c,d,t=colors; z=''
    if 'pot' in prop:
        z=P('M-26 24Q-45 38 -38 76Q-29 102 0 104Q35 101 39 75Q45 39 24 24L24 16L-25 16Z','#B57A45',INK,2)+O(0,15,26,7,'#724C31',INK,1.5)+P('M-32 36Q0 51 33 36M-35 84Q0 95 35 82','none','#E6B878',2)
    elif 'bell' in prop:
        z=P('M-27 76Q-16 66 -16 42Q-14 28 0 28Q15 28 17 42Q17 67 28 76L33 85L-33 85Z','#B39154',INK,2)+O(0,86,32,7,'#765333',INK,1.5)+O(0,96,5,7,'#947243')+P('M-7 29L-5 16L5 16L8 29','none',INK,2)
        if 'cracked' in prop:z+=P('M1 47L-7 62L2 68L-5 84','none','#4D3B2F',2.1)
    elif 'mirror'==prop:
        z=O(0,43,31,41,'#D4CAB7',INK,2)+O(0,43,25,34,'#ADCBD1','#6C878B',1.5)+P('M-5 85L-7 110L7 110L5 85Z','#B6A881',INK,1.5)+P('M-15 27L15 9M-18 43L12 25','none','#E4EEEE',2.8)
    elif 'ring' in prop:
        z=O(0,57,27,27,'#D2A95B',INK,2)+O(0,57,18,18,PAPER,INK,1.4)+P('M-17 25L-12 12L12 12L17 25L12 41L-12 41Z','#AF733D',INK,1.6)+P('M-6 23L0 17L6 23L0 32Z','#DAB565',INK,1)
    elif 'conch' in prop:z=P('M-29 67Q-42 51 -19 27Q1 1 29 14L37 30L19 46L30 59L9 72L-7 90L-28 79Z','#DBCEB0',INK,2)+P('M-13 33Q19 30 4 51Q-15 62 -6 75M21 18L9 29L20 43','none','#9B8973',2)
    elif 'vial' in prop:z=P('M-10 11L10 11L10 29Q22 35 22 46L22 96Q0 107 -22 96L-22 46Q-22 35 -10 29Z','#9EBBA6',INK,2)+P('M-21 65Q0 60 21 65L21 95Q0 106 -21 95Z','#568E70',INK,1.2)+P('M-12 9L12 9L12 20L-12 20Z','#98714D')
    elif 'staff' in prop:z=P('M-6 8Q-1 3 6 8L7 109L-6 109Z','#554635',INK,1.6)+P('M-7 26L7 27M-6 34L7 35M-5 74L7 74','none','#B6A87E',2)
    elif 'sword' in prop:z=P('M-6 51L-5 18L2 8L11 19L2 24L8 32L-1 39L6 50Z','#829399',INK,1.7)+P('M-23 51L22 51L22 57L-23 57Z','#B99C64',INK,1.7)+P('M-5 57L5 57L5 105L-5 105Z','#71543A',INK,1.7)
    elif 'letter' in prop or 'scroll' in prop or 'ledger' in prop:
        z=P('M-35 26Q-17 16 0 25Q17 16 35 26L35 95Q17 87 0 96Q-17 87 -35 95Z','#D7BC87',INK,1.7)+L(0,25,0,96,'#927651',1.4)
        for y in [39,51,63,75]:z+=L(-28,y,-6,y,'#A58B62',1.3)+L(6,y,28,y,'#A58B62',1.3)
        if 'letter' in prop:z+=O(0,74,10,10,'#9F473E')
    elif 'seal' in prop or 'tag' in prop:z=P('M-27 20L27 20L27 88L0 102L-27 88Z','#A7834F',INK,2)+O(0,59,18,20,'#D9BD86',INK,1.5)+P('M-9 62L0 47L9 62L0 70Z',d,INK,1.1)
    elif 'flag' in prop:z=P('M-32 4L-26 4L-26 110L-32 110Z','#73674B')+P('M-26 10Q0 1 37 27L25 45Q-2 25 -26 35Z',c)
    elif 'key' in prop:z=O(0,25,16,18,'#B49D65',INK,2)+O(0,25,8,9,PAPER,INK,1)+P('M-4 42L4 42L4 98L17 98L17 109L-4 109Z','#B49D65',INK,2)
    elif prop=='rope':
        for k in range(7):z+=O(0,58,33-k*3,36-k*3,'none','#94764F',3.8)
        z+=P('M23 81q32 14 14 34','none','#94764F',5)
    elif prop in ['basket','cloth_bundle','medical_pouch']:
        z=P('M-29 31Q-43 44 -35 89Q0 110 35 89Q43 44 29 31Z','#AA875D',INK,2)+P('M-17 37Q-16 7 0 6Q17 7 18 37','none',INK,3)
        for y in [47,59,71,83]:z+=L(-32,y,32,y,'#D4B688',1.5)
    elif 'peanuts'==prop:
        for x,y,zr in [(-22,58,-20),(5,45,30),(21,74,-38),(-11,89,70)]:
            z+=G(P('M-15 -8Q0 -15 8 -8Q18 -2 10 9Q0 14 -6 7Q-17 12 -15 -8Z','#BC8C52',INK,1)+P('M-9 -5l16 11M-12 0l9 5','none','#88653E',1),x,y,1,1,zr)
    else:z=P('M-30 30L30 90M30 30L-30 90','none','#AFA08A',1.5)
    return z

def svg_start(w=1600,h=1000):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs><linearGradient id="board" x2="0" y2="1"><stop stop-color="#F6E8CB"/><stop offset="1" stop-color="#D9C5A6"/></linearGradient><linearGradient id="panel" x2="1" y2="1"><stop stop-color="#1B1E2A"/><stop offset="1" stop-color="#222634"/></linearGradient></defs><rect width="{w}" height="{h}" fill="url(#panel)"/>'
def header(r,status,idx):
    return T(40,36,'ARKIES  /  ADRISHYA AGNI  /  CAST DESIGN DOCUMENT',17,'#E0B672',weight=700)+T(40,90,r['name'],42,'#FAF0DB',weight=700)+T(1550,39,f'ROLE {idx+1:02d}  •  '+status,16,'#F0BD79',weight=700,anchor='end')+T(1550,85,'CANON: '+str(r['source']),15,'#BFB6AA',anchor='end')+L(40,116,1560,116,'#5F5962',1.5)
def panel(x,y,w,h,title):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="url(#board)"/>'+L(x+12,y+h-37,x+w-12,y+h-37,'#A99B87',1)+T(x+15,y+h-12,title,15,'#504234',weight=700)
def sheet(r,p,idx):
    out=svg_start()+header(r,'WIP • STRUCTURAL CONCEPT',idx)
    out+=T(40,143,'DESIGN TURNAROUND • common baseline • independently authored contours',17,'#D6C9B1',weight=700)
    for i,(v,lab) in enumerate([('front','FRONT'),('threequarter','3/4'),('profile','PROFILE'),('rear','BACK')]):
        px=40+i*257; py=160; w=247; h=603;out+=panel(px,py,w,h,lab)
        sc=.735 if p['style']!='spirit' else .74
        if p['style']=='spirit':
            out+=G(monkey(p,v),px+w/2,py+80,sc)
        else:
            for yi in [0,1,2,3,4]:
                yy=py+22+yi*132
                out+=L(px+17,yy,px+26,yy,'#988672',1)
            out+=G(figure(p,v),px+w/2,py+35,sc)
        out+=T(px+w-13,py+19,f'{[0,40,90,180][i]}°',13,'#6E5945',anchor='end')
    xx=1076; out+=T(xx,142,'FACE / PERFORMANCE STUDIES',17,'#D6C9B1',weight=700)
    for i,(emo,lab) in enumerate([('neutral','Neutral'),('warm','Warm / smile'),('concern','Concern'),('resolve','Resolve')]):
        x=xx+(i%2)*242; y=160+(i//2)*200
        out+=panel(x,y,231,190,lab)
        if p['style']=='spirit':
            out+=G(O(0,25,44,41,p['hairc'],INK,1.7)+O(0,29,36,30,p['skin'],INK,1)+O(-43,23,12,14,p['hairc'])+O(43,23,12,14,p['hairc'])+O(-16,25,8,10,'#FFF2D8')+O(16,25,8,10,'#FFF2D8')+O(-15,25,3,6,'#362C27')+O(15,25,3,6,'#362C27')+O(0,40,7,4,'#8E5636')+P('M-12 48Q0 '+('58' if emo=='warm' else '46')+' 12 48','none',INK,1.4),x+115,y+27,1.28)
        else:out+=G(head(p,'threequarter' if i%2 else 'front',emo),x+115,y+22,1.02)
    out+=panel(xx,565,231,198,'MOTIF / PROP')+G(prop_art(p['prop'],p['colors']),xx+117,580,1.12)+T(xx+116,719,p['prop'].replace('_',' ').title(),13,'#514637',anchor='middle')
    out+=panel(xx+242,565,231,198,'HAND / DETAIL STUDY')
    if p['style']=='spirit':out+=G(P('M-30 0Q-20 -17 -5 -5L-1 -22Q7 -28 9 -14L14 -4Q32 -12 29 8L15 29Q0 40 -16 29Z',p['skin'])+P('M-15 8Q0 17 15 8','none',INK,1.4),xx+358,620,2)
    else:out+=G(hand(p['skin']),xx+356,619,3.0)+T(xx+358,721,'five-finger design',12,'#514637',anchor='middle')
    out+=L(40,790,1560,790,'#62585C',1.4)
    out+=T(40,819,'IDENTITY LOCK / PROPOSAL',17,'#EBC27B',weight=700)
    out+=txtwrap(40,850,p['cue'],width=106,size=17,space=23)
    out+=T(40,920,f"AGE: {p['age']}   •   DESIGN STATURE: {p['cm']} cm   •   HEAD RATIO: {p['heads']}:1 (PROPOSAL)",15,'#CBBFAE')
    out+=T(40,951,'WIP structural concept: below locked 3D style standard. Not an approved model, rig, or publication-ready character.',14,'#AEAA9F')
    for j,col in enumerate([p['skin'],p['hairc']]+p['colors']):
        out+=f'<rect x="{1120+j*84}" y="819" width="73" height="48" rx="2" fill="{col}" stroke="#A39B90" stroke-width=".8"/>'+T(1156+j*84,888,col,12,'#CEC1AE',anchor='middle')
    out+=T(1120,916,'PALETTE STUDY',15,'#EBC27B',weight=700)
    return out+'</svg>'

def audio_sheet(r,idx):
    ctx=canon['scriptContext'].get(r['id'],{})
    out=svg_start()+header(r,'VOICE / NO BODY',idx)+T(56,200,'NON-VISUAL ROLE SHEET',37,'#EBC27B',weight=700)
    out+=T(56,250,'Do not invent a body or place a speaking mouth on-screen.',25,'#F6E8CB')
    out+=f'<rect x="40" y="302" width="1520" height="305" rx="5" fill="#E5D5B8"/>'
    for k in range(90):
        x=90+k*15.7; a=20+75*math.sin(k*.29)**2*math.sin(k*.079+1)**2
        out+=L(x,450-a,x,450+a,'#A47953',2.3)
    out+=T(56,661,'Canonical speaker label(s): '+', '.join((r.get('speaker') or {}).get('labels_te',[])),20,'#EBC27B')
    out+=T(56,709,'Voice slot: '+str((r.get('voice') or {}).get('id','none')),20)
    out+=T(56,754,'First cue: '+str((r.get('speaker') or {}).get('firstLine')),18)
    out+=txtwrap(56,807,'Scene evidence: '+str(ctx.get('action',r.get('E001',{}).get('direction','No visible performer specified.'))),width=115,size=19,space=28)
    out+=T(56,950,'Identity/voice metadata only. Waveform above is decorative, not a synthesized voice or recording.',15,'#BDAE99')
    return out+'</svg>'
def families_sheet(r,idx):
    out=svg_start()+header(r,'BACKGROUND CASTING • PROPOSED',idx)
    out+=T(40,145,'E001 village waiting families • four distinct casting proposals • not fixed named identities',20,'#D6C9B1')
    for i,p in enumerate(FAMILIES):
        x=40+i*382;out+=panel(x,180,365,595,chr(65+i)+'  /  '+p['age'])
        out+=G(figure(p,'front'),x+116,217,.69)+G(figure(p,'rear'),x+269,257,.60)
        out+=T(x+15,800,p['cue'],14,'#D9CCB7')
    out+=T(40,860,'Use individually cast faces / heights / ages. Keep the background group around courtyard, never block the test.',20,'#EBC27B',weight=600)
    out+=T(40,918,'No named role substitutes, no cloning a hero mesh. This group proposal requires visual and scene-specific approval.',17,'#D6C9B1')
    return out+'</svg>'

records=[]
for i,r in enumerate(BB['characters']):
    id=r['id']; rec={'id':id,'name':r['name'],'source':r['source'],'firstCue':(r.get('speaker') or {}).get('firstLine'),'voice':(r.get('voice') or {}).get('id'),'onScreenContext':canon['scriptContext'].get(id,{}),'canonLook':(r.get('design') or {}).get('look'),'status':None,'approval':'pending'}
    if id in LOCKED:
        rec.update(sheet=LOCKED[id],status='LOCKED_EXISTING_3D_REFERENCE',approval='user-approved identity — preserve source untouched',asset_source=('samples/Krishna_F001.glb' if id=='krishna' else 'qa/cast/shiva.jpg existing locked sheet; independent approved native rig not reverified'))
    else:
        p=PROFILES.get(id)
        if id in AUDIO_ONLY:
            body=audio_sheet(r,i); rec.update(status='VOICE_ONLY_RECORD_NO_BODY',approval='no visual model applicable',sheet=f'production/cast_review_v1/sheets/{id}.svg')
        elif id=='families':
            body=families_sheet(r,i); rec.update(status='ORIGINAL_BACKGROUND_CAST_CONCEPT_UNAPPROVED',sheet=f'production/cast_review_v1/sheets/{id}.svg',proposals=FAMILIES)
        else:
            if p is None:raise KeyError(id)
            body=sheet(r,p,i);rec.update(status='ORIGINAL_VECTOR_CONCEPT_UNAPPROVED_NOT_RIGGED',sheet=f'production/cast_review_v1/sheets/{id}.svg',designProposal=p)
        dest=OUT/(id+'.svg');dest.write_text(body,encoding='utf8');rec['sha256']=hashlib.sha256(dest.read_bytes()).hexdigest()
    records.append(rec)
manifest={'title':'ARKIES 41-role cast review V1','canonicalSource':canon['source'],'canonicalCount':len(records),'lockedExisting':2,'visualConceptRecords':33,'audioOnly':6,'warning':'All 33 new visual sheets are editable WIP structural concept proposals. Actual reviewed previews do not yet match Krishna/Shiva native 3D quality and must be refined before approval. They are NOT native 3D models, expression rigs or final animation-quality character assets. First source references govern role facts; design ages/measurements/colors beyond canon are explicitly proposals. Background role labels can represent different people in different scenes, use new casting records when needed. Preserve Krishna and Shiva exact original reference sheets. Echo is voice-only based on E072 actual unseen echo beat, despite prior recurring role classification.','roles':records}
(D/'CAST_REVIEW_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
index=['# ARKIES • Cast review V1','', '**Design approval required. No new model is approved.** The user approved Krishna and Shiva; both existing reference images are preserved byte-for-byte. The remaining roles use original editable, separately authored SVG structural concepts only. They are visually below the locked lead models’ approved native 3D quality; do not promote them into character rigs or use in finished shots. Six audio-only records have no invented bodies; the E072 Echo is an unseen voice.','', '| ID | Canonical role | State | Sheet |','|---|---|---|---|']
for r in records:
    rel=('../../'+r['sheet'] if r['id'] in LOCKED else 'sheets/'+r['id']+'.svg')
    index.append('| '+r['id']+' | '+r['name']+' | '+r['status']+' | [Open sheet]('+rel+') |')
index+=['','## Review gate','1. Review the two locked 3D sheets against all new concepts, starting with Lakshmi.','2. Approve pose and silhouette before commissioning organic 3D model rebuilds. Every canonical design proposal remains editable.','3. Check separate character geometry, connected organic body, 360° model views, face rig, hands, cloth and contact animation against the sheet.','4. Add additional scene-level cast instances for repeatable role labels and families; no one unnamed role is a global clone.','5. Never mark a sheet, model or full scene approved from successful rendering alone.']
(D/'README.md').write_text('\n'.join(index)+'\n')
print('generated',len(list(OUT.glob('*.svg'))),'SVG',len(records),'records')
