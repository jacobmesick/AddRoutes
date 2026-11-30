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
# ##### END GPL LICENSE BLOCK #####

"""Selects a MIDI I/O library (an RtMidi binding) for AddRoutes.

Why this exists: Blender 5.1 moved to Python 3.13, and 'python-rtmidi' has no
prebuilt Python 3.13 wheels on PyPI. So the order is:

  1. python-rtmidi  ('import rtmidi')      -> Python <= 3.12 (Blender <= 5.0)
  2. supriya-midi   ('import supriya_midi') -> has Python 3.13 wheels
  3. an inert stub, so the add-on still loads (and says what is missing)

Everything else in the add-on only uses MidiIn / MidiOut / open_midiinput /
open_midioutput from this module.
"""

BACKEND = None          # name of the backend actually in use
BACKEND_ERRORS = []     # why other backends could not be used (for the UI)


class _NullMidiPort:
    """Inert stand-in used when no MIDI backend is available or usable."""
    def is_port_open(self): return False
    def get_ports(self): return []
    def get_port_count(self): return 0
    def get_port_name(self, *a, **k): return ""
    def open_port(self, *a, **k): pass
    def open_virtual_port(self, *a, **k): pass
    def close_port(self): pass
    def delete(self): pass
    def send_message(self, *a, **k): pass
    def get_message(self): return None
    def set_callback(self, *a, **k): pass
    def cancel_callback(self): pass
    def ignore_types(self, *a, **k): pass


def _base_name(name):
    """Port name without the trailing index Windows appends ('MIDI Mix 8' -> 'MIDI Mix')."""
    import re
    return re.sub(r"\s+\d+$", "", str(name)).strip().lower()


def find_port(ports, port):
    """Index of a port from an int, an exact name, or a name whose trailing
    index changed (Windows renumbers ports as devices come and go)."""
    if isinstance(port, int):
        return port
    for i, name in enumerate(ports):
        if name == port:
            return i
    base = _base_name(port)
    for i, name in enumerate(ports):
        if _base_name(name) == base:
            return i
    for i, name in enumerate(ports):
        if str(port).lower() in name.lower():
            return i
    raise ValueError("MIDI port %r not found (available: %s)" % (port, ports))


def _find_port(midi, port):
    return find_port(midi.get_ports(), port)


def _open(cls, port, use_virtual, client_name, port_name):
    midi = cls(client_name=client_name) if client_name else cls()
    if use_virtual:
        name = port_name or client_name or "AddRoutes"
        midi.open_virtual_port(name)
        return midi, name
    idx = _find_port(midi, port)
    name = midi.get_port_name(idx)
    midi.open_port(idx, port_name) if port_name else midi.open_port(idx)
    return midi, name


# Blender's extension installer unpacks only the packages from a wheel, so the
# 'supriya_midi.libs' folder holding its C++ runtime (msvcp140-*.dll) never
# arrives. AddRoutes ships that DLL in ./win_dlls and tells Windows where it is.
_DLL_HANDLES = []


def _add_windows_dll_dirs():
    import os
    if os.name != "nt" or not hasattr(os, "add_dll_directory"):
        return
    here = os.path.dirname(os.path.abspath(__file__))
    candidates = [os.path.join(here, "win_dlls")]
    try:
        import importlib.util
        spec = importlib.util.find_spec("supriya_midi")
        if spec and spec.origin:
            candidates.append(os.path.join(os.path.dirname(os.path.dirname(spec.origin)), "supriya_midi.libs"))
    except Exception:
        pass
    for path in candidates:
        if os.path.isdir(path):
            try:
                _DLL_HANDLES.append(os.add_dll_directory(path))  # keep the handle alive
            except OSError:
                pass


_add_windows_dll_dirs()


try:
    import rtmidi as _rtmidi
    from rtmidi.midiutil import open_midiinput, open_midioutput
    MidiIn = _rtmidi.MidiIn
    MidiOut = _rtmidi.MidiOut
    BACKEND = "python-rtmidi"
except Exception as _e1:
    BACKEND_ERRORS.append("python-rtmidi: %s" % (_e1,))
    try:
        import supriya_midi as _supriya

        # supriya-midi exposes `is_port_open` as a property, while python-rtmidi (which
        # the rest of this add-on was written for) has it as a method: make it callable.
        class MidiIn(_supriya.MidiIn):
            def is_port_open(self):
                return bool(super().is_port_open)

        class MidiOut(_supriya.MidiOut):
            def is_port_open(self):
                return bool(super().is_port_open)

        def open_midiinput(port=None, api=None, use_virtual=False, interactive=False,
                           client_name=None, port_name=None):
            return _open(MidiIn, port, use_virtual, client_name, port_name)

        def open_midioutput(port=None, api=None, use_virtual=False, interactive=False,
                            client_name=None, port_name=None):
            return _open(MidiOut, port, use_virtual, client_name, port_name)

        BACKEND = "supriya-midi"
    except Exception as _e2:
        BACKEND_ERRORS.append("supriya-midi: %s" % (_e2,))
        MidiIn = MidiOut = _NullMidiPort

        def open_midiinput(*a, **k):
            raise RuntimeError("No MIDI backend installed (%s)" % "; ".join(BACKEND_ERRORS))

        open_midioutput = open_midiinput


def new_midi_in():
    try:
        return MidiIn()
    except Exception as e:
        print("AddRoutes: cannot create MIDI input (%s)" % e)
        return _NullMidiPort()


def new_midi_out():
    try:
        return MidiOut()
    except Exception as e:
        print("AddRoutes: cannot create MIDI output (%s)" % e)
        return _NullMidiPort()


print("AddRoutes: MIDI backend = %s%s" % (BACKEND, "" if BACKEND else "  (" + "; ".join(BACKEND_ERRORS) + ")"))
