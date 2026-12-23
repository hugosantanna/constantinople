"""Textured, transferable materials. Vertex colour 'Tint' MULTIPLIES base colour; its alpha is a moss mask."""
import bpy
from common import *
def image(name, srgb):
    im = bpy.data.images.get(name + '.png')
    if im is None:
        im = bpy.data.images.load(str(TEX / (name + '.png'))); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
    return im
class G:
    def __init__(s, name, lin, rough):
        s.m = bpy.data.materials.new(name); s.m.use_nodes = True; s.t = s.m.node_tree; s.t.nodes.clear(); s.m.diffuse_color = (*lin, 1); s.m.roughness = rough; s.m.metallic = 0; s.x = 0
    def n(s, k, **a):
        n = s.t.nodes.new(k); s.x += 160; n.location = (s.x, 0)
        for q, v in a.items(): setattr(n, q, v)
        return n
    def l(s, a, b): s.t.links.new(a, b)
    def tex(s, name, scale=1., srgb=True):
        i = s.n('ShaderNodeTexImage', image=image(name, srgb)); u = s.n('ShaderNodeUVMap', uv_map='UVMap'); v = s.n('ShaderNodeVectorMath', operation='SCALE'); v.inputs['Scale'].default_value = scale; s.l(u.outputs[0], v.inputs[0]); s.l(v.outputs[0], i.inputs[0]); return i.outputs[0]
    def mix(s, a, b, f, mode='MIX'):
        m = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode); fi = m.inputs[0]
        if isinstance(f, (int, float)): fi.default_value = f
        else: s.l(f, fi)
        for v, k in ((a, 6), (b, 7)):
            if isinstance(v, tuple): m.inputs[k].default_value = (*v, 1)
            else: s.l(v, m.inputs[k])
        return m.outputs[2]
    def math(s, op, a, b=0., clamp=False):
        m = s.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for v, k in ((a, 0), (b, 1)):
            if isinstance(v, (int, float)): m.inputs[k].default_value = v
            else: s.l(v, m.inputs[k])
        return m.outputs[0]
    def out(s, col, nor, rough, strength=1., trans=0., tcol=None):
        p = s.n('ShaderNodeBsdfPrincipled'); s.l(col, p.inputs['Base Color']); p.inputs['Roughness'].default_value = rough; p.inputs['Specular IOR Level'].default_value = .28
        if nor is not None: q = s.n('ShaderNodeNormalMap', uv_map='UVMap'); q.inputs['Strength'].default_value = strength; s.l(nor, q.inputs['Color']); s.l(q.outputs[0], p.inputs['Normal'])
        o = s.n('ShaderNodeOutputMaterial'); r = p.outputs[0]
        if trans:
            t = s.n('ShaderNodeBsdfTranslucent'); s.l(tcol or col, t.inputs[0]); m = s.n('ShaderNodeMixShader'); m.inputs[0].default_value = trans; s.l(r, m.inputs[1]); s.l(t.outputs[0], m.inputs[2]); r = m.outputs[0]
        s.l(r, o.inputs[0]); return s.m
def tinted(name, tex, lin, rough, mossy=False, scale=1., strength=1.):
    g = G(name, lin, rough); a = g.n('ShaderNodeVertexColor', layer_name='Tint'); c = g.mix(g.tex(tex + '_D', scale), a.outputs[0], 1., 'MULTIPLY'); n = g.tex(tex + '_N', scale, False)
    if mossy: c = g.mix(c, g.tex('T_Moss_D', 1.6), a.outputs[1]); n = g.mix(n, g.tex('T_Moss_N', 1.6, False), a.outputs[1])
    return g.out(c, n, rough, strength)
def leafmat(name, lin, tex='T_Leaf_Atlas_D', trans=.42):
    g = G(name, lin, .52); a = g.n('ShaderNodeVertexColor', layer_name='Tint'); c = g.mix(g.tex(tex), a.outputs[0], 1., 'MULTIPLY'); t = g.mix(c, (1.75, 1.65, .75), 1., 'MULTIPLY')
    g.m.use_backface_culling = False; return g.out(c, None, .52, 1, trans, t)
