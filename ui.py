# ##### BEGIN GPL LICENSE BLOCK #####
#
#  This program is free software; you can redistribute it and/or
#  modify it under the terms of the GNU General Public License
#  as published by the Free Software Foundation; either version 2
#  of the License, or (at your option) any later version.
#
#  This program is distributed in the hope that it will be useful,
#  but WITHOUT ANY WARRANTY; without even the implied warranty of
#  MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#  GNU General Public License for more details.
#
#  You should have received a copy of the GNU General Public License
#  along with this program; if not, write to the Free Software Foundation,
#  Inc., 51 Franklin Street, Fifth Floor, Boston, MA 02110-1301, USA.
#
#  Copyright (C) 2019 JPfeP
#
# ##### END GPL LICENSE BLOCK #####


import bpy
from bpy.utils import register_class, unregister_class
from bpy.types import Panel
from bpy.types import Menu
from bpy_extras.io_utils import ImportHelper

import json
import time

from . import g_vars
from .data import generate_dict


def draw_midi_status(layout, context):
    from . import midi_backend
    wm = context.window_manager
    col = layout.column(align=True)
    col.label(text="MIDI backend: " + (midi_backend.BACKEND or "NONE FOUND"), icon='INFO' if midi_backend.BACKEND else 'ERROR')
    if midi_backend.BACKEND is None:
        for e in midi_backend.BACKEND_ERRORS:
            col.label(text=e[:110])
    elif (wm.addroutes_midi_in_alert or wm.addroutes_midi_out_alert) and g_vars.midi_error:
        last = g_vars.midi_error.strip().splitlines()[-1]
        col.label(text=last[:110], icon='ERROR')
        col.label(text="(full details: Window > Toggle System Console)")


class VIEW3D_PT_AddRoutes_MIDI_Config(Panel):
    bl_category = "AddR Config"
    bl_idname = "VIEW3D_PT_addroutes_config_midi"
    bl_label = "MIDI Config"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        prefs = g_vars.get_prefs()
        layout = self.layout

        box = layout.box()
        box.prop(context.window_manager, 'addroutes_midi_settings')

        col = box.column(align=True)
        row1 = col.row()
        row2 = col.row()
        row1.alert = context.window_manager.addroutes_midi_in_alert
        row2.alert = context.window_manager.addroutes_midi_out_alert
        draw_midi_status(box, context)

        if context.window_manager.addroutes_midi_settings == 'Project':
            row1.prop(context.window_manager, "addroutes_midi_in_enum", text="Project In")
            row2.prop(context.window_manager, "addroutes_midi_out_enum", text="Project Out")
        else:
            row1.prop(context.window_manager, "addroutes_sys_midi_in_enum", text="System In")
            row2.prop(context.window_manager, "addroutes_sys_midi_out_enum", text="System Out")
            box.operator('wm.save_userpref')

        box.operator("addroutes.refresh_devices", text='Refresh Devices List')
        box.prop(bpy.context.window_manager, 'addroutes_midi_debug', text='Print MIDI messages in console (slow)')

        row = box.row()
        row.prop(context.scene, 'off_to_0', text='Convert notes off')

        box = layout.box()
        box.label(text="Synchronization:")

        row = box.row(align=True)
        row.prop(context.scene, 'sync')
        row.prop(context.scene, 'SPP')

        row = box.row(align=True)
        row.prop(context.scene, 'midi_clock_out')
        row.prop(context.scene, 'SPP_out')

        row = box.row()
        row.operator('addroutes.midiplay', text='Play', icon='PLAY')
        row.operator('addroutes.midicont', text='Pause', icon='PAUSE')
        #row.operator('addroutes.midistop', text='Stop', icon='MATPLANE')
        row = box.row()
        row.prop(context.scene, 'tempo')

        box = layout.box()
        box.label(text="Midifile settings:")
        row = box.row()
        row.prop(context.scene, 'midifile', text='')
        row.operator('addroutes.openmidifile', text='', icon='FILEBROWSER')
        row.operator('addroutes.midifile_parse', text='', icon='FILE_REFRESH')

        row = box.row(align=True)
        row.operator("addroutes.midifile", text='Convert midifile')
        row.prop(context.scene, 'mf_offset')
        box.prop(context.scene, 'mf_extraspoil', text='No Extrapolation')
        box.prop(context.scene, 'mf_render', text='Contribute while rendering')
        box.prop(context.scene, 'mf_play', text='Contribute while playing (Blender bug !)')

        box = layout.box()
        box.label(text="Postprocessing:")
        box.prop(context.scene, 'show_postprocess')
        #box.prop(context.scene, 'auto_postprocess')


class VIEW3D_PT_AddRoutes_OSC_Config(Panel):
    bl_category = "AddR Config"
    bl_idname = "VIEW3D_PT_addroutes_config_osc"
    bl_label = "OSC Config"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        prefs = g_vars.get_prefs()
        layout = self.layout
        box = layout.box()
        col = box.column()

        col.prop(context.window_manager, 'addroutes_osc_settings')
        row = col.row(align=True)
        row.alert = bpy.context.window_manager.addroutes_osc_in_alert and g_vars.osc_in_enable
        col2 = layout.column(align=True)
        row2 = col.row(align=True)
        row2.alert = bpy.context.window_manager.addroutes_osc_out_alert and g_vars.osc_out_enable

        if context.window_manager.addroutes_osc_settings == 'Project':
            row.prop(bpy.context.window_manager, 'addroutes_osc_udp_in', text="Listen on")
            row.prop(bpy.context.window_manager, 'addroutes_osc_port_in', text="Input port")
            row.prop(bpy.context.window_manager, 'addroutes_osc_in_enable', text="")

            row2.prop(bpy.context.window_manager, 'addroutes_osc_udp_out', text="Destination address")
            row2.prop(bpy.context.window_manager, 'addroutes_osc_port_out', text="Outport port")
            row2.prop(bpy.context.window_manager, 'addroutes_osc_out_enable', text="")
        else:

            row.prop(prefs, 'osc_udp_in', text="Listen on ")
            row.prop(prefs, 'osc_port_in', text="Input port")
            row.prop(prefs, 'osc_in_enable', text="")

            row2.prop(prefs, 'osc_udp_out', text="Destination address")
            row2.prop(prefs, 'osc_port_out', text="Outport port")
            row2.prop(prefs, 'osc_out_enable', text="")
            col2.operator('wm.save_userpref')

        #col3 = layout.column()
        row3 = col.row(align=True)
        row3.prop(bpy.context.window_manager, 'addroutes_osc_debug', text='Debug (!)')

        box = layout.box()
        col = box.column()
        #col.separator()
        col.label(text="File conversion:")
        row = col.row()
        row.prop(context.scene, 'addroutes_qlistfile', text='')
        row.operator('addroutes.qlistopen', text='', icon='FILEBROWSER')
        row = col.row()
        row.operator('addroutes.qlistconvert')
        row.prop(context.scene, 'addroutes_qf_offset')

        col.separator()
        row = col.row()
        row.prop(context.scene, 'addroutes_fcapfile', text='')
        row.operator('addroutes.fcapopen', text='', icon='FILEBROWSER')
        row = col.row()
        row.operator('addroutes.fcapconvert')
        row.prop(context.scene, 'addroutes_fcap_offset')


