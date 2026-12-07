# -*- coding: utf-8 -*-
# ba_meta require api 9
# =====================================================================
#  ultimate theme  -  v1.0   (BombSquad 1.7.x / API 9 plugin)
#  by ByDafuqBoom7
# =====================================================================
#  Turns the whole game around:
#
#   BACKGROUND  the 3D background of the main menu changes colour all
#               the time: a rainbow look plus 8 more looks (neon,
#               sunset, ocean, toxic, candy, ice, lava, galaxy) that
#               fade into each other. Floating rainbow bubbles, orbiting
#               lights and sparks make the scene alive.
#   LOGO        the BombSquad logo in the middle is replaced with your
#               own text (default: ByDafuqBoom7) - waving letters in
#               rainbow colours.
#   IN GAME     the same colour looks can tint the matches too (soft,
#               so you can still see what is going on - or turn it off).
#   BUTTONS     every button gets an icon (play, settings, store, ...),
#               optionally ICONS ONLY, optional rainbow colours (static
#               or animated) and optional square style.
#   EDITOR      Settings > Advanced > Plugins > "ultimate theme" > the
#               settings icon opens an editor: change the logo text,
#               turn every feature on / off, speed, brightness,
#               saturation, which looks are used, and copy / paste a
#               whole theme as a code to share it.
#
#  INSTALL: copy to the BombSquad "mods" folder, restart the game and
#  enable the plugin in Settings > Advanced > Plugins.
#
#  NOTE: logo replacement hides the original logo on a best-effort
#  basis (its internals differ between game versions). If the old logo
#  still shows, switch "logo" off and on again, or press "apply now".
#  Button changes apply to windows opened AFTER you changed them.
# =====================================================================

from __future__ import annotations

import colorsys
import json
import math
import random
import time
import weakref
from typing import TYPE_CHECKING

import babase
import bascenev1 as bs
import bauiv1 as bui

if TYPE_CHECKING:
    from typing import Any, Callable, Sequence

VERSION = '1.0'
CREDIT = 'ByDafuqBoom7'
CFG_KEY = 'bd7_theme'
THEME_CODE_PREFIX = 'BD7T1:'

DEFAULTS: dict = {
    'logo_text': CREDIT,
    'menu_bg': True, 'ingame_bg': True,
    'logo': True, 'wave_logo': True,
    'lights': True, 'bubbles': True, 'sparks': True,
    'bubble_count': 12,
    'speed': 1, 'bright': 1, 'sat': 1, 'interval': 1,
    'ingame_strength': 1,
    'btn_mode': 1,            # 0 off, 1 icon + text, 2 icons only
    'btn_fallback': True,     # give unknown buttons an icon too
    'btn_recolor': 1,         # 0 off, 1 static rainbow, 2 animated
    'btn_square': False,
    'looks': ['rainbow', 'neon', 'sunset', 'ocean', 'toxic', 'candy',
              'ice', 'lava', 'galaxy'],
}

SPEEDS = [0.4, 1.0, 2.0, 4.0]
SPEED_NAMES = ['slow', 'normal', 'fast', 'insane']
BRIGHTS = [0.75, 1.0, 1.25]
BRIGHT_NAMES = ['dim', 'normal', 'bright']
SATS = [0.6, 1.0, 1.4]
SAT_NAMES = ['soft', 'normal', 'vivid']
INTERVALS = [6.0, 12.0, 24.0, 48.0]
INTERVAL_NAMES = ['6s', '12s', '24s', '48s']
STRENGTHS = [0.0, 0.35, 0.6]
STRENGTH_NAMES = ['off', 'soft', 'medium']
BUBBLE_COUNTS = [6, 12, 20, 30]
BTN_MODE_NAMES = ['off', 'icon + text', 'icons only']
RECOLOR_NAMES = ['off', 'static', 'animated']
FADE_SECONDS = 3.0

