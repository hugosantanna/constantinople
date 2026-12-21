"""Session-only Blender controls for a generated Regia study."""
from datetime import datetime
import json
from pathlib import Path
import sys

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
from portrait_blender import start_take

CAMERAS = ('Front', 'Three quarter', 'Profile', 'Full body')
PT = {'Front': 'Frente', 'Three quarter': 'Três quartos', 'Profile': 'Perfil', 'Full body': 'Corpo inteiro',
      'Idle': 'Repouso', 'Run': 'Corrida', 'Walk': 'Caminhada', 'Talk': 'Conversa',
      'Expression study': 'Expressão', 'Jaw width': 'Largura da mandíbula',
      'Chin projection': 'Projeção do queixo', 'Cheekbones': 'Maçãs do rosto',
      'Nose bridge': 'Ponte do nariz', 'Nose width': 'Largura do nariz', 'Lip fullness': 'Volume dos lábios',
      'Mouth width': 'Largura da boca', 'Brow ridge': 'Arco das sobrancelhas',
      'Compare original': 'Ver original', 'Back to study': 'Voltar ao estudo', 'Face': 'Rosto',
      'Motion': 'Movimento', 'Reset face': 'Restaurar', 'Save preset': 'Salvar ajustes',
      'Study': 'Estudo', 'Original': 'Original', 'Play': 'Reproduzir', 'Pause': 'Pausar'}


def tr(label):
    return PT.get(label, label) if bpy.app.translations.locale.startswith('pt') else label


def save_preset(scene, target):
    keys = bpy.data.objects[scene['actor']].data.shape_keys.key_blocks
    controls = {k.name: k.value for k in list(keys)[1:]}
    data = dict(schema=1, actor=scene['actor'], look=scene['look'], controls=controls)
    with target.open('x', encoding='utf-8') as stream:
        json.dump(data, stream, indent=2, allow_nan=False)


class REGIA_OT_study(bpy.types.Operator):
    bl_idname = 'regia.study'
    bl_label = 'Regia'
    bl_options = {'UNDO'}
    command: bpy.props.StringProperty()

    def execute(self, context):
        scene = context.scene
        obj = bpy.data.objects[scene['actor']]
        cmd = self.command
        if cmd in CAMERAS:
            scene.camera = bpy.data.objects[cmd]
            for area in context.screen.areas if context.screen else []:
                if area.type == 'VIEW_3D':
                    area.spaces.active.region_3d.view_perspective = 'CAMERA'
        elif cmd in json.loads(scene['ranges']):
            start_take(scene, cmd)
        elif cmd == 'compare':
            source = bpy.data.objects['Original']
            obj.hide_render = obj.hide_viewport = source.hide_viewport
            source.hide_render = source.hide_viewport = not obj.hide_viewport
            active = source if obj.hide_viewport else obj
            context.view_layer.objects.active = active
            active.select_set(True)
        elif cmd == 'reset':
            for k in list(obj.data.shape_keys.key_blocks)[1:]:
                k.value = 0.
        elif cmd == 'save':
            target = Path(bpy.data.filepath).with_name(datetime.now().strftime('Face-%Y%m%d-%H%M%S-%f.json'))
            try:
                save_preset(scene, target)
            except (OSError, ValueError) as exc:
                self.report({'ERROR'}, str(exc))
                return {'CANCELLED'}
            self.report({'INFO'}, str(target))
        elif cmd in ('previous', 'next'):
            delta = 1 if cmd == 'next' else -1
            scene.frame_set(max(scene.frame_preview_start, min(scene.frame_current + delta, scene.frame_preview_end)))
        else:
            return {'CANCELLED'}
        return {'FINISHED'}


class REGIA_PT_study(bpy.types.Panel):
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Regia'
    bl_label = 'Regia  /  1150'

    @classmethod
    def poll(cls, context):
        return 'ranges' in context.scene and context.scene.get('actor', '') in bpy.data.objects

    def draw(self, context):
        scene = context.scene
        obj = bpy.data.objects[scene['actor']]
        layout = self.layout
        layout.label(text=obj.name + '   /   ' + tr('Original' if obj.hide_viewport else 'Study'), icon='USER')
        grid = layout.grid_flow(columns=2, align=True)
        for name in CAMERAS:
            grid.operator('regia.study', text=tr(name), depress=scene.camera == bpy.data.objects.get(name)).command = name
        if scene['look'] == 'fine':
            label = 'Back to study' if obj.hide_viewport else 'Compare original'
            layout.operator('regia.study', text=tr(label), icon='TIME', depress=obj.hide_viewport).command = 'compare'
        box = layout.box()
        box.label(text=tr('Face'))
        box.enabled = not obj.hide_viewport
        for key in list(obj.data.shape_keys.key_blocks)[1:]:
            box.prop(key, 'value', text=tr(key.name), slider=True)
        row = box.row(align=True)
        row.operator('regia.study', text=tr('Reset face')).command = 'reset'
        row.operator('regia.study', text=tr('Save preset')).command = 'save'
        layout.label(text=tr('Motion') + '   /   ' + str(scene.frame_current - scene.frame_preview_start))
        grid = layout.grid_flow(columns=2, align=True)
        for name, (first, last) in json.loads(scene['ranges']).items():
            grid.operator('regia.study', text=tr(name), depress=first <= scene.frame_current <= last).command = name
        row = layout.row(align=True)
        row.operator('regia.study', text='', icon='PREV_KEYFRAME').command = 'previous'
        running = context.screen.is_animation_playing
        row.operator('screen.animation_play', text=tr('Pause' if running else 'Play'), icon='PAUSE' if running else 'PLAY')
        row.operator('regia.study', text='', icon='NEXT_KEYFRAME').command = 'next'


def show_panel():
    for area in bpy.context.screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.show_region_ui = True
            for region in area.regions:
                if region.type == 'UI' and hasattr(region, 'active_panel_category'):
                    region.active_panel_category = 'Regia'
            area.tag_redraw()


if __name__ == '__main__':
    bpy.utils.register_class(REGIA_OT_study)
    bpy.utils.register_class(REGIA_PT_study)
    if not bpy.app.background:
        bpy.app.timers.register(show_panel, first_interval=.6)