class VIEW3D_PT_AddRoutes_Blemote_Config(Panel):
    bl_category = "AddR Config"
    bl_idname = "VIEW3D_PT_addroutes_config_blemote"
    bl_label = "Blemote Config"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        prefs = g_vars.get_prefs()
        box = layout.box()
        box.label(text="Blemote Settings:")
        box.prop(prefs, "blemote_enable")
        box.prop(prefs, "blemote_autoconf")
        col = box.column(align=True)
        row = col.row(align=True)
        row.alert = bpy.context.window_manager.addroutes_blemote_alert and prefs.blemote_enable
        row.prop(prefs, "blemote_udp_in")
        row.prop(prefs, "blemote_port_in")

        row = col.row(align=True)
        row.prop(prefs, "blemote_udp_out")
        row.prop(prefs, "blemote_port_out")
        row.active = not (prefs.blemote_autoconf)
        box.operator('wm.save_userpref')

        box = layout.box()
        box.prop(bpy.context.window_manager, 'addroutes_blemote_debug')
        box.operator('addroutes.showblenderip')


class VIEW3D_PT_AddRoutes_Tools(Panel):
    bl_category = "Routes"
    bl_idname = "VIEW3D_PT_addroutes_tools"
    bl_label = "Tools"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        col = layout.column(align=True)

        row = col.row(align=True)
        row.prop(context.scene, 'MOM_catenum')
        row.operator('addroutes.addcat', icon='ADD', text='')
        row.operator('addroutes.removecat', icon='PANEL_CLOSE', text='')

        row = col.row(align=True)
        row.operator('addroutes.renamecat')
        row.operator('addroutes.copycat')

        row = col.row(align=True)
        row.operator('addroutes.catimport', icon='FILEBROWSER')
        row.operator('addroutes.catexport', icon='FILEBROWSER')

        layout.operator('addroutes.autoname_routes', icon='SORTALPHA')

        col = layout.column()
        col.label(text='Routes sorting:')
        row = col.row(align=True)
        row.prop(context.scene, 'MOM_sorting', expand=True)

        box = layout.box()
        box.label(text="Extra route parameters:")
        box.prop(context.scene, 'show_postprocess')
        box.prop(context.scene, 'show_categories')
        box.prop(context.scene, 'addroutes_show_name_setting')

        #box.prop(context.scene, 'show_routes_number')

        row = layout.row()
        n_events = str(context.window_manager.n_overflow)
        row.label(text='Overflow events: ' + n_events)


def _section_title(layout, text, icon='NONE'):
    """A small heading used to split a route into readable sections."""
    layout.separator()
    layout.label(text=text, icon=icon)


INDENT = 0.1  # numbered boxes are 10% narrower and pushed to the right


def _route_label(item, i, is_system):
    name = item.route_name or (('Route S%d' if is_system else 'Route #%d') % i)
    return "%s  (%s %s)" % (name, item.engine, item.mode)


def _draw_route_header(header, item, i, route_type):
    """Route title, drawn in a panel header (theme 'Panel Header' colour, bold text)."""
    is_system = route_type == 'SYSTEM'
    has_problem = item.alert is True and item.mode != 'Off'
    header.prop(item, 'color_tag', text='', icon_only=True, emboss=False)
    row = header.row(align=True)
    row.alert = has_problem
    row.label(text=_route_label(item, i, is_system), icon='ERROR' if has_problem else 'NONE')
    row = header.row(align=True)
    op = row.operator("addroutes.rename_route", icon='GREASEPENCIL', text='', emboss=False)
    op.n = i
    op.system = is_system
    if is_system:
        row.operator("addroutes.copysysprop", icon='DUPLICATE', text='', emboss=False).n = i
        row.operator("addroutes.remsysroute", icon='PANEL_CLOSE', text='', emboss=False).n = i
    else:
        row.operator("addroutes.copyprop", icon='DUPLICATE', text='', emboss=False).n = i
        row.operator("addroutes.removeprop", icon='PANEL_CLOSE', text='', emboss=False).n = i


def _section(layout, item, flag, number, title, icon):
    """Numbered collapsible sub-panel. Returns its body layout, or None while closed."""
    text = "%d. %s" % (number, title)
    if not hasattr(item, flag):
        layout.label(text=text, icon=icon)
        return layout
    header, body = layout.panel_prop(item, flag)
    header.label(text=text, icon=icon)
    return body


def _numbered_box(layout, number, title="", alert=False):
    """A box indented by INDENT, headed '#n  title', so #n in Targets matches #n in Values."""
    split = layout.split(factor=INDENT)
    split.column()
    sub = split.column().box()
    col = sub.column(align=True)
    col.alert = alert
    head = col.row(align=True)
    head.label(text="#%d  %s" % (number, title))
    return col, head


def _draw_route_direction(box, item):
    """Receive / Send / Both / Off, plus the Record toggle (most important setting: first)."""
    split = box.split(factor=0.8)
    row = split.row()
    row.prop(item, 'mode', expand=True)
    row.enabled = item.engine != 'Blemote'
    split.row().prop(item, 'record', text='Rec', icon='RADIOBUT_ON')