# looks: (tint, ambient, vignette outer, vignette inner)
LOOKS: dict = {
    'neon': ((0.75, 0.55, 1.15), (0.85, 0.65, 1.2), (0.25, 0.0, 0.45),
             (0.85, 0.6, 1.0)),
    'sunset': ((1.2, 0.8, 0.65), (1.2, 0.85, 0.7), (0.45, 0.1, 0.1),
               (1.0, 0.75, 0.6)),
    'ocean': ((0.65, 0.9, 1.2), (0.7, 0.95, 1.2), (0.05, 0.15, 0.35),
              (0.6, 0.85, 1.0)),
    'toxic': ((0.7, 1.2, 0.6), (0.8, 1.2, 0.7), (0.05, 0.3, 0.05),
              (0.7, 1.0, 0.6)),
    'candy': ((1.2, 0.8, 1.1), (1.2, 0.85, 1.1), (0.4, 0.1, 0.35),
              (1.0, 0.8, 1.0)),
    'ice': ((0.8, 1.0, 1.25), (0.9, 1.05, 1.25), (0.1, 0.2, 0.4),
            (0.8, 0.95, 1.0)),
    'lava': ((1.25, 0.6, 0.45), (1.2, 0.7, 0.5), (0.5, 0.05, 0.0),
             (1.0, 0.6, 0.4)),
    'galaxy': ((0.55, 0.5, 1.1), (0.6, 0.5, 1.0), (0.1, 0.0, 0.3),
               (0.6, 0.5, 0.9)),
}
ALL_LOOKS = ['rainbow'] + list(LOOKS.keys())

# button keywords -> SpecialChar member name
BUTTON_ICONS: list = [
    (('play', 'start', 'launch'), 'PLAY_BUTTON'),
    (('settings', 'options', 'config'), 'NINJA_STAR'),
    (('store', 'shop', 'buy', 'purchase', 'ticket', 'get tickets'),
     'TICKET'),
    (('quit', 'exit', 'leave', 'disconnect'), 'SKULL'),
    (('achievement', 'trophy', 'leaderboard', 'rank'), 'TROPHY1'),
    (('account', 'sign in', 'login', 'profile'), 'LOCAL_ACCOUNT'),
    (('gather', 'party', 'friends', 'chat', 'invite'), 'PARTY_ICON'),
    (('help', 'about', 'tips', 'how to'), 'EYE_BALL'),
    (('credits', 'thanks'), 'CROWN'),
    (('join', 'connect', 'rejoin', 'enter'), 'RIGHT_ARROW'),
    (('host', 'create', 'new', 'add'), 'FIREBALL'),
    (('copy',), 'TOP_BUTTON'),
    (('paste', 'import'), 'BOTTOM_BUTTON'),
    (('delete', 'remove', 'clear', 'reset'), 'DELETE'),
    (('edit', 'rename', 'customize', 'modify'), 'FEDORA'),
    (('ok', 'done', 'accept', 'yes', 'confirm', 'apply', 'save'),
     'PLAY_BUTTON'),
    (('cancel', 'close', 'no', 'back'), 'BACK'),
    (('co-op', 'coop', 'campaign', 'versus', 'teams', 'free-for-all',
      'ffa'), 'HELMET'),
    (('watch', 'replay', 'record'), 'REWIND_BUTTON'),
    (('score', 'stats', 'level'), 'TROPHY2'),
    (('character', 'icon', 'color', 'colour'), 'MUSHROOM'),
    (('language', 'lang'), 'LOGO_FLAT'),
    (('sound', 'music', 'audio', 'volume'), 'MOON'),
    (('graphics', 'video', 'display'), 'DRAGON'),
    (('controller', 'controls', 'keyboard', 'touch'), 'DPAD_CENTER_BUTTON'),
    (('plugin', 'mod'), 'LOGO'),
]
FALLBACK_ICONS = ['HEART', 'FIREBALL', 'NINJA_STAR', 'MOON', 'MUSHROOM',
                  'DRAGON', 'HELMET', 'VIKING_HELMET', 'SPIDER', 'HAL',
                  'YIN_YANG', 'FEDORA', 'EYE_BALL', 'CROWN', 'TICKET']


# ---------------------------------------------------------------------
#  settings
# ---------------------------------------------------------------------
def get_cfg() -> dict:
    cfg = dict(DEFAULTS)
    cfg['looks'] = list(DEFAULTS['looks'])
    try:
        stored = babase.app.config.get(CFG_KEY, {})
        if isinstance(stored, dict):
            for k, v in stored.items():
                if k in DEFAULTS:
                    cfg[k] = v
    except Exception:
        pass
    return cfg


def save_cfg(cfg: dict) -> None:
    try:
        c = babase.app.config
        c[CFG_KEY] = dict(cfg)
        c.commit()
    except Exception:
        pass


def export_code(cfg: dict) -> str:
    return THEME_CODE_PREFIX + json.dumps(cfg, separators=(',', ':'),
                                          ensure_ascii=False)


