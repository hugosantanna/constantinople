"""Portable principled materials. Every colour input is an image multiplied by Tint and by the instance colour.
The meadow Tint on the ground is stored at 1/3 of its linear gain, restored by one multiply."""
import bpy
from common import TEX
MATS = {}
class G:
    def __init__(s, name, lin, rough):
        m = bpy.data.materials.new(name); m.use_nodes = True; m.diffuse_color = (*lin, 1); m.roughness = rough; s.m = m; s.t = m.node_tree; s.t.nodes.clear(); s.x = 0; MATS[name] = m
    def n(s, k, **a):
        n = s.t.nodes.new(k); s.x += 170; n.location = (s.x, 0); [setattr(n, q, v) for q, v in a.items()]; return n
    def l(s, a, b): s.t.links.new(a, b)
    def tex(s, name, scale=1., srgb=True):
        im = bpy.data.images.get(name+'.png')
        if im is None: im = bpy.data.images.load(str(TEX/(name+'.png'))); im.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'
        i = s.n('ShaderNodeTexImage', image=im); u = s.n('ShaderNodeUVMap', uv_map='UVMap'); v = s.n('ShaderNodeVectorMath', operation='SCALE'); v.inputs['Scale'].default_value = scale; s.l(u.outputs[0], v.inputs[0]); s.l(v.outputs[0], i.inputs[0]); return i.outputs[0]
    def mix(s, a, b, f, mode='MIX'):
        m = s.n('ShaderNodeMix', data_type='RGBA', blend_type=mode)
        if isinstance(f, (int, float)): m.inputs[0].default_value = f
        else: s.l(f, m.inputs[0])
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
    def tint(s, c, inst=True):
        a = s.n('ShaderNodeVertexColor', layer_name='Tint'); c = s.mix(c, a.outputs[0], 1., 'MULTIPLY')
        if inst: o = s.n('ShaderNodeObjectInfo'); c = s.mix(c, o.outputs['Color'], 1., 'MULTIPLY')
        return c, a
    def out(s, col, nor, rough, strength=1., trans=0., tcol=None, alpha=None):
        p = s.n('ShaderNodeBsdfPrincipled'); s.l(col, p.inputs['Base Color']); p.inputs['Specular IOR Level'].default_value = .25
        if isinstance(rough, (int, float)): p.inputs['Roughness'].default_value = rough
        else: s.l(rough, p.inputs['Roughness'])
        if nor is not None: q = s.n('ShaderNodeNormalMap', uv_map='UVMap'); q.inputs['Strength'].default_value = strength; s.l(nor, q.inputs['Color']); s.l(q.outputs[0], p.inputs['Normal'])
        if alpha is not None: s.l(alpha, p.inputs['Alpha'])
        r = p.outputs[0]; o = s.n('ShaderNodeOutputMaterial')
        if trans: t = s.n('ShaderNodeBsdfTranslucent'); s.l(tcol or col, t.inputs[0]); m = s.n('ShaderNodeMixShader'); m.inputs[0].default_value = trans; s.l(r, m.inputs[1]); s.l(t.outputs[0], m.inputs[2]); r = m.outputs[0]
        s.l(r, o.inputs[0]); return s.m
def bark(name, tex, lin, scale=1., mossy=True):
    g = G(name, lin, .9); c, a = g.tint(g.tex(tex+'_D', scale)); n = g.tex(tex+'_N', scale, False)
    if mossy: c = g.mix(c, g.tex('T_Moss_D', 1.6), a.outputs[1]); n = g.mix(n, g.tex('T_Moss_N', 1.6, False), a.outputs[1])
    return g.out(c, n, .9)
def leaf(name, lin, tex='T_Leaf_Atlas_D', trans=.42, gain=(1.6, 1.5, .8), base=None):
    g = G(name, lin, .55); c, a = g.tint(g.tex(tex)); c = g.mix(c, base, 1., 'MULTIPLY') if base else c; return g.out(c, None, .55, 1, trans, g.mix(c, gain, 1., 'MULTIPLY'))
