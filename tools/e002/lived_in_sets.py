"""World-space set replacement for E002.
No actor geometry, camera or contact trajectories are edited. Seat and prop
support surfaces remain at the original authored planes. All details are actual
geometry, with reused linked mesh foliage rather than 2D cutouts."""
import bpy,math,random
from mathutils import Vector
from math import sin,cos,pi

def dress(scene,sceneid,meta,helpers,mats):
    mat,box,cyl,sphere,lathe,pipe,assign=helpers
    clay,rim,earth,stone,wood,ochre,wallbase,tile,dark,brass,leaf=mats
    rng=random.Random(172+sceneid)
    lime=mat('Limewash fresh edges',(.66,.54,.35),.91,1)
    sandstone=[mat('Red sandstone weathered '+str(i),c,.91,1) for i,c in enumerate([
        (.36,.19,.105),(.41,.225,.126),(.31,.155,.09),(.47,.26,.145),(.34,.17,.102)])]
    mortar=mat('Stone joints ochre mortar',(.19,.12,.075),.95,1)
    reed=mat('Woven reeds patina',(.47,.31,.12),.90,1)
    copper=mat('Old copper utensil',(.44,.19,.075),.38,1,.48)
    handloom=mat('Muted indigo cotton',(.07,.16,.24),.95,1)
    charcoal=mat('Stove soot',(.055,.043,.033),.94,1)
    cream=mat('Rice flour chalk marks',(.82,.77,.54),.91)
    def remove(name):
        ob=bpy.data.objects.get(name)
        if ob:bpy.data.objects.remove(ob,do_unlink=True)
    def segment(name,x0,x1,z0,z1,y,thick,m):
        if x1-x0>.001 and z1-z0>.001:return box(name,((x0+x1)/2,y,(z0+z1)/2),(x1-x0,thick,z1-z0),m,.012)
    def open_wall(name,x0,x1,z0,z1,y,thick,hole,m):
        a,b,c,d=hole
        for k,q in enumerate([(x0,a,z0,z1),(b,x1,z0,z1),(a,b,z0,c),(a,b,d,z1)]):
            segment(name+' masonry '+str(k),*q,y,thick,m)
    def basket(name,loc,r=.15,h=.22):
        # A continuous woven vessel with toroidal reed strands following curvature.
        o=lathe(name,[(0,r*.55),(.02,r*.7),(h*.4,r*.91),(h*.86,r),(h,r*.94),(h,r*.88),(h*.8,r*.88),(0.04,r*.58)],reed,40)
        o.location=loc
        for ring in range(1,11):
            t=ring/11;z=loc[2]+h*t;rr=r*(.66+.34*t)
            pipe(name+' coiled reed '+str(ring),[(loc[0]+rr*cos(a*pi/16),loc[1]+rr*sin(a*pi/16),z+.002*sin(a*pi/4)) for a in range(33)],.003,reed)
        return o
    def jar(name,loc,r,h,m):
        o=lathe(name,[(0,0),(.012,r*.58),(.15*h,r*.85),(.48*h,r),(.74*h,r*.87),(.89*h,r*.62),(h,r*.65),(h,r*.55),(.85*h,r*.51),(.13*h,r*.2)],m,44);o.location=loc
        return o
    def timber_open_door(origin,width,height,floor,angle):
        # Actual hinged pane, with plank width and protruding braces.
        x,y=origin
        for i in range(6):
            u=(i+.5)*width/6;ob=box('Open old door plank',(x+u*cos(angle),y+u*sin(angle),floor+height/2),(width/6-.005,.055,height),wood,.008);ob.rotation_euler.z=angle
        for z in (floor+.32,floor+height-.30):
            u=width/2;ob=box('Open door bracing',(x+u*cos(angle),y+u*sin(angle)-.027,z),(width,.055,.08),wood,.007);ob.rotation_euler.z=angle
        u=width*.87
        o=sphere('Door bronze pull',(x+u*cos(angle),y+u*sin(angle)-.045,floor+height*.53),(.027,.018,.027),brass)
    def leaf_tree(loc):
        bark=mat('Banyan weathered bark',(.14,.075,.027),.93,1)
        canopy=[mat('Tree leaf green '+str(i),c,.88,1) for i,c in enumerate([(.12,.23,.055),(.18,.30,.062),(.08,.20,.06),(.24,.32,.077)])]
        x,y=loc
        pipe('Courtyard tree angled trunk',[(x,y,0),(x+.03,y,.68),(x-.05,y,1.33),(x-.12,y,2.2)],.09,bark)
        proto=sphere('Tree foliage linked source',(20,20,-20),(.09,.042,.016),canopy[0]);proto.hide_render=True
        for b in range(5):
            a=(b*2.4+.25);end=Vector((x+cos(a)*.8,y+sin(a)*.6,1.9+.22*(b%3)))
            pipe('Branch '+str(b),[(x-.05,y,1.20),(x+cos(a)*.35,y+sin(a)*.25,1.65),end],.032,bark)
            for k in range(36):
                t=rng.uniform(.12,1);ang=rng.uniform(0,2*pi);r=rng.uniform(.04,.34)
                ob=proto.copy();ob.data=proto.data;scene.collection.objects.link(ob);ob.hide_render=False
                ob.location=(end.x+cos(ang)*r,end.y+sin(ang)*r,end.z+rng.uniform(-.20,.24))
                ob.rotation_euler=(rng.uniform(-.9,.9),rng.uniform(-.8,.8),ang)
                s=rng.uniform(.7,1.25);ob.scale=(.09*s,.042*s,.016*s)
                # Object-level material slot override preserves linked geometry.
                ob.material_slots[0].link='OBJECT';ob.material_slots[0].material=canopy[k%4]
    if sceneid==1:
        # Replace the flat door panel with an actual opening and depth.
        remove('Rear house lime wall');remove('Dark doorway')
        open_wall('Courtyard lime wall',-2.95,2.95,0,2.84,1.08,.26,(-1.365,-.575,.26,2.225),ochre)
        box('Visible inner room floor',(-.97,1.88,.215),(1.38,1.8,.43),stone)
        box('Recessed cool room back wall',(-.97,2.65,1.52),(1.58,.16,2.65),dark)
        for x in (-1.73,-.20):box('Recessed doorway side reveal',(x,1.80,1.42),(.12,1.65,2.45),wallbase)
        timber_open_door((-1.365,1.05),.76,1.92,.43,1.13)
        # Convert the isolated bench into a continuous stone veranda, maintaining
        # the exact sitting contact top at z=.44 and front edge y=-.075.
        for n in ('Seat platform','Seat front rim','Raised veranda stage'):remove(n)
        box('Continuous veranda masonry base',(0,.573,.205),(3.26,1.296,.41),mortar,.01)
        for row in range(2):
            z=.104+row*.196
            boundaries=[-1.63,-1.20,-.78,-.35,.08,.51,.95,1.37,1.63] if row==0 else [-1.63,-1.41,-.98,-.56,-.13,.29,.72,1.16,1.63]
            for k,(x0,x1) in enumerate(zip(boundaries,boundaries[1:])):
                box('Staggered red stone riser',((x0+x1)/2,-.072,z),(x1-x0-.010,.045,.187),sandstone[(k+row)%5],.014)
        # Continuous top prevents faux floating bench; slabs meet y=-.075.
        for k in range(8):
            x=-1.63+(k+.5)*3.26/8
            box('Veranda capstone '+str(k),(x,.573,.425),(3.26/8-.004,1.296,.030),sandstone[k%5],.006)
        box('Door threshold stone',(-.97,.89,.452),(.88,.22,.026),sandstone[3],.005)
        # Quiet entrance rice-flour rangoli outside feet; repeated on next set.
        cx,cy=-1.36,-.56
        pts=[(cx+.14*cos(i*pi/4),cy+.14*sin(i*pi/4),.003)for i in range(9)]
        pipe('Threshold rangoli outer',pts,.002,cream)
        for j in range(4):
            a=j*pi/2;pipe('Threshold rangoli petal',[(cx,cy,.003),(cx+.07*cos(a+.45),cy+.07*sin(a+.45),.003),(cx+.136*cos(a),cy+.136*sin(a),.003),(cx+.07*cos(a-.45),cy+.07*sin(a-.45),.003),(cx,cy,.003)],.002,cream)
        # Worked household vessels and basket placed against sides, not in actor path.
        basket('Harvest reed basket',(1.2,.62,.445),.16,.19)
        jar('Water pot beside entrance',(-1.52,.56,.44),.17,.29,clay)
        jar('Small bronze vessel',(-1.30,.58,.445),.095,.15,copper)
        # Roof rafters, clay channels, still greenery beyond the veranda.
        for i in range(10):
            x=-1.62+i*.36
            ob=box('Eave timber rafter',(x,.14,2.66),(.075,1.44,.083),wood,.006);ob.rotation_euler.x=.18
        # Original toran leaves on the doorway, understated yellow/green.
        pipe('Toran cotton string',[(-1.42,.78,2.33),(-.97,.77,2.28),(-.53,.78,2.33)],.004,reed)
        for i in range(9):
            x=-1.38+i*.10;z=2.32-.04*(1-abs(i-4)/4)
            ob=sphere('Mango leaf toran',(x,.77,z-.055),(.032,.007,.065),leaf);ob.rotation_euler.y=(i%3-1)*.28
        leaf_tree((-1.78,-.16))
        # Low foreground garden border adds depth without entering the boy's walk.
        for j in range(5):
            x=-1.36-j*.10;y=-.88+.04*sin(j)
            box('Courtyard garden rough stone',(x,y,.043),(.12,.15,.086),sandstone[j%5],.016)
        jar('Foreground garden clay planter',(-1.32,-.82,.09),.125,.18,clay)
        for k in range(8):
            a=k*2.4;h=.14+.12*(k%3)/2;end=(-1.32+.11*cos(a),-.82+.10*sin(a),.25+h)
            pipe('Foreground garden stem',[(-1.32,-.82,.24),end],.003,wood)
            ob=sphere('Foreground garden leaf',end,(.047,.018,.009),leaf);ob.rotation_euler.z=a

    else:
        # Build coherent covered family courtyard (scene2) vs kitchen doorway
        # (scene3). They share plaster, trim and vessel style but different
        # anchored layouts, avoiding portrait behind every shot.
        remove('Plastered interior rear wall')
        if sceneid==2:
            open_wall('Covered courtyard back wall',-2.35,2.35,0,2.86,.58,.20,(-1.41,-.67,1.52,2.34),ochre)
            remove('Window recess')
            box('Window deep reveal',(-1.04,.99,1.93),(.92,.12,1.05),dark)
            for x in (-1.43,-.65):box('Courtyard window sill edge',(x,.443,1.93),(.085,.17,.9),wood)
            box('Window sill timber',(-1.04,.39,1.48),(.85,.23,.065),wood)
            # Framed portrait is in a family niche, not random wallpaper.
            box('Family niche pale surround',(-.315,.464,1.41),(.65,.025,.70),wallbase,.01)
            for x in (-.64,.01):box('Niche wood vertical trim',(x,.405,1.41),(.045,.075,.73),wood,.005)
            box('Niche carved top',(-.315,.395,1.77),(.70,.08,.06),wood,.005)
            basket('Dry herbs basket',(0.90,.26,.985),.11,.13)
            jar('Covered courtyard brass water lota',(1.20,.23,.98),.085,.17,brass)
            jar('Clay lamp oil jar',(-.82,.23,.985),.075,.13,clay)
        else:
            # Kitchen doorway truly opens to a dim pantry. Painting is elsewhere,
            # preserving its presence in scene2 only.
            for n in ('Window recess','Side shelf','Diya','Lamp flame','Wall base'):remove(n)
            for ob in list(scene.objects):
                if ob.name.startswith('Window lattice'):bpy.data.objects.remove(ob,do_unlink=True)
            open_wall('Kitchen lime wall',-2.35,2.35,0,2.86,.58,.20,(-1.42,-.58,.08,2.22),ochre)
            # Old base ran straight across the doorway; split it around the opening.
            for x0,x1 in ((-2.35,-1.42),(-.58,2.35)):
                box('Kitchen repaired wall base',((x0+x1)/2,.46,.16),(x1-x0,.06,.32),stone,.005)
            # Keep the heirloom visible for the final glance; provide a real
            # shallow mounting shelf and a limewashed niche rather than a
            # floating picture on the kitchen wall.
            box('Kitchen portrait backing',(-.315,.468,1.41),(.57,.025,.64),wallbase,.007)
            box('Kitchen portrait ledge',(-.315,.40,1.112),(.55,.16,.043),wood,.004)
            box('Pantry dark rear wall',(-1.0,1.85,1.45),(1.32,.16,2.75),dark)
            for x in (-1.54,-.48):box('Kitchen doorway jamb',(x,.41,1.16),(.11,.18,2.21),wood)
            box('Kitchen lintel',(-1.0,.40,2.23),(1.16,.19,.15),wood)
            timber_open_door((-1.42,.62),.73,2.0,.08,1.24)
            # Genuine pantry shelf and everyday utensils away from actor contact.
            for z in (1.11,1.65):
                box('Kitchen timber storage shelf',(1.05,.29,z),(.93,.33,.07),wood)
                for x in (.67,1.43):box('Kitchen shelf bracket',(x,.36,z-.15),(.06,.14,.27),wood)
            for i,x in enumerate((.70,.98,1.26)):
                jar('Spice and grain jar '+str(i),(x,.22,1.145),.105,.20,clay if i!=1 else copper)
            jar('Brass cooking lota',(0.69,.23,1.685),.12,.19,brass)
            basket('Rice pantry basket',(1.26,.23,1.685),.13,.15)
            box('Handloom hanging kitchen towel',(1.61,.381,1.30),(.23,.022,.46),handloom,.008)
            for y in (-.705,-.67):
                box('Soot dark hearth opening edge',(.449,y,.23),(.25,.03,.16),charcoal,.008)
            # Small firewood ends and muted warm embers deep inside stove aperture.
            for j in range(3):
                o=cyl('Firewood inside stove',(.389+j*.060,-.720,.155),.023,.14,wood,12);o.rotation_euler.x=pi/2
            ember=mat('Low coal glow',(.60,.12,.02),.8);p=ember.node_tree.nodes.get('Principled BSDF');p.inputs['Emission Color'].default_value=(1,.17,.01,1);p.inputs['Emission Strength'].default_value=.6
            for j in range(5):
                sphere('Low hearth ember',(.36+j*.04,-.746,.125),(.026,.012,.016),ember)

    # Authored, restrained domestic detail. Locations are against rear walls
    # (y>.28) or courtyard margins and never intersect floor/seat/table contact.
    # Small repairs have rounded mortar edges and nonrepeating dimensions.
    if sceneid==1:
        for x in (-2.48,1.95):
            for j in range(3):
                z=.65+.32*j
                box('Courtyard wall repaired limewash patch',(x+.025*j,.944,z),(.10+.03*j,.006,.09),lime,.006)
        # Exterior lintel underside and eave ends break the flat silhouette.
        for x in (-1.37,1.45):
            box('Door post foot repair band',(x,.27,.60),(.13,.125,.035),wood,.004)
        # A real woven floor mat placed well outside performers' walk.
        for i in range(13):
            x=1.80+i*.025
            box('Reed mat individual warp',(x,.47,.446),(.017,.26,.006),reed,.001)
        for j in range(6):
            box('Reed mat transverse weft',(1.95,.35+j*.048,.452),(.32,.008,.004),handloom,.001)
    elif sceneid==2:
        # Family room ledge details stay at the outer margins away from hands.
        jar('Small lidded clay storage jar',(1.40,.28,.985),.071,.15,clay)
        # A soft vertical cloth strip over a wooden rail, away from portrait.
        pipe('Folded handloom wall rail',[(1.60,.38,1.68),(1.93,.38,1.68)],.012,wood)
        for j in range(5):
            box('Stored towel textile fold',(1.63+j*.055,.36-.012*sin(j),1.49),(.051,.015,.34),handloom,.007)
        box('Family room narrow shelf carved edge',(1.20,.34,.901),(.81,.07,.035),wood,.004)
    else:
        # Dark marks and wood pieces near the back of the hearth only. No
        # extra objects around the lid/handle or milk contact trajectory.
        for j in range(4):
            x=.88+.075*j
            ob=box('Stacked firewood storage',(x,.34,.075),(.06,.18,.12),wood,.008)
            ob.rotation_euler.z=(-1)**j*.11
        for x in (1.48,1.67):
            pipe('Utensil hanging peg',[(x,.47,1.28),(x,.40,1.28),(x,.38,1.31)],.008,brass)