def _draw_route_target(context, box, item, i, route_type):
    """2. Targets: the main target is #1, extra targets are #2, #3 ..."""
    box = _section(box, item, 'show_sec_targets', 2, "Targets - what to control", 'OBJECT_DATA')
    if box is None:
        return
    col = box.column(align=True)

    # options that change how #1 is described come first
    if (item.engine == 'MIDI' or item.engine == 'OSC') and not item.is_str2eval:
        col.prop(item, 'is_multi')
        if item.is_multi:
            mcol = box.column(align=True)
            mcol.prop(item, 'number')
            mcol.prop(item, 'offset')
            mcol.prop(item, 'VAR_use')
    if route_type == 'NORMAL' and not item.is_multi:
        col.prop(item, 'is_str2eval', text='Use a Python expression instead')

    alert = item.alert is True and item.mode != 'Off'
    tcol, head = _numbered_box(box, 1, "main target", alert)
    if route_type == 'NORMAL':
        _learn_button(head, i, 1)
    if item.is_str2eval:
        tcol.prop(item, 'str2eval')
        tcol.prop(item, 'withctx')
        tcol.prop(item, 'is_array', text='Is Array (show Index/All)')
        tcol.prop(item, 'is_angle', text='Is Angle (allow conversion)')
    if route_type == 'NORMAL' and not item.is_str2eval:
        tcol.prop(item, 'id_type', text='Data type')
        if item.is_multi and (item.VAR_use == 'name'):
            tcol.prop(item, 'name_var')
        else:
            tcol.prop_search(item.id, item.id_type, bpy.data, item.id_type, text='Item')
        prow = tcol.row(align=True)
        prow.prop(item, 'data_path', text='Property path')
        if item.id_type == 'objects' and item.id.objects is not None and len(item.id.objects.modifiers):
            op = prow.operator('addroutes.pick_modifier', icon='MODIFIER', text='')
            op.n, op.number = i, 1

    if item.is_array:
        row_dp = tcol.row(align=True)
        if item.engine == 'MIDI' or item.engine == 'Blemote':
            if item.eval_mode in ('hsv_h', 'hsv_s', 'hsv_v'):
                row_dp.label(text="Whole colour (index not used)")
            else:
                row_dp.prop(item, 'array', text="Index")
                tcol.label(text="0 = X / R    1 = Y / G    2 = Z / B")
        elif item.engine == 'OSC':
            if item.use_array is False:
                row_dp.prop(item, 'array', text='Index')
            row_dp.prop(item, 'use_array', toggle=True)
    if item.is_angle:
        tcol.prop(item, 'rad2deg', toggle=True)

    if _has_extras_ui(item, route_type):
        for k, tg in enumerate(item.extra_targets):
            ecol, head = _numbered_box(box, k + 2, "", tg.alert)
            head.prop(tg, 'enabled', text='')
            head.prop(tg, 'id_type', text='', icon_only=True)
            head.prop_search(tg.id, tg.id_type, bpy.data, tg.id_type, text='')
            _learn_button(head, i, k + 2)
            op = head.operator('addroutes.extra_target_remove', icon='X', text='')
            op.n, op.k = i, k
            prow = ecol.row(align=True)
            prow.prop(tg, 'data_path', text='Path')
            if tg.id_type == 'objects' and tg.id.objects is not None and len(tg.id.objects.modifiers):
                op = prow.operator('addroutes.pick_modifier', icon='MODIFIER', text='')
                op.n, op.number = i, k + 2
            ecol.prop(tg, 'index')
            if tg.alert:
                ecol.label(text="Can't find this property", icon='ERROR')
        _learn_hint(box, i)
        split = box.split(factor=INDENT)
        split.column()
        split.column().operator('addroutes.extra_target_add', icon='ADD',
                                text='Add target #%d' % (len(item.extra_targets) + 2)).n = i


def _short_target(path, index):
    """'location', 0 -> 'location X'  (so a Values box says which property it feeds)."""
    if not path:
        return "(no path yet)"
    if index is not None and index >= 0:
        return "%s %s" % (path, "XYZW"[index] if index < 4 else "[%d]" % index)
    return path


def _learn_button(row, i, number):
    armed = g_vars.target_learn == (i, number)
    op = row.operator('addroutes.target_learn', icon='EYEDROPPER', text='', depress=armed)
    op.n, op.number = i, number


def _learn_hint(box, i):
    if g_vars.target_learn is not None and g_vars.target_learn[0] == i:
        row = box.row()
        row.alert = True
        row.label(text="Right-click any value > 'Use as target #%d'" % g_vars.target_learn[1], icon='EYEDROPPER')


def _has_extras_ui(item, route_type):
    return (route_type == 'NORMAL' and item.engine == 'MIDI'
            and item.mode in ('Receive', 'Both', 'Off') and hasattr(item, 'extra_targets'))


def _draw_route_values(box, item, route_type):
    """3. Values: what each numbered target receives, from Low (control at minimum) to High."""
    if item.engine != 'MIDI':
        return
    box = _section(box, item, 'show_sec_values', 3, "Values - what each target gets", 'DRIVER_TRANSFORM')
    if box is None:
        return
    col = box.column(align=True)
    col.label(text='Rescale (MIDI value -> Blender value):')
    col.row(align=True).prop(item, 'rescale_mode', expand=True)
    if item.rescale_mode not in ('Auto', 'Direct'):
        row = col.row(align=True)
        row.label(text='MIDI in')
        row.prop(item, 'rescale_outside_low')
        row.prop(item, 'rescale_outside_high')

    main = item.str2eval if item.is_str2eval else _short_target(item.data_path, item.array if item.is_array else -1)
    vcol, _head = _numbered_box(box, 1, main[:32])
    if item.rescale_mode == 'Direct':
        vcol.label(text="Raw MIDI value (Direct)")
    else:
        row = vcol.row(align=True)
        row.prop(item, 'rescale_blender_low')
        row.prop(item, 'rescale_blender_high')

    if _has_extras_ui(item, route_type):
        for k, tg in enumerate(item.extra_targets):
            ecol, head = _numbered_box(box, k + 2, _short_target(tg.data_path, tg.index), tg.alert)
            ecol.active = tg.enabled
            row = ecol.row(align=True)
            row.prop(tg, 'low')
            row.prop(tg, 'high')
        if len(item.extra_targets):
            split = box.split(factor=INDENT)
            split.column()
            split.column().prop(item, 'extra_ignore_zero')


def _draw_route_input(box, item, i, j, route_type):
    """1. Signal: engine and MIDI / OSC settings."""
    box = _section(box, item, 'show_sec_signal', 1, "Signal - where it comes from", 'PLUGIN')
    if box is None:
        return
    split = box.split(factor=0.8)
    split.row().prop(item, 'engine', text='Engine', expand=False)
    if item.engine != 'Blemote':
        split.row().prop(item, 'blem_switch', text='Blemote')

    if item.engine == 'MIDI':
        learning = g_vars.midi_learn is not None and g_vars.midi_learn[0] == i and g_vars.midi_learn[1] == j
        row = box.row()
        row.scale_y = 1.3
        row.operator("addroutes.midi_learn",
                     text="Listening... move a control (click to cancel)" if learning else "Learn from MIDI controller",
                     icon='REC' if learning else 'EYEDROPPER', depress=learning).r = (i, j, 0)

        col = box.column()
        col.prop(item, 'channel')
        col.prop(item, 'cont_type', text='Message type')

        # Some message types carry a controller / note number
        if item.f_show:
            col.prop(item, 'filter', text='Only a specific number')
        if item.filter:
            col.prop(item, 'controller', text='Controller / note number')


    elif item.engine == 'OSC':
        split = box.split(factor=0.8)
        split.row().prop(item, 'osc_address')
        split.row().operator("addroutes.osc_pick", text='Pick').r = (i, j, 0)

        split = box.split(factor=0.8)
        row = split.row(align=True)
        row.prop(item, 'osc_select_rank')
        row.prop(item, 'osc_select_n')
        row = split.row()
        row.alignment = 'CENTER'
        if route_type != "SYSTEM":
            row.label(text='(' + str(item.len) + ')' if (item.is_array and item.use_array) else '(1)')
        else:
            row.label(text='(?)' if item.use_array else '(1)')

    if item.blem_switch or item.engine == 'Blemote':
        box.label(text='Blemote slider:')
        row = box.row(align=True)
        row.prop(item, 'blem_min')
        row.prop(item, 'blem_max')
        row.prop(item, 'blem_step')


