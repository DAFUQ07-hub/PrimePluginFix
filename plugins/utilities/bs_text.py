# ba_meta require api 9

"""
BS Text v1.0 - Add custom text overlays on your screen.

  Btxt()  ->  open editor  (type in dev console, no exec)
  Save()  ->  save texts   (type in dev console, no exec)
"""

from __future__ import annotations
from colorsys import hsv_to_rgb
import os
import ast

import babase
import bauiv1 as bui
import bascenev1 as bs

from babase import Plugin
from _babase import set_dev_console_input_text as dset
from bauiv1 import (
    containerwidget as cw,
    scrollwidget    as sw,
    buttonwidget    as bw,
    imagewidget     as iw,
    checkboxwidget  as cbw,
    columnwidget    as colw,
    spinnerwidget   as spw,
    textwidget      as tw,
    gettexture      as gt,
    getsound        as gs,
)
from bascenev1 import broadcastmessage as broad

def _ok(m):  broad(m, color=(0, 1, 0)); gs('dingSmall').play()
def _err(m): broad(m, color=(1, 0, 0)); gs('error').play()

_SAVE_FILE = os.path.join(
    babase.env()['python_directory_user'],
    'bs_text_save.py'
)


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  Save / Load
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def _write_save(entries: list) -> None:
    lines = ['Saved = {\n']
    for i, e in enumerate(entries):
        key = f'text{i + 1}'
        lines.append(f'    "{key}": {{\n')
        lines.append(f"        'text':     {repr(e.label)},\n")
        lines.append(f"        'color':    \"{e.color[0]}, {e.color[1]}, {e.color[2]}\",\n")
        lines.append(f"        'rainbow':  \"{'on' if e.rainbow else 'off'}\",\n")
        lines.append(f"        'position': \"{int(e.pos_x)}, {int(e.pos_y)}\",\n")
        lines.append(f"        'scale':    \"{e.scale}\",\n")
        lines.append(f'    }},\n')
    lines.append('}\n')
    with open(_SAVE_FILE, 'w', encoding='utf-8') as f:
        f.writelines(lines)


def _read_save() -> list:
    if not os.path.exists(_SAVE_FILE):
        return []
    try:
        with open(_SAVE_FILE, 'r', encoding='utf-8') as f:
            src = f.read()
        ns: dict = {}
        exec(compile(ast.parse(src, mode='exec'), _SAVE_FILE, 'exec'),
             {'__builtins__': {}}, ns)
        saved: dict = ns.get('Saved', {})
        entries = []
        for _key, d in saved.items():
            try:
                color = [float(v) for v in d['color'].split(',')]
            except Exception:
                color = [1.0, 1.0, 1.0]
            try:
                px, py = [float(v) for v in d['position'].split(',')]
            except Exception:
                px, py = 0.0, 200.0
            entries.append(TextEntry(
                label   = d.get('text',    'Text'),
                color   = color,
                rainbow = d.get('rainbow', 'off').strip().lower() == 'on',
                pos_x   = px,
                pos_y   = py,
                scale   = float(d.get('scale', '1.0')),
            ))
        return entries
    except Exception as ex:
        import logging
        logging.warning('BS Text: failed to read save: %s', ex)
        return []


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  Data
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

class TextEntry:
    def __init__(
        self,
        label:   str   = 'Text',
        color:   list  = None,
        rainbow: bool  = False,
        pos_x:   float = 0.0,
        pos_y:   float = 200.0,
        scale:   float = 1.0,
    ):
        self.label   = label
        self.color   = color if color is not None else [1.0, 1.0, 1.0]
        self.rainbow = rainbow
        self.pos_x   = float(pos_x)
        self.pos_y   = float(pos_y)
        self.scale   = float(scale)
        self.node    = None
        self._hue    = 0.0


# ══════════════════════════════════════════════════════
#  Color Picker
# ══════════════════════════════════════════════════════

class ColorPickerWindow:
    _GRID = [
        [(0.56,0,0),(0.67,0,0),(0.78,0,0),(0.89,0,0),(1.0,0,0)],
        [(0.56,0.37,0),(0.67,0.44,0),(0.78,0.52,0),(0.89,0.59,0),(1.0,0.67,0)],
        [(0.37,0.56,0),(0.44,0.67,0),(0.52,0.78,0),(0.59,0.89,0),(0.67,1.0,0)],
        [(0,0.56,0),(0,0.67,0),(0,0.78,0),(0,0.89,0),(0,1.0,0)],
        [(0,0.56,0.37),(0,0.67,0.44),(0,0.78,0.52),(0,0.89,0.59),(0,1.0,0.67)],
        [(0,0.37,0.56),(0,0.44,0.67),(0,0.52,0.78),(0,0.59,0.89),(0,0.67,1.0)],
        [(0,0,0.56),(0,0,0.67),(0,0,0.78),(0,0,0.89),(0,0,1.0)],
        [(0.37,0,0.56),(0.44,0,0.67),(0.52,0,0.78),(0.59,0,0.89),(0.67,0,1.0)],
        [(0.56,0,0.37),(0.67,0,0.44),(0.78,0,0.52),(0.89,0,0.59),(1.0,0,0.67)],
        [(0.1,0.1,0.1),(0.47,0.47,0.47),(0.67,0.67,0.67),(0.78,0.78,0.78),(1,1,1)],
    ]

    def __init__(self, callback):
        self._callback = callback
        self._root = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(0,0), stack_offset=(-30,0),
            transition='in_scale', on_cancel_call=self._close,
        )
        iw(texture=gt('white'), opacity=1,
           position=(-540,-210), size=(1080,501),
           parent=self._root, color=(0.2,0.2,0.2))
        iw(texture=gt('white'), opacity=1,
           position=(-320,-308), size=(700,100),
           parent=self._root, color=(0.2,0.2,0.2))
        iw(texture=gt('white'), opacity=0.6,
           position=(-539,220), size=(1080,70),
           parent=self._root, color=(0.15,0.15,0.15))
        tw(parent=self._root, position=(-45.7,240.1), size=(100,30),
           text='COLORS', big=True, color=(1,1,1.2), scale=1.35)

        for col_i, col_colors in enumerate(self._GRID):
            x = -537 + col_i * 108
            for row_i, color in enumerate(col_colors):
                y = -208 + row_i * 86
                bw(label='', parent=self._root,
                   size=(100,80), button_type='square',
                   color=color, position=(x,y), texture=gt('white'),
                   on_activate_call=lambda c=color: self._pick(c))

        self._preview = bw(label='', parent=self._root,
            size=(70,72), button_type='square',
            color=(0,0,0), position=(129,-288),
            texture=gt('white'), enable_sound=False)

        tw(parent=self._root, position=(-277.2,-272.1), size=(100,30),
           text='TYPE A VALUE:', scale=1.3, big=True)
        self._field = tw(parent=self._root, editable=True,
            position=(-50,-270), size=(130,30),
            text='(0,0,0)', scale=1.35,
            description='(R,G,B)  e.g. (1,1,1) = white')
        bw(label='OK', parent=self._root,
           size=(70,60), button_type='square',
           color=(0,0.4,0.6), position=(210,-292),
           texture=gt('white'), on_activate_call=self._apply_typed)
        bui.containerwidget(edit=self._root, on_cancel_call=self._close)

    def _pick(self, color):
        self._callback(color)
        bw(edit=self._preview, color=color)
        gs('click01').play()

    def _apply_typed(self):
        raw = tw(query=self._field)
        try:
            vals = eval(raw)  # noqa: S307
            if len(vals) == 3:
                color = tuple(float(v) for v in vals)
                self._callback(color)
                bw(edit=self._preview, color=color)
                gs('ding').play()
        except Exception:
            gs('error').play()
            bui.screenmessage('Use (R,G,B) like (1,0,0)', color=(1,0,0))

    def _close(self):
        bui.containerwidget(edit=self._root, transition='out_scale')


# ══════════════════════════════════════════════════════
#  Main UI
# ══════════════════════════════════════════════════════

class BsTextUI:
    INS: 'BsTextUI | None' = None

    def __init__(self, mod: 'BsTextMod'):
        BsTextUI.INS   = self
        self._mod      = mod
        self._selected: int | None = None
        self._scroll   = None
        self._list_col = None
        self._saved        = True   # becomes False on any change
        self._confirm      = None   # confirm dialog ref
        self._editor_panel = None   # sub-container for editor (hidden until entry selected)

        self._root = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(0,0), stack_offset=(60,0),
            transition='in_scale', on_cancel_call=self._try_close,
        )
        self._build_panels()
        self._build_list_panel()
        self._build_editor_panel()

        if self._mod.entries:
            self._select(0, skip_apply=True)
        else:
            self._rebuild_scroll()

    # ── Layout ───────────────────────────────────────

    def _build_panels(self):
        # Left panel background
        iw(texture=gt('white'), opacity=1,
           position=(-700,-370), size=(300,800),
           parent=self._root, color=(0.15,0.15,0.2))
        # Right panel background
        iw(texture=gt('white'), opacity=1,
           position=(-370,-370), size=(200,800),
           parent=self._root, color=(0.15,0.15,0.2))
        # Title bar background
        iw(texture=gt('white'), opacity=0.6,
           position=(-740,280), size=(340,80),
           parent=self._root, color=(0,0.15,0.3))
        # Title bar bottom line
        iw(texture=gt('white'), opacity=0.6,
           position=(-740,280), size=(340,3.5),
           parent=self._root, color=(0,0.3,0.5))
        # Title text
        tw(parent=self._root, position=(-570,310), size=(100,30),
           text='BS TEXT', big=True, color=(0,0.5,0.7), scale=1.5, shadow=0)
        # Back button (red, top-left)
        bw(label='', parent=self._root,
           size=(60,60), button_type='square',
           color=(0.25,0.1,0.1), textcolor=(0.8,0.4,0.4),
           position=(-693,293), texture=gt('white'),
           on_activate_call=self._try_close)
        # Editor section dividers
        for y in (280, 180, 10):
            iw(texture=gt('white'), opacity=0.6,
               position=(-358,y), size=(175,3.5),
               parent=self._root, color=(0,0.2,0.4))
        # Divider below scale field
        iw(texture=gt('white'), opacity=0.6,
           position=(-363,-31), size=(180,3.5),
           parent=self._root, color=(0,0.2,0.4))

    def _build_list_panel(self):
        # Scroll list
        self._scroll = sw(parent=self._root,
           position=(-687,-276), size=(265,540), border_opacity=0.3)
        self._list_col = colw(parent=self._scroll, border=2, margin=0)
        # + button
        bw(label='+', parent=self._root,
           size=(220,30), button_type='square',
           textcolor=(0.8,0.8,0), color=(0.7,0.7,0),
           position=(-664,-312), texture=gt('white'),
           on_activate_call=self._add_text)
        # Save button (bottom of left panel)
        bw(label='Save', parent=self._root,
           size=(260,35), button_type='square',
           textcolor=(0,0.6,0), color=(0,0.2,0),
           position=(-685,-356), texture=gt('white'),
           on_activate_call=self._save_and_notify)

    def _build_editor_panel(self):
        # Wrap everything in a sub-container so we can show/hide it as one unit.
        # Starts hidden (opacity=0); shown only when an entry is selected.
        self._editor_panel = bui.containerwidget(
            parent=self._root,
            size=(0, 0),
            position=(0, 0),
            scale=0.001,        # hidden by default; shown on select
            background=False,
        )
        p = self._editor_panel   # shorthand

        # ─ Label ─
        tw(parent=p, position=(-345.3,321.8), size=(100,30), text='Label')
        self._label_field = tw(
            parent=p, editable=True,
            position=(-361.3,291.8), size=(180,30),
            text='', description='Text content')

        # ─ Color ─
        tw(parent=p, position=(-365.3,241.8), size=(100,30), text='Color')
        self._color_btn = bw(
            label='', parent=p,
            size=(40,30), button_type='square', color=(1,1,1),
            position=(-360,200), texture=gt('white'), enable_sound=False)
        iw(texture=gt('white'), opacity=0.6,
           position=(-310,194), size=(5,40), parent=p)
        iw(texture=gt('white'), opacity=0.6,
           position=(-305,239), size=(5,40), parent=p)
        self._rainbow_chk = cbw(
            parent=p, position=(-298.1,242), size=(100,30),
            text='Rainbow', scale=0.875,
            textcolor=(0,0.6,0.8), color=(0,0.3,0.5),
            on_value_change_call=self._on_rainbow_change)
        bw(label='Pick', parent=p,
           size=(120,30), button_type='square',
           textcolor=(0,0.6,0.8), color=(0.0,0.15,0.22),
           position=(-298,200), texture=gt('white'),
           on_activate_call=self._open_color_picker)

        # ─ Pos ─
        tw(parent=p, position=(-364.3,141.8), size=(50,30), text='Pos')
        self._pos_x_field = tw(
            parent=p, editable=True,
            position=(-314.3,141.8), size=(50,30),
            text='0', description='X (left/right)')
        self._pos_y_field = tw(
            parent=p, editable=True,
            position=(-254.3,141.8), size=(70,30),
            text='200', description='Y (down/up)')

        # Arrow buttons
        for lbl, pos, (dx, dy) in [
            ('', (-360, 80),  ( 0,  10)),
            ('', (-264, 80),  (10,   0)),
            ('', (-360, 20),  ( 0, -10)),
            ('', (-264, 20),  (-10,  0)),
        ]:
            bw(label=lbl, parent=p,
               size=(80,50), button_type='square',
               color=(0.0,0.3,0.5), textcolor=(0,0.6,0.8),
               position=pos, texture=gt('white'),
               on_activate_call=lambda _dx=dx, _dy=dy: self._move(_dx, _dy))

        # ─ Scale ─
        tw(parent=p, position=(-364.3,-18.2), size=(50,30), text='Scale')
        self._scale_field = tw(
            parent=p, editable=True,
            position=(-294.3,-22.2), size=(100,30),
            text='1', description='Scale (size)')

        # ─ Copy button ─
        bw(label='Copy', parent=p,
           size=(180,40), button_type='square',
           textcolor=(0,0.6,0.8), color=(0.0,0.15,0.22),
           position=(-359,-77), texture=gt('white'),
           on_activate_call=self._copy_text)

        # ─ Delete button ─
        bw(label='Delete', parent=p,
           size=(180,40), button_type='square',
           textcolor=(0.5,0.2,0.2), color=(0.25,0.1,0.1),
           position=(-359,-127), texture=gt('white'),
           on_activate_call=self._delete_text)

        # ─ Apply button ─
        bw(label='Apply', parent=p,
           size=(180,40), button_type='square',
           textcolor=(0,0.6,0), color=(0.0,0.15,0),
           position=(-359,-357), texture=gt('white'),
           on_activate_call=self._apply_changes)

        # ─ More Soon ─
        tw(parent=p, position=(-334.7,-168.5), size=(100,30),
           text='More Soon... ', color=(0,0.2,0.35), shadow=0)
        spw(parent=p, position=(-274.5,-183.9), size=30.0)

    # ── Scroll ───────────────────────────────────────

    def _rebuild_scroll(self):
        try:
            if self._list_col is not None and self._list_col.exists():
                self._list_col.delete()
        except Exception:
            pass
        self._list_col = colw(parent=self._scroll, border=2, margin=0)
        for i, entry in enumerate(self._mod.entries):
            sel = (i == self._selected)
            bw(label=('>  ' if sel else '    ') + entry.label,
               parent=self._list_col,
               size=(248,28), button_type='square',
               textcolor=(0,1,0) if sel else (0.8,0.8,0.8),
               color=(0.1,0.1,0.15), text_scale=0.85,
               on_activate_call=lambda idx=i: self._select(idx))

    # ── Selection ────────────────────────────────────

    def _select(self, idx: int, *, skip_apply: bool = False):
        if not skip_apply:
            self._apply_changes()
        self._selected = idx
        entry = self._mod.entries[idx]
        tw(edit=self._label_field, text=entry.label)
        tw(edit=self._pos_x_field, text=str(int(entry.pos_x)))
        tw(edit=self._pos_y_field, text=str(int(entry.pos_y)))
        tw(edit=self._scale_field, text=str(entry.scale))
        bw(edit=self._color_btn,   color=tuple(entry.color))
        cbw(edit=self._rainbow_chk, value=entry.rainbow)
        # Show the editor panel now that an entry is selected
        bui.containerwidget(edit=self._editor_panel, scale=1.0)
        self._rebuild_scroll()

    # ── Actions ──────────────────────────────────────

    def _add_text(self):
        n     = len(self._mod.entries) + 1
        entry = TextEntry(label=f'Text #{n}')
        self._mod.entries.append(entry)
        self._mod._spawn_node(entry)
        self._saved = False
        self._select(len(self._mod.entries) - 1)
        gs('dingSmall').play()

    def _copy_text(self):
        if self._selected is None or not self._mod.entries:
            return
        self._apply_changes()
        src = self._mod.entries[self._selected]
        copy = TextEntry(
            label   = src.label,
            color   = list(src.color),
            rainbow = src.rainbow,
            pos_x   = src.pos_x,
            pos_y   = src.pos_y,
            scale   = src.scale,
        )
        insert_idx = self._selected + 1
        self._mod.entries.insert(insert_idx, copy)
        self._mod._spawn_node(copy)
        self._saved = False
        bui.screenmessage('Copied!', color=(0, 1, 0))
        gs('dingSmall').play()
        self._select(insert_idx, skip_apply=True)

    def _delete_text(self):
        if self._selected is None or not self._mod.entries:
            return
        entry = self._mod.entries[self._selected]
        # Kill scene node
        try:
            if entry.node is not None and entry.node.exists():
                activity = self._mod._get_activity()
                if activity:
                    with activity.context:
                        entry.node.delete()
        except Exception:
            pass
        entry.node = None
        self._mod.entries.pop(self._selected)
        self._saved = False
        gs('error').play()
        if self._mod.entries:
            new_sel = max(0, self._selected - 1)
            self._selected = None
            self._select(new_sel, skip_apply=True)
        else:
            self._selected = None
            bui.containerwidget(edit=self._editor_panel, scale=0.001)
            self._rebuild_scroll()

    def _apply_changes(self):
        if self._selected is None or self._selected >= len(self._mod.entries):
            return
        entry = self._mod.entries[self._selected]
        lbl = tw(query=self._label_field).strip()
        if lbl:
            entry.label = lbl
        try: entry.pos_x = float(tw(query=self._pos_x_field))
        except Exception: pass
        try: entry.pos_y = float(tw(query=self._pos_y_field))
        except Exception: pass
        try: entry.scale = float(tw(query=self._scale_field))
        except Exception: pass
        self._saved = False
        self._mod._update_node(entry)
        self._rebuild_scroll()

    def _move(self, dx: float, dy: float):
        if self._selected is None:
            return
        entry = self._mod.entries[self._selected]
        entry.pos_x += dx
        entry.pos_y += dy
        tw(edit=self._pos_x_field, text=str(int(entry.pos_x)))
        tw(edit=self._pos_y_field, text=str(int(entry.pos_y)))
        self._saved = False
        self._mod._update_node(entry)

    def _on_rainbow_change(self, val: bool):
        if self._selected is not None:
            self._mod.entries[self._selected].rainbow = val
            self._saved = False

    def _on_color_picked(self, color: tuple):
        if self._selected is None:
            return
        entry = self._mod.entries[self._selected]
        entry.color = list(color)
        bw(edit=self._color_btn, color=color)
        self._saved = False
        self._mod._update_node(entry)

    def _open_color_picker(self):
        ColorPickerWindow(self._on_color_picked)

    def _save_and_notify(self):
        self._apply_changes()
        self._mod.save()
        self._saved = True

    # ── Exit confirmation ─────────────────────────────

    def _try_close(self):
        """Close directly if saved, else show confirmation dialog."""
        if self._saved:
            self._do_close()
        else:
            self._show_confirm()

    def _show_confirm(self):
        self._confirm = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(0,0), stack_offset=(60,0),
            transition='in_scale',
            on_cancel_call=self._dismiss_confirm,
        )
        # Background box
        iw(texture=gt('white'), opacity=1,
           position=(-190,-110), size=(380,220),
           parent=self._confirm, color=(0.12,0.12,0.18))
        # Top line
        iw(texture=gt('white'), opacity=0.6,
           position=(-190,70), size=(380,3.5),
           parent=self._confirm, color=(0,0.2,0.4))
        # Title
        tw(parent=self._confirm,
           position=(0,90), size=(0,0),
           text='Are You Sure?', big=True,
           color=(1,1,1), scale=1.1,
           h_align='center', v_align='center')
        # Subtitle
        tw(parent=self._confirm,
           position=(0,52), size=(0,0),
           text="You didn't save changes.",
           color=(0.55,0.55,0.55), scale=0.75,
           h_align='center', v_align='center')
        # Save button
        bw(label='Save', parent=self._confirm,
           size=(155,50), button_type='square',
           textcolor=(0,0.7,0), color=(0,0.2,0),
           position=(-180,-95), texture=gt('white'),
           on_activate_call=self._confirm_save_leave)
        # Leave button
        bw(label='LEAVE', parent=self._confirm,
           size=(155,50), button_type='square',
           textcolor=(0.7,0.3,0.3), color=(0.25,0.1,0.1),
           position=(15,-95), texture=gt('white'),
           on_activate_call=self._do_close)
        bui.containerwidget(edit=self._confirm,
                            on_cancel_call=self._dismiss_confirm)

    def _dismiss_confirm(self):
        try:
            bui.containerwidget(edit=self._confirm, transition='out_scale')
        except Exception:
            pass
        self._confirm = None

    def _confirm_save_leave(self):
        self._dismiss_confirm()
        self._save_and_notify()
        self._do_close()

    def _do_close(self):
        self._dismiss_confirm()
        bui.containerwidget(edit=self._root, transition='out_scale')
        BsTextUI.INS  = None
        self._mod._ui = None