def import_code(text: str) -> dict | None:
    """Parse a theme code; returns a cleaned settings dict or None."""
    text = text.strip()
    if not text.startswith(THEME_CODE_PREFIX):
        return None
    try:
        data = json.loads(text[len(THEME_CODE_PREFIX):])
    except Exception:
        return None
    if not isinstance(data, dict):
        return None
    cfg = get_cfg()
    for k, default in DEFAULTS.items():
        if k not in data:
            continue
        v = data[k]
        if isinstance(default, bool):
            if isinstance(v, bool):
                cfg[k] = v
        elif isinstance(default, int):
            if isinstance(v, int) and not isinstance(v, bool):
                cfg[k] = v
        elif isinstance(default, str):
            if isinstance(v, str):
                cfg[k] = v[:16]
        elif isinstance(default, list):
            if isinstance(v, list):
                cfg[k] = [x for x in v if x in ALL_LOOKS] or ['rainbow']
    return cfg


def say(text: str, color: Sequence[float] = (1, 1, 1)) -> None:
    try:
        bui.screenmessage(text, color=tuple(color))
    except Exception:
        pass


# ---------------------------------------------------------------------
#  colour maths
# ---------------------------------------------------------------------
def rainbow(h: float, s: float = 0.85, v: float = 1.0) -> tuple:
    return colorsys.hsv_to_rgb(h % 1.0, s, v)


