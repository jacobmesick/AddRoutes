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


def get_prefs():
    """Add-on preferences, whatever name/package the add-on was installed under
    (legacy add-on 'AddRoutes' or an extension like 'bl_ext.user_default.addroutes')."""
    return bpy.context.preferences.addons[__package__].preferences


from .midi_backend import new_midi_in, new_midi_out


# Creation of two MIDI ports
midiin = new_midi_in()
midiout = new_midi_out()

# last MIDI error message (shown in the UI when a MIDI port is red)
midi_error = ''

# for inhibiting saving
save_inh = False
midi_update_inh = False

# just to have a global namespace
last_osc_addr = None

# MIDI learn: None, or [i, j, started_at, route_type] of the route waiting for a MIDI message
midi_learn = None

# Target learn: None, or (route index, target number) waiting for a right-clicked property.
# Target number 1 is the route's main target, 2.. are its extra targets.
target_learn = None

# Colour tags for routes (match the tape on your controller strips)
COLOR_TAGS = [('NONE', 'No tag', 'No colour tag', 'BLANK1', 0)] + [
    ('COLORSET_%02d_VEC' % n, 'Tag %d' % n, 'Colour tag %d' % n, 'COLORSET_%02d_VEC' % n, n)
    for n in range(1, 21)]
blemote_midi_fb = []
osc_queue = []
blemote_fb = []

# OSC
osc_out_enable = False
osc_in_enable = False
osc_client = None

addroutes_in = {}
addroutes_osc_in = []
addroutes_blemote = {}

eval_ref = None
eval_prop = None

highest_rank = 0


def evalprop(toeval, withctx):
    for window in bpy.data.window_managers[0].windows:
        screen = window.screen

        for area in screen.areas:
            if area.type == withctx:
                with bpy.context.temp_override(window=window, screen=screen, area=area):
                    bpy.ops.addroutes.getctx(s=toeval)
                return

    # No window shows an area of the requested type (e.g. no 3D viewport open):
    # evaluate with the current context rather than silently doing nothing.
    bpy.ops.addroutes.getctx(s=toeval)


def get_item(i, j):
    if j == 0:
        return bpy.context.scene.MOM_Items[i]
    else:
        return get_prefs().AddR_System_Routes[i]


def debugcopy(self, context):
    prefs = get_prefs()
    text = bpy.data.texts.get("AddRoutes: Debug in/out")
    if text is None and prefs.debug_copy:
        text = bpy.data.texts.new('AddRoutes: Debug in/out')
    return


Cont_types = [
            ('key_on', 'Key On number', ''),
            ('key_off', 'Key Off number', ''),
            ('key_on', 'Note On velocity', 'f_opt'),
            ('key_off', 'Note Off velocity', 'f_opt'),
            ('AT_mono', 'Aftertouch mono', ''),
            ('AT_poly', 'Aftertouch poly', 'f_forced'),
            ('pitchbend', 'Pitchbend 14bit', ''),
            ('pgm', 'Program Change', ''),
            ('cc7', 'Continous Controller 7bit', 'f_forced'),
            ('rpn', 'RPN 7bit', 'f_forced'),
            ('rpn14', 'RPN 14bit', 'f_forced'),
            ('nrpn', 'NRPN 7bit', 'f_forced'),
            ('nrpn14', 'NRPN 14bit', 'f_forced'),
            ]