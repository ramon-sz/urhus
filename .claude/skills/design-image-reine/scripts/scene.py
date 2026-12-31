"""Boîte à outils commune : scène, lumières, caméra, tissus."""
import bpy, math, sys, random
from mathutils import Vector, noise
def reset(w,h,spp):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=spp
    s.cycles.use_denoising=True; s.cycles.use_adaptive_sampling=True; s.cycles.max_bounces=6
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.image_settings.file_format='PNG'
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True
    b=wd.node_tree.nodes['Background']; b.inputs[0].default_value=(.02,.021,.024,1); b.inputs[1].default_value=.6
    return s
def obj(me,mat=None,loc=(0,0,0),rot=(0,0,0)):
    o=bpy.data.objects.new('o',me); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot
    if mat: me.materials.append(mat)
    return o
def area(loc,tgt,size,power,col,sy=None):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=power; l.color=col
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=bpy.data.objects.new('l',l); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
def cam(loc,tgt,lens,fstop=None):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o)
    o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o
    if fstop: c.dof.use_dof=True; c.dof.focus_distance=(Vector(tgt)-Vector(loc)).length; c.dof.aperture_fstop=fstop
def plain(col,rough=.6,metal=0,sheen=0):
    m=bpy.data.materials.new('p'); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    b.inputs['Sheen Weight'].default_value=sheen; return m
def fabric(kind,col,scale=1,coord='UV',strength=1):
    """kind: tissu | microfibre. scale = fils par unité de coordonnée"""
    m=bpy.data.materials.new(kind); m.use_nodes=True; t=m.node_tree; N=t.nodes; L=t.links; b=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord'); src=tc.outputs[coord]
    def math_(op,a,bv=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,v in enumerate((a,bv)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    def noise_(s,d=4,r=.55):
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; L.new(src,n.inputs['Vector']); return n.outputs[0]
    if kind=='tissu':
        w=N.new('ShaderNodeVectorMath'); w.operation='ADD'; L.new(src,w.inputs[0])
        nn=N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=scale*.35; L.new(src,nn.inputs['Vector'])
        sc=N.new('ShaderNodeVectorMath'); sc.operation='SCALE'; L.new(nn.outputs[1],sc.inputs[0]); sc.inputs[3].default_value=.35/scale; L.new(sc.outputs[0],w.inputs[1])
        sp=N.new('ShaderNodeSeparateXYZ'); L.new(w.outputs[0],sp.inputs[0])
        x=math_('MULTIPLY',sp.outputs[0],scale*math.pi); y=math_('MULTIPLY',sp.outputs[1],scale*math.pi)
        # armure toile : trame et chaine en opposition
        sx,sy=math_('SINE',x),math_('SINE',y); ax,ay=math_('ABSOLUTE',sx),math_('ABSOLUTE',sy)
        par=math_('MULTIPLY',math_('SINE',math_('ADD',x,0)),math_('SINE',y))
        chk=math_('GREATER_THAN',par,0)
        hx=math_('MULTIPLY',math_('POWER',ay,.5),math_('ADD',math_('MULTIPLY',ax,.6),.4)); hy=math_('MULTIPLY',math_('POWER',ax,.5),math_('ADD',math_('MULTIPLY',ay,.6),.4))
        h=math_('ADD',math_('MULTIPLY',hx,chk),math_('MULTIPLY',hy,math_('SUBTRACT',1,chk)))
        fib=noise_(scale*6,3); h=math_('ADD',h,math_('MULTIPLY',fib,.35))
        dist=.35/scale; tone=math_('ADD',math_('MULTIPLY',noise_(scale*.8,5,.7),.5),math_('MULTIPLY',h,.35)); rough,sh=.85,.35
    else:
        h=math_('ADD',math_('MULTIPLY',noise_(scale*3,6,.7),.6),math_('MULTIPLY',noise_(scale*.25,3),.25)); dist=.5/scale
        tone=math_('ADD',math_('MULTIPLY',noise_(scale*.12,5,.65),.75),math_('MULTIPLY',noise_(scale*2,3),.25)); rough,sh=1,1
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.25; r.color_ramp.elements[1].position=.75
    r.color_ramp.elements[0].color=(*[c*.5 for c in col],1); r.color_ramp.elements[1].color=(*[min(1,c*1.35) for c in col],1)
    L.new(tone,r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=strength; bp.inputs['Distance'].default_value=dist; L.new(h,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=sh; b.inputs['Sheen Roughness'].default_value=.35
    b.inputs['Sheen Tint'].default_value=(*[min(1,c*1.5+.25) for c in col],1); b.inputs['Specular IOR Level'].default_value=.25 if kind=='tissu' else .04
    return m
WARM=(1,.80,.60); NEUT=(1,.93,.86); COOL=(.72,.82,1)
COL={'tissu':(.42,.37,.31),'microfibre':(.27,.028,.026),'boucle':(.72,.66,.57)}
def out(n): bpy.context.scene.render.filepath=__import__('os').path.abspath(n); bpy.ops.render.render(write_still=True)