def _draw_route_advanced(context, box, item, i, j):
    """4. Processing: actualization, envelope and keyframe options."""
    box = _section(box, item, 'show_sec_processing', 4, "Processing & recording", 'MODIFIER')
    if box is None:
        return
    col = box.column(align=True)
    col.prop(item, 'eval_mode')
    if item.eval_mode == 'expr':
        col.prop(item, 'eval_expr')
    elif item.eval_mode in ('hsv_h', 'hsv_s', 'hsv_v'):
        col.label(text="Target a colour property (e.g. Path: color).", icon='INFO')
        col.label(text="One route sets the whole colour. Keep Blender range 0 to 1.")
        if not item.is_array:
            col.label(text="This property is not a colour: no effect.", icon='ERROR')

    if context.scene.show_postprocess:
        box.separator()
        row = box.row(align=True)
        row.label(text='Envelope:')
        row.prop(item, 'env_attack', text='Attack')
        row.prop(item, 'env_release', text='Release')
        row = box.row()
        row.prop(item, 'env_auto')
        row.operator("addroutes.midienv", text='Apply Envelope').r = (i, j, 0)

    if item.record:
        box.separator()
        box.label(text='Keyframe options (Rec is on):')
        # (kf_rgb / "XYZ to RGB" is not shown: Blender removed that keying option)
        row = box.row()
        row.prop(item, 'kf_needed', text='Needed')
        row.prop(item, 'kf_visual', text='Visual')
        row.prop(item, 'kf_replace', text='Replace')
        row = box.row()
        row.prop(item, 'kf_available', text='Available')
        row.prop(item, 'kf_cycle', text='Cycle aware')
        box.prop(item, 'kf_group', text='Group')


def show_routes(context, layout, item, i, route_type):
    """Draw one route: header > direction > 1 signal > 2 targets > 3 values > 4 processing."""
    j = 0 if route_type == 'NORMAL' else 1

    header, body = layout.panel_prop(item, "show_expanded")
    _draw_route_header(header, item, i, route_type)
    if body is None:
        return
    box = body

    col = box.column(align=True)
    if context.scene.show_categories and route_type != 'SYSTEM':
        col.prop(item, 'category')
    if context.scene.addroutes_show_name_setting:
        col.prop(item, 'route_name')

    _draw_route_direction(box, item)
    _draw_route_input(box, item, i, j, route_type)
    _draw_route_target(context, box, item, i, route_type)
    _draw_route_values(box, item, route_type)
    _draw_route_advanced(context, box, item, i, j)


class VIEW3D_PT_AddRoutes_Routes(Panel):
    bl_category = "Routes"
    bl_label = "Project Routes"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_idname = "VIEW3D_PT_Mom_routes"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        layout = self.layout
        col = layout.column(align=True)

        for i, item in enumerate(bpy.context.scene.MOM_Items):
            if (item.category == context.scene.MOM_catenum and context.scene.MOM_sorting == 'Category') or context.scene.MOM_sorting == 'None':
                show_routes(context, layout, item, i, 'NORMAL')

        if len(bpy.context.scene.MOM_Items) == 0:
            box = layout.box()
            box.label(text="No routes yet. Click 'Add route', then:", icon='INFO')
            box.label(text="1. Pick what to control (Target)")
            box.label(text="2. Set Mode = Receive, then the MIDI channel/type")
            box.label(text="Tip: 'Print MIDI messages in console' (AddR Config)")
            box.label(text="shows the channel/type/number of every knob you move.")

        layout.operator("addroutes.addprop", text='Add route', icon='ADD')


class VIEW3D_PT_AddR_Sys_Routes(Panel):
    bl_category = "Routes"
    bl_label = "System Routes"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_idname = "VIEW3D_PT_AddR_system_routes"
    bl_options = {'DEFAULT_CLOSED'}

    def draw(self, context):
        prefs = g_vars.get_prefs()
        layout = self.layout
        col = layout.column(align=True)

        for i, item in enumerate(prefs.AddR_System_Routes):
            show_routes(context, layout, item, i, 'SYSTEM')

        layout.operator("addroutes.addsysroute", text='Add system route')
        layout.operator('wm.save_userpref')


def route_target_name(item):
    """Short readable name for what a route controls, e.g. 'Triangle_2a lv.hue'."""
    try:
        if item.is_str2eval:
            text = item.str2eval.strip()
            for prefix in ("bpy.data.objects", "bpy.data."):
                if text.startswith(prefix):
                    text = text[len(prefix):]
                    break
            import re
            text = re.sub(r"""\[\s*["']([^"']+)["']\s*\]\.?""", r" \1 ", text)
            return " ".join(text.split())[:40]
        target = getattr(item.id, item.id_type)
        if target is None or not item.data_path:
            return ""
        name = "%s %s" % (target.name, item.data_path)
        if item.is_array and not item.use_array:
            axes = "XYZW"
            name += " " + (axes[item.array] if item.array < 4 else "[%d]" % item.array)
        return name
    except Exception:
        return ""


def _route_collection(context, system):
    return g_vars.get_prefs().AddR_System_Routes if system else context.scene.MOM_Items


class AddRoutes_RenameRoute(bpy.types.Operator):
    """Rename this route (leave empty to go back to 'Route #n')"""
    bl_idname = "addroutes.rename_route"
    bl_label = "Rename Route"
    bl_options = {'REGISTER', 'UNDO'}

    n: bpy.props.IntProperty()
    system: bpy.props.BoolProperty()
    new_name: bpy.props.StringProperty(name="Name")

    def invoke(self, context, event):
        coll = _route_collection(context, self.system)
        if self.n >= len(coll):
            return {'CANCELLED'}
        item = coll[self.n]
        self.new_name = item.route_name or route_target_name(item)
        return context.window_manager.invoke_props_dialog(self, width=320)

    def draw(self, context):
        layout = self.layout
        layout.prop(self, "new_name", text="")
        item = _route_collection(context, self.system)[self.n]
        hint = route_target_name(item)
        if hint:
            layout.label(text="Target: " + hint, icon='INFO')

    def execute(self, context):
        coll = _route_collection(context, self.system)
        if self.n >= len(coll):
            return {'CANCELLED'}
        coll[self.n].route_name = self.new_name.strip()
        for area in context.screen.areas if context.screen else []:
            area.tag_redraw()
        return {'FINISHED'}


class AddRoutes_AutoNameRoutes(bpy.types.Operator):
    """Name every unnamed route after the property it controls"""
    bl_idname = "addroutes.autoname_routes"
    bl_label = "Auto-name Routes"
    bl_options = {'REGISTER', 'UNDO'}

    overwrite: bpy.props.BoolProperty(name="Rename named routes too", default=False)

    def execute(self, context):
        count = 0
        for item in context.scene.MOM_Items:
            if item.route_name and not self.overwrite:
                continue
            name = route_target_name(item)
            if name:
                item.route_name = name
                count += 1
        self.report({'INFO'}, "Named %d routes" % count)
        return {'FINISHED'}


class AddRoutes_ExtraTargetAdd(bpy.types.Operator):
    """Add another property for this route's control to drive"""
    bl_idname = "addroutes.extra_target_add"
    bl_label = "Add Target"
    bl_options = {'REGISTER', 'UNDO'}

    n: bpy.props.IntProperty()

    def execute(self, context):
        item = context.scene.MOM_Items[self.n]
        tg = item.extra_targets.add()
        # start from the route's own item so usually only the path needs typing
        if not item.is_str2eval:
            tg.id_type = item.id_type
            try:
                setattr(tg.id, item.id_type, getattr(item.id, item.id_type))
            except Exception:
                pass
        tg.low = item.rescale_blender_low
        tg.high = item.rescale_blender_high
        return {'FINISHED'}


class AddRoutes_ExtraTargetRemove(bpy.types.Operator):
    """Remove this extra target"""
    bl_idname = "addroutes.extra_target_remove"
    bl_label = "Remove Target"
    bl_options = {'REGISTER', 'UNDO'}

    n: bpy.props.IntProperty()
    k: bpy.props.IntProperty()

    def execute(self, context):
        context.scene.MOM_Items[self.n].extra_targets.remove(self.k)
        return {'FINISHED'}


EXTRA_KEYS = ('enabled', 'id_type', 'data_path', 'index', 'low', 'high')


def extra_targets_to_list(item):
    out = []
    for tg in item.extra_targets:
        d = {k: getattr(tg, k) for k in EXTRA_KEYS}
        target = getattr(tg.id, tg.id_type, None)
        d['id'] = target.name if target is not None else ''
        out.append(d)
    return out


def extra_targets_from_list(item, data):
    item.extra_targets.clear()
    for d in data or []:
        tg = item.extra_targets.add()
        for k in EXTRA_KEYS:
            if k in d:
                try:
                    setattr(tg, k, d[k])
                except Exception:
                    pass
        coll = getattr(bpy.data, tg.id_type, None)
        if coll is not None and d.get('id') in coll:
            setattr(tg.id, tg.id_type, coll[d['id']])


def addaroute(collection):
    item = collection.add()
    g_vars.highest_rank += 1
    item.perma_rank = g_vars.highest_rank
    return item


class AddRoutes_AddProp(bpy.types.Operator):
    """Add a route"""
    bl_idname = "addroutes.addprop"
    bl_label = "AddRoutes Add Route"
    bl_options = {'UNDO'}

    def execute(self, context):
        my_item = addaroute(bpy.context.scene.MOM_Items)
        my_item.cont_type = 'key_on'
        return{'FINISHED'}


class AddR_AddSysRoutes(bpy.types.Operator):
    """Add a system route"""
    bl_idname = "addroutes.addsysroute"
    bl_label = "AddRoutes Add Route"
    bl_options = {'UNDO'}

    def execute(self, context):
        prefs = g_vars.get_prefs()
        my_item = addaroute(prefs.AddR_System_Routes)
        my_item.cont_type = 'key_on'
        return{'FINISHED'}


class AddRoutes_RemoveProp(bpy.types.Operator):
    """Remove route"""
    bl_idname = "addroutes.removeprop"
    bl_label = "AddRoutes Remove Route"
    bl_options = {'UNDO'}

    n: bpy.props.IntProperty()

    def execute(self, context):
        bpy.context.scene.MOM_Items.remove(self.n)
        generate_dict(self, context)
        return {'FINISHED'}


class AddRoutes_RemoveSysRoute(bpy.types.Operator):
    """Remove sys route"""
    bl_idname = "addroutes.remsysroute"
    bl_label = "AddRoutes Remove Sys Route"
    bl_options = {'UNDO'}

    n: bpy.props.IntProperty()
    
    def execute(self, context):
        prefs = g_vars.get_prefs()
        prefs.AddR_System_Routes.remove(self.n)
        generate_dict(self, context)
        return{'FINISHED'}


class AddRoutes_CopyProp(bpy.types.Operator):
    """Copy a route"""
    bl_idname = "addroutes.copyprop"
    bl_label = "Copy Route"
    bl_options = {'UNDO'}

    n: bpy.props.IntProperty()

    def execute(self, context):
        my_item = addaroute(context.scene.MOM_Items)
        src = context.scene.MOM_Items[self.n]
        for k, v in src.items():
            if k not in ('perma_rank', 'extra_targets'):
                try:
                    my_item[k] = v
                except:
                    pass
        extra_targets_from_list(my_item, extra_targets_to_list(src))
        generate_dict(self, context)
        return{'FINISHED'}


def highest_rank(scene):
    highest = 0
    for item in scene.MOM_categories:
        if item.rank > highest:
            highest = item.rank
    return highest + 1


def list_scenes(self, context):
    result = []
    for sce in bpy.data.scenes:
        result.append((sce.name, sce.name, ''))
    return result


class AddRoutes_CopySysProp(bpy.types.Operator):
    """Copy a route"""
    bl_idname = "addroutes.copysysprop"
    bl_label = "Copy System Route"
    bl_options = {'UNDO'}

    n: bpy.props.IntProperty()

    def execute(self, context):
        prefs = g_vars.get_prefs()
        my_item = addaroute(prefs.AddR_System_Routes)
        for k, v in prefs.AddR_System_Routes[self.n].items():
            if k != 'perma_rank':
                try:
                    my_item[k] = v
                except:
                    pass
        generate_dict(self, context)
        return{'FINISHED'}