def lerp(a: Sequence[float], b: Sequence[float], t: float) -> tuple:
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def smooth(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def adjust(c: Sequence[float], bright: float, sat: float) -> tuple:
    gray = (c[0] + c[1] + c[2]) / 3.0
    return tuple(max(0.0, (gray + (c[i] - gray) * sat) * bright)
                 for i in range(3))


def look_colors(name: str, t: float, speed: float) -> tuple:
    """(tint, ambient, vignette outer, vignette inner) for a look."""
    if name == 'rainbow':
        h = (t * 0.05 * speed) % 1.0
        return (rainbow(h, 0.55, 1.15), rainbow(h + 0.08, 0.45, 1.15),
                rainbow(h + 0.5, 0.9, 0.35), rainbow(h, 0.3, 1.0))
    return LOOKS.get(name, LOOKS['neon'])


def blended_look(cfg: dict, t: float) -> tuple:
    """Current colours: cross-fades between the enabled looks over time."""
    looks = [x for x in cfg['looks'] if x in ALL_LOOKS] or ['rainbow']
    speed = SPEEDS[int(cfg['speed']) % len(SPEEDS)]
    period = INTERVALS[int(cfg['interval']) % len(INTERVALS)]
    idx = int(t // period) % len(looks)
    cur = looks[idx]
    prev = looks[(idx - 1) % len(looks)]
    cols = look_colors(cur, t, speed)
    if len(looks) > 1:
        blend = smooth((t % period) / FADE_SECONDS)
        a = look_colors(prev, t, speed)
        cols = tuple(lerp(a[i], cols[i], blend) for i in range(4))
    bright = BRIGHTS[int(cfg['bright']) % len(BRIGHTS)]
    sat = SATS[int(cfg['sat']) % len(SATS)]
    return tuple(adjust(c, bright, sat) for c in cols)


# ---------------------------------------------------------------------
#  scene decoration (main menu + games)
# ---------------------------------------------------------------------
LOGO_WORDS = {'B', 'O', 'M', 'S', 'Q', 'U', 'A', 'D', 'BOMB', 'SQUAD',
              'BOMBSQUAD', 'BOMB SQUAD', 'BOMBSQUAD™', 'BS'}


def hide_original_logo() -> int:
    """Best-effort: remove the original logo's text nodes."""
    removed = 0
    try:
        nodes = bs.getnodes()
    except Exception:
        return 0
    for node in nodes:
        try:
            if node.getnodetype() != 'text':
                continue
            text = str(node.text).strip().upper()
            if text in LOGO_WORDS:
                node.delete()
                removed += 1
        except Exception:
            pass
    return removed


class SceneDecor:
    """Colour looks (+ extras in the menu) for one activity."""

    def __init__(self, activity: Any, menu: bool):
        self.activity = activity
        self.menu = menu
        self.t = 0.0
        self.nodes: list = []
        self.bubbles: list = []
        self.lights: list = []
        self.timer: Any = None
        self.spark_timer: Any = None
        self.base_tint = (1.0, 1.0, 1.0)
        self.cfg = get_cfg()

    # -------------------------------------------------- lifecycle
    def start(self) -> None:
        self.cfg = get_cfg()
        try:
            self.base_tint = tuple(self.activity.globalsnode.tint)
        except Exception:
            self.base_tint = (1.0, 1.0, 1.0)
        if self._wants_colors():
            self.timer = bs.Timer(0.05, bs.WeakCall(self.tick),
                                  repeat=True)
        if self.menu:
            self._build_extras()

    def stop(self) -> None:
        self.timer = None
        self.spark_timer = None
        for n in self.nodes:
            try:
                n.delete()
            except Exception:
                pass
        self.nodes = []
        self.bubbles = []
        self.lights = []

    def restart(self) -> None:
        self.stop()
        self.t = 0.0
        self.start()

    def _wants_colors(self) -> bool:
        if self.menu:
            return bool(self.cfg.get('menu_bg'))
        return bool(self.cfg.get('ingame_bg')) and STRENGTHS[
            int(self.cfg['ingame_strength']) % 3] > 0

    # -------------------------------------------------- colours
    def tick(self) -> None:
        self.t += 0.05
        cols = blended_look(self.cfg, self.t)
        g = self.activity.globalsnode
        try:
            if self.menu:
                g.tint, g.ambient_color = cols[0], cols[1]
                g.vignette_outer, g.vignette_inner = cols[2], cols[3]
            else:
                s = STRENGTHS[int(self.cfg['ingame_strength']) % 3]
                mix = lerp((1.0, 1.0, 1.0), cols[0], s)
                g.tint = tuple(self.base_tint[i] * mix[i]
                               for i in range(3))
        except Exception:
            pass
        if self.menu:
            self._move_extras()

    # -------------------------------------------------- menu extras
    def _build_extras(self) -> None:
        cfg = self.cfg
        if cfg.get('lights'):
            for i in range(4):
                try:
                    n = bs.newnode('light', attrs={
                        'position': (0, 4, -3), 'color': rainbow(i / 4.0),
                        'radius': 1.2, 'intensity': 1.1,
                        'volume_intensity_scale': 1.5})
                    self.nodes.append(n)
                    self.lights.append({'n': n, 'ph': i * 1.57,
                                        'r': 5 + i * 1.6})
                except Exception:
                    break
        if cfg.get('bubbles'):
            count = BUBBLE_COUNTS[int(cfg['bubble_count']) % 4] \
                if int(cfg['bubble_count']) < 4 else 12
            for i in range(count):
                try:
                    x = random.uniform(-9, 9)
                    n = bs.newnode('shield', attrs={
                        'position': (x, random.uniform(0, 8),
                                     random.uniform(-9, 1)),
                        'radius': random.uniform(0.2, 0.55),
                        'color': rainbow(random.random())})
                    self.nodes.append(n)
                    self.bubbles.append({
                        'n': n, 'x': x, 'y': random.uniform(0, 8),
                        'z': random.uniform(-9, 1),
                        'v': random.uniform(0.4, 1.2),
                        'ph': random.random() * 6.28,
                        'hue': random.random()})
                except Exception:
                    break
        if cfg.get('sparks'):
            self.spark_timer = bs.Timer(0.3, bs.WeakCall(self._spark),
                                        repeat=True)
        if cfg.get('logo'):
            self._build_logo()
            for delay in (0.2, 1.2, 3.0, 6.0):
                bs.timer(delay, hide_original_logo)

    def _move_extras(self) -> None:
        t = self.t
        for li in self.lights:
            try:
                a = t * 0.6 + li['ph']
                li['n'].position = (math.cos(a) * li['r'],
                                    3.5 + math.sin(t + li['ph']) * 1.5,
                                    -3 + math.sin(a) * li['r'] * 0.6)
                li['n'].color = rainbow(t * 0.1 + li['ph'])
            except Exception:
                pass
        for b in self.bubbles:
            try:
                b['y'] += b['v'] * 0.05
                if b['y'] > 10:
                    b['y'] = -0.5
                    b['x'] = random.uniform(-9, 9)
                b['n'].position = (b['x'] + math.sin(t + b['ph']) * 0.6,
                                   b['y'], b['z'])
                b['n'].color = rainbow(t * 0.08 + b['hue'])
            except Exception:
                pass

    def _spark(self) -> None:
        try:
            bs.emitfx(position=(random.uniform(-8, 8),
                                random.uniform(0, 6),
                                random.uniform(-8, 0)),
                      velocity=(0, random.uniform(2, 5), 0),
                      count=random.randint(3, 8), scale=0.9, spread=0.5,
                      chunk_type='spark')
        except Exception:
            pass

    # -------------------------------------------------- logo
    def _build_logo(self) -> None:
        text = str(self.cfg.get('logo_text') or CREDIT)[:16]
        n = len(text)
        scale = 2.7 if n <= 10 else 2.1
        step = 36.0 * scale / 2.7
        y = -150.0
        for i, ch in enumerate(text):
            x = (i - (n - 1) / 2.0) * step
            if ch == ' ':
                continue
            try:
                node = bs.newnode('text', attrs={
                    'v_attach': 'top', 'h_attach': 'center',
                    'h_align': 'center', 'v_align': 'center',
                    'position': (x, y), 'scale': scale, 'text': ch,
                    'shadow': 1.0, 'flatness': 1.0,
                    'color': rainbow(i / float(max(1, n)))})
                self.nodes.append(node)
                self._animate_letter(node, i, n, x, y)
            except Exception:
                break

    def _animate_letter(self, node: Any, i: int, n: int, x: float,
                        y: float) -> None:
        steps = 8
        pos_keys, col_keys = {}, {}
        for k in range(steps + 1):
            tt = k * 0.2
            phase = (k / float(steps)) * 6.2832 + i * 0.6
            if self.cfg.get('wave_logo'):
                pos_keys[tt] = (x, y + math.sin(phase) * 9)
            hue = (k / float(steps)) + i / float(max(1, n))
            col_keys[tt] = rainbow(hue, 0.85, 1.0) + (1.0,)
        try:
            if self.cfg.get('wave_logo'):
                bs.animate_array(node, 'position', 2, pos_keys, loop=True)
            bs.animate_array(node, 'color', 4, col_keys, loop=True)
        except Exception:
            pass


MENU_DECOR: Any = None          # weakref to the live menu decor


def _live_menu_decor() -> SceneDecor | None:
    return MENU_DECOR() if MENU_DECOR is not None else None


def apply_to_menu_now() -> bool:
    """Re-apply the (changed) theme to the menu that is on screen."""
    deco = _live_menu_decor()
    if deco is None:
        return False
    try:
        with deco.activity.context:
            deco.restart()
        return True
    except Exception:
        return False


_KEEP_ALIVE: list = []          # strong refs for live decors


def _attach_decor(activity: Any, menu: bool) -> None:
    global MENU_DECOR
    cfg = get_cfg()
    if menu and not (cfg['menu_bg'] or cfg['logo'] or cfg['lights']
                     or cfg['bubbles'] or cfg['sparks']):
        return
    deco = SceneDecor(activity, menu)
    _KEEP_ALIVE.append(deco)
    del _KEEP_ALIVE[:-4]
    if menu:
        MENU_DECOR = weakref.ref(deco)
    deco.start()


# ---------------------------------------------------------------------
#  button theming (icons, colours, square style)
# ---------------------------------------------------------------------
_orig_button: Any = None
TRACKED: list = []            # buttons that get animated rainbow colours
_BTN_CLOCK = [0.0]


def _label_text(label: Any) -> str:
    if label is None:
        return ''
    if isinstance(label, str):
        return label
    try:
        return str(label.evaluate())
    except Exception:
        return ''


def _glyph(member_name: str) -> str:
    member = getattr(bui.SpecialChar, member_name, None)
    if member is None:
        return ''
    try:
        return bui.charstr(member)
    except Exception:
        return ''


def icon_for(text: str, cfg: dict) -> str:
    low = text.lower()
    for words, member in BUTTON_ICONS:
        for w in words:
            if w in low:
                g = _glyph(member)
                if g:
                    return g
    if cfg.get('btn_fallback'):
        idx = sum(ord(c) for c in low) % len(FALLBACK_ICONS)
        return _glyph(FALLBACK_ICONS[idx])
    return ''


def _decorate_kwargs(kw: dict, cfg: dict) -> dict:
    kw = dict(kw)
    text = _label_text(kw.get('label'))
    btype = str(kw.get('button_type', '') or '')
    skip_label = (not text.strip() or len(text.strip()) <= 1
                  or btype in ('back', 'backSmall'))
    if int(cfg['btn_mode']) > 0 and not skip_label:
        g = icon_for(text, cfg)
        if g:
            kw['label'] = g if int(cfg['btn_mode']) == 2 \
                else g + ' ' + text
    if cfg.get('btn_square') and not btype:
        kw['button_type'] = 'square'
    if int(cfg['btn_recolor']) > 0 and not skip_label:
        hue = (sum(ord(c) for c in text) % 100) / 100.0
        kw['color'] = rainbow(hue, 0.6, 0.78)
    return kw


def themed_button(*args: Any, **kw: Any) -> Any:
    """Replacement for bauiv1.buttonwidget (adds icons / colours)."""
    creating = kw.get('edit') is None
    cfg = None
    if creating and 'label' in kw:
        try:
            cfg = get_cfg()
            if int(cfg['btn_mode']) or int(cfg['btn_recolor']) \
                    or cfg.get('btn_square'):
                kw = _decorate_kwargs(kw, cfg)
        except Exception:
            pass
    btn = _orig_button(*args, **kw)
    try:
        if creating and cfg is not None and int(cfg['btn_recolor']) == 2:
            TRACKED.append(btn)
            del TRACKED[:-150]
    except Exception:
        pass
    return btn


def _animate_buttons() -> None:
    """Timer: slowly shifts the rainbow colour of tracked buttons."""
    if not TRACKED or _orig_button is None:
        return
    cfg = get_cfg()
    if int(cfg['btn_recolor']) != 2:
        return
    _BTN_CLOCK[0] += 0.25 * SPEEDS[int(cfg['speed']) % len(SPEEDS)]
    alive = []
    for i, w in enumerate(TRACKED):
        try:
            if not w.exists():
                continue
            _orig_button(edit=w, color=rainbow(
                _BTN_CLOCK[0] * 0.05 + i * 0.05, 0.6, 0.8))
            alive.append(w)
        except Exception:
            pass
    TRACKED[:] = alive


# ---------------------------------------------------------------------
#  settings editor window
# ---------------------------------------------------------------------
_open_editor: Any = None


def _btn(**kw: Any) -> Any:
    """Plain (un-themed) button creator for our own window."""
    return (_orig_button or bui.buttonwidget)(**kw)


class ThemeEditor(bui.Window):
    """Square editor with a rainbow frame: change everything."""

    W = 780
    H = 590

    def __init__(self, origin_widget: Any = None):
        global _open_editor
        if _open_editor is not None:
            try:
                _open_editor.close()
            except Exception:
                pass
        _open_editor = self
        self.cfg = get_cfg()
        self._hue = 0.0
        self._rb: list = []          # rainbow text widgets
        self._bars: list = []        # rainbow frame segments
        self._input: Any = None
        self._closing = False

        uiscale = bui.app.ui_v1.uiscale
        scale = (1.2 if uiscale is bui.UIScale.SMALL else
                 0.95 if uiscale is bui.UIScale.MEDIUM else 0.85)
        origin = (0, 0)
        if origin_widget is not None:
            try:
                origin = origin_widget.get_screen_space_center()
            except Exception:
                pass
        self._root_widget = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(self.W, self.H), scale=scale, transition='in_scale',
            scale_origin_stack_offset=origin, background=False,
            on_cancel_call=self.close)
        super().__init__(self._root_widget, cleanupcheck=False)
        self._build()
        self._timer = bui.AppTimer(0.1, self._tick, repeat=True)

    # ------------------------------------------------------- helpers
    def close(self) -> None:
        global _open_editor
        self._closing = True
        self._timer = None
        if _open_editor is self:
            _open_editor = None
        try:
            bui.containerwidget(edit=self._root_widget,
                                transition='out_scale')
        except Exception:
            pass

    def _text(self, x: float, y: float, text: str, scale: float = 0.8,
              color: Sequence[float] = (1, 1, 1), h_align: str = 'left',
              maxwidth: float = 300) -> Any:
        return bui.textwidget(
            parent=self._root_widget, position=(x, y), size=(0, 0),
            h_align=h_align, v_align='center', text=text, scale=scale,
            color=tuple(color), maxwidth=maxwidth)

    def _b(self, x: float, y: float, w: float, h: float, label: str,
           call: Callable, color: Sequence[float] = (0.36, 0.2, 0.58),
           scale: float = 0.75) -> Any:
        return _btn(parent=self._root_widget, position=(x, y), size=(w, h),
                    label=label, autoselect=True, color=tuple(color),
                    textcolor=(1, 1, 1), text_scale=scale,
                    button_type='square', on_activate_call=call)

    def _save(self) -> None:
        save_cfg(self.cfg)

    def _alive(self) -> bool:
        try:
            return not self._closing and self._root_widget.exists()
        except Exception:
            return False

    # ------------------------------------------------------- layout
    def _build(self) -> None:
        W, H = self.W, self.H
        root = self._root_widget
        cfg = self.cfg
        self._rb = []
        self._bars = []
        white = bui.gettexture('white')
        bui.imagewidget(parent=root, position=(0, 0), size=(W, H),
                        texture=white, color=(0.10, 0.04, 0.2),
                        opacity=0.98)
        n = 30
        for edge in range(4):
            for i in range(n):
                if edge == 0:
                    pos, size = (i * W / n, 0), (W / n + 1, 5)
                elif edge == 1:
                    pos, size = (i * W / n, H - 5), (W / n + 1, 5)
                elif edge == 2:
                    pos, size = (0, i * H / n), (5, H / n + 1)
                else:
                    pos, size = (W - 5, i * H / n), (5, H / n + 1)
                self._bars.append(bui.imagewidget(
                    parent=root, position=pos, size=size, texture=white,
                    color=rainbow(i / float(n))))

        title = self._text(W / 2, H - 34, 'ultimate theme editor', 1.5,
                           (1, 0.5, 1), 'center', 600)
        self._rb.append(title)
        self._text(W / 2, H - 58, 'v' + VERSION + '  by ' + CREDIT, 0.7,
                   (0.85, 0.85, 1), 'center')
        self._b(W - 98, H - 62, 86, 40, 'close', self.close, (0.62, 0.2, 0.3),
                0.85)

        # logo text row
        self._text(20, H - 100, 'logo text:', 0.8, (0.9, 0.85, 1))
        self._input = bui.textwidget(
            parent=root, position=(110, H - 120), size=(250, 38),
            editable=True, text=str(cfg['logo_text']),
            description='logo text', max_chars=16, h_align='left',
            v_align='center', color=(1, 1, 1), maxwidth=230, padding=4)
        self._b(366, H - 120, 100, 38, 'apply', self._apply_logo,
                (0.22, 0.62, 0.36))
        self._b(470, H - 120, 150, 38, 'apply now', self._apply_now,
                (0.22, 0.5, 0.7))
        self._b(624, H - 120, 140, 38, 'reset all', self._reset,
                (0.62, 0.24, 0.3))

        # feature toggles (3 columns)
        toggles = [
            ('menu background', 'menu_bg'), ('in-game tint', 'ingame_bg'),
            ('logo replace', 'logo'), ('wave logo', 'wave_logo'),
            ('orbit lights', 'lights'), ('bubbles', 'bubbles'),
            ('sparks', 'sparks'), ('icons on buttons', 'btn_fallback'),
            ('square buttons', 'btn_square'),
        ]
        for i, (label, key) in enumerate(toggles):
            r, c = divmod(i, 3)
            on = bool(cfg[key])
            self._b(20 + c * 250, H - 176 - r * 46, 242, 40,
                    label + (': ON' if on else ': off'),
                    lambda k=key: self._toggle(k),
                    (0.22, 0.62, 0.36) if on else (0.36, 0.2, 0.58))

        # value cyclers (3 columns)
        cyc = [
            ('rainbow speed', 'speed', SPEED_NAMES),
            ('brightness', 'bright', BRIGHT_NAMES),
            ('saturation', 'sat', SAT_NAMES),
            ('look change', 'interval', INTERVAL_NAMES),
            ('in-game tint', 'ingame_strength', STRENGTH_NAMES),
            ('bubbles count', 'bubble_count',
             [str(x) for x in BUBBLE_COUNTS]),
            ('button icons', 'btn_mode', BTN_MODE_NAMES),
            ('button colours', 'btn_recolor', RECOLOR_NAMES),
        ]
        for i, (label, key, names) in enumerate(cyc):
            r, c = divmod(i, 3)
            val = names[int(cfg[key]) % len(names)]
            self._b(20 + c * 250, H - 330 - r * 46, 242, 40,
                    label + ': ' + val,
                    lambda k=key, nm=names: self._cycle(k, len(nm)),
                    (0.3, 0.3, 0.62))

        # looks (which colour looks are used)
        self._text(20, 176, 'looks used for the background:', 0.8,
                   (0.9, 0.85, 1), 'left', 400)
        for i, name in enumerate(ALL_LOOKS):
            r, c = divmod(i, 5)
            on = name in cfg['looks']
            self._b(20 + c * 148, 124 - r * 44, 142, 38,
                    name + (' ✔' if on else ''),
                    lambda nm=name: self._toggle_look(nm),
                    rainbow(i / 9.0, 0.6, 0.7) if on else (0.25, 0.2, 0.35),
                    0.75)

        # theme code
        self._b(20, 20, 200, 38, 'copy theme code', self._copy_code,
                (0.36, 0.2, 0.58))
        self._b(226, 20, 200, 38, 'paste theme code', self._paste_code,
                (0.36, 0.2, 0.58))
        self._text(W - 20, 40, 'by ' + CREDIT, 1.0, (1, 0.4, 1), 'right',
                   200)
        self._rb.append(bui.textwidget(
            parent=root, position=(W - 20, 40), size=(0, 0),
            h_align='right', v_align='center', text='', scale=0.1))

    def _rebuild(self) -> None:
        try:
            for child in self._root_widget.get_children():
                child.delete()
        except Exception:
            pass
        self._build()

    # ------------------------------------------------------- actions
    def _toggle(self, key: str) -> None:
        self.cfg[key] = not self.cfg[key]
        self._save()
        self._rebuild()

    def _cycle(self, key: str, count: int) -> None:
        self.cfg[key] = (int(self.cfg[key]) + 1) % count
        self._save()
        self._rebuild()

    def _toggle_look(self, name: str) -> None:
        looks = list(self.cfg['looks'])
        if name in looks:
            if len(looks) > 1:
                looks.remove(name)
            else:
                say('keep at least one look', (1, 0.7, 0.4))
        else:
            looks.append(name)
        self.cfg['looks'] = [x for x in ALL_LOOKS if x in looks]
        self._save()
        self._rebuild()

    def _apply_logo(self) -> None:
        try:
            text = bui.textwidget(query=self._input).strip()
        except Exception:
            text = ''
        self.cfg['logo_text'] = text[:16] or CREDIT
        self._save()
        say('logo: ' + self.cfg['logo_text'], (0.6, 1, 0.6))
        self._apply_now()

    def _apply_now(self) -> None:
        self._save()
        if apply_to_menu_now():
            say('theme applied', (0.6, 1, 0.6))
        else:
            say('saved - it shows in the main menu', (0.8, 0.9, 1))

    def _reset(self) -> None:
        self.cfg = dict(DEFAULTS)
        self.cfg['looks'] = list(DEFAULTS['looks'])
        self._save()
        self._rebuild()
        say('reset to defaults', (1, 0.8, 0.4))

    def _copy_code(self) -> None:
        code = export_code(self.cfg)
        try:
            if bui.clipboard_is_supported():
                bui.clipboard_set_text(code)
                say('theme code copied', (0.6, 1, 0.6))
                return
        except Exception:
            pass
        say(code, (1, 0.9, 0.5))

    def _paste_code(self) -> None:
        try:
            text = bui.clipboard_get_text() \
                if bui.clipboard_has_text() else ''
        except Exception:
            text = ''
        cfg = import_code(text)
        if cfg is None:
            say('clipboard has no theme code', (1, 0.5, 0.4))
            return
        self.cfg = cfg
        self._save()
        self._rebuild()
        say('theme loaded', (0.6, 1, 0.6))

    # ------------------------------------------------------- animation
    def _tick(self) -> None:
        if not self._alive():
            self._timer = None
            return
        self._hue = (self._hue + 0.01) % 1.0
        n = 30
        for idx, w in enumerate(self._bars):
            try:
                bui.imagewidget(edit=w, color=rainbow(
                    self._hue * 3 + (idx % n) / float(n)))
            except Exception:
                pass
        for i, w in enumerate(self._rb):
            try:
                bui.textwidget(edit=w, color=rainbow(self._hue * 3 + i * .3))
            except Exception:
                pass


# ---------------------------------------------------------------------
#  hooks
# ---------------------------------------------------------------------
_HOOKED = [False]


def _hook_menu_activity() -> None:
    try:
        from bascenev1lib.mainmenu import MainMenuActivity
    except Exception:
        return
    original = MainMenuActivity.on_begin

    def on_begin(self: Any, *args: Any, **kwargs: Any) -> Any:
        result = original(self, *args, **kwargs)
        try:
            _attach_decor(self, True)
        except Exception:
            pass
        return result

    MainMenuActivity.on_begin = on_begin


def _hook_game_activity() -> None:
    cls = getattr(bs, 'GameActivity', None)
    if cls is None:
        return
    original = cls.on_begin

    def on_begin(self: Any, *args: Any, **kwargs: Any) -> Any:
        result = original(self, *args, **kwargs)
        try:
            if get_cfg()['ingame_bg']:
                _attach_decor(self, False)
        except Exception:
            pass
        return result

    cls.on_begin = on_begin


def _hook_buttons() -> None:
    global _orig_button
    if _orig_button is None:
        _orig_button = bui.buttonwidget
        bui.buttonwidget = themed_button


# ba_meta export babase.Plugin
class UltimateTheme(babase.Plugin):
    """ultimate theme v1.0 - by ByDafuqBoom7."""

    def on_app_running(self) -> None:
        if _HOOKED[0]:
            return
        _HOOKED[0] = True
        _hook_buttons()
        _hook_menu_activity()
        _hook_game_activity()
        self._btn_timer = bui.AppTimer(0.25, _animate_buttons, repeat=True)

    def has_settings_ui(self) -> bool:
        return True

    def show_settings_ui(self, source_widget: Any | None) -> None:
        ThemeEditor(source_widget)