def ground():
    """Mask: R worn earth, G limestone chips, B leaf litter, A cover opacity. Tint RGB: meadow drift colour, A packed earth. UV in metres."""
    g = G('M_Rise_Ground', (.16, .13, .06), .92); a = g.n('ShaderNodeVertexColor', layer_name='Mask'); sp = g.n('ShaderNodeSeparateColor'); g.l(a.outputs[0], sp.inputs[0]); t = g.n('ShaderNodeVertexColor', layer_name='Tint')
    md = g.mix(g.tex('T_RiseMeadow_D', 1/3.6), g.tex('T_RiseMeadow_D', 1/12.7), .38); md = g.mix(md, t.outputs[0], 1., 'MULTIPLY'); md = g.mix(md, (3., 3., 3.), 1., 'MULTIPLY'); bw = g.n('ShaderNodeRGBToBW'); g.l(g.tex('T_RiseMeadow_D', 1/3.6), bw.inputs[0])
    er = g.mix(g.tex('T_RiseTrack_D', 1/3.2), g.tex('T_RiseTrack_D', 1/8.3), .34); er = g.mix(er, (1.18, 1.32, 1.60), 1., 'MULTIPLY'); er = g.mix(er, g.mix(er, (.56, .53, .50), 1., 'MULTIPLY'), t.outputs[1]); c = md; n = g.tex('T_RiseMeadow_N', 1/3.6, False)
    for ch, col, nn in ((2, g.tex('T_Litter_Oak_D', 1/1.8), g.tex('T_Litter_Oak_N', 1/1.8, False)), (0, er, g.tex('T_RiseTrack_N', 1/3.2, False)), (1, g.mix(g.tex('T_Gravel_D', 1/1.6), (1.55, 1.42, 1.15), 1., 'MULTIPLY'), g.tex('T_Gravel_N', 1/1.6, False))):
        f = g.math('ADD', sp.outputs[ch], g.math('MULTIPLY', g.math('SUBTRACT', .13, bw.outputs[0]), 1.7)); f = g.math('MULTIPLY', g.math('SUBTRACT', f, .30), 2.7, True)
        if ch == 1: f = g.math('MULTIPLY', f, .75)
        c = g.mix(c, col, f); n = g.mix(n, nn, f)
    al = g.math('ADD', a.outputs[1], g.math('MULTIPLY', g.math('SUBTRACT', bw.outputs[0], .13), 1.1)); al = g.math('MULTIPLY', g.math('SUBTRACT', al, .26), 2.1, True); al = g.math('MULTIPLY', al, g.math('MULTIPLY', a.outputs[1], 9., True), True); return g.out(c, n, .92, .5, alpha=al)
def make():
    return dict(ground=ground(), oakbark=bark('M_Rise_Bark_Oak', 'T_Bark_Oak', (.12, .085, .055)), cut=bark('M_Rise_Wood_Weathered', 'T_Bark_Hornbeam', (.30, .25, .18), 2., False), twig=bark('M_Rise_Twig', 'T_Bark_Hornbeam', (.2, .17, .13), 1., False), oakleaf=leaf('M_Rise_Leaf_Oak', (.06, .115, .02)), grass=leaf('M_Rise_Grass_Green', (.11, .15, .02), trans=.36, gain=(1.35, 1.5, .8), base=(1.15, 1.38, 2.9)), straw=leaf('M_Rise_Grass_Dry', (.50, .40, .19), 'T_Straw_D', .28, (1.1, 1.05, .9), (.80, .82, 1.25)),
        herb=leaf('M_Rise_Herb', (.06, .12, .03), trans=.34, gain=(1.3, 1.5, .7), base=(1.05, 1.32, 2.5)), scrub=leaf('M_Rise_Scrub', (.05, .07, .035), trans=.18), petal=leaf('M_Rise_Petal', (.8, .7, .5), 'T_Petal_D', .3), dry=leaf('M_Rise_Leaf_Dry', (.27, .17, .08), 'T_Leaf_Dry_D', .12), stone=bark('M_Rise_Limestone', 'T_Fieldstone', (.35, .31, .24), 1.3), farleaf=leaf('M_Rise_Far_Foliage', (.05, .075, .03), trans=.12), farbark=bark('M_Rise_Far_Bark', 'T_Bark_Oak', (.1, .08, .06), 1., False))