class AddRoutes_CopyCategory(bpy.types.Operator):
    """Copy a whole category to another scene"""
    bl_idname = "addroutes.copycat"
    bl_label = "Copy to a scene"
    bl_property = "enumsce"
    #n: bpy.props.IntProperty()
    #targetsce : bpy.props.StringProperty()
    enumsce : bpy.props.EnumProperty(items=list_scenes)

    def invoke(self, context, event):
        wm = context.window_manager
        wm.invoke_search_popup(self)
        return {'FINISHED'}

    def execute(self, context):
        sce = bpy.data.scenes[self.enumsce]
        # first check is a similar category exist there
        if sce.MOM_categories.find(context.scene.MOM_catenum) == -1:
            new = sce.MOM_categories.add()
            new.name = context.scene.MOM_catenum
            new.rank = highest_rank(sce)

        for item in bpy.context.scene.MOM_Items:
            if item.category == context.scene.MOM_catenum:
                my_item = addaroute(sce.MOM_Items)
                for k, v in item.items():
                    try:
                        if k != 'category':
                            my_item[k] = v
                        else:
                            my_item[k] = sce.MOM_categories[context.scene.MOM_catenum].rank
                    except:
                        pass
        return{'FINISHED'}


class AddRoutes_CreateCategory(bpy.types.Operator):
    """Create a category"""
    bl_idname = "addroutes.addcat"
    bl_label = "Create a category"

    name: bpy.props.StringProperty(default='New Category')

    def invoke(self, context, event):
        wm = context.window_manager
        return wm.invoke_props_dialog(self)

    def execute(self, context):
        new = context.scene.MOM_categories.add()
        new.name = self.name
        new.rank = highest_rank(context.scene)

        return{'FINISHED'}


class AddRoutes_RenameCategory(bpy.types.Operator):
    """Rename a category"""
    bl_idname = "addroutes.renamecat"
    bl_label = "Rename"

    name: bpy.props.StringProperty(default='New Category')

    def invoke(self, context, event):
        if context.scene.MOM_catenum == 'Default':
            self.report({'INFO'}, "'Default' cannot be renamed !")
            return{'FINISHED'}
        wm = context.window_manager
        return wm.invoke_props_dialog(self)

    def execute(self, context):
        n = context.scene.MOM_categories.find(context.scene.MOM_catenum)
        target = context.scene.MOM_categories[n]
        target.name = self.name

        return{'FINISHED'}


class AddRoutes_RemoveCategory(bpy.types.Operator):
    """Remove a category"""
    bl_idname = "addroutes.removecat"
    bl_label = "Remove a category"

    def execute(self, context):
        for item in context.scene.MOM_Items:
            if item.category == context.scene.MOM_catenum:
                item.category = 'Default'

        rank = context.scene.MOM_categories.find(context.scene.MOM_catenum)
        context.scene.MOM_categories.remove(rank)
        context.scene.MOM_catenum = 'Default'

        return{'FINISHED'}


def keep_good_keys(dir_list):
    bad = ('__annotations__', '__dict__', '__doc__', '__module__', '__weakref__', 'bl_rna', 'rna_type',  'upd_max', 'upd_min',  'double', 'int', 'name')
    for bad_item in bad:
        try:
            dir_list.remove(bad_item)
        except:
            #print("Export, not found :", bad_item)
            pass
    return dir_list


def catexport(sce):
    catroutes = {}
    route = {}
    for i, item in enumerate(sce.MOM_Items):
        if item.category == sce.MOM_catenum:
            pair = {}
            k_list = keep_good_keys(dir(item))
            for k in k_list:
                if k == 'id':
                    pair[k] = getattr(item.id, item.id_type).name
                elif k == 'extra_targets':
                    pair[k] = extra_targets_to_list(item)
                elif k == 'perma_rank':
                    continue
                else:
                    try:
                        v = getattr(item, k)
                    except Exception:
                        continue
                    if callable(v):
                        continue  # Blender 5.x adds methods to dir(); they aren't settings
                    if hasattr(v, '__len__') and not isinstance(v, str):
                        try:
                            v = list(v)
                        except Exception:
                            continue
                    try:
                        json.dumps(v)
                    except (TypeError, ValueError):
                        continue
                    pair[k] = v
            route[i] = pair
    catroutes[sce.MOM_catenum] = route

    return json.dumps(catroutes)


class AddRoutes_Category_Export(bpy.types.Operator):
    """Export category to a file in JSON format"""
    bl_idname = "addroutes.catexport"
    bl_label = "Export"

    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filename: bpy.props.StringProperty()

    def execute(self, context):
        file = open(self.filepath, 'w')
        file.write(catexport(context.scene))
        return {'FINISHED'}

    def invoke(self, context, event):
        self.filename = context.scene.MOM_catenum+'.routes'
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


def catimport(scene, file):
    table = json.load(file)
    for catroutes in table.items():
        # check if the category need to be created
        cat = catroutes[0]
        routes = catroutes[1]
        if scene.MOM_categories.get(cat) is None:
            new = scene.MOM_categories.add()
            new.name = cat
            new.rank = highest_rank(scene)

        for route in routes.items():
            item = scene.MOM_Items.add()
            i = route[0]
            t = route[1]
            ID = ""
            for k, v in t.items():

                if k == "id":
                    ID = v

                elif k == "extra_targets":
                    extra_targets_from_list(item, v)

                elif k == "id_type":
                    setattr(item, k, v)
                    ref = getattr(bpy.data, item.id_type)
                    try:
                        setattr(item.id, item.id_type, ref[ID])
                    except:
                        pass

                else:
                    try:
                        setattr(item, k, v)
                    except Exception:
                        pass
            item.category = cat
        #updaterank()


class AddRoutes_Category_Import(bpy.types.Operator, ImportHelper):
    """Import category to a file in JSON format"""
    bl_idname = "addroutes.catimport"
    bl_label = "Import"

    filepath: bpy.props.StringProperty(subtype="FILE_PATH")
    filename: bpy.props.StringProperty()
    filter_glob: bpy.props.StringProperty(
        default="*.routes",
        options={'HIDDEN'})

    def execute(self, context):
        file = open(self.filepath, 'r')
        catimport(context.scene, file)
        return {'FINISHED'}

    def invoke(self, context, event):
        self.filename = ""
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


