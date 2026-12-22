"""Presentation light and CPU Cycles settings. Staging only, never exported."""
import bpy, math
def light(sc, elev=43, az=205, energy=5.2):
    """az: bearing the light comes from, degrees clockwise from +Y."""
    w = bpy.data.worlds.new('STAGING_Sky'); w.use_nodes = True; sc.world = w; t = w.node_tree; bg = next(n for n in t.nodes if n.type == 'BACKGROUND'); s = t.nodes.new('ShaderNodeTexSky'); s.sky_type = 'MULTIPLE_SCATTERING'; s.sun_disc = False; s.sun_elevation = math.radians(elev); s.sun_rotation = math.radians(az); t.links.new(s.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .13
    d = bpy.data.lights.new('STAGING_Sun', 'SUN'); d.energy = energy; d.color = (1, .90, .74); d.angle = math.radians(.6); o = bpy.data.objects.new('STAGING_Sun', d); o.rotation_euler = (math.radians(90 - elev), 0, math.radians(180 - az)); return_col = sc.collection; return_col.objects.link(o); return o
def settings(sc, w, h, spp, bounces=7):
    try: sc.render.engine = 'CYCLES'
    except TypeError:
        import addon_utils; addon_utils.enable('cycles', default_set=True); sc.render.engine = 'CYCLES'
    c = sc.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; c.denoising_prefilter = 'ACCURATE'; c.max_bounces = bounces; c.diffuse_bounces = 4; c.transmission_bounces = 5; c.glossy_bounces = 2; c.sample_clamp_indirect = 6; c.seed = 7; c.caustics_reflective = False; c.caustics_refractive = False
    r = sc.render; r.threads_mode = 'FIXED'; r.threads = 2; r.resolution_x = w; r.resolution_y = h; r.resolution_percentage = 100; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Base Contrast'; sc.view_settings.exposure = .35; r.use_persistent_data = False
def render(sc, path, w, h, spp, bounces=7): settings(sc, w, h, spp, bounces); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