# ══════════════════════════════════════════════════════
#  Core Logic
# ══════════════════════════════════════════════════════

class BsTextMod:
    INS: 'BsTextMod | None' = None

    def __init__(self, open_ui: bool = True):
        BsTextMod.INS         = self
        self.entries: list[TextEntry] = []
        self._ui: BsTextUI | None     = None
        self._last_activity           = None
        self.entries = _read_save()
        self._start_loop()
        if open_ui:
            self.open_ui()

    # ── Persistence ──────────────────────────────────

    def save(self):
        _write_save(self.entries)
        bui.screenmessage('Saved!', color=(0,1,0))
        gs('cashRegister').play()

    # ── UI ───────────────────────────────────────────

    def open_ui(self):
        if BsTextUI.INS is None:
            self._ui = BsTextUI(self)

    # ── Nodes ────────────────────────────────────────

    def _get_activity(self):
        try:    return bs.get_foreground_host_activity()
        except Exception: return None

    def _spawn_node(self, entry: TextEntry):
        activity = self._get_activity()
        if activity is None:
            return
        try:
            with activity.context:
                color = (hsv_to_rgb(entry._hue, 1.0, 1.0)
                         if entry.rainbow else tuple(entry.color))
                entry.node = bs.newnode('text', attrs={
                    'text':     entry.label,
                    'scale':    entry.scale,
                    'color':    color,
                    'h_attach': 'center',
                    'v_attach': 'center',
                    'h_align':  'center',
                    'v_align':  'center',
                    'position': (entry.pos_x, entry.pos_y),
                    'flatness': 0.0,
                    'shadow':   1.0,
                    'opacity':  1.0,
                })
        except Exception:
            pass

    def _update_node(self, entry: TextEntry):
        if entry.node is not None:
            try:
                if entry.node.exists():
                    activity = self._get_activity()
                    if activity is None:
                        return
                    with activity.context:
                        color = (hsv_to_rgb(entry._hue, 1.0, 1.0)
                                 if entry.rainbow else tuple(entry.color))
                        entry.node.text     = entry.label
                        entry.node.scale    = entry.scale
                        entry.node.color    = color
                        entry.node.position = (entry.pos_x, entry.pos_y)
                    return
            except Exception:
                entry.node = None
        self._spawn_node(entry)

    # ── Loop — never dies ────────────────────────────

    def _start_loop(self):
        babase.apptimer(0.5, babase.WeakCall(self._loop))

    def _loop(self):
        has_rainbow = False
        try:
            activity = self._get_activity()

            # Activity changed → clear stale nodes, respawn fresh
            if activity is not self._last_activity:
                for entry in self.entries:
                    entry.node = None
                self._last_activity = activity

            if activity is not None:
                for entry in self.entries:
                    try:
                        if entry.rainbow:
                            has_rainbow = True
                            entry._hue = (entry._hue + 0.01) % 1.0

                        node_alive = False
                        try:
                            node_alive = (entry.node is not None
                                          and entry.node.exists())
                        except Exception:
                            entry.node = None

                        if not node_alive:
                            self._spawn_node(entry)
                        elif entry.rainbow:
                            try:
                                with activity.context:
                                    entry.node.color = hsv_to_rgb(
                                        entry._hue, 1.0, 1.0)
                            except Exception:
                                entry.node = None
                    except Exception:
                        pass
        except Exception:
            pass

        babase.apptimer(
            0.05 if has_rainbow else 0.5,
            babase.WeakCall(self._loop))


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  Console API
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

def Btxt() -> None:
    mod = BsTextMod.INS or BsTextMod(open_ui=False)
    mod.open_ui()

def Save() -> None:
    if BsTextMod.INS:
        BsTextMod.INS.save()
    else:
        _err('Run Btxt() first!')

def _pipe(text: str) -> None:
    t = text.strip().lower()
    if   t == 'btxt()': dset(''); Btxt()
    elif t == 'save()': dset(''); Save()


# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
#  Plugin
# ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

# ba_meta export babase.Plugin
class HardDrap(Plugin):
    def __init__(self):
        from babase._ui import DevConsoleStringEditAdapter as A
        _orig = A._do_apply
        def _patched(z, text): _orig(z, text); _pipe(text)
        A._do_apply = _patched

    def on_app_running(self) -> None:
        BsTextMod(open_ui=False)