# This is for the contextual menu to create route from a property
class WM_OT_button_context_addroutes(bpy.types.Operator):
    """Create a route"""
    bl_idname = "wm.button_context_addroutes"
    bl_label = "Create a realtime route"

    # @classmethod
    # def poll(cls, context):
    #      print (context.active_operator)
    #      return context.active_object is not None

    def execute(self, context):
        value1 = getattr(context, "button_pointer", None)
        if value1 is not None:
            id = value1.id_data

        value2 = getattr(context, "button_prop", None)
        if value2 is not None:
            prop = value2.identifier
            my_item = addaroute(bpy.context.scene.MOM_Items)
            my_item.cont_type = 'key_on'

            # Shader node trees of materials / worlds / lights are embedded in their owner:
            # find the owner that really contains this node tree (instead of guessing
            # "the active object's material", which can be a different one)
            if isinstance(id, bpy.types.NodeTree) and id.is_embedded_data:
                owner_type, owner = None, None
                for coll, coll_name in ((bpy.data.materials, 'materials'),
                                        (bpy.data.worlds, 'worlds'),
                                        (bpy.data.lights, 'lights')):
                    for candidate in coll:
                        if getattr(candidate, 'node_tree', None) == id:
                            owner_type, owner = coll_name, candidate
                            break
                    if owner is not None:
                        break

                if owner is None:
                    self.report({'WARNING'}, "Could not find which material/world/light owns this node tree")
                else:
                    try:
                        data_path = 'node_tree.' + value1.path_from_id(prop)
                        eval(repr(owner) + '.' + data_path)     # raises if the path is invalid
                        my_item.id_type = owner_type
                        setattr(my_item.id, owner_type, owner)
                        my_item.data_path = data_path
                    except Exception as e:
                        self.report({'WARNING'}, "Could not create the route: %s" % e)

            else:
                try:
                    id_type = repr(id).split(".")[2].split('[')[0]
                    data_path = value1.path_from_id(prop)

                    my_item.id_type = id_type
                    setattr(my_item.id, id_type, id)
                    my_item.data_path = data_path
                except:
                    print (value1, value2, prop)
                    self.report({'INFO'}, "Error !")

        return {'FINISHED'}


# Dynamic enum items must stay referenced while Blender shows them
_PICK_CACHE = {'mods': [], 'settings': []}


def _picker_object(context, n, number):
    item = context.scene.MOM_Items[n]
    if number == 1:
        return item.id.objects if item.id_type == 'objects' else None
    tg = item.extra_targets[number - 2]
    return tg.id.objects if tg.id_type == 'objects' else None


def _modifier_settings(mod):
    """(data_path, index, label) for each value of a modifier a route can drive."""
    out = []
    base = 'modifiers["%s"]' % mod.name.replace('"', '\\"')
    if mod.type == 'NODES' and mod.node_group is not None:
        for sock in mod.node_group.interface.items_tree:
            if getattr(sock, 'item_type', '') != 'SOCKET' or sock.in_out != 'INPUT':
                continue
            if sock.socket_type in ('NodeSocketGeometry', 'NodeSocketObject', 'NodeSocketCollection',
                                    'NodeSocketMaterial', 'NodeSocketImage', 'NodeSocketString'):
                continue
            path = '%s.properties.inputs.%s.value' % (base, sock.identifier)
            if sock.socket_type in ('NodeSocketVector', 'NodeSocketColor', 'NodeSocketRotation'):
                for k, axis in enumerate('XYZW' if sock.socket_type != 'NodeSocketColor' else 'RGBA'):
                    if sock.socket_type != 'NodeSocketColor' and k == 3:
                        break
                    out.append((path, k, '%s %s' % (sock.name, axis)))
            else:
                out.append((path, -1, sock.name))
    for prop in mod.bl_rna.properties:
        if prop.is_readonly or prop.type not in ('FLOAT', 'INT', 'BOOLEAN'):
            continue
        if prop.identifier in ('rna_type', 'is_active', 'is_override_data', 'use_pin_to_last',
                               'show_expanded', 'show_on_cage', 'show_in_editmode'):
            continue
        path = '%s.%s' % (base, prop.identifier)
        if getattr(prop, 'is_array', False) and prop.array_length > 1:
            for k in range(prop.array_length):
                out.append((path, k, '%s [%d]' % (prop.name, k)))
        else:
            out.append((path, -1, prop.name))
    return out


def _pick_mod_items(self, context):
    ob = _picker_object(context, self.n, self.number)
    items = [(m.name, m.name, m.type.title(), 'MODIFIER', i) for i, m in enumerate(ob.modifiers)] if ob else []
    _PICK_CACHE['mods'] = items or [('NONE', 'No modifiers', '')]
    return _PICK_CACHE['mods']


def _pick_setting_items(self, context):
    ob = _picker_object(context, self.n, self.number)
    mod = ob.modifiers.get(self.modifier) if ob else None
    items = []
    if mod is not None:
        for i, (path, index, label) in enumerate(_modifier_settings(mod)):
            items.append(('%s|%d' % (path, index), label, path, 'NODETREE' if '.inputs.' in path else 'DOT', i))
    _PICK_CACHE['settings'] = items or [('NONE', 'Nothing to drive', '')]
    return _PICK_CACHE['settings']


class AddRoutes_PickModifier(bpy.types.Operator):
    """Choose a modifier setting (geometry nodes inputs included) and fill in the path"""
    bl_idname = "addroutes.pick_modifier"
    bl_label = "Modifier Setting"
    bl_options = {'REGISTER', 'UNDO'}

    n: bpy.props.IntProperty()
    number: bpy.props.IntProperty()
    modifier: bpy.props.EnumProperty(name="Modifier", items=_pick_mod_items)
    setting: bpy.props.EnumProperty(name="Setting", items=_pick_setting_items)

    def invoke(self, context, event):
        if _picker_object(context, self.n, self.number) is None:
            self.report({'WARNING'}, "Pick an Object in Item first")
            return {'CANCELLED'}
        return context.window_manager.invoke_props_dialog(self, width=360)

    def draw(self, context):
        col = self.layout.column()
        col.prop(self, "modifier")
        col.prop(self, "setting")

    def execute(self, context):
        if self.setting in ('', 'NONE'):
            return {'CANCELLED'}
        path, index = self.setting.rsplit('|', 1)
        index = int(index)
        item = context.scene.MOM_Items[self.n]
        if self.number == 1:
            item.data_path = path
            if index >= 0:
                item.array = index
        else:
            tg = item.extra_targets[self.number - 2]
            tg.data_path = path
            tg.index = index
            tg.alert = False
        generate_dict(self, context)
        return {'FINISHED'}


class AddRoutes_TargetLearn(bpy.types.Operator):
    """Pick this target by right-clicking any value in Blender (click again to cancel)"""
    bl_idname = "addroutes.target_learn"
    bl_label = "Learn Target"

    n: bpy.props.IntProperty()
    number: bpy.props.IntProperty()

    def execute(self, context):
        if g_vars.target_learn == (self.n, self.number):
            g_vars.target_learn = None
        else:
            g_vars.target_learn = (self.n, self.number)
            self.report({'INFO'}, "Right-click any value and choose 'Use as target #%d'" % self.number)
        for area in context.screen.areas if context.screen else []:
            area.tag_redraw()
        return {'FINISHED'}


