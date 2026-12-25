"""E002 production-recovery materials; fixed world-space textures and bounded
two-tone diffuse grading. No stochastic frame keys, no contact geometry changes."""
import bpy
def _noise(nt, coord, scale, detail=2):
    n=nt.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=scale;n.inputs['Detail'].default_value=detail
    nt.links.new(coord,n.inputs['Vector']);return n.outputs['Fac']
def _ramp(nt, fac, low, high, a=.12,b=.88):
    n=nt.nodes.new('ShaderNodeValToRGB');r=n.color_ramp;r.elements[0].position=a;r.elements[0].color=(*low,1);r.elements[1].position=b;r.elements[1].color=(*high,1);nt.links.new(fac,n.inputs[0]);return n.outputs['Color']
def _mul(nt,a,b,amount=1):
    n=nt.nodes.new('ShaderNodeMixRGB');n.blend_type='MULTIPLY';n.inputs[0].default_value=amount
    for i,v in enumerate((a,b),1):
        if hasattr(v,'node'):nt.links.new(v,n.inputs[i])
        else:n.inputs[i].default_value=v
    return n.outputs[0]
def _bump(nt,p,fac,dist,strength):
    n=nt.nodes.new('ShaderNodeBump');n.inputs['Strength'].default_value=strength;n.inputs['Distance'].default_value=dist
    nt.links.new(fac,n.inputs['Height']);dest=p.inputs['Normal']
    if dest.is_linked:nt.links.new(dest.links[0].from_socket,n.inputs['Normal'])
    nt.links.new(n.outputs['Normal'],dest)
def refine_surfaces(scene,hero,sceneid):
    count={}
    actor_materials=set(hero.data.materials)
    for ma in list(bpy.data.materials):
        if not ma.use_nodes:continue
        nt=ma.node_tree;p=nt.nodes.get('Principled BSDF')
        if not p and ma.name.startswith('Heirloom father portrait artwork'):
            # Preserve original painted art pixels but restore real surface response.
            image=next((n for n in nt.nodes if n.type=='TEX_IMAGE'),None)
            output=next((n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'),None)
            if image and output:
                p=nt.nodes.new('ShaderNodeBsdfPrincipled')
                nt.links.new(image.outputs['Color'],p.inputs['Base Color'])
                p.inputs['Roughness'].default_value=.94
                p.inputs['Specular IOR Level'].default_value=.10
                nt.links.new(image.outputs['Color'],p.inputs['Emission Color'])
                p.inputs['Emission Strength'].default_value=.055
                nt.links.new(p.outputs['BSDF'],output.inputs['Surface'])
        if not p:continue
        name=ma.name.lower();src=p.inputs['Base Color']
        # Keep actor-authored palette and eye glints. The graded lighting does not
        # replace physical shadows and never alter geometry or vertex colours.
        actor=ma in actor_materials or any(v in name for v in ('skin','hair','scalp','sari','saree','blouse','aged skin'))
        if actor:
            p.inputs['Roughness'].default_value=.86
            p.inputs['Specular IOR Level'].default_value=.13
            p.inputs['Emission Strength'].default_value=.035 if ma in actor_materials else .018
            g=nt.nodes.new('ShaderNodeNewGeometry');dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT'
            dot.inputs[1].default_value=(-.43,-.67,.60) if sceneid in (1,2) else (-.31,-.82,.47)
            nt.links.new(g.outputs['Normal'],dot.inputs[0])
            # Smooth, broad 2-tone transfer; no hard threshold = no temporal band flicker.
            ramp=nt.nodes.new('ShaderNodeValToRGB');r=ramp.color_ramp;r.interpolation='EASE'
            r.elements[0].position=.05;r.elements[0].color=(.77,.78,.85,1);r.elements[1].position=.46;r.elements[1].color=(1,.98,.94,1)
            nt.links.new(dot.outputs['Value'],ramp.inputs[0])
            original=src.links[0].from_socket if src.is_linked else tuple(src.default_value)
            nt.links.new(_mul(nt,original,ramp.outputs['Color'],.65),src)
            count['actor'] = count.get('actor',0)+1
            continue
        # All textures use world/object position in metre-scaled scene, not
        # per-object Generated coordinates (which stretch at doors and walls).
        name=ma.name.lower();category=None
        if any(x in name for x in ('plaster','limewash','lime wash','lime mortar')):category='wall'
        elif any(x in name for x in ('timber','teak','wood','door jamb','woodgrain')):category='wood'
        elif any(x in name for x in ('packed','sandstone','stone joint','terracotta step','mortar')):category='floor'
        if not category:continue
        g=nt.nodes.new('ShaderNodeNewGeometry');coord=g.outputs['Position']
        original=src.links[0].from_socket if src.is_linked else tuple(src.default_value)
        if category=='wall':
            large=_noise(nt,coord,2.4,3);small=_noise(nt,coord,58,3)
            factor=_ramp(nt,large,(.75,.71,.63),(1,.99,.93));nt.links.new(_mul(nt,original,factor,.4),src)
            _bump(nt,p,small,.004,.20);p.inputs['Roughness'].default_value=.93
        elif category=='wood':
            # Long subtle grain, world-axis oriented vertically, planks remain geometry.
            sc=nt.nodes.new('ShaderNodeVectorMath');sc.operation='MULTIPLY';sc.inputs[1].default_value=(4,4,.18);nt.links.new(coord,sc.inputs[0])
            grain=_noise(nt,sc.outputs[0],37,3);tone=_ramp(nt,grain,(.53,.42,.32),(1.0,.92,.80),.22,.79)
            nt.links.new(_mul(nt,original,tone,.55),src);_bump(nt,p,grain,.0018,.15);p.inputs['Roughness'].default_value=.80
        else:
            worn=_noise(nt,coord,5,3);fine=_noise(nt,coord,95,2)
            tone=_ramp(nt,worn,(.71,.66,.57),(1,.96,.87));nt.links.new(_mul(nt,original,tone,.42),src)
            _bump(nt,p,fine,.003,.22);p.inputs['Roughness'].default_value=.9
        count[category]=count.get(category,0)+1
    print('E002 stable materials:',count)
