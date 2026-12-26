"""E002 seated-only corrective shape. Values in metres. Requires native identity topology."""
import numpy as np
def soften(x, w):
    t=np.clip((x+w)/(2*w),0,1)
    return np.maximum(x-w,0)+w*t*t

def blend_rings(q,first,last,center,inner,outer):
    # Interpolate coherent fabric meridians across compressed bend.
    phase=np.abs(np.arange(48)-center)
    weight=np.clip((outer-phase)/(outer-inner),0,1)
    weight=(weight*weight*(3-2*weight))[None,:,None]
    a=q[first]; b=q[last]
    u=np.linspace(0,1,last-first+1)[:,None,None]
    p=a+(a-q[first-2])*1.20*(first==25)
    r=b-(q[last+2]-b)*1.10*(first==25)
    dest=a*(1-u)**3+3*p*(1-u)**2*u+3*r*(1-u)*u*u+b*u**3
    q[first:last+1]+=weight*(dest-q[first:last+1])

def corrected(v):
    out=v.astype(np.float64).copy()
    for start,sign in [(31302,1),(36261,-1)]:
        q=out[start:start+3360].reshape(70,48,3)
        blend_rings(q,25,46,24,8,13)
        blend_rings(q,42 if sign==1 else 45,65 if sign==1 else 62,36 if sign==1 else 12,4,8)
        normal=np.array([.940,.341174,.0])*sign
        medial=(q-[-.370,-.003,.0])@normal
        q[42:]+=(.0016+.009*np.logaddexp(0,(medial[42:]-.0016)/.009)-medial[42:])[:,:,None]*normal
        # Bridge the bevel on the two rigid coplanar capstones.
        w=np.clip((q[:,:,1]+.145)/.046,0,1)
        q[:,:,2]+=soften(.44035-q[:,:,2],.005)*w*w*(3-2*w)
    # Two woven tails sharing the belt anchor. Keep native loops, open hems and palette.
    for start,layer in [(45269,0),(45869,1)]:
        q=out[start:start+600].reshape(30,20,3)
        t=np.linspace(0,1,30)
        ph=np.linspace(0,2*np.pi,20,endpoint=False)
        if layer==0:
            x=np.interp(t,[0,.40,.58,.74,.86,1],[-.067,-.069,-.082,-.101,-.131,-.217])
            y=np.interp(t,[0,.40,.58,.74,.86,1],[-.145,-.138,-.123,-.122,-.108,-.082])
            z=.364+.298*t
            width=.040-.009*t
        else:
            x=np.interp(t,[0,.40,.58,.74,.86,1],[-.095,-.096,-.103,-.121,-.148,-.212])
            y=np.interp(t,[0,.40,.58,.74,.86,1],[-.056,-.050,-.043,-.035,-.029,-.016])
            z=.442+.224*t
            width=.024-.003*t
        for a in (x,y):
            for _ in range(3):a[1:-1]=.25*a[:-2]+.5*a[1:-1]+.25*a[2:]
        q[:,:,0]=x[:,None]+.005*np.cos(ph)[None,:]+(.006*np.sin(ph))[None,:]+.003*np.sin(3*ph[None,:])*np.cos(t[:,None]*3)
        q[:,:,1]=y[:,None]+width[:,None]*np.sin(ph)
        q[:,:,2]=z[:,None]
    return out.astype(np.float32)

def apply():
    """Run in Blender in a copy of the canonical E002 seated opening, before rendering."""
    import bpy
    s=bpy.context.scene
    obj=next(o for o in s.objects if o.name.startswith('E002 /') and o.type=='MESH' and len(o.data.vertices)==46469)
    name="E002 seated dhoti • bend and seat clearance"
    tag="e002_seated_dhoti_delta"
    if obj.modifiers.get(name):return obj
    restore=s.frame_current
    if restore!=1:s.frame_set(1)
    bpy.context.view_layer.update()
    raw=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    v=np.empty((len(raw.vertices),3),np.float32)
    raw.vertices.foreach_get('co',v.ravel())
    ref=np.array([[-.165,-.397,.210],[-.362,-.467,.214],[-.164,-.086,.366],[-.145,-.019,.423]])
    if np.max(np.abs(v[[31302,36261,45269,45869]]-ref))>.002:
        raise ValueError("Unknown pose or garment topology. This correction is only for the verified seated opening.")
    delta=corrected(v)-v
    data=obj.data.attributes.new(tag,'FLOAT_VECTOR','POINT')
    data.data.foreach_set('vector',delta.ravel())
    tree=bpy.data.node_groups.new(name,'GeometryNodeTree')
    for io in ('INPUT','OUTPUT'):tree.interface.new_socket(name='Geometry',in_out=io,socket_type='NodeSocketGeometry')
    src=tree.nodes.new('NodeGroupInput');out=tree.nodes.new('NodeGroupOutput')
    off=tree.nodes.new('GeometryNodeInputNamedAttribute');off.data_type='FLOAT_VECTOR';off.inputs['Name'].default_value=tag
    pos=tree.nodes.new('GeometryNodeSetPosition')
    src.location=(-360,120);off.location=(-360,-60);out.location=(250,100)
    tree.links.new(src.outputs['Geometry'],pos.inputs['Geometry'])
    tree.links.new(off.outputs['Attribute'],pos.inputs['Offset'])
    tree.links.new(pos.outputs['Geometry'],out.inputs['Geometry'])
    obj.modifiers.new(name,'NODES').node_group=tree
    obj.data.update()
    if restore!=1:s.frame_set(restore)
    bpy.context.view_layer.update()
    return obj