def _button_target(context):
    """(id_type, id, data_path, index or -1) of the right-clicked button, or None."""
    pointer = getattr(context, "button_pointer", None)
    prop = getattr(context, "button_prop", None)
    if pointer is None or prop is None:
        return None
    owner = pointer.id_data
    data_path = pointer.path_from_id(prop.identifier)
    id_type = None
    if isinstance(owner, bpy.types.NodeTree) and owner.is_embedded_data:
        for coll, coll_name in ((bpy.data.materials, 'materials'), (bpy.data.worlds, 'worlds'),
                                (bpy.data.lights, 'lights')):
            for candidate in coll:
                if getattr(candidate, 'node_tree', None) == owner:
                    owner, id_type, data_path = candidate, coll_name, 'node_tree.' + data_path
                    break
            if id_type:
                break
    if id_type is None:
        id_type = repr(owner).split(".")[2].split('[')[0]
    index = -1
    if getattr(prop, 'is_array', False):
        index = 0
        # Copy Full Data Path includes the hovered component, e.g. ...location[1]
        wm = context.window_manager
        old = wm.clipboard
        try:
            bpy.ops.ui.copy_data_path_button(full_path=True)
            import re
            m = re.search(r"\[(\d+)\]$", wm.clipboard.strip())
            if m:
                index = int(m.group(1))
        except Exception:
            pass
        finally:
            wm.clipboard = old
    return id_type, owner, data_path, index


class WM_OT_addroutes_use_as_target(bpy.types.Operator):
    """Use this property as the route target waiting to be learned"""
    bl_idname = "wm.addroutes_use_as_target"
    bl_label = "Use as route target"
    bl_options = {'UNDO'}

    def execute(self, context):
        state = g_vars.target_learn
        if state is None:
            return {'CANCELLED'}
        found = _button_target(context)
        if found is None:
            self.report({'WARNING'}, "Right-click directly on a value")
            return {'CANCELLED'}
        id_type, owner, data_path, index = found
        n, number = state
        items = context.scene.MOM_Items
        if n >= len(items):
            g_vars.target_learn = None
            return {'CANCELLED'}
        item = items[n]
        try:
            if number == 1:
                item.is_str2eval = False
                item.id_type = id_type
                setattr(item.id, id_type, owner)
                item.data_path = data_path
                if index >= 0:
                    item.array = index
            else:
                tg = item.extra_targets[number - 2]
                tg.id_type = id_type
                setattr(tg.id, id_type, owner)
                tg.data_path = data_path
                tg.index = index
                tg.alert = False
        except Exception as e:
            self.report({'WARNING'}, "Could not use this property: %s" % e)
            return {'CANCELLED'}
        g_vars.target_learn = None
        generate_dict(self, context)
        self.report({'INFO'}, "Target #%d: %s %s" % (number, owner.name, data_path))
        return {'FINISHED'}


# This class has to be exactly named like that to insert an entry in the right click menu
class WM_MT_button_context(Menu):
    bl_label = "Unused"

    def draw(self, context):
        pass


class AddRoutes_MidiLearn(bpy.types.Operator):
    """Click, then move a knob / fader or press a pad on your controller: this route
    takes that control's MIDI channel, message type and number"""
    bl_idname = "addroutes.midi_learn"
    bl_label = "MIDI Learn"

    r: bpy.props.IntVectorProperty()

    def execute(self, context):
        target = g_vars.midi_learn
        if target is not None and target[0] == self.r[0] and target[1] == self.r[1]:
            from . import midi
            midi.cancel_midi_learn()        # clicking again cancels
            return {'CANCELLED'}
        if not g_vars.midiin.is_port_open():
            self.report({'WARNING'}, "No MIDI input is open: choose a device in AddR Config")
            return {'CANCELLED'}
        g_vars.midi_learn = [self.r[0], self.r[1], time.time()]
        return {'FINISHED'}


class AddRoutes_OscPick(bpy.types.Operator):
    """Pick last event OSC address"""
    bl_idname = "addroutes.osc_pick"
    bl_label = "AddRoutes OSC event pick address"
    bl_options = {'UNDO'}

    r: bpy.props.IntVectorProperty()

    def execute(self, context):
        item = g_vars.get_item(self.r[0], self.r[1])
        if g_vars.last_osc_addr is not None:
            item.osc_address = g_vars.last_osc_addr

        return {'FINISHED'}


class AddRoutes_DebugInfo(bpy.types.Operator):
    """Copy debug messages in Info window"""
    bl_idname = "addroutes.debuginfo"
    bl_label = "Copy Debug in Info window"

    msg: bpy.props.StringProperty()

    def execute(self, context):
        g_vars.debugcopy(self, context)
        prefs = g_vars.get_prefs()

        if prefs.debug_timestamp:
            msg = time.strftime("%H:%M:%S", time.localtime()) + ': ' + self.msg
        else:
            msg = self.msg
        if prefs.debug_copy:
            text = bpy.data.texts.get("AddRoutes: Debug in/out")
            if text is not None:
                text.cursor_set(line=0)
                text.write(msg+'\n\n')
        print(msg+'\n\n')

        return {'FINISHED'}


def menu_func(self, context):
    layout = self.layout
    layout.separator()
    state = g_vars.target_learn
    if state is not None:
        items = context.scene.MOM_Items
        name = items[state[0]].route_name if state[0] < len(items) else ""
        layout.operator(WM_OT_addroutes_use_as_target.bl_idname,
                        text="Use as target #%d of '%s'" % (state[1], name or "Route #%d" % state[0]),
                        icon='EYEDROPPER')
    layout.operator(WM_OT_button_context_addroutes.bl_idname)


cls = ( AddRoutes_AddProp,
        AddRoutes_RenameRoute,
        AddRoutes_ExtraTargetAdd,
        AddRoutes_TargetLearn,
        AddRoutes_PickModifier,
        WM_OT_addroutes_use_as_target,
        AddRoutes_ExtraTargetRemove,
        AddRoutes_AutoNameRoutes,
        AddRoutes_RemoveProp,
        AddRoutes_RemoveSysRoute,
        AddRoutes_CopyProp,
        AddRoutes_CopySysProp,
        AddRoutes_CreateCategory,
        AddRoutes_CopyCategory,
        AddRoutes_RemoveCategory,
        AddRoutes_RenameCategory,
        AddRoutes_Category_Export,
        AddRoutes_Category_Import,
        AddRoutes_OscPick,
        AddRoutes_MidiLearn,
        AddRoutes_DebugInfo,
        VIEW3D_PT_AddRoutes_MIDI_Config,
        VIEW3D_PT_AddRoutes_OSC_Config,
        VIEW3D_PT_AddRoutes_Blemote_Config,
        VIEW3D_PT_AddRoutes_Tools,
        VIEW3D_PT_AddRoutes_Routes,
        VIEW3D_PT_AddR_Sys_Routes,
        WM_OT_button_context_addroutes,
        WM_MT_button_context,
        AddR_AddSysRoutes,
    )


def register():
    for c in cls:
        register_class(c)
    bpy.types.WM_MT_button_context.append(menu_func)


def unregister():
    bpy.types.WM_MT_button_context.remove(menu_func)  # order was important
    for c in cls:
        unregister_class(c)


if __name__ == "__main__":
    register()