JOIN_EARTH = (1.58, 1.75, 1.72); JOIN_VERGE = (1.95, 1.65, 2.17)   # linear lift to the farm lane and turf averages, faded by UVJoin.U
def ground():
    """GroundMask colour: R worn earth, G gravel, B verge grass, A moisture and compaction; the remainder is leaf litter. UV is in metres."""
    g = G('M_Ground_Woodland_Blend', (.16, .105, .06), .92); a = g.n('ShaderNodeVertexColor', layer_name='GroundMask'); sp = g.n('ShaderNodeSeparateColor'); g.l(a.outputs[0], sp.inputs[0])
    D = {k: g.tex(f'T_{k}_D', s) for k, s in (('Litter_Oak', 1 / 1.8), ('Verge_Grass', 1 / 1.6), ('Earth_Worn', 1 / 2.2), ('Gravel', 1 / 1.6))}; N = {k: g.tex(f'T_{k}_N', s, False) for k, s in (('Litter_Oak', 1 / 1.8), ('Verge_Grass', 1 / 1.6), ('Earth_Worn', 1 / 2.2), ('Gravel', 1 / 1.6))}
    for k, s in (('Litter_Oak', 1 / 1.8), ('Verge_Grass', 1 / 1.6)): D[k] = g.mix(D[k], g.tex(f'T_{k}_D', s * .287), .42)   # second octave hides the tile
    ju = g.n('ShaderNodeUVMap', uv_map='UVJoin'); jx = g.n('ShaderNodeSeparateXYZ'); g.l(ju.outputs[0], jx.inputs[0]); J = jx.outputs[0]   # second UV set, U = dry sunlit join weight
    bw = g.n('ShaderNodeRGBToBW'); g.l(D['Litter_Oak'], bw.inputs[0]); c = D['Litter_Oak']; n = N['Litter_Oak']
    for k, t in (('Earth_Worn', JOIN_EARTH), ('Verge_Grass', JOIN_VERGE)): D[k] = g.mix(D[k], g.mix(D[k], t, 1., 'MULTIPLY'), J)
    for ch, k in ((2, 'Verge_Grass'), (0, 'Earth_Worn'), (1, 'Gravel')):   # litter brightness breaks up every transition
        f = g.math('ADD', sp.outputs[ch], g.math('MULTIPLY', g.math('SUBTRACT', bw.outputs[0], .13), -1.6)); f = g.math('MULTIPLY', g.math('SUBTRACT', f, .36), 3.6, True); c = g.mix(c, D[k], f); n = g.mix(n, N[k], f)
    macro = g.n('ShaderNodeRGBToBW'); g.l(g.tex('T_Earth_Worn_D', 1 / 17.), macro.inputs[0]); mm = g.math('ADD', g.math('MULTIPLY', macro.outputs[0], 1.9), .62); mm = g.math('ADD', mm, g.math('MULTIPLY', J, g.math('SUBTRACT', 1., mm))); cc = g.n('ShaderNodeCombineColor'); [g.l(mm, cc.inputs[i]) for i in range(3)]
    c = g.mix(c, cc.outputs[0], 1., 'MULTIPLY'); c = g.mix(c, g.mix(c, (.40, .355, .325), 1., 'MULTIPLY'), a.outputs[1]); m = g.out(c, n, .92, .9)   # damp, packed ground: darker and slightly smoother
    g.l(g.math('SUBTRACT', .93, g.math('MULTIPLY', a.outputs[1], .30)), next(k for k in g.t.nodes if k.type == 'BSDF_PRINCIPLED').inputs['Roughness']); return m
def flat(name, lin, rough):
    g = G(name, lin, rough); c = g.n('ShaderNodeRGB'); c.outputs[0].default_value = (*lin, 1); return g.out(c.outputs[0], None, rough)
def make():
    return dict(ground=ground(), oakbark=tinted('M_Bark_Oak_Furrowed', 'T_Bark_Oak', (.12, .085, .055), .9, True), hornbark=tinted('M_Bark_Hornbeam_Smooth', 'T_Bark_Hornbeam', (.22, .20, .16), .78, True), figbark=tinted('M_Bark_Fig_Pale', 'T_Bark_Hornbeam', (.24, .22, .18), .8, True, 1.4),
        cut=tinted('M_Wood_Cut_Pale', 'T_Bark_Hornbeam', (.36, .26, .15), .8, False, 2.), oakleaf=leafmat('M_Leaf_Oak_Summer', (.06, .125, .012)), hornleaf=leafmat('M_Leaf_Hornbeam_Summer', (.05, .12, .018)), stoolleaf=leafmat('M_Leaf_Coppice_Young', (.10, .17, .016)), figleaf=leafmat('M_Leaf_Fig_Broad', (.04, .11, .018), trans=.3),
        straw=leafmat('M_Grass_Straw', (.50, .40, .19), 'T_Straw_D', .25), petal=leafmat('M_Petal_Matte', (.8, .7, .5), 'T_Petal_D', .3), dry=leafmat('M_Leaf_Dry_Oak', (.27, .17, .08), 'T_Leaf_Dry_D', .12), stone=tinted('M_Fieldstone_Lichened', 'T_Fieldstone', (.27, .23, .17), .88, True, 1.3), soil=tinted('M_Soil_Tilled', 'T_Earth_Worn', (.10, .06, .035), .95))
