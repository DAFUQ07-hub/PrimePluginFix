# -*- coding: utf-8 -*-
# ba_meta require api 9
# =====================================================================
#  PRIME BOX  -  v2.0          (BombSquad 1.7.x / API 9)
#  by ByDafuqBoom7   -   discord: CRX SQUAD  https://discord.gg/TQg2jf2H3
# =====================================================================
#  One button in the PAUSE menu (top-left, label "Tools", golden chest)
#  opens a dark window with a 4 x 5 grid of icon buttons.  Every button
#  opens its own page.  The background is a slowly shifting RAINBOW.
#
#   PLAYERS   big character icons on the left (tap = wear that skin) and
#             the powers on the right: god mode, speed, 3D fly, infinite
#             bombs, mega punch, shields, gloves, hockey, regen, jump...
#             (+ PLAYER CARDS and GROUP pages)
#   BOMBS     every bomb type, random mix, count, blast size, combos.
#   SKINS     icons of every character + body/highlight COLORS.
#   POWERUPS  give any power-up, drop boxes, auto power-ups, rain.
#   SPAWN     TNT, bombs, mines, boxes, blasts + BOTS of every kind.
#   WORLD     light presets, slow motion, vignette + MAP teleports.
#   CHAOS     bomb rain, TNT rain, carpets, rings, meteors, tornado.
#   FUN       mini games, shows, snowfall, light show, sudden death.
#   EFFECTS   bursts, fireworks, shock ring, flashes, trails, auras,
#             fountains, rainbow body, tints.
#   EMOTES    celebrate / dance / sleep / spin / floating phrases.
#   TELEPORT  centre, sky, corners, line, circle, tower, gather, swap.
#   CAMERA    modes, shake, cinema mode.
#   RANKS     OWNER / ADMIN / VIP ... floating animated crown + title.
#   SOUNDS    60 game sounds.        TEXT   messages, chat, floating text.
#   BUILDS    save / load your own power sets + MACRO / LOOP.
#   QUICK SET choose what the quick menu shows.   LOOK   themes, size.
#   GUIDE     what everything does (+ INFO: who has which powers).
#
#  WHO IS THE TARGET?  The TARGET row inside every page: ME / ALL /
#  OTHERS / or tap a player's name.  Every option uses that target.
#
#  IMPORTANT (honest note): it changes the game YOU are running: single
#  player, co-op, a local game or a server that YOU host.  On somebody
#  else's server the game does not let a client move nodes.
#
#  Install: put this file in the BombSquad "mods" folder.
# =====================================================================
from __future__ import annotations

import colorsys
import json
import math
import random
import time
from functools import partial as PCall
from typing import TYPE_CHECKING

import babase
import bascenev1 as bs
import bauiv1 as bui

if TYPE_CHECKING:
    from typing import Any, Callable, Sequence

VERSION = '2.0'
NAME = 'ULTRACMD'
CREDIT = 'ByDafuqBoom7'
DISCORD = 'https://discord.gg/TQg2jf2H3'
CFG_KEY = 'bd7_tum_cfg'

# ---------------------------------------------------------------------
#  game-class imports (they live in bascenev1lib; guarded so the file
#  still loads if a class moved in some future version)
# ---------------------------------------------------------------------
try:
    from bascenev1lib.actor.bomb import Bomb, Blast
except Exception:                                 # pragma: no cover
    Bomb = Blast = None
try:
    from bascenev1lib.actor.powerupbox import PowerupBox
except Exception:                                 # pragma: no cover
    PowerupBox = None
try:
    import bascenev1lib.actor.spazbot as _sb
except Exception:                                 # pragma: no cover
    _sb = None


# ---------------------------------------------------------------------
#  small helpers
# ---------------------------------------------------------------------
def say(text: str, color: Sequence[float] = (1.0, 1.0, 1.0)) -> None:
    """On-screen message (works in every context)."""
    try:
        bui.screenmessage(text, color=tuple(color))
    except Exception:
        pass


def rainbow(h: float, s: float = 0.85, v: float = 1.0) -> tuple:
    return colorsys.hsv_to_rgb(h % 1.0, s, v)


def clamp(v: float, lo: float, hi: float) -> float:
    return lo if v < lo else hi if v > hi else v


def short(text: str, n: int = 14) -> str:
    return text if len(text) <= n else text[:max(1, n - 1)] + '~'


def vec_len(v: Sequence[float]) -> float:
    return math.sqrt(sum(c * c for c in v))


# ---------------------------------------------------------------------
#  saved settings
# ---------------------------------------------------------------------
DEFAULT_CFG: dict = {
    'theme': 0,          # colour theme of the box
    'scale': 1,          # 0 small / 1 normal / 2 large
    'spot': 0,           # where the floating bar sits (0..7)
    'bar': False,        # floating bar (off: it covers the screen)
    'autoclose': False,  # close the box after every option
    'cfg_ver': 2,
    'sound': True,
    'confirm': True,     # ask before the destructive "kill all"
    'quick': ['god', 'speed8', 'fly', 'infbomb', 'mix', 'tnt_here',
              'tnt_rain', 'slowmo', 'night', 'heal_all', 'kill_others',
              'rainbow'],
    'last_tab': 'players',
    'last_target': 'me',
}


def load_cfg() -> dict:
    cfg = dict(DEFAULT_CFG)
    try:
        stored = babase.app.config.get(CFG_KEY, {})
        if isinstance(stored, dict):
            cfg.update(stored)
            if int(stored.get('cfg_ver', 1)) < 2:     # old versions
                cfg['bar'] = False
                cfg['cfg_ver'] = 2
    except Exception:
        pass
    return cfg


CFG: dict = {}


def save_cfg() -> None:
    try:
        c = babase.app.config
        c[CFG_KEY] = dict(CFG)
        c.commit()
    except Exception:
        pass


# ---------------------------------------------------------------------
#  colour themes of the box
# ---------------------------------------------------------------------
THEMES: list = [
    # name,        bg,                 button,              on,                  off
    ('emerald', (0.03, 0.18, 0.13), (0.10, 0.36, 0.26), (0.10, 0.75, 0.40), (0.65, 0.18, 0.18)),
    ('violet', (0.14, 0.08, 0.24), (0.30, 0.20, 0.50), (0.60, 0.30, 0.95), (0.65, 0.18, 0.25)),
    ('ocean', (0.04, 0.12, 0.25), (0.12, 0.30, 0.52), (0.15, 0.60, 0.95), (0.65, 0.20, 0.20)),
    ('fire', (0.22, 0.07, 0.04), (0.50, 0.20, 0.08), (0.95, 0.50, 0.10), (0.45, 0.10, 0.10)),
    ('rose', (0.24, 0.06, 0.14), (0.52, 0.16, 0.32), (0.95, 0.30, 0.60), (0.40, 0.12, 0.20)),
    ('gold', (0.20, 0.15, 0.03), (0.46, 0.34, 0.08), (0.95, 0.75, 0.15), (0.55, 0.15, 0.10)),
    ('steel', (0.10, 0.11, 0.14), (0.24, 0.27, 0.33), (0.40, 0.65, 0.85), (0.60, 0.20, 0.20)),
    ('night', (0.02, 0.02, 0.05), (0.10, 0.10, 0.22), (0.30, 0.30, 0.90), (0.55, 0.12, 0.18)),
    ('toxic', (0.08, 0.15, 0.02), (0.22, 0.38, 0.06), (0.60, 0.95, 0.10), (0.60, 0.15, 0.10)),
    ('ice', (0.10, 0.18, 0.24), (0.25, 0.42, 0.55), (0.55, 0.90, 1.00), (0.60, 0.25, 0.25)),
]


def theme() -> dict:
    i = int(CFG.get('theme', 0)) % len(THEMES)
    n, bg, btn, on, off = THEMES[i]
    return {'name': n, 'bg': bg, 'btn': btn, 'on': on, 'off': off}


# ---------------------------------------------------------------------
#  catalogs  (everything the boxes offer comes from these tables)
# ---------------------------------------------------------------------
BOMB_TYPES: list = [
    ('normal', 'Normal', (1.0, 0.85, 0.4)),
    ('ice', 'Ice', (0.5, 0.85, 1.0)),
    ('sticky', 'Sticky', (0.5, 1.0, 0.5)),
    ('impact', 'Impact', (1.0, 0.5, 0.5)),
    ('land_mine', 'Land mine', (0.8, 0.8, 0.3)),
    ('tnt', 'TNT', (1.0, 0.3, 0.3)),
]
BOMB_KEYS = [b[0] for b in BOMB_TYPES]

POWERUPS: list = [
    ('triple_bombs', 'Triple bombs'), ('ice_bombs', 'Ice bombs'),
    ('punch', 'Boxing gloves'), ('impact_bombs', 'Impact bombs'),
    ('land_mines', 'Land mines'), ('sticky_bombs', 'Sticky bombs'),
    ('shield', 'Shield'), ('health', 'Health'), ('curse', 'Curse'),
]

BLAST_TYPES: list = [('normal', 'Normal'), ('ice', 'Ice'),
                     ('sticky', 'Sticky'), ('impact', 'Impact'),
                     ('land_mine', 'Land mine'), ('tnt', 'TNT')]

#  colours for bodies (name, rgb)
PALETTE: list = [
    ('red', (1.0, 0.1, 0.1)), ('orange', (1.0, 0.5, 0.05)),
    ('yellow', (1.0, 0.9, 0.1)), ('lime', (0.6, 1.0, 0.1)),
    ('green', (0.1, 0.9, 0.2)), ('mint', (0.3, 1.0, 0.7)),
    ('cyan', (0.1, 0.9, 1.0)), ('sky', (0.3, 0.6, 1.0)),
    ('blue', (0.1, 0.2, 1.0)), ('indigo', (0.3, 0.1, 0.9)),
    ('purple', (0.7, 0.1, 1.0)), ('magenta', (1.0, 0.1, 0.9)),
    ('pink', (1.0, 0.45, 0.7)), ('rose', (1.0, 0.2, 0.4)),
    ('white', (1.0, 1.0, 1.0)), ('silver', (0.75, 0.75, 0.8)),
    ('grey', (0.4, 0.4, 0.45)), ('black', (0.05, 0.05, 0.07)),
    ('brown', (0.5, 0.28, 0.1)), ('gold', (1.0, 0.78, 0.15)),
    ('teal', (0.05, 0.55, 0.55)), ('navy', (0.05, 0.08, 0.4)),
    ('maroon', (0.5, 0.05, 0.1)), ('olive', (0.5, 0.5, 0.1)),
]

#  world light presets: name -> (tint, ambient, vignette_outer, vignette_inner)
WORLDS: list = [
    ('day', (1.0, 1.0, 1.0), (1.0, 1.0, 1.0), (0.6, 0.6, 0.6), (0.95, 0.95, 0.95)),
    ('bright', (1.4, 1.4, 1.4), (1.4, 1.4, 1.4), (0.9, 0.9, 0.9), (1.0, 1.0, 1.0)),
    ('night', (0.35, 0.4, 0.8), (0.4, 0.45, 0.9), (0.2, 0.2, 0.35), (0.7, 0.7, 0.9)),
    ('deep night', (0.15, 0.18, 0.4), (0.2, 0.22, 0.5), (0.08, 0.08, 0.18), (0.5, 0.5, 0.7)),
    ('sunset', (1.3, 0.8, 0.5), (1.3, 0.8, 0.55), (0.5, 0.3, 0.2), (0.95, 0.8, 0.7)),
    ('dawn', (1.1, 0.9, 1.1), (1.1, 0.95, 1.2), (0.5, 0.4, 0.55), (0.95, 0.9, 1.0)),
    ('neon pink', (1.5, 0.6, 1.2), (1.5, 0.6, 1.2), (0.5, 0.15, 0.4), (1.0, 0.7, 1.0)),
    ('neon blue', (0.6, 0.9, 1.6), (0.6, 0.9, 1.6), (0.1, 0.3, 0.5), (0.7, 0.95, 1.0)),
    ('toxic', (0.7, 1.5, 0.5), (0.7, 1.5, 0.5), (0.2, 0.5, 0.1), (0.8, 1.0, 0.7)),
    ('blood', (1.5, 0.45, 0.4), (1.5, 0.45, 0.4), (0.5, 0.1, 0.1), (1.0, 0.6, 0.6)),
    ('ice', (0.8, 1.2, 1.5), (0.8, 1.2, 1.5), (0.3, 0.5, 0.6), (0.85, 1.0, 1.0)),
    ('gold', (1.5, 1.2, 0.6), (1.5, 1.2, 0.6), (0.5, 0.4, 0.1), (1.0, 0.95, 0.7)),
    ('mono', (0.8, 0.8, 0.8), (0.8, 0.8, 0.8), (0.3, 0.3, 0.3), (0.8, 0.8, 0.8)),
    ('dim', (0.6, 0.6, 0.6), (0.6, 0.6, 0.6), (0.2, 0.2, 0.2), (0.6, 0.6, 0.6)),
]

SPEED_LEVELS = [2, 4, 8, 16, 32]
RADIUS_LEVELS = [1, 2, 3, 4, 6, 8]
TRAIL_KINDS = ['spark', 'sweat', 'ice', 'slime', 'rock', 'metal',
               'splinter']

#  where the floating bar can sit (anchor x, anchor y, dx, dy) -> see
#  bar_position()
SPOTS = ['top-left', 'top-right', 'bottom-left', 'bottom-right',
         'mid-left', 'mid-right', 'top-centre', 'bottom-centre']
SCALE_NAMES = ['small', 'normal', 'large']
SCALE_VALUES = [0.8, 1.0, 1.25]


# =====================================================================
#  GAME ACCESS
# =====================================================================
def get_act() -> Any:
    """The running activity that THIS device hosts (None if none)."""
    try:
        return bs.get_foreground_host_activity()
    except Exception:
        return None


class _NoCtx:
    def __enter__(self) -> None:
        return None

    def __exit__(self, *a: Any) -> bool:
        return False


def ctx(act: Any) -> Any:
    try:
        return act.context
    except Exception:
        return _NoCtx()


KEEP: list = []                     # timers / objects that must stay alive
STATE: dict = {'act_id': 0, 'mode': 'me', 'bots': None, 'tick': 0,
               'last_msg': ''}


def need_game() -> Any:
    act = get_act()
    if act is None:
        say('no game of yours is running (single player / co-op / a '
            'server you host)', (1.0, 0.6, 0.4))
    return act


def game(fn: Callable) -> Callable:
    """Decorator: run `fn(act, ...)` inside the activity context, safe."""
    def run(*a: Any, **k: Any) -> Any:
        act = need_game()
        if act is None:
            return None
        try:
            with ctx(act):
                return fn(act, *a, **k)
        except Exception as exc:
            say('error: ' + short(repr(exc), 60), (1.0, 0.4, 0.4))
            return None
    run.__name__ = getattr(fn, '__name__', 'game_fn')
    run.__doc__ = fn.__doc__
    return run


def players_of(act: Any) -> list:
    try:
        return list(act.players)
    except Exception:
        return []


def pname(p: Any) -> str:
    try:
        return str(p.getname(full=True))
    except Exception:
        try:
            return str(p.getname())
        except Exception:
            return '?'


def spaz_of(p: Any) -> Any:
    """The living character of a player, or None."""
    try:
        if not p.is_alive():
            return None
        a = p.actor
        if a is None or not a.node or not a.node.exists():
            return None
        return a
    except Exception:
        return None


def is_local(p: Any) -> bool:
    try:
        return p.sessionplayer.inputdevice.client_id == -1
    except Exception:
        return False


def pos_of(sp: Any) -> tuple:
    try:
        v = sp.node.position
        return (float(v[0]), float(v[1]), float(v[2]))
    except Exception:
        return (0.0, 2.0, 0.0)


def targets(act: Any, alive_only: bool = True) -> list:
    """Players picked by the target row (ME / ALL / OTHERS / name)."""
    allp = players_of(act)
    mode = STATE['mode']
    if mode == 'all':
        out = allp
    elif mode == 'others':
        out = [p for p in allp if not is_local(p)]
    elif mode.startswith('p:'):
        out = [p for p in allp if pname(p) == mode[2:]]
    else:                                           # me
        out = [p for p in allp if is_local(p)] or allp[:1]
    if alive_only:
        out = [p for p in out if spaz_of(p) is not None]
    return out


def target_label() -> str:
    m = STATE['mode']
    return ('ME' if m == 'me' else 'ALL' if m == 'all' else
            'OTHERS' if m == 'others' else short(m[2:], 12))


def count_msg(label: str, n: int) -> None:
    if n:
        say(label + '  (' + str(n) + ')', (0.6, 1.0, 0.7))
    else:
        say(label + ': nobody alive in target', (1.0, 0.8, 0.4))


# =====================================================================
#  PER-PLAYER POWERS
# =====================================================================
POWERS: dict = {}                    # id(player) -> flag dict


def flags_of(p: Any) -> dict:
    return POWERS.setdefault(id(p), {'name': pname(p), 'spaz': 0})


def flag_on(p: Any, key: str) -> bool:
    f = POWERS.get(id(p))
    return bool(f and f.get(key))


def reset_powers_if_new_game(act: Any) -> None:
    if STATE['act_id'] != id(act):
        STATE['act_id'] = id(act)
        POWERS.clear()
        STATE['bots'] = None


def set_flag(key: str, value: Any = None, label: str = '') -> None:
    """Toggle (value None) or set a flag on every targeted player."""
    act = need_game()
    if act is None:
        return
    reset_powers_if_new_game(act)
    tg = targets(act, alive_only=False)
    if not tg:
        say('no players in this game', (1.0, 0.7, 0.4))
        return
    # toggle by the first player's state so ALL go the same way
    cur = flags_of(tg[0]).get(key)
    new = (not cur) if value is None else value
    if value is not None and cur == value and not isinstance(value, bool):
        new = None                                   # same level -> off
    for p in tg:
        f = flags_of(p)
        if new is None or new is False:
            f.pop(key, None)
            f['spaz'] = 0                            # re-apply defaults
            _undo(p, key)
        else:
            f[key] = new
            f['spaz'] = 0
    state = 'OFF' if (new is None or new is False) else \
        ('ON' if new is True else str(new))
    say((label or key) + ': ' + state + '  [' + target_label() + ']',
        (0.6, 1.0, 0.7) if state != 'OFF' else (1.0, 0.8, 0.5))


def _undo(p: Any, key: str) -> None:
    """Best effort to switch a power off on a living character."""
    act = get_act()
    sp = spaz_of(p)
    if act is None or sp is None:
        return
    try:
        with ctx(act):
            n = sp.node
            if key == 'god':
                n.invincible = False
            elif key == 'fly':
                n.fly = False
            elif key == 'gloves':
                n.boxing_gloves = False
            elif key == 'hockey':
                n.hockey = False
            elif key == 'punch':
                sp._punch_power_scale = 1.2
            elif key == 'radius':
                sp.blast_radius = 2.0
            elif key in ('rainbow', 'color'):
                pass
            elif key == 'rank':
                clear_rank(p)
            elif key == 'infbomb':
                sp.set_bomb_count(1)
            elif key == 'mix':
                sp.bomb_type = sp.bomb_type_default
            elif key == 'bomb':
                sp.bomb_type = sp.bomb_type_default
    except Exception:
        pass


def is_flag_set_for_target(key: str, value: Any = True) -> bool:
    act = get_act()
    if act is None:
        return False
    tg = targets(act, alive_only=False)
    if not tg:
        return False
    return POWERS.get(id(tg[0]), {}).get(key) == value


# ----- appearance -----------------------------------------------------
def all_skins() -> list:
    names: list = []
    try:
        names = sorted(babase.app.classic.spaz_appearances.keys())
    except Exception:
        pass
    if not names:
        names = ['Spaz', 'Zoe', 'Snake Shadow', 'Kronk', 'Mel',
                 'Jack Morgan', 'Santa Claus', 'Frosty', 'Bernard',
                 'Pascal', 'Taobao Mascot', 'B-9000', 'Agent Johnson',
                 'Grumbledorf', 'Pixel', 'Bones', 'Easter Bunny',
                 'Wizard', 'Cyborg', 'Penguin', 'Bunny']
    return names


_TEXTURE_ATTRS = ('color_texture', 'color_mask_texture')
_MESH_ATTRS = ('head_mesh', 'torso_mesh', 'pelvis_mesh', 'upper_arm_mesh',
               'forearm_mesh', 'hand_mesh', 'upper_leg_mesh',
               'lower_leg_mesh', 'toes_mesh')


def apply_skin(sp: Any, name: str) -> bool:
    """Swap every body part + texture of a living character."""
    try:
        app = babase.app.classic.spaz_appearances[name]
    except Exception:
        return False
    n = sp.node
    ok = 0
    for attr in _TEXTURE_ATTRS:
        try:
            setattr(n, attr, bs.gettexture(getattr(app, attr)))
            ok += 1
        except Exception:
            pass
    for attr in _MESH_ATTRS:
        try:
            setattr(n, attr, bs.getmesh(getattr(app, attr)))
            ok += 1
        except Exception:
            pass
    try:
        n.style = app.style
    except Exception:
        pass
    return ok > 0


def apply_color(sp: Any, body: Sequence[float], light: Sequence[float]) -> None:
    try:
        sp.node.color = tuple(body)
        sp.node.highlight = tuple(light)
    except Exception:
        pass


# ----- spawning helpers -----------------------------------------------
def pos_near(p: Any, radius: float = 2.0, up: float = 1.0) -> tuple:
    sp = spaz_of(p)
    x, y, z = pos_of(sp) if sp is not None else (0.0, 2.0, 0.0)
    a = random.uniform(0, 6.283)
    r = random.uniform(radius * 0.6, radius)
    return (x + math.cos(a) * r, y + up, z + math.sin(a) * r)


def bounds(act: Any) -> tuple:
    """Playable box of the map: (xmin, ymin, zmin, xmax, ymax, zmax)."""
    try:
        b = act.map.get_def_bound_box('map_bounds')
        return tuple(float(c) for c in b)
    except Exception:
        return (-10.0, 0.0, -6.0, 10.0, 8.0, 6.0)


def rand_in_map(act: Any, y_extra: float = 0.0, shrink: float = 0.8) -> tuple:
    x0, y0, z0, x1, y1, z1 = bounds(act)
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    hx, hz = (x1 - x0) / 2.0 * shrink, (z1 - z0) / 2.0 * shrink
    return (cx + random.uniform(-hx, hx), max(y1, 6.0) + y_extra,
            cz + random.uniform(-hz, hz))


def make_bomb(kind: str, pos: Sequence[float],
              vel: Sequence[float] = (0, 0, 0), radius: float = 2.0,
              owner: Any = None, player: Any = None) -> Any:
    if Bomb is None:
        raise RuntimeError('Bomb class missing in this game version')
    kw: dict = {'position': tuple(pos), 'velocity': tuple(vel),
                'bomb_type': kind, 'blast_radius': radius}
    if player is not None:
        kw['source_player'] = player
    if owner is not None:
        kw['owner'] = owner
    return Bomb(**kw).autoretain()


def make_blast(kind: str, pos: Sequence[float], radius: float = 2.5,
               player: Any = None) -> Any:
    if Blast is None:
        raise RuntimeError('Blast class missing in this game version')
    kw: dict = {'position': tuple(pos), 'velocity': (0, 0, 0),
                'blast_radius': radius, 'blast_type': kind,
                'hit_type': 'explosion', 'hit_subtype': 'normal'}
    if player is not None:
        kw['source_player'] = player
    return Blast(**kw).autoretain()


def make_powerup(kind: str, pos: Sequence[float]) -> Any:
    if PowerupBox is None:
        raise RuntimeError('PowerupBox class missing in this game version')
    return PowerupBox(position=tuple(pos), poweruptype=kind,
                      expire=False).autoretain()


def impulse(sp: Any, direction: Sequence[float], mag: float) -> None:
    """Push a character (same call the game uses for explosions)."""
    try:
        p = sp.node.position
        d = direction
        sp.node.handlemessage('impulse', p[0], p[1], p[2], d[0], d[1], d[2],
                              mag, 0.0, 0.0, 0, d[0], d[1], d[2])
    except Exception:
        pass


# =====================================================================
#  THE ENGINE TICK  (20 times a second, only runs while powers exist)
# =====================================================================
SPEED_POWER = [1.0]                      # global strength knob (LOOK tab)


def apply_once(p: Any, sp: Any, f: dict) -> None:
    """Things that only need setting when the character is (re)spawned."""
    n = sp.node
    if f.get('gloves'):
        n.boxing_gloves = True
    if f.get('hockey'):
        n.hockey = True
    if f.get('punch'):
        sp._punch_power_scale = 1.2 * float(f['punch'])
    if f.get('radius'):
        sp.blast_radius = 2.0 * float(f['radius'])
    if f.get('infbomb'):
        sp.set_bomb_count(int(f.get('infbomb_n', 40)))
    if f.get('bomb') in BOMB_KEYS:
        sp.bomb_type = f['bomb']
    if f.get('skin'):
        apply_skin(sp, str(f['skin']))
    if f.get('color') and not f.get('rainbow'):
        body, light = f['color']
        apply_color(sp, body, light)
    if f.get('god'):
        n.invincible = True
    if f.get('fly'):
        try:
            n.fly = True
        except Exception:
            pass
    if f.get('rank'):
        try:
            attach_rank(p, sp, str(f['rank']))
        except Exception:
            pass


def tick_player(p: Any, sp: Any, f: dict, t: float, k: int) -> None:
    n = sp.node
    pos = pos_of(sp)
    # --- god mode: cannot die, cannot fall out of the world
    if f.get('god'):
        try:
            n.invincible = True
            n.hurt = 0.0
            sp.hitpoints = sp.hitpoints_max
        except Exception:
            pass
        if pos[1] > 0.4:
            f['safe'] = pos
        elif pos[1] < -3.0 and f.get('safe'):
            try:
                n.position = f['safe'] if isinstance(f['safe'], tuple) \
                    else (0.0, 3.0, 0.0)
            except Exception:
                pass
    # --- speed boost: step the body forward along its running direction
    #     (position stepping = reliable; x2 means twice the distance)
    lvl = int(f.get('speed', 0) or 0)
    if lvl > 1:
        try:
            v = n.velocity
            hs = math.hypot(v[0], v[2])
            held = abs(float(n.move_left_right)) + abs(float(n.move_up_down))
            if hs > 0.6 and held > 0.1:
                step = 0.05 * (lvl - 1) * SPEED_POWER[0]
                n.position = (pos[0] + v[0] * step, pos[1],
                              pos[2] + v[2] * step)
        except Exception:
            pass
    # --- 3D flight: jump = up, punch = down, otherwise HOVER in place
    if f.get('fly'):
        try:
            up = bool(n.jump_pressed)
            down = bool(n.punch_pressed)
            fy = float(f.get('fy', pos[1]))
            if up:
                fy += 0.30 * SPEED_POWER[0]
            elif down:
                fy -= 0.30 * SPEED_POWER[0]
            fy = clamp(fy, -1.0, 60.0)
            if not up and not down and abs(fy - pos[1]) > 3.0:
                fy = pos[1]                       # got pushed: re-anchor
            f['fy'] = fy
            n.position = (pos[0], fy, pos[2])
            v = n.velocity
            hs = math.hypot(v[0], v[2])
            held = abs(float(n.move_left_right)) + abs(float(n.move_up_down))
            if hs > 0.6 and held > 0.1:          # fly forward faster
                step = 0.05 * 1.2 * SPEED_POWER[0]
                n.position = (pos[0] + v[0] * step, fy, pos[2] + v[2] * step)
        except Exception:
            pass
    # --- high jump (when not flying)
    elif f.get('jump'):
        try:
            if bool(n.jump_pressed) and pos[1] < 2.4:
                f['rise'] = 6
            if f.get('rise', 0) > 0:
                f['rise'] -= 1
                n.position = (pos[0], pos[1] + 0.35 * float(f['jump']),
                              pos[2])
        except Exception:
            pass
    # --- infinite bombs
    if f.get('infbomb') and k % 10 == 0:
        try:
            if sp.bomb_count < 3:
                sp.set_bomb_count(int(f.get('infbomb_n', 40)))
        except Exception:
            pass
    # --- random bomb mix
    if f.get('mix') and k % 4 == 0:
        try:
            sp.bomb_type = random.choice(BOMB_KEYS)
        except Exception:
            pass
    # --- shield renewal
    if f.get('shield') and k % 60 == 0:
        try:
            if getattr(sp, 'shield', None) is None:
                sp.equip_shields()
        except Exception:
            pass
    # --- regeneration
    if f.get('regen') and k % 40 == 0:
        try:
            if sp.hitpoints < sp.hitpoints_max:
                sp.handlemessage(bs.PowerupMessage('health'))
        except Exception:
            pass
    # --- rainbow body
    if f.get('rainbow'):
        try:
            n.color = rainbow(t * 0.7)
            n.highlight = rainbow(t * 0.7 + 0.5)
        except Exception:
            pass
    # --- rank: sparkles around the crown
    if f.get('rank') and RANK_FX['sparks'] and k % 8 == 0:
        try:
            bs.emitfx(position=(pos[0], pos[1] + 1.6 + RANK_FX['y'], pos[2]),
                      velocity=(0, 0.6, 0), count=3, scale=0.5, spread=0.5,
                      chunk_type='spark')
        except Exception:
            pass
    # --- trail of particles
    kind = f.get('trail')
    if kind and k % 2 == 0:
        try:
            bs.emitfx(position=pos, velocity=(0, 1.5, 0), count=5,
                      scale=0.9, spread=0.3, chunk_type=kind)
        except Exception:
            pass
    # --- bomb aura: a bomb every 1.2 s around the character
    aura = f.get('aura')
    if aura and k % 24 == 0:
        try:
            a = random.uniform(0, 6.283)
            make_bomb(aura, (pos[0] + math.cos(a) * 2.5, pos[1] + 0.8,
                             pos[2] + math.sin(a) * 2.5), (0, 0, 0),
                      2.0, sp.node, p)
        except Exception:
            pass
    # --- TNT / mine trail: drops one behind you every 2 s
    trail_b = f.get('bombtrail')
    if trail_b and k % 40 == 0:
        try:
            make_bomb(trail_b, (pos[0], pos[1] + 0.6, pos[2]), (0, 0, 0),
                      2.0, sp.node, p)
        except Exception:
            pass
    # --- bomb fountain: shoots bombs up from the head
    if f.get('fountain') and k % 12 == 0:
        try:
            make_bomb(str(f['fountain']),
                      (pos[0], pos[1] + 2.0, pos[2]),
                      (random.uniform(-3, 3), random.uniform(6, 11),
                       random.uniform(-3, 3)), 2.0, sp.node, p)
        except Exception:
            pass


EX: dict = {}          # extra always-on helpers (see p3g)


def engine_tick() -> None:
    STATE['tick'] += 1
    if not POWERS and not any(GLOBAL.values()) and \
            not any(EX.values()) and not CFG.get('auto_rank') and \
            not CFG.get('rank_holders'):
        return
    act = get_act()
    if act is None:
        return
    reset_powers_if_new_game(act)
    k = STATE['tick']
    t = time.time()
    try:
        ctxm = act.context
    except Exception:
        ctxm = _NoCtx()
    with ctxm:
        try:
            global_tick(act, k, t)
        except Exception:
            pass
        try:
            extra_tick(act, k, t)
        except Exception:
            pass
        auto = CFG.get('auto_rank')
        for p in players_of(act):
            f = POWERS.get(id(p))
            if not f and auto and is_local(p):
                f = flags_of(p)
                f['rank'] = auto
            if not f:
                continue
            sp = spaz_of(p)
            if sp is None:
                f['spaz'] = 0
                continue
            try:
                if f.get('spaz') != id(sp):          # new body -> re-apply
                    f['spaz'] = id(sp)
                    apply_once(p, sp, f)
                tick_player(p, sp, f, t, k)
            except Exception:
                pass



# =====================================================================
#  ONE-SHOT ACTIONS
# =====================================================================
def pick(act: Any, which: str = 'target') -> list:
    """which: target | all | others | me | dead"""
    allp = players_of(act)
    if which == 'all':
        return [p for p in allp if spaz_of(p) is not None]
    if which == 'others':
        return [p for p in allp if not is_local(p) and spaz_of(p)]
    if which == 'me':
        return [p for p in allp if is_local(p) and spaz_of(p)]
    if which == 'dead':
        return [p for p in allp if spaz_of(p) is None]
    return targets(act)


def lift(sp: Any, height: float, steps: int = 14) -> None:
    """Rise `height` units in `steps` small hops (a smooth launch)."""
    per = height / float(steps)
    for i in range(steps):
        def hop(sp: Any = sp) -> None:
            try:
                if sp.node and sp.node.exists():
                    x, y, z = sp.node.position
                    sp.node.position = (x, y + per, z)
            except Exception:
                pass
        bs.timer(0.03 * i, hop)


def later(delay: float, fn: Callable) -> None:
    try:
        bs.timer(delay, fn)
    except Exception:
        pass


# ----- group / life ---------------------------------------------------
@game
def a_kill(act: Any, which: str = 'target') -> None:
    tg = pick(act, which)
    for p in tg:
        sp = spaz_of(p)
        if sp is not None:
            try:
                sp.node.invincible = False
            except Exception:
                pass
            sp.handlemessage(bs.DieMessage())
    count_msg('killed', len(tg))


@game
def a_revive(act: Any, which: str = 'dead') -> None:
    n = 0
    for p in pick(act, 'dead' if which == 'dead' else which):
        try:
            if spaz_of(p) is None:
                act.spawn_player(p)
                n += 1
        except Exception:
            pass
    say('revived (' + str(n) + ')', (0.6, 1.0, 0.7))


@game
def a_respawn(act: Any, which: str = 'target') -> None:
    n = 0
    for p in players_of(act) if which == 'all' else (targets(act, False)):
        try:
            sp = spaz_of(p)
            if sp is not None:
                sp.handlemessage(bs.DieMessage(immediate=True))
            later(0.4, PCall(act.spawn_player, p))
            n += 1
        except Exception:
            pass
    say('respawn (' + str(n) + ')', (0.6, 1.0, 0.7))


@game
def a_heal(act: Any, which: str = 'target') -> None:
    tg = pick(act, which)
    for p in tg:
        sp = spaz_of(p)
        try:
            sp.hitpoints = sp.hitpoints_max
            sp.node.hurt = 0.0
            sp.handlemessage(bs.PowerupMessage('health'))
        except Exception:
            pass
    count_msg('healed', len(tg))


@game
def a_freeze(act: Any, which: str = 'target', thaw: bool = False) -> None:
    tg = pick(act, which)
    for p in tg:
        sp = spaz_of(p)
        try:
            sp.handlemessage(bs.ThawMessage() if thaw
                             else bs.FreezeMessage())
        except Exception:
            pass
    count_msg('thawed' if thaw else 'frozen', len(tg))


@game
def a_launch(act: Any, which: str = 'target', height: float = 14.0) -> None:
    tg = pick(act, which)
    for p in tg:
        lift(spaz_of(p), height)
    count_msg('launched', len(tg))


@game
def a_curse(act: Any, which: str = 'target') -> None:
    tg = pick(act, which)
    for p in tg:
        try:
            spaz_of(p).curse()
        except Exception:
            pass
    count_msg('cursed', len(tg))


@game
def a_powerup(act: Any, kind: str, which: str = 'target') -> None:
    tg = pick(act, which)
    for p in tg:
        try:
            spaz_of(p).handlemessage(bs.PowerupMessage(kind))
        except Exception:
            pass
    count_msg('power-up ' + kind, len(tg))


@game
def a_random_powerup(act: Any, which: str = 'target') -> None:
    tg = pick(act, which)
    for p in tg:
        try:
            spaz_of(p).handlemessage(
                bs.PowerupMessage(random.choice(POWERUPS)[0]))
        except Exception:
            pass
    count_msg('random power-up', len(tg))


@game
def a_shield(act: Any, which: str = 'target') -> None:
    tg = pick(act, which)
    for p in tg:
        try:
            spaz_of(p).equip_shields()
        except Exception:
            pass
    count_msg('shield', len(tg))


@game
def a_gather(act: Any, scatter: bool = False) -> None:
    me = pick(act, 'me')
    if not me and not scatter:
        say('no local player found', (1.0, 0.7, 0.4))
        return
    c = pos_of(spaz_of(me[0])) if me else (0.0, 3.0, 0.0)
    tg = [p for p in pick(act, 'all') if p not in me]
    for i, p in enumerate(tg):
        try:
            if scatter:
                q = rand_in_map(act, 0.0, 0.7)
                spaz_of(p).node.position = (q[0], 4.0, q[2])
            else:
                a = 6.283 * i / max(1, len(tg))
                spaz_of(p).node.position = (c[0] + math.cos(a) * 2.2,
                                            c[1] + 0.5,
                                            c[2] + math.sin(a) * 2.2)
        except Exception:
            pass
    count_msg('scattered' if scatter else 'gathered', len(tg))


@game
def a_teleport_me_to(act: Any, index: int) -> None:
    me = pick(act, 'me')
    others = [p for p in pick(act, 'all') if p not in me]
    if not me or not others:
        say('need me + another player', (1.0, 0.7, 0.4))
        return
    q = pos_of(spaz_of(others[index % len(others)]))
    spaz_of(me[0]).node.position = (q[0] + 1.5, q[1] + 1.0, q[2])
    say('teleported', (0.6, 1.0, 0.7))


@game
def a_swap(act: Any) -> None:
    ps = pick(act, 'all')
    if len(ps) < 2:
        say('need 2+ players', (1.0, 0.7, 0.4))
        return
    pts = [pos_of(spaz_of(p)) for p in ps]
    pts = pts[1:] + pts[:1]
    for p, q in zip(ps, pts):
        try:
            spaz_of(p).node.position = (q[0], q[1] + 0.5, q[2])
        except Exception:
            pass
    say('swapped places (' + str(len(ps)) + ')', (0.6, 1.0, 0.7))


@game
def a_spin(act: Any, which: str = 'target') -> None:
    tg = pick(act, which)
    for p in tg:
        sp = spaz_of(p)
        for i in range(24):
            def hop(sp: Any = sp, i: int = i) -> None:
                try:
                    x, y, z = sp.node.position
                    a = i * 0.5
                    sp.node.position = (x + math.cos(a) * 0.4, y + 0.05,
                                        z + math.sin(a) * 0.4)
                except Exception:
                    pass
            later(0.04 * i, hop)
    count_msg('spin', len(tg))


# ----- skins / colours ------------------------------------------------
@game
def a_skin(act: Any, name: str) -> None:
    reset_powers_if_new_game(act)
    tg = targets(act)
    for p in tg:
        flags_of(p)['skin'] = name
        flags_of(p)['spaz'] = 0
    count_msg('skin ' + name, len(tg))


@game
def a_skin_random(act: Any) -> None:
    reset_powers_if_new_game(act)
    names = all_skins()
    tg = targets(act)
    for p in tg:
        flags_of(p)['skin'] = random.choice(names)
        flags_of(p)['spaz'] = 0
    count_msg('random skins', len(tg))


@game
def a_skin_restore(act: Any) -> None:
    reset_powers_if_new_game(act)
    tg = targets(act)
    for p in tg:
        f = flags_of(p)
        f.pop('skin', None)
        f.pop('color', None)
        f.pop('rainbow', None)
        sp = spaz_of(p)
        try:
            apply_skin(sp, str(p.character))
            apply_color(sp, p.color, p.highlight)
        except Exception:
            pass
    count_msg('original look', len(tg))


@game
def a_color(act: Any, idx: int, rand: bool = False) -> None:
    reset_powers_if_new_game(act)
    tg = targets(act)
    for p in tg:
        f = flags_of(p)
        f.pop('rainbow', None)
        if rand:
            body = rainbow(random.random(), 0.9, 1.0)
            light = rainbow(random.random(), 0.5, 1.0)
        else:
            body = PALETTE[idx][1]
            light = tuple(clamp(c * 0.6 + 0.4, 0.0, 1.0) for c in body)
        f['color'] = (body, light)
        f['spaz'] = 0
    count_msg('colour ' + ('random' if rand else PALETTE[idx][0]), len(tg))


@game
def a_color_pair(act: Any, i: int, j: int) -> None:
    reset_powers_if_new_game(act)
    tg = targets(act)
    for p in tg:
        f = flags_of(p)
        f.pop('rainbow', None)
        f['color'] = (PALETTE[i][1], PALETTE[j][1])
        f['spaz'] = 0
    count_msg('colour ' + PALETTE[i][0] + '/' + PALETTE[j][0], len(tg))


# ----- bombs ----------------------------------------------------------
def set_bomb_loadout(kind: str) -> None:
    set_flag('bomb', kind, 'bombs: ' + kind)


def set_bomb_count(n: int) -> None:
    act = need_game()
    if act is None:
        return
    reset_powers_if_new_game(act)
    tg = targets(act, alive_only=False)
    for p in tg:
        f = flags_of(p)
        f['infbomb'] = True
        f['infbomb_n'] = n
        f['spaz'] = 0
    say('bomb count ' + str(n) + '  [' + target_label() + ']',
        (0.6, 1.0, 0.7))


# ----- spawn at the target -------------------------------------------
@game
def a_spawn_bomb(act: Any, kind: str, n: int = 1, up: float = 1.5,
                 radius: float = 2.0) -> None:
    tg = targets(act)
    for p in tg:
        for i in range(n):
            pos = pos_near(p, 1.0 + 0.6 * n ** 0.5, up)
            later(0.12 * i, PCall(make_bomb, kind, pos, (0, 0, 0),
                                    radius, None, p))
    count_msg('spawned ' + str(n) + 'x ' + kind, len(tg))


@game
def a_spawn_tnt_pile(act: Any, size: int = 3) -> None:
    tg = targets(act)
    for p in tg:
        x, y, z = pos_of(spaz_of(p))
        for i in range(size):
            for j in range(size):
                make_bomb('tnt', (x + 3 + i * 1.1, y + 0.6, z + (
                    j - size / 2.0) * 1.1), (0, 0, 0), 2.0, None, p)
    count_msg('TNT pile ' + str(size) + 'x' + str(size), len(tg))


@game
def a_spawn_wall(act: Any, kind: str = 'tnt') -> None:
    tg = targets(act)
    for p in tg:
        x, y, z = pos_of(spaz_of(p))
        for i in range(9):
            make_bomb(kind, (x - 4.4 + i * 1.1, y + 0.6, z + 4.0),
                      (0, 0, 0), 2.0, None, p)
    count_msg('wall of ' + kind, len(tg))


@game
def a_spawn_blast(act: Any, kind: str, radius: float = 2.5) -> None:
    tg = targets(act)
    for p in tg:
        make_blast(kind, pos_of(spaz_of(p)), radius, p)
    count_msg('blast ' + kind, len(tg))


@game
def a_spawn_powerup(act: Any, kind: str, n: int = 1) -> None:
    tg = targets(act)
    for p in tg:
        for i in range(n):
            make_powerup(kind, pos_near(p, 2.5, 0.8))
    count_msg('box ' + kind, len(tg))


@game
def a_spawn_all_powerups(act: Any) -> None:
    tg = targets(act)
    for p in tg:
        for i, (kind, _) in enumerate(POWERUPS):
            a = 6.283 * i / len(POWERUPS)
            x, y, z = pos_of(spaz_of(p))
            make_powerup(kind, (x + math.cos(a) * 3, y + 0.8,
                                z + math.sin(a) * 3))
    count_msg('all power-up boxes', len(tg))


@game
def a_mine_field(act: Any, kind: str = 'land_mine') -> None:
    x0, y0, z0, x1, y1, z1 = bounds(act)
    for i in range(18):
        make_bomb(kind, (random.uniform(x0 * 0.7, x1 * 0.7), 2.0,
                         random.uniform(z0 * 0.7, z1 * 0.7)))
    say('mine field (' + kind + ')', (0.6, 1.0, 0.7))


# ----- bots -----------------------------------------------------------
BOT_NAMES = ['BomberBot', 'BomberBotPro', 'BomberBotProShielded',
             'BrawlerBot', 'BrawlerBotPro', 'BrawlerBotProShielded',
             'TriggerBot', 'TriggerBotPro', 'TriggerBotProShielded',
             'ChargerBot', 'ChargerBotPro', 'ChargerBotProShielded',
             'ExplodeyBot', 'StickyBot', 'BouncyBot']


def bot_classes() -> list:
    out = []
    if _sb is None:
        return out
    for n in BOT_NAMES:
        c = getattr(_sb, n, None)
        if c is not None:
            out.append((n, c))
    return out


def bot_set(act: Any) -> Any:
    if STATE.get('bots') is None and _sb is not None:
        STATE['bots'] = _sb.SpazBotSet()
    return STATE.get('bots')


@game
def a_spawn_bot(act: Any, name: str, n: int = 1) -> None:
    cls = getattr(_sb, name, None)
    if cls is None:
        say('bot class missing: ' + name, (1.0, 0.5, 0.4))
        return
    bots = bot_set(act)
    tg = targets(act) or pick(act, 'all')
    for i in range(n):
        if tg:
            pos = pos_near(tg[i % len(tg)], 6.0, 0.5)
        else:
            pos = rand_in_map(act)
            pos = (pos[0], 3.0, pos[2])
        bots.spawn_bot(cls, pos=pos, spawn_time=0.4)
    try:
        bots.start_moving()
    except Exception:
        pass
    say(name + ' x' + str(n), (0.6, 1.0, 0.7))


@game
def a_kill_bots(act: Any) -> None:
    bots = STATE.get('bots')
    n = 0
    try:
        for b in list(bots.get_living_bots()):
            b.handlemessage(bs.DieMessage())
            n += 1
    except Exception:
        pass
    say('bots killed (' + str(n) + ')', (0.6, 1.0, 0.7))


@game
def a_bot_mix(act: Any) -> None:
    cl = bot_classes()
    if not cl:
        say('no bot classes found', (1.0, 0.5, 0.4))
        return
    bots = bot_set(act)
    for i in range(8):
        name, cls = random.choice(cl)
        q = rand_in_map(act)
        bots.spawn_bot(cls, pos=(q[0], 3.0, q[2]), spawn_time=0.3 * i)
    try:
        bots.start_moving()
    except Exception:
        pass
    say('bot party (8)', (0.6, 1.0, 0.7))


# ----- world ----------------------------------------------------------
@game
def a_world(act: Any, idx: int) -> None:
    name, tint, amb, vo, vi = WORLDS[idx]
    g = act.globalsnode
    g.tint = tint
    g.ambient_color = amb
    g.vignette_outer = vo
    g.vignette_inner = vi
    say('light: ' + name, (0.6, 1.0, 0.7))


@game
def a_slowmo(act: Any, force: Any = None) -> None:
    g = act.globalsnode
    g.slow_motion = (not g.slow_motion) if force is None else bool(force)
    say('slow motion ' + ('ON' if g.slow_motion else 'OFF'),
        (0.6, 1.0, 0.7))


@game
def a_camera(act: Any, mode: str) -> None:
    act.globalsnode.camera_mode = mode
    say('camera: ' + mode, (0.6, 1.0, 0.7))


@game
def a_vignette(act: Any, strong: bool) -> None:
    g = act.globalsnode
    if strong:
        g.vignette_outer = (0.1, 0.1, 0.1)
        g.vignette_inner = (0.5, 0.5, 0.5)
    else:
        g.vignette_outer = (0.7, 0.7, 0.7)
        g.vignette_inner = (1.0, 1.0, 1.0)
    say('vignette ' + ('strong' if strong else 'soft'), (0.6, 1.0, 0.7))


@game
def a_end_game(act: Any) -> None:
    act.end_game()
    say('ending the round...', (1.0, 0.8, 0.4))


# ----- chaos ----------------------------------------------------------
def _rain(act: Any, kind: str, n: int, dur: float, meteor: bool = False,
          target: Any = None) -> None:
    for i in range(n):
        def drop(i: int = i) -> None:
            try:
                if target is not None:
                    sp = spaz_of(target)
                    if sp is None:
                        return
                    x, y, z = pos_of(sp)
                    pos = (x + random.uniform(-3, 3), y + 12,
                           z + random.uniform(-3, 3))
                else:
                    pos = rand_in_map(act, random.uniform(0, 4))
                k = random.choice(BOMB_KEYS) if kind == 'mix' else kind
                vel = (random.uniform(-6, 6), -22, random.uniform(-6, 6)) \
                    if meteor else (0, 0, 0)
                make_bomb(k, pos, vel, 2.0)
            except Exception:
                pass
        later(dur * i / float(n), drop)


@game
def a_rain(act: Any, kind: str, n: int = 40, dur: float = 12.0,
           meteor: bool = False) -> None:
    _rain(act, kind, n, dur, meteor)
    say(('meteors ' if meteor else 'rain ') + kind + ' x' + str(n),
        (0.6, 1.0, 0.7))


@game
def a_rain_on_target(act: Any, kind: str = 'mix', n: int = 30) -> None:
    tg = targets(act)
    for p in tg:
        _rain(act, kind, n, 8.0, False, p)
    count_msg('rain on target', len(tg))


@game
def a_carpet(act: Any, kind: str = 'normal') -> None:
    x0, y0, z0, x1, y1, z1 = bounds(act)
    zc = random.uniform(z0 * 0.6, z1 * 0.6)
    n = 24
    for i in range(n):
        x = x0 * 0.9 + (x1 - x0) * 0.9 * i / float(n - 1)
        later(0.08 * i, PCall(make_bomb, kind, (x, 7.0, zc), (0, -6, 0)))
    say('carpet ' + kind, (0.6, 1.0, 0.7))


@game
def a_ring(act: Any, kind: str = 'mix', n: int = 12) -> None:
    tg = targets(act)
    for p in tg:
        x, y, z = pos_of(spaz_of(p))
        for i in range(n):
            a = 6.283 * i / n
            k = random.choice(BOMB_KEYS) if kind == 'mix' else kind
            later(0.05 * i, PCall(make_bomb, k, (
                x + math.cos(a) * 4.0, y + 2.0, z + math.sin(a) * 4.0),
                (0, 0, 0), 2.0, None, p))
    count_msg('ring of ' + kind, len(tg))


@game
def a_fountain(act: Any, kind: str = 'mix') -> None:
    tg = targets(act)
    for p in tg:
        x, y, z = pos_of(spaz_of(p))
        for i in range(20):
            k = random.choice(BOMB_KEYS) if kind == 'mix' else kind
            later(0.15 * i, PCall(make_bomb, k, (x, y + 1.5, z), (
                random.uniform(-5, 5), random.uniform(8, 14),
                random.uniform(-5, 5)), 2.0, None, p))
    count_msg('fountain', len(tg))


@game
def a_nuke(act: Any) -> None:
    x0, y0, z0, x1, y1, z1 = bounds(act)
    c = ((x0 + x1) / 2.0, 1.5, (z0 + z1) / 2.0)
    make_blast('tnt', c, 14.0)
    for i in range(8):
        a = 6.283 * i / 8.0
        later(0.2 + 0.05 * i, PCall(make_blast, 'normal', (
            c[0] + math.cos(a) * 6, 1.5, c[2] + math.sin(a) * 6), 6.0))
    say('NUKE!', (1.0, 0.4, 0.3))


@game
def a_earthquake(act: Any) -> None:
    ps = pick(act, 'all')
    for i in range(30):
        def shake() -> None:
            for p in ps:
                sp = spaz_of(p)
                if sp is not None:
                    x, y, z = pos_of(sp)
                    sp.node.position = (x + random.uniform(-0.5, 0.5),
                                        y + random.uniform(0, 0.4),
                                        z + random.uniform(-0.5, 0.5))
        later(0.1 * i, shake)
    say('earthquake', (1.0, 0.8, 0.4))


@game
def a_tornado(act: Any) -> None:
    ps = pick(act, 'all')
    x0, y0, z0, x1, y1, z1 = bounds(act)
    c = ((x0 + x1) / 2.0, (z0 + z1) / 2.0)
    for i in range(80):
        def swirl(i: int = i) -> None:
            for j, p in enumerate(ps):
                sp = spaz_of(p)
                if sp is None:
                    continue
                a = i * 0.25 + j * 1.3
                r = 3.0 + 0.04 * i
                sp.node.position = (c[0] + math.cos(a) * r,
                                    1.0 + (i % 40) * 0.12,
                                    c[1] + math.sin(a) * r)
        later(0.06 * i, swirl)
    say('tornado', (1.0, 0.8, 0.4))


@game
def a_airstrike(act: Any) -> None:
    tg = targets(act)
    for p in tg:
        x, y, z = pos_of(spaz_of(p))
        for i in range(10):
            later(0.12 * i, PCall(make_bomb, 'impact', (
                x + random.uniform(-2, 2), y + 14, z + random.uniform(-2, 2)),
                (0, -14, 0), 2.0, None, p))
    count_msg('air strike', len(tg))


@game
def a_chain_tnt(act: Any) -> None:
    x0, y0, z0, x1, y1, z1 = bounds(act)
    for i in range(14):
        make_bomb('tnt', (x0 * 0.8 + (x1 - x0) * 0.8 * i / 13.0, 1.0, 0.0))
    say('TNT chain', (1.0, 0.8, 0.4))


# =====================================================================
#  THE CATALOG   (tab, key, label, function, tip, on-state)
# =====================================================================
class Item:
    def __init__(self, tab: str, key: str, label: str, fn: Callable,
                 tip: str = '', on: Callable | None = None,
                 color: tuple | None = None, confirm: bool = False):
        self.tab = tab
        self.key = key
        self.label = label
        self.fn = fn
        self.tip = tip
        self.on = on
        self.color = color
        self.confirm = confirm


CATALOG: list = []
BY_KEY: dict = {}
SPAWN_N = [1]                       # how many bombs the DROP buttons make
HISTORY: list = []                  # last pressed item keys
TABS: list = [('players', 'PLAYERS'), ('bombs', 'BOMBS'),
              ('skins', 'SKINS'), ('colors', 'COLORS'),
              ('spawn', 'SPAWN'), ('bots', 'BOTS'), ('aflight', 'AUTOMATED FLIGHT'), ('world', 'WORLD'),
              ('chaos', 'CHAOS'), ('group', 'GROUP'),
              ('cards', 'PLAYER CARDS'), ('combos', 'COMBOS'),
              ('builds', 'MY BUILDS'), ('rankhold', 'RANK HOLDERS'), ('ranks', 'CROWNS'),
              ('cmds', 'COMMANDS'),
              ('say', 'TEXT'), ('auto', 'MACRO / LOOP'),
              ('sounds', 'SOUNDS'), ('effects', 'EFFECTS'), ('powerups', 'POWERUPS'),
              ('emotes', 'EMOTES'), ('teleport', 'TELEPORT'),
              ('camera', 'CAMERA'), ('volumes', 'PLAYER SIZES'), ('chat2', 'CHAT V2'),
              ('music', 'MUSIC'), ('tints', 'TINTS'), ('names', 'NAMES'),
              ('classes', 'CLASSES'), ('arsenal', 'ARSENAL'),
              ('squads', 'SQUADS'), ('health', 'HEALTH'), ('announce', 'ANNOUNCE'),
              ('vol_world', 'WORLD SIZES'), ('shapes', 'SHAPES'),
              ('disasters', 'DISASTERS'), ('admin', 'ADMIN'),
              ('fun', 'FUN'), ('map', 'MAP'),
              ('info', 'INFO'), ('quick', 'QUICK SET'), ('look', 'LOOK'),
              ('guide', 'GUIDE')]


def reg(tab: str, key: str, label: str, fn: Callable, tip: str = '',
        on: Callable | None = None, color: tuple | None = None,
        confirm: bool = False) -> None:
    it = Item(tab, key, label, fn, tip, on, color, confirm)
    CATALOG.append(it)
    BY_KEY[key] = it


def tog(tab: str, key: str, label: str, flag: str, tip: str) -> None:
    reg(tab, key, label, lambda: set_flag(flag, None, label), tip,
        lambda: is_flag_set_for_target(flag, True))


def lvl(tab: str, key: str, label: str, flag: str, value: Any,
        tip: str) -> None:
    reg(tab, key, label, lambda: set_flag(flag, value, label), tip,
        lambda: is_flag_set_for_target(flag, value))


def build_catalog() -> None:
    del CATALOG[:]
    BY_KEY.clear()
    P = 'players'
    tog(P, 'god', 'GOD MODE (no death)', 'god',
        'Cannot die, cannot be hurt, cannot fall out of the map.')
    tog(P, 'fly', '3D FLY', 'fly',
        'Jump = up, punch = down, release = hover. Move to fly forward.')
    for v in SPEED_LEVELS:
        lvl(P, 'speed' + str(v), 'SPEED x' + str(v), 'speed', v,
            'Runs ' + str(v) + ' times faster (tap again = off).')
    tog(P, 'infbomb', 'INFINITE BOMBS', 'infbomb',
        'Never run out of bombs (40 at once).')
    tog(P, 'mix', 'ALL BOMB TYPES (mix)', 'mix',
        'Every throw is a random type: normal, ice, sticky, impact, '
        'mine, TNT.')
    for v in (2, 4, 8, 16):
        lvl(P, 'punch' + str(v), 'MEGA PUNCH x' + str(v), 'punch', v,
            'Punch power x' + str(v) + '.')
    tog(P, 'gloves', 'Boxing gloves', 'gloves', 'Permanent gloves.')
    tog(P, 'shield', 'Auto shield', 'shield',
        'A new shield whenever the old one is gone.')
    tog(P, 'hockey', 'Hockey slide', 'hockey', 'Slippery like ice.')
    tog(P, 'regen', 'Regeneration', 'regen', 'Heals itself.')
    for v in (1, 2, 4):
        lvl(P, 'jump' + str(v), 'HIGH JUMP x' + str(v), 'jump', v,
            'Jump much higher.')
    tog(P, 'rainbow', 'Rainbow body', 'rainbow', 'Colour cycles.')
    for k in TRAIL_KINDS:
        lvl(P, 'trail_' + k, 'Trail: ' + k, 'trail', k,
            'Particles behind the character.')
    for k, lab, _ in BOMB_TYPES:
        lvl(P, 'aura_' + k, 'Aura: ' + lab, 'aura', k,
            'A ' + lab + ' bomb every 1.2 s around you.')
    for k in ('tnt', 'land_mine', 'normal', 'ice', 'sticky'):
        lvl(P, 'btrail_' + k, 'Drop ' + k + ' trail', 'bombtrail', k,
            'Leaves a ' + k + ' behind every 2 s.')
    for k in ('normal', 'tnt', 'mix'):
        lvl(P, 'fount_' + k, 'Fountain: ' + k, 'fountain', k,
            'Shoots bombs up from your head.')
    reg(P, 'clear_powers', 'CLEAR ALL POWERS', a_clear_powers,
        'Switch every power off for the target.', color=(0.7, 0.2, 0.2))

    B = 'bombs'
    for k, lab, col in BOMB_TYPES:
        lvl(B, 'load_' + k, 'Throw: ' + lab, 'bomb', k,
            'Your bombs become ' + lab + '.')
    tog(B, 'mix_b', 'Random mix', 'mix', 'Random type every throw.')
    tog(B, 'infbomb_b', 'Infinite count', 'infbomb', '40 bombs.')
    for n in (3, 5, 10, 20, 40, 99):
        reg(B, 'count' + str(n), 'Bomb count ' + str(n),
            lambda n=n: set_bomb_count(n), 'Carry ' + str(n) + ' bombs.')
    for v in RADIUS_LEVELS:
        lvl(B, 'rad' + str(v), 'Blast size x' + str(v), 'radius', v,
            'Bigger explosions (x' + str(v) + ').')
    for k, lab, _ in BOMB_TYPES:
        reg(B, 'give_' + k, 'Drop 1 ' + lab,
            lambda k=k: a_spawn_bomb(k, 1), 'One ' + lab + ' bomb now.')

    reg('skins', 'skin_rand', 'RANDOM SKIN', lambda: a_skin_random(),
        'A random character for each target.')
    reg('skins', 'skin_back', 'BACK TO MY SKIN', lambda: a_skin_restore(),
        'Original character + colours.', color=(0.7, 0.4, 0.2))

    C = 'colors'
    for i, (n, rgb) in enumerate(PALETTE):
        reg(C, 'col_' + n, n, lambda i=i: a_color(i), 'Body colour ' + n,
            color=tuple(c * 0.8 for c in rgb))
    reg(C, 'col_rand', 'RANDOM colour', lambda: a_color(0, True),
        'Random body + highlight.')
    tog(C, 'rainbow_c', 'RAINBOW cycle', 'rainbow', 'Animated colours.')
    for i, j in ((0, 14), (8, 19), (10, 13), (4, 2), (6, 11), (17, 0),
                 (14, 8), (19, 17)):
        reg(C, 'pair_%d_%d' % (i, j),
            PALETTE[i][0] + '/' + PALETTE[j][0],
            lambda i=i, j=j: a_color_pair(i, j), 'Body / highlight pair.')

    S = 'spawn'
    for k, lab, col in BOMB_TYPES:
        reg(S, 'drop_' + k, 'Drop ' + lab,
            lambda k=k: a_spawn_bomb(k, SPAWN_N[0]),
            'Amount x' + 'N (see the amount buttons).', color=tuple(
                c * 0.6 for c in col))
    for n in (1, 3, 5, 10, 25):
        reg(S, 'amt%d' % n, 'AMOUNT x%d' % n,
            lambda n=n: SPAWN_N.__setitem__(0, n),
            'How many bombs the DROP buttons create.',
            lambda n=n: SPAWN_N[0] == n, (0.3, 0.3, 0.5))
    reg(S, 'tnt_here', 'TNT here', lambda: a_spawn_bomb('tnt', SPAWN_N[0]),
        'One TNT next to the target.', color=(0.7, 0.2, 0.2))
    for k, lab, col in BOMB_TYPES:
        reg(S, 'x5_' + k, '5x ' + lab, lambda k=k: a_spawn_bomb(k, 5),
            'Five ' + lab + ' bombs.')
    reg(S, 'tnt_pile3', 'TNT pile 3x3', lambda: a_spawn_tnt_pile(3),
        '9 TNT in a block.', color=(0.7, 0.2, 0.2))
    reg(S, 'tnt_pile5', 'TNT pile 5x5', lambda: a_spawn_tnt_pile(5),
        '25 TNT. Careful!', color=(0.8, 0.1, 0.1))
    reg(S, 'wall_tnt', 'TNT wall', lambda: a_spawn_wall('tnt'),
        'A line of 9 TNT.')
    reg(S, 'wall_mine', 'Mine wall', lambda: a_spawn_wall('land_mine'),
        'A line of 9 mines.')
    reg(S, 'minefield', 'Mine field', lambda: a_mine_field('land_mine'),
        '18 land mines over the map.')
    reg(S, 'tntfield', 'TNT field', lambda: a_mine_field('tnt'),
        '18 TNT over the map.')
    for k, lab in BLAST_TYPES:
        reg(S, 'blast_' + k, 'Blast: ' + lab,
            lambda k=k: a_spawn_blast(k), 'Explosion on the target.')
    reg(S, 'blast_big', 'BIG blast', lambda: a_spawn_blast('tnt', 8.0),
        'A huge explosion.', color=(0.8, 0.1, 0.1))
    for k, lab in POWERUPS:
        reg(S, 'box_' + k, 'Box: ' + lab,
            lambda k=k: a_spawn_powerup(k), 'Power-up box: ' + lab)
    reg(S, 'box_all', 'ALL boxes (ring)', a_spawn_all_powerups,
        'One box of every kind around the target.')

    for name in BOT_NAMES:
        reg('bots', 'bot_' + name, name.replace('Bot', ' bot'),
            lambda name=name: a_spawn_bot(name, 1), 'Spawn ' + name)
    for name in ('BomberBot', 'BrawlerBot', 'TriggerBot', 'ChargerBot',
                 'ExplodeyBot', 'BouncyBot'):
        reg('bots', 'squad_' + name, 'Squad: ' + name.replace('Bot', ''),
            lambda name=name: a_spawn_bot(name, 5), '5 x ' + name)
    reg('bots', 'bot_party', 'BOT PARTY (mixed 8)', a_bot_mix,
        'Eight random bots over the map.')
    reg('bots', 'bot_kill', 'KILL ALL BOTS', a_kill_bots,
        'Removes the bots this box spawned.', color=(0.7, 0.2, 0.2))

    W = 'world'
    for i, w in enumerate(WORLDS):
        reg(W, 'world_' + w[0], 'Light: ' + w[0],
            lambda i=i: a_world(i), 'Tint / ambient / vignette preset.')
    reg(W, 'slowmo', 'SLOW MOTION', lambda: a_slowmo(), 'Toggle slow-mo.')
    reg(W, 'night', 'Night', lambda: a_world(2), 'Night light.')
    reg(W, 'cam_follow', 'Camera: follow',
        lambda: a_camera('follow'), 'Normal camera.')
    reg(W, 'cam_rotate', 'Camera: rotate',
        lambda: a_camera('rotate'), 'Slowly rotating camera.')
    reg(W, 'vig_strong', 'Vignette strong',
        lambda: a_vignette(True), 'Dark edges.')
    reg(W, 'vig_soft', 'Vignette soft', lambda: a_vignette(False),
        'Normal edges.')
    reg(W, 'end_game', 'END THE ROUND', a_end_game, 'Finish this game.',
        color=(0.7, 0.2, 0.2), confirm=True)

    H = 'chaos'
    for k in BOMB_KEYS + ['mix']:
        reg(H, 'rain_' + k, 'Rain: ' + k,
            lambda k=k: a_rain(k, 40, 12.0), '40 bombs fall from the sky.')
    reg(H, 'tnt_rain', 'TNT RAIN', lambda: a_rain('tnt', 30, 10.0),
        '30 TNT from the sky.', color=(0.8, 0.2, 0.2))
    for k in BOMB_KEYS + ['mix']:
        reg(H, 'meteor_' + k, 'Meteors: ' + k,
            lambda k=k: a_rain(k, 25, 6.0, True), 'Fast falling bombs.')
    reg(H, 'rain_target', 'Rain on target', lambda: a_rain_on_target(),
        'Mixed bombs only over the target.')
    for k in ('normal', 'impact', 'tnt'):
        reg(H, 'carpet_' + k, 'Carpet: ' + k,
            lambda k=k: a_carpet(k), 'A line of bombs across the map.')
    reg(H, 'ring', 'Bomb ring', lambda: a_ring(), 'Ring around target.')
    reg(H, 'fountain', 'Bomb fountain', lambda: a_fountain(),
        'Bombs shoot up from the target.')
    reg(H, 'airstrike', 'Air strike', a_airstrike, '10 impact bombs.')
    reg(H, 'chain_tnt', 'TNT chain', a_chain_tnt, 'Line of TNT.')
    reg(H, 'nuke', 'NUKE', a_nuke, 'Giant explosion in the middle.',
        color=(0.9, 0.1, 0.1), confirm=True)
    reg(H, 'quake', 'Earthquake', a_earthquake, 'Shakes everybody.')
    reg(H, 'tornado', 'Tornado', a_tornado, 'Swirls everybody around.')

    G = 'group'
    reg(G, 'kill_t', 'Kill target', lambda: a_kill('target'), '',
        color=(0.7, 0.2, 0.2))
    reg(G, 'kill_others', 'Kill OTHERS', lambda: a_kill('others'), '',
        color=(0.7, 0.2, 0.2))
    reg(G, 'kill_all', 'KILL ALL', lambda: a_kill('all'), '',
        color=(0.8, 0.1, 0.1), confirm=True)
    reg(G, 'revive_dead', 'Revive all dead', lambda: a_revive('dead'),
        'Respawns everyone who is dead.')
    reg(G, 'respawn_t', 'Respawn target', lambda: a_respawn('target'),
        'Kill + respawn (fresh body).')
    reg(G, 'heal_t', 'Heal target', lambda: a_heal('target'), '')
    reg(G, 'heal_all', 'Heal ALL', lambda: a_heal('all'), '')
    reg(G, 'freeze_t', 'Freeze target', lambda: a_freeze('target'), '')
    reg(G, 'freeze_o', 'Freeze OTHERS', lambda: a_freeze('others'), '')
    reg(G, 'freeze_a', 'Freeze ALL', lambda: a_freeze('all'), '')
    reg(G, 'thaw_a', 'Thaw ALL', lambda: a_freeze('all', True), '')
    reg(G, 'launch_t', 'Launch target', lambda: a_launch('target'),
        'Throw up high.')
    reg(G, 'launch_a', 'Launch ALL', lambda: a_launch('all', 18.0), '')
    reg(G, 'curse_o', 'Curse OTHERS', lambda: a_curse('others'), '')
    reg(G, 'shield_a', 'Shield ALL', lambda: a_shield('all'), '')
    reg(G, 'gather', 'Gather all to me', lambda: a_gather(False), '')
    reg(G, 'scatter', 'Scatter all', lambda: a_gather(True), '')
    reg(G, 'swap', 'Swap places', a_swap, 'Everybody moves to the next '
        'player\'s spot.')
    reg(G, 'spin_t', 'Spin target', lambda: a_spin('target'), '')
    reg(G, 'spin_a', 'Spin ALL', lambda: a_spin('all'), '')
    reg(G, 'tp0', 'Teleport me -> player 1', lambda: a_teleport_me_to(0), '')
    reg(G, 'tp1', 'Teleport me -> player 2', lambda: a_teleport_me_to(1), '')
    reg(G, 'rpow_a', 'Random power-up ALL',
        lambda: a_random_powerup('all'), '')
    for k, lab in POWERUPS:
        reg(G, 'pu_' + k, 'Give: ' + lab, lambda k=k: a_powerup(k), '')


def a_clear_powers() -> None:
    act = need_game()
    if act is None:
        return
    tg = targets(act, alive_only=False)
    for p in tg:
        for key in list(flags_of(p).keys()):
            if key not in ('name', 'spaz'):
                _undo(p, key)
        POWERS.pop(id(p), None)
    say('all powers off  [' + target_label() + ']', (1.0, 0.8, 0.5))



# =====================================================================
#  COMBOS  (one tap = a whole character build)
# =====================================================================
COMBOS: dict = {
    'SUPERMAN': {'god': True, 'fly': True, 'speed': 8, 'punch': 8,
                 'regen': True, 'trail': 'spark'},
    'TANK': {'god': True, 'shield': True, 'radius': 4, 'infbomb': True,
             'bomb': 'impact', 'punch': 4, 'speed': 2},
    'BOMBER KING': {'infbomb': True, 'mix': True, 'radius': 3,
                    'aura': 'tnt', 'god': True},
    'NINJA': {'speed': 16, 'jump': 4, 'hockey': True, 'trail': 'sweat',
              'shield': True},
    'GHOST': {'fly': True, 'speed': 4, 'god': True, 'trail': 'ice',
              'color': (PALETTE[14][1], PALETTE[15][1])},
    'DISCO': {'rainbow': True, 'trail': 'spark', 'fountain': 'mix',
              'jump': 2},
    'ICE LORD': {'bomb': 'ice', 'infbomb': True, 'aura': 'ice',
                 'hockey': True, 'trail': 'ice',
                 'color': (PALETTE[7][1], PALETTE[6][1])},
    'FIRE LORD': {'bomb': 'impact', 'radius': 3, 'trail': 'spark',
                  'aura': 'normal', 'infbomb': True,
                  'color': (PALETTE[1][1], PALETTE[0][1])},
    'MINER': {'bombtrail': 'land_mine', 'speed': 4, 'god': True},
    'TNT MAN': {'bombtrail': 'tnt', 'infbomb': True, 'bomb': 'tnt',
                'god': True, 'speed': 4},
    'TROLL': {'aura': 'sticky', 'mix': True, 'speed': 8, 'infbomb': True},
    'RUNNER': {'speed': 32, 'jump': 4},
    'TITAN': {'god': True, 'punch': 16, 'gloves': True, 'radius': 8,
              'regen': True, 'speed': 2},
    'SKY BOMBER': {'fly': True, 'infbomb': True, 'mix': True,
                   'radius': 4, 'god': True},
    'ZOMBIE': {'color': (PALETTE[4][1], PALETTE[3][1]), 'regen': True,
               'speed': 2, 'trail': 'slime'},
    'SANTA': {'skin': 'Santa Claus', 'fly': True, 'fountain': 'mix',
              'trail': 'ice', 'god': True},
    'SNIPER': {'infbomb': True, 'bomb': 'impact', 'speed': 4,
               'jump': 2, 'god': True},
    'TEAM MEDIC': {'regen': True, 'shield': True, 'speed': 4,
                   'trail': 'sweat', 'god': True},
}


def apply_combo(name: str, replace: bool = True) -> None:
    act = need_game()
    if act is None:
        return
    reset_powers_if_new_game(act)
    tg = targets(act, alive_only=False)
    if not tg:
        say('no players in this game', (1.0, 0.7, 0.4))
        return
    spec = COMBOS[name]
    for p in tg:
        if replace:
            for key in list(flags_of(p).keys()):
                if key not in ('name', 'spaz'):
                    _undo(p, key)
            POWERS.pop(id(p), None)
        f = flags_of(p)
        f.update(spec)
        f['spaz'] = 0
    say('COMBO ' + name + '  [' + target_label() + ']', (0.6, 1.0, 0.7))


# =====================================================================
#  WAYPOINTS / MAP
# =====================================================================
WAYPOINTS: list = [None] * 6


@game
def a_save_waypoint(act: Any, slot: int) -> None:
    me = pick(act, 'me')
    if not me:
        say('no local player found', (1.0, 0.7, 0.4))
        return
    WAYPOINTS[slot] = pos_of(spaz_of(me[0]))
    say('saved spot ' + str(slot + 1), (0.6, 1.0, 0.7))


@game
def a_goto_waypoint(act: Any, slot: int) -> None:
    pt = WAYPOINTS[slot]
    if pt is None:
        say('spot ' + str(slot + 1) + ' is empty - save it first',
            (1.0, 0.7, 0.4))
        return
    tg = targets(act)
    for p in tg:
        spaz_of(p).node.position = (pt[0], pt[1] + 0.5, pt[2])
    count_msg('teleported to spot ' + str(slot + 1), len(tg))


@game
def a_goto_map(act: Any, where: str) -> None:
    x0, y0, z0, x1, y1, z1 = bounds(act)
    cx, cz = (x0 + x1) / 2.0, (z0 + z1) / 2.0
    spots = {'centre': (cx, 3.0, cz), 'sky': (cx, 40.0, cz),
             'left': (x0 * 0.85, 3.0, cz), 'right': (x1 * 0.85, 3.0, cz),
             'back': (cx, 3.0, z0 * 0.85), 'front': (cx, 3.0, z1 * 0.85),
             'high': (cx, 18.0, cz)}
    tg = targets(act)
    for p in tg:
        spaz_of(p).node.position = spots[where]
        flags_of(p).pop('fy', None)
    count_msg('to ' + where, len(tg))


@game
def a_map_info(act: Any) -> None:
    b = bounds(act)
    try:
        nm = str(act.map.name)
    except Exception:
        nm = '?'
    say('map ' + nm + '  x ' + str(int(b[0])) + '..' + str(int(b[3])) +
        '  z ' + str(int(b[2])) + '..' + str(int(b[5])), (0.8, 0.9, 1.0))


# =====================================================================
#  FUN  (timed little games + always-on helpers)
# =====================================================================
GLOBAL: dict = {'autorevive': False, 'autoheal': False,
                'rainbowworld': False, 'boxrain': False, 'stormy': False,
                'autoghost': False}


def gtoggle(key: str, label: str) -> None:
    GLOBAL[key] = not GLOBAL[key]
    say(label + (': ON' if GLOBAL[key] else ': OFF'),
        (0.6, 1.0, 0.7) if GLOBAL[key] else (1.0, 0.8, 0.5))


def global_tick(act: Any, k: int, t: float) -> None:
    """Always-on helpers (called from the engine inside the context)."""
    if GLOBAL['autorevive'] and k % 60 == 0:
        for p in players_of(act):
            if spaz_of(p) is None:
                try:
                    act.spawn_player(p)
                except Exception:
                    pass
    if GLOBAL['autoheal'] and k % 20 == 0:
        for p in players_of(act):
            sp = spaz_of(p)
            if sp is not None:
                try:
                    if sp.hitpoints < sp.hitpoints_max:
                        sp.handlemessage(bs.PowerupMessage('health'))
                except Exception:
                    pass
    if GLOBAL['rainbowworld'] and k % 4 == 0:
        try:
            c = rainbow(t * 0.15, 0.45, 1.2)
            act.globalsnode.tint = c
        except Exception:
            pass
    if GLOBAL['boxrain'] and k % 60 == 0:
        try:
            q = rand_in_map(act, 0.0, 0.8)
            make_powerup(random.choice(POWERUPS)[0], (q[0], 8.0, q[2]))
        except Exception:
            pass
    if GLOBAL['stormy'] and k % 10 == 0:
        try:
            make_bomb(random.choice(BOMB_KEYS), rand_in_map(act, 0, 0.9))
        except Exception:
            pass


@game
def a_hot_potato(act: Any, rounds: int = 8) -> None:
    for i in range(rounds):
        def curse(i: int = i) -> None:
            ps = pick(act, 'all')
            if ps:
                p = random.choice(ps)
                try:
                    spaz_of(p).curse()
                    say('HOT POTATO: ' + pname(p), (1.0, 0.6, 0.3))
                except Exception:
                    pass
        later(6.0 * (i + 1), curse)
    say('hot potato: a curse every 6 s', (1.0, 0.8, 0.4))


@game
def a_random_launch(act: Any, rounds: int = 12) -> None:
    for i in range(rounds):
        def go() -> None:
            ps = pick(act, 'all')
            if ps:
                lift(spaz_of(random.choice(ps)), 12.0)
        later(2.5 * i, go)
    say('random launches', (1.0, 0.8, 0.4))


@game
def a_color_party(act: Any, secs: int = 20) -> None:
    for i in range(secs * 2):
        def paint() -> None:
            for p in pick(act, 'all'):
                apply_color(spaz_of(p), rainbow(random.random()),
                            rainbow(random.random(), 0.5))
        later(0.5 * i, paint)
    say('colour party', (1.0, 0.8, 0.4))


@game
def a_skin_party(act: Any, rounds: int = 12) -> None:
    names = all_skins()
    for i in range(rounds):
        def swap() -> None:
            for p in pick(act, 'all'):
                apply_skin(spaz_of(p), random.choice(names))
        later(2.0 * i, swap)
    say('skin party', (1.0, 0.8, 0.4))


@game
def a_moon(act: Any) -> None:
    reset_powers_if_new_game(act)
    for p in pick(act, 'all'):
        f = flags_of(p)
        f['jump'] = 4
        f['spaz'] = 0
    act.globalsnode.slow_motion = True
    say('MOON mode: high jumps + slow motion', (0.8, 0.9, 1.0))


@game
def a_bomb_tag(act: Any, rounds: int = 10) -> None:
    """Every 5 s a random player gets a TNT dropped on him."""
    for i in range(rounds):
        def tag() -> None:
            ps = pick(act, 'all')
            if ps:
                p = random.choice(ps)
                x, y, z = pos_of(spaz_of(p))
                make_bomb('tnt', (x, y + 3.0, z), (0, 0, 0), 2.0, None, p)
                say('TAG: ' + pname(p), (1.0, 0.5, 0.4))
        later(5.0 * (i + 1), tag)
    say('bomb tag: TNT on a random player every 5 s', (1.0, 0.8, 0.4))


@game
def a_giant_party(act: Any) -> None:
    for p in pick(act, 'all'):
        f = flags_of(p)
        f.update({'god': True, 'fly': True, 'trail': 'spark',
                  'rainbow': True, 'speed': 4})
        f['spaz'] = 0
    say('everybody flies, rainbow, god!', (0.6, 1.0, 0.7))


# =====================================================================
#  SEQUENCES  (a "show": several buttons one after another)
# =====================================================================
SEQUENCES: dict = {
    'MOVIE': [(0, 'night'), (2, 'rain_mix'), (6, 'quake'),
              (10, 'nuke'), (14, 'world_day')],
    'PARTY': [(0, 'world_neon pink'), (1, 'bot_party'), (3, 'ring'),
              (6, 'fountain'), (10, 'rain_ice')],
    'WAR': [(0, 'world_blood'), (0, 'bot_party'), (3, 'airstrike'),
            (6, 'carpet_impact'), (10, 'rain_tnt')],
    'BLIZZARD': [(0, 'world_ice'), (1, 'rain_ice'), (6, 'freeze_o'),
                 (12, 'thaw_a')],
    'CLEAN UP': [(0, 'bot_kill'), (0, 'heal_all'), (1, 'revive_dead'),
                 (2, 'world_day')],
}


def run_sequence(name: str) -> None:
    n = 0
    for delay, key in SEQUENCES[name]:
        it = BY_KEY.get(key)
        if it is None:
            continue
        n += 1
        if delay <= 0:
            it.fn()
        else:
            bui.apptimer(float(delay), it.fn)
    say('show ' + name + ' (' + str(n) + ' steps)', (0.6, 1.0, 0.7))


def build_extra() -> None:
    """More catalog entries (combos, map, fun, shows)."""
    for name, spec in COMBOS.items():
        reg('combos', 'combo_' + name, name,
            lambda name=name: apply_combo(name),
            'Sets: ' + ', '.join(sorted(spec.keys())),
            color=(0.35, 0.25, 0.55))
    reg('combos', 'combo_add', 'ADD instead of replace (SUPERMAN)',
        lambda: apply_combo('SUPERMAN', False),
        'SUPERMAN on top of what you already have.')
    for i in range(6):
        reg('map', 'wp_save%d' % i, 'SAVE spot ' + str(i + 1),
            lambda i=i: a_save_waypoint(i), 'Remember where ME stands.')
    for i in range(6):
        reg('map', 'wp_go%d' % i, 'GO to spot ' + str(i + 1),
            lambda i=i: a_goto_waypoint(i), 'Teleport the target there.',
            color=(0.2, 0.45, 0.6))
    for w in ('centre', 'sky', 'high', 'left', 'right', 'back', 'front'):
        reg('map', 'goto_' + w, 'Teleport: ' + w,
            lambda w=w: a_goto_map(w), 'Teleport the target.')
    reg('map', 'map_info', 'Map info', a_map_info, 'Name + size.')
    for key, lab in (('autorevive', 'Auto revive'),
                     ('autoheal', 'Auto heal all'),
                     ('rainbowworld', 'Rainbow world'),
                     ('boxrain', 'Power-up box rain'),
                     ('stormy', 'Endless bomb storm')):
        reg('fun', 'g_' + key, lab,
            lambda key=key, lab=lab: gtoggle(key, lab),
            'Always on until you tap again.',
            lambda key=key: GLOBAL[key])
    reg('fun', 'hot_potato', 'Hot potato (curse)', a_hot_potato,
        'A random curse every 6 s.')
    reg('fun', 'rand_launch', 'Random launches', a_random_launch,
        'A random player flies up every 2.5 s.')
    reg('fun', 'color_party', 'Colour party', a_color_party, '20 s.')
    reg('fun', 'skin_party', 'Skin party', a_skin_party,
        'Everybody changes character every 2 s.')
    reg('fun', 'moon', 'MOON mode', a_moon, 'High jumps + slow motion.')
    reg('fun', 'bomb_tag', 'Bomb tag (TNT)', a_bomb_tag,
        'TNT on a random player every 5 s.', color=(0.7, 0.25, 0.2))
    reg('fun', 'giant_party', 'Everybody flies', a_giant_party,
        'God + fly + rainbow for all.')
    for name in SEQUENCES:
        reg('fun', 'show_' + name, 'SHOW: ' + name,
            lambda name=name: run_sequence(name),
            ' > '.join(k for _, k in SEQUENCES[name]),
            color=(0.5, 0.3, 0.1))


# =====================================================================
#  MY BUILDS  (save / load the powers of a player, kept after restart)
# =====================================================================
RUNTIME_KEYS = ('name', 'spaz', 'safe', 'fy', 'rise')   # (rank IS saved)


def _json_safe(v: Any) -> Any:
    if isinstance(v, tuple):
        return [_json_safe(x) for x in v]
    if isinstance(v, list):
        return [_json_safe(x) for x in v]
    return v


def _from_json(key: str, v: Any) -> Any:
    if key == 'color' and isinstance(v, list) and len(v) == 2:
        return (tuple(v[0]), tuple(v[1]))
    return v


def builds() -> list:
    b = CFG.get('builds')
    if not isinstance(b, list) or len(b) != 6:
        b = [None] * 6
        CFG['builds'] = b
    return b


def save_build(slot: int) -> None:
    act = need_game()
    if act is None:
        return
    tg = targets(act, alive_only=False)
    if not tg:
        say('no players in this game', (1.0, 0.7, 0.4))
        return
    f = POWERS.get(id(tg[0]), {})
    data = {k: _json_safe(v) for k, v in f.items()
            if k not in RUNTIME_KEYS}
    builds()[slot] = data
    save_cfg()
    say('build ' + str(slot + 1) + ' saved (' + str(len(data)) +
        ' powers)', (0.6, 1.0, 0.7))


def load_build(slot: int) -> None:
    data = builds()[slot]
    if not data:
        say('build ' + str(slot + 1) + ' is empty - save it first',
            (1.0, 0.7, 0.4))
        return
    act = need_game()
    if act is None:
        return
    reset_powers_if_new_game(act)
    for p in targets(act, alive_only=False):
        f = flags_of(p)
        for key in list(f.keys()):
            if key not in RUNTIME_KEYS:
                _undo(p, key)
                f.pop(key, None)
        for k, v in data.items():
            f[k] = _from_json(k, v)
        f['spaz'] = 0
    say('build ' + str(slot + 1) + ' loaded  [' + target_label() + ']',
        (0.6, 1.0, 0.7))


def clear_build(slot: int) -> None:
    builds()[slot] = None
    save_cfg()
    say('build ' + str(slot + 1) + ' cleared', (1.0, 0.8, 0.5))


def build_label(slot: int) -> str:
    d = builds()[slot]
    return ('(empty)' if not d else str(len(d)) + ' powers')


def register_builds() -> None:
    for i in range(6):
        reg('builds', 'bsave%d' % i, 'SAVE build %d' % (i + 1),
            lambda i=i: save_build(i),
            'Remember the powers the target has right now.',
            color=(0.2, 0.45, 0.3))
    for i in range(6):
        reg('builds', 'bload%d' % i, 'LOAD build %d' % (i + 1),
            lambda i=i: load_build(i), 'Give the target that build.',
            lambda i=i: bool(builds()[i]) and False, (0.25, 0.35, 0.6))
    for i in range(6):
        reg('builds', 'bclear%d' % i, 'clear build %d' % (i + 1),
            lambda i=i: clear_build(i), 'Forget that slot.',
            color=(0.5, 0.2, 0.2))


# =====================================================================
#  PLAYER CARDS  (one row per player, per-player buttons)
# =====================================================================
class OnlyFor:
    """with OnlyFor('Bob'): ...   -> the target is just that player."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.old = STATE['mode']

    def __enter__(self) -> None:
        STATE['mode'] = 'p:' + self.name

    def __exit__(self, *a: Any) -> bool:
        STATE['mode'] = self.old
        return False


@game
def a_bring(act: Any, name: str) -> None:
    me = pick(act, 'me')
    other = [p for p in players_of(act) if pname(p) == name]
    if not me or not other or spaz_of(other[0]) is None:
        say('cannot bring ' + name, (1.0, 0.7, 0.4))
        return
    x, y, z = pos_of(spaz_of(me[0]))
    spaz_of(other[0]).node.position = (x + 1.8, y + 0.5, z)
    say('brought ' + name, (0.6, 1.0, 0.7))


@game
def a_goto_player(act: Any, name: str) -> None:
    me = pick(act, 'me')
    other = [p for p in players_of(act) if pname(p) == name]
    if not me or not other or spaz_of(other[0]) is None:
        say('cannot go to ' + name, (1.0, 0.7, 0.4))
        return
    x, y, z = pos_of(spaz_of(other[0]))
    spaz_of(me[0]).node.position = (x + 1.8, y + 0.5, z)
    say('went to ' + name, (0.6, 1.0, 0.7))


CARD_ACTIONS: list = [
    ('GOD', lambda n: set_flag('god', None, 'god')),
    ('FLY', lambda n: set_flag('fly', None, 'fly')),
    ('SPD', lambda n: set_flag('speed', 8, 'speed x8')),
    ('INF', lambda n: set_flag('infbomb', None, 'infinite bombs')),
    ('MIX', lambda n: set_flag('mix', None, 'all bombs')),
    ('HEAL', lambda n: a_heal('target')),
    ('FREEZE', lambda n: a_freeze('target')),
    ('LAUNCH', lambda n: a_launch('target')),
    ('KILL', lambda n: a_kill('target')),
    ('BRING', lambda n: a_bring(n)),
    ('GO TO', lambda n: a_goto_player(n)),
    ('TNT', lambda n: a_spawn_bomb('tnt', 1)),
]


def card_press(name: str, idx: int) -> None:
    with OnlyFor(name):
        CARD_ACTIONS[idx][1](name)



# =====================================================================
#  RANKS  - a coloured, decorated tag + crown floating over the head
# =====================================================================
_C = {
    'gold': (1.0, 0.85, 0.1), 'orange': (1.0, 0.45, 0.1),
    'red': (1.0, 0.15, 0.15), 'pink': (1.0, 0.3, 0.8),
    'purple': (0.7, 0.3, 1.0), 'blue': (0.3, 0.55, 1.0),
    'cyan': (0.2, 0.95, 1.0), 'green': (0.25, 1.0, 0.5),
    'lime': (0.7, 1.0, 0.2), 'white': (1.0, 1.0, 1.0),
    'silver': (0.8, 0.85, 0.95),
}
#            key         label         decoration  colour cycle
RANKS: list = [
    ('owner', 'OWNER', '*', ['gold', 'orange', 'pink', 'purple', 'cyan',
                             'green']),
    ('coowner', 'CO-OWNER', '+', ['red', 'orange', 'gold']),
    ('founder', 'FOUNDER', '#', ['gold', 'white', 'gold', 'orange']),
    ('admin', 'ADMIN', '=', ['red', 'pink', 'red', 'white']),
    ('mod', 'MOD', '~', ['blue', 'cyan', 'blue', 'white']),
    ('dev', 'DEV', '<>', ['green', 'lime', 'cyan', 'green']),
    ('king', 'KING', '*', ['gold', 'orange', 'gold']),
    ('queen', 'QUEEN', '*', ['pink', 'purple', 'pink']),
    ('legend', 'LEGEND', '*', ['purple', 'pink', 'blue', 'cyan']),
    ('vip', 'VIP', '+', ['gold', 'white']),
    ('elite', 'ELITE', '=', ['cyan', 'blue', 'purple']),
    ('pro', 'PRO', '~', ['green', 'lime']),
    ('helper', 'HELPER', '+', ['cyan', 'green']),
    ('crx', 'CRX SQUAD', '*', ['red', 'white', 'red', 'orange']),
    ('boss', 'BOSS', '#', ['red', 'orange', 'gold', 'red']),
    ('god', 'GOD', '*', ['white', 'gold', 'white', 'cyan']),
    ('yt', 'YOUTUBER', '>', ['red', 'white', 'red']),
    ('troll', 'TROLL', '~', ['lime', 'purple', 'lime', 'pink']),
    ('noob', 'NOOB', '.', ['silver', 'white']),
    ('creator', 'CREATOR', '*', ['gold', 'red', 'white', 'gold', 'orange']),
    ('sadmin', 'SUPER ADMIN', '=', ['red', 'gold', 'red', 'white']),
    ('rainbow', 'RAINBOW', '*', ['red', 'orange', 'gold', 'green', 'cyan',
                                  'blue', 'purple', 'pink']),
]
RANK_BY: dict = {r[0]: r for r in RANKS}
TAGS: dict = {}                       # id(player) -> [nodes]
RANK_FX = {'sparks': True, 'y': 1.0}  # sparkles around the crown / height


def crown_glyph() -> str:
    try:
        return str(babase.charstr(babase.SpecialChar.CROWN))
    except Exception:
        try:
            return str(bui.charstr(bui.SpecialChar.CROWN))
        except Exception:
            return '^'


def rank_text(spec: str) -> tuple:
    """-> (label, decoration, [rgb cycle]) for 'owner' or 'text:MY RANK'."""
    if spec.startswith('text:'):
        return spec[5:][:16].upper(), '*', [_C[c] for c in (
            'gold', 'pink', 'cyan', 'green')]
    r = RANK_BY.get(spec) or RANK_BY['owner']
    return r[1], r[2], [_C[c] for c in r[3]]


def clear_rank(p: Any) -> None:
    for n in TAGS.pop(id(p), []):
        try:
            n.delete()
        except Exception:
            pass


def glyph(name: str) -> str:
    for mod in (babase, bui):
        try:
            return str(mod.charstr(getattr(mod.SpecialChar, name)))
        except Exception:
            continue
    return '*'


def rank_icons(spec: str) -> tuple:
    pair = ('TICKET', 'LOGO_FLAT')
    for d in RANK_DEFS_ICONS:
        if d[0] == spec:
            pair = d[1]
    return glyph(pair[0]), glyph(pair[1])


RANK_DEFS_ICONS: list = [
    ('text:ByDafuqBoom7', ('TROPHY1', 'TICKET')),
    ('creator', ('TROPHY2', 'LOGO_FLAT')), ('owner', ('TROPHY3', 'PARTY_ICON')),
    ('coowner', ('TICKET', 'MUSIC_NOTE')), ('sadmin', ('LOGO_FLAT', 'TICKET')),
    ('admin', ('PARTY_ICON', 'TROPHY4')), ('mod', ('MUSIC_NOTE', 'TICKET')),
    ('helper', ('TICKET', 'PARTY_ICON')), ('vip', ('LOGO_FLAT', 'MUSIC_NOTE')),
]


def attach_rank(p: Any, sp: Any, spec: str) -> bool:
    """Float a crown + colourful decorated title above the head."""
    clear_rank(p)
    label, deco, cols = rank_text(spec)
    n = sp.node
    crown = crown_glyph()
    g1, g2 = rank_icons(spec)
    top = (' ' + g1 + g2 + ' ').join([crown] * 3)
    lines = (
        (top, 1.95 + RANK_FX['y'] - 1.0, 0.017),
        (deco + ' ' + label + ' ' + deco, 1.58 + RANK_FX['y'] - 1.0,
         0.0135),
    )
    nodes: list = []
    for text, yoff, scale in lines:
        m = bs.newnode('math', owner=n,
                       attrs={'input1': (0.0, yoff, 0.0),
                              'operation': 'add'})
        n.connectattr('torso_position', m, 'input2')
        t = bs.newnode('text', owner=n, attrs={
            'text': text, 'in_world': True, 'shadow': 1.0,
            'flatness': 1.0, 'color': cols[0], 'scale': scale,
            'h_align': 'center'})
        m.connectattr('output', t, 'position')
        keys: dict = {}
        step = 0.55
        for i, c in enumerate(cols):
            keys[i * step] = tuple(c)
        keys[len(cols) * step] = tuple(cols[0])
        bs.animate_array(t, 'color', 3, keys, loop=True)
        bs.animate(t, 'scale', {0.0: scale, 0.6: scale * 1.12,
                                1.2: scale}, loop=True)
        nodes += [m, t]
    TAGS[id(p)] = nodes
    return True


def set_rank(spec: str | None) -> None:
    act = need_game()
    if act is None:
        return
    reset_powers_if_new_game(act)
    tg = targets(act, alive_only=False)
    if not tg:
        say('no players in this game', (1.0, 0.7, 0.4))
        return
    for p in tg:
        f = flags_of(p)
        if spec is None:
            f.pop('rank', None)
            clear_rank(p)
        else:
            f['rank'] = spec
        f['spaz'] = 0
    if STATE['mode'] == 'me':
        if spec is None:
            CFG.pop('auto_rank', None)
        else:
            CFG['auto_rank'] = spec           # comes back every round
        save_cfg()
    if spec is None:
        say('rank removed  [' + target_label() + ']', (1.0, 0.8, 0.5))
    else:
        say('RANK ' + rank_text(spec)[0] + '  [' + target_label() + ']',
            (1.0, 0.9, 0.3))


def register_ranks() -> None:
    for key, label, deco, cols in RANKS:
        reg('ranks', 'rank_' + key, label, lambda key=key: set_rank(key),
            'Crown + ' + label + ' tag over the head.',
            lambda key=key: is_flag_set_for_target('rank', key),
            tuple(c * 0.55 for c in _C[cols[0]]))
    reg('ranks', 'rank_off', 'REMOVE RANK', lambda: set_rank(None),
        'Takes the tag away.', color=(0.6, 0.2, 0.2))
    reg('ranks', 'rank_sparks', 'Sparkles around crown',
        lambda: RANK_FX.__setitem__('sparks', not RANK_FX['sparks']),
        'Particles around the crown.', lambda: RANK_FX['sparks'])
    for name, y in (('low', 0.7), ('normal', 1.0), ('high', 1.5),
                    ('very high', 2.2)):
        reg('ranks', 'rank_y_' + name, 'Height: ' + name,
            lambda y=y: RANK_FX.__setitem__('y', y),
            'Distance of the tag above the head (applies on next '
            'respawn / re-apply).', lambda y=y: abs(RANK_FX['y'] - y) < 0.01)



# =====================================================================
#  MACROS (record what you press, replay it) + LOOP (repeat an option)
# =====================================================================
MACRO: dict = {'rec': False, 'start': 0.0, 'steps': []}
LOOP: dict = {'key': None, 'every': 0.0, 'timer': None}
_SKIP_PREFIX = ('macro_', 'loop_')


def macro_note(key: str) -> None:
    """Called for every pressed option (see run_item)."""
    if MACRO['rec'] and not key.startswith(_SKIP_PREFIX):
        MACRO['steps'].append([round(time.time() - MACRO['start'], 2), key])
        del MACRO['steps'][60:]


def macro_toggle() -> None:
    if MACRO['rec']:
        MACRO['rec'] = False
        say('recording stopped: ' + str(len(MACRO['steps'])) + ' steps',
            (1.0, 0.8, 0.5))
    else:
        MACRO.update(rec=True, start=time.time(), steps=[])
        say('RECORDING - press options, then save to a slot',
            (1.0, 0.5, 0.5))


def macros() -> list:
    m = CFG.get('macros')
    if not isinstance(m, list) or len(m) != 3:
        m = [None, None, None]
        CFG['macros'] = m
    return m


def macro_save(slot: int) -> None:
    MACRO['rec'] = False
    if not MACRO['steps']:
        say('nothing recorded yet', (1.0, 0.7, 0.4))
        return
    macros()[slot] = [list(s) for s in MACRO['steps']]
    save_cfg()
    say('macro ' + str(slot + 1) + ' saved (' +
        str(len(MACRO['steps'])) + ' steps)', (0.6, 1.0, 0.7))


def macro_play(slot: int) -> None:
    steps = macros()[slot]
    if not steps:
        say('macro ' + str(slot + 1) + ' is empty', (1.0, 0.7, 0.4))
        return
    n = 0
    for dt, key in steps:
        it = BY_KEY.get(key)
        if it is None:
            continue
        n += 1
        if dt <= 0.05:
            it.fn()
        else:
            bui.apptimer(float(dt), it.fn)
    say('macro ' + str(slot + 1) + ' playing (' + str(n) + ' steps)',
        (0.6, 1.0, 0.7))


def macro_clear(slot: int) -> None:
    macros()[slot] = None
    save_cfg()
    say('macro ' + str(slot + 1) + ' cleared', (1.0, 0.8, 0.5))


def loop_stop() -> None:
    LOOP['timer'] = None
    LOOP['key'] = None
    LOOP['every'] = 0.0
    say('loop stopped', (1.0, 0.8, 0.5))


def loop_start(every: float) -> None:
    key = None
    for k in reversed(HISTORY):
        if not k.startswith(_SKIP_PREFIX):
            key = k
            break
    if key is None or key not in BY_KEY:
        say('press an option first, then start the loop', (1.0, 0.7, 0.4))
        return
    it = BY_KEY[key]

    def again() -> None:
        try:
            it.fn()
        except Exception:
            pass
    LOOP.update(key=key, every=every,
                timer=bui.AppTimer(every, again, repeat=True))
    say('LOOP: "' + it.label + '" every ' + str(int(every)) + ' s',
        (0.6, 1.0, 0.7))


# =====================================================================
#  SOUNDS
# =====================================================================
SOUND_NAMES: list = [
    'explosion01', 'explosion02', 'explosion03', 'explosion04',
    'explosion05', 'bigExplosion', 'bombDrop', 'bomb', 'impactMedium',
    'impactHard', 'impactHard2', 'punch01', 'punchStrong01', 'swish',
    'swish2', 'swish3', 'ding', 'dingSmall', 'dingSmallHigh',
    'dingSmallLow', 'deek', 'tap', 'block', 'error', 'laser', 'gong',
    'cashRegister', 'cashRegister2', 'applause', 'boo', 'cheer',
    'powerup01', 'shieldUp', 'shieldDown', 'freeze', 'iceBreak',
    'fuse01', 'nice', 'woo', 'woo2', 'woo3', 'laugh1', 'laugh2',
    'bellHigh', 'bellLow', 'bellMed', 'boxingBell', 'drumRoll',
    'scoreHit01', 'scoreHit02', 'orchestraHit', 'orchestraHit2',
    'orchestraHit3', 'orchestraHit4', 'dripSound', 'gunCocking',
    'spazDie01', 'spazDie02', 'kronkDie01', 'zoeDie01',
]


def play_sound(name: str) -> None:
    try:
        bui.getsound(name).play()
    except Exception:
        say('sound not found: ' + name, (1.0, 0.7, 0.4))


# =====================================================================
#  TEXT  (messages + floating 3D text over a player)
# =====================================================================
TEXT_COLORS: list = [('white', (1, 1, 1)), ('red', (1, 0.2, 0.2)),
                     ('gold', (1, 0.85, 0.1)), ('green', (0.2, 1, 0.4)),
                     ('cyan', (0.2, 0.9, 1)), ('blue', (0.3, 0.5, 1)),
                     ('pink', (1, 0.4, 0.8)), ('purple', (0.7, 0.3, 1))]


def text_screen(text: str, color: Sequence[float]) -> None:
    """On YOUR screen only."""
    say(text, color)


@game
def text_broadcast(act: Any, text: str, color: Sequence[float]) -> None:
    """On every player's screen (game message)."""
    bs.broadcastmessage(text, color=tuple(color))


def text_chat(text: str) -> None:
    try:
        bs.chatmessage(text)
    except Exception as exc:
        say('chat failed: ' + short(repr(exc), 50), (1.0, 0.5, 0.4))


@game
def a_float_text(act: Any, text: str, color: Sequence[float],
                 secs: float = 15.0) -> None:
    tg = targets(act)
    for p in tg:
        sp = spaz_of(p)
        n = sp.node
        m = bs.newnode('math', owner=n, attrs={
            'input1': (0.0, 2.6, 0.0), 'operation': 'add'})
        n.connectattr('torso_position', m, 'input2')
        t = bs.newnode('text', owner=n, attrs={
            'text': text, 'in_world': True, 'shadow': 1.0, 'flatness': 1.0,
            'color': tuple(color), 'scale': 0.02, 'h_align': 'center'})
        m.connectattr('output', t, 'position')
        keys: dict = {}
        cols = [tuple(color), rainbow(0.1), rainbow(0.5), rainbow(0.8)]
        for i, c in enumerate(cols):
            keys[i * 0.5] = c
        keys[len(cols) * 0.5] = cols[0]
        bs.animate_array(t, 'color', 3, keys, loop=True)

        def kill(t: Any = t, m: Any = m) -> None:
            for o in (t, m):
                try:
                    o.delete()
                except Exception:
                    pass
        later(secs, kill)
    count_msg('floating text', len(tg))


def register_more() -> None:
    reg('auto', 'macro_rec', 'RECORD (start/stop)', macro_toggle,
        'Records every option you press (60 steps max).',
        lambda: MACRO['rec'], (0.6, 0.2, 0.2))
    for i in range(3):
        reg('auto', 'macro_save%d' % i, 'SAVE as macro %d' % (i + 1),
            lambda i=i: macro_save(i), 'Keep the recording.',
            color=(0.2, 0.45, 0.3))
    for i in range(3):
        reg('auto', 'macro_play%d' % i, 'PLAY macro %d' % (i + 1),
            lambda i=i: macro_play(i), 'Replays the steps with the same '
            'timing.', color=(0.25, 0.35, 0.6))
    for i in range(3):
        reg('auto', 'macro_clear%d' % i, 'clear macro %d' % (i + 1),
            lambda i=i: macro_clear(i), '', color=(0.5, 0.2, 0.2))
    for s in (2, 5, 10, 30):
        reg('auto', 'loop_%d' % s, 'LOOP last option / %ds' % s,
            lambda s=s: loop_start(float(s)),
            'Repeats the option you pressed last every ' + str(s) +
            ' seconds.', lambda s=s: LOOP['every'] == float(s))
    reg('auto', 'loop_stop', 'STOP loop', loop_stop, 'Stops the repeating.',
        color=(0.6, 0.2, 0.2))
    for nm in SOUND_NAMES:
        reg('sounds', 'snd_' + nm, nm,
            lambda nm=nm: play_sound(nm), 'Plays the game sound.')

# =====================================================================
#  EFFECTS  (tab "effects": every visual effect in one place)
# =====================================================================
FX_COLORS: list = [('red', (1, 0.1, 0.1)), ('orange', (1, 0.5, 0.05)),
                   ('yellow', (1, 1, 0.1)), ('green', (0.1, 1, 0.2)),
                   ('cyan', (0.1, 0.9, 1)), ('blue', (0.15, 0.3, 1)),
                   ('purple', (0.6, 0.2, 1)), ('white', (1, 1, 1))]


def _emit(pos: Sequence[float], kind: str = 'spark', count: int = 40,
          spread: float = 1.0, scale: float = 1.2,
          emit: str = 'chunks') -> None:
    try:
        bs.emitfx(position=tuple(pos), velocity=(0, 3, 0), count=count,
                  scale=scale, spread=spread, chunk_type=kind,
                  emit_type=emit)
    except Exception:
        try:
            bs.emitfx(position=tuple(pos), count=count, scale=scale,
                      spread=spread, chunk_type=kind)
        except Exception:
            pass


@game
def a_fx_burst(act: Any, kind: str) -> None:
    tg = targets(act)
    for p in tg:
        x, y, z = pos_of(spaz_of(p))
        _emit((x, y + 1.0, z), kind, 60, 1.2)
    count_msg('burst: ' + kind, len(tg))


@game
def a_fx_emit(act: Any, emit: str) -> None:
    tg = targets(act)
    for p in tg:
        x, y, z = pos_of(spaz_of(p))
        _emit((x, y + 1.0, z), 'spark', 30, 1.0, 1.4, emit)
    count_msg('effect: ' + emit, len(tg))


@game
def a_fx_ring(act: Any) -> None:
    tg = targets(act)
    for p in tg:
        x, y, z = pos_of(spaz_of(p))
        for i in range(24):
            a = i * 6.2832 / 24.0
            later(0.02 * i, PCall(
                _emit, (x + math.cos(a) * 2.5, y + 0.6,
                        z + math.sin(a) * 2.5), 'spark', 12, 0.3))
    count_msg('shock ring', len(tg))


@game
def a_fx_fireworks(act: Any) -> None:
    tg = targets(act)
    kinds = ['spark', 'ice', 'slime', 'metal', 'splinter', 'sweat']
    for p in tg:
        x, y, z = pos_of(spaz_of(p))
        for i in range(14):
            later(0.25 * i, PCall(
                _emit, (x + random.uniform(-4, 4), y + random.uniform(3, 7),
                        z + random.uniform(-4, 4)),
                random.choice(kinds), 70, 1.8, 1.5))
    count_msg('fireworks', len(tg))


@game
def a_fx_flash(act: Any, rgb: Sequence[float]) -> None:
    tg = targets(act)
    for p in tg:
        x, y, z = pos_of(spaz_of(p))
        try:
            lt = bs.newnode('light', attrs={
                'position': (x, y + 1.5, z), 'color': tuple(rgb),
                'radius': 0.6, 'intensity': 1.2,
                'volume_intensity_scale': 6.0})
            bs.animate(lt, 'intensity', {0: 0, 0.1: 4.0, 0.9: 0})
            bs.timer(1.0, lt.delete)
        except Exception:
            pass
    count_msg('flash', len(tg))


def register_effects() -> None:
    E = 'effects'
    for k in TRAIL_KINDS:
        reg(E, 'fxb_' + k, 'Burst: ' + k, lambda k=k: a_fx_burst(k),
            'One big particle burst.')
    for e in ('stickers', 'tendrils', 'distortion'):
        reg(E, 'fxe_' + e, 'FX: ' + e, lambda e=e: a_fx_emit(e),
            'Special effect type: ' + e + '.')
    reg(E, 'fx_ring', 'Shock ring', a_fx_ring, 'Ring of sparks.')
    reg(E, 'fx_fireworks', 'FIREWORKS', a_fx_fireworks, '3.5 s show.',
        color=(0.5, 0.25, 0.6))
    for nm, rgb in FX_COLORS:
        reg(E, 'fxl_' + nm, 'Flash: ' + nm,
            lambda rgb=rgb: a_fx_flash(rgb), 'Coloured light flash.',
            color=tuple(c * 0.55 for c in rgb))
    # aliases of the existing continuous / world effects
    wanted = (['trail_' + k for k in TRAIL_KINDS] + ['rainbow'] +
              ['aura_' + k for k, _l, _c in BOMB_TYPES] +
              ['btrail_' + k for k in ('tnt', 'land_mine', 'normal',
                                       'ice', 'sticky')] +
              ['fount_' + k for k in ('normal', 'tnt', 'mix')] +
              ['world_' + w[0] for w in WORLDS] +
              ['slowmo', 'night', 'vig_strong', 'vig_soft', 'fountain'])
    for key in wanted:
        it = BY_KEY.get(key)
        if it is not None:
            reg(E, 'fx_' + key, it.label, it.fn, it.tip, it.on, it.color,
                it.confirm)
# =====================================================================
#  v2 EXTRAS: POWERUPS / EMOTES / TELEPORT / CAMERA / more FUN
# =====================================================================
def _spz(p: Any) -> Any:
    sp = spaz_of(p)
    return sp if sp is not None and getattr(sp, 'node', None) else None


def _tp(sp: Any, pos: Sequence[float]) -> None:
    try:
        sp.node.position = tuple(pos)
        sp.node.velocity = (0, 0, 0)
    except Exception:
        pass


# ----- POWERUPS --------------------------------------------------------
@game
def a_give(act: Any, kind: str) -> None:
    tg = targets(act)
    for p in tg:
        _spz(p).handlemessage(bs.PowerupMessage(kind))
    count_msg('gave ' + kind, len(tg))


@game
def a_give_all(act: Any) -> None:
    tg = targets(act)
    for p in tg:
        for kind, _l in POWERUPS:
            if kind == 'curse':
                continue
            try:
                _spz(p).handlemessage(bs.PowerupMessage(kind))
            except Exception:
                pass
    count_msg('gave every power-up', len(tg))


@game
def a_drop_box(act: Any, kind: str) -> None:
    tg = targets(act)
    for p in tg:
        x, y, z = pos_of(_spz(p))
        make_powerup(kind, (x + 1.5, y + 1.5, z))
    count_msg('box: ' + kind, len(tg))


@game
def a_box_circle(act: Any) -> None:
    tg = targets(act)
    for p in tg:
        x, y, z = pos_of(_spz(p))
        n = len(POWERUPS)
        for i, (kind, _l) in enumerate(POWERUPS):
            a = 6.2832 * i / n
            make_powerup(kind, (x + math.cos(a) * 3, y + 1.2,
                                z + math.sin(a) * 3))
    count_msg('circle of boxes', len(tg))


@game
def a_box_rain(act: Any) -> None:
    for i in range(24):
        later(0.2 * i, PCall(
            make_powerup, random.choice(POWERUPS)[0],
            rand_in_map(act, 6.0)))
    say('power-up rain (5 s)', (0.6, 1.0, 0.7))


# ----- EMOTES ----------------------------------------------------------
@game
def a_emote_node(act: Any, msg: str, ms: int = 0) -> None:
    tg = targets(act)
    for p in tg:
        try:
            if ms:
                _spz(p).node.handlemessage(msg, ms)
            else:
                _spz(p).node.handlemessage(msg)
        except Exception:
            pass
    count_msg(msg, len(tg))


@game
def a_dance(act: Any) -> None:
    tg = targets(act)
    for i in range(6):
        for p in tg:
            later(1.6 * i, PCall(_celebrate, p))
    count_msg('dance (10 s)', len(tg))


def _celebrate(p: Any) -> None:
    try:
        sp = _spz(p)
        if sp is not None:
            sp.node.handlemessage('celebrate', 1700)
    except Exception:
        pass


@game
def a_twirl(act: Any) -> None:
    tg = targets(act)
    for p in tg:
        for i in range(30):
            later(0.05 * i, PCall(_nudge, p, i))
    count_msg('spin', len(tg))


def _nudge(p: Any, i: int) -> None:
    sp = _spz(p)
    if sp is None:
        return
    a = i * 0.7
    try:
        sp.node.handlemessage('impulse', *pos_of(sp), 0, 0, 0, 0.0, 0.0,
                              0.0, 0.0, 0, math.cos(a), 0, math.sin(a))
    except Exception:
        pass


PHRASES: list = ['GG', 'LOL', 'WOW', 'BOOM!', 'NOOB', 'HELP!', 'RUN!',
                 'EZ', 'OWNER', 'LEGEND', 'FIRE', 'HI :)']


@game
def a_phrase(act: Any, text: str) -> None:
    a_float_text(text, random.choice(FX_COLORS)[1])


# ----- TELEPORT --------------------------------------------------------
def _mid(act: Any) -> tuple:
    x0, y0, z0, x1, y1, z1 = bounds(act)
    return (x0 + x1) / 2.0, (z0 + z1) / 2.0


@game
def a_tp_to(act: Any, where: str) -> None:
    x0, y0, z0, x1, y1, z1 = bounds(act)
    cx, cz = _mid(act)
    pts = {'centre': (cx, 2.0, cz), 'sky': (cx, 22.0, cz),
           'corner NW': (x0 * 0.8, 2.0, z0 * 0.8),
           'corner NE': (x1 * 0.8, 2.0, z0 * 0.8),
           'corner SW': (x0 * 0.8, 2.0, z1 * 0.8),
           'corner SE': (x1 * 0.8, 2.0, z1 * 0.8),
           'left edge': (x0 * 0.85, 2.0, cz),
           'right edge': (x1 * 0.85, 2.0, cz)}
    tg = targets(act)
    for p in tg:
        _tp(_spz(p), pts[where])
    count_msg('teleport: ' + where, len(tg))


@game
def a_tp_random(act: Any) -> None:
    tg = targets(act)
    for p in tg:
        _tp(_spz(p), rand_in_map(act, 1.0))
    count_msg('scatter', len(tg))


@game
def a_tp_line(act: Any) -> None:
    tg = targets(act)
    cx, cz = _mid(act)
    for i, p in enumerate(tg):
        _tp(_spz(p), (cx + (i - len(tg) / 2.0) * 1.6, 2.0, cz))
    count_msg('line up', len(tg))


@game
def a_tp_circle(act: Any) -> None:
    tg = targets(act)
    cx, cz = _mid(act)
    n = max(1, len(tg))
    for i, p in enumerate(tg):
        a = 6.2832 * i / n
        _tp(_spz(p), (cx + math.cos(a) * 5, 2.0, cz + math.sin(a) * 5))
    count_msg('circle', len(tg))


@game
def a_tp_tower(act: Any) -> None:
    tg = targets(act)
    cx, cz = _mid(act)
    for i, p in enumerate(tg):
        _tp(_spz(p), (cx, 2.0 + i * 1.8, cz))
    count_msg('tower', len(tg))


@game
def a_tp_gather(act: Any) -> None:
    me = [p for p in players_of(act) if is_local(p) and _spz(p)]
    if not me:
        say('you are not alive', (1.0, 0.7, 0.4))
        return
    x, y, z = pos_of(_spz(me[0]))
    tg = [p for p in targets(act) if p is not me[0]]
    for i, p in enumerate(tg):
        a = 6.2832 * i / max(1, len(tg))
        _tp(_spz(p), (x + math.cos(a) * 2, y + 0.5, z + math.sin(a) * 2))
    count_msg('gathered to you', len(tg))


@game
def a_tp_swap(act: Any) -> None:
    alive = [p for p in players_of(act) if _spz(p)]
    if len(alive) < 2:
        say('need two living players', (1.0, 0.7, 0.4))
        return
    me = [p for p in alive if is_local(p)] or alive[:1]
    other = random.choice([p for p in alive if p is not me[0]])
    a, b = pos_of(_spz(me[0])), pos_of(_spz(other))
    _tp(_spz(me[0]), b)
    _tp(_spz(other), a)
    say('swapped with ' + pname(other), (0.6, 1.0, 0.7))


# ----- CAMERA ----------------------------------------------------------
@game
def a_cam_mode(act: Any, mode: str) -> None:
    act.globalsnode.camera_mode = mode
    say('camera: ' + mode, (0.7, 0.9, 1.0))


@game
def a_cam_shake(act: Any, power: float) -> None:
    try:
        bs.camerashake(power)
    except Exception:
        import _bascenev1
        _bascenev1.camerashake(power)
    say('camera shake x' + str(power), (0.7, 0.9, 1.0))


@game
def a_cinema(act: Any) -> None:
    act.globalsnode.camera_mode = 'rotate'
    a_slowmo(True)
    say('cinema mode', (1.0, 0.9, 0.6))


# ----- more FUN --------------------------------------------------------
@game
def a_low_hp(act: Any) -> None:
    tg = targets(act)
    for p in tg:
        try:
            _spz(p).hitpoints = 120
        except Exception:
            pass
    count_msg('low hp', len(tg))


@game
def a_snow(act: Any) -> None:
    for i in range(60):
        later(0.1 * i, PCall(_emit, rand_in_map(act, 8.0), 'ice', 6,
                               0.2))
    say('snow (6 s)', (0.8, 0.95, 1.0))


@game
def a_curse_all(act: Any) -> None:
    tg = targets(act)
    for p in tg:
        try:
            _spz(p).handlemessage(bs.PowerupMessage('curse'))
        except Exception:
            pass
    count_msg('curse', len(tg))


# ----- always-on helpers (EX) -----------------------------------------
def ex_flip(key: str, label: str) -> None:
    EX[key] = not EX.get(key, False)
    say(label + (': ON' if EX[key] else ': off'),
        (0.6, 1.0, 0.7) if EX[key] else (1.0, 0.7, 0.4))


def extra_tick(act: Any, k: int, t: float) -> None:
    rank_sync_tick(act, k)
    vol_tick(act, k, t)
    ann_tick(k)
    tint_tick(act, k, t)
    fl_tick(act, k)
    if EX.get('auto_pu') and k % 120 == 0:
        for p in targets(act):
            _spz(p).handlemessage(bs.PowerupMessage(
                random.choice(POWERUPS)[0]))
    if EX.get('auto_heal') and k % 20 == 0:
        for p in targets(act):
            _spz(p).handlemessage(bs.PowerupMessage('health'))
    if EX.get('auto_box') and k % 100 == 0:
        make_powerup(random.choice(POWERUPS)[0], rand_in_map(act, 6.0))
    if EX.get('snowfall') and k % 6 == 0:
        _emit(rand_in_map(act, 8.0), 'ice', 4, 0.2)
    if EX.get('lightshow') and k % 10 == 0:
        a = random.choice(FX_COLORS)[1]
        try:
            lt = bs.newnode('light', attrs={
                'position': rand_in_map(act, 3.0), 'color': a,
                'radius': 0.8, 'intensity': 1.0,
                'volume_intensity_scale': 6.0})
            bs.animate(lt, 'intensity', {0: 0, 0.1: 3.0, 0.5: 0})
            bs.timer(0.6, lt.delete)
        except Exception:
            pass


def register_v2() -> None:
    PU = 'powerups'
    for kind, lab in POWERUPS:
        reg(PU, 'give_' + kind, 'Give: ' + lab,
            lambda kind=kind: a_give(kind), 'Power-up straight onto the '
            'target.')
    reg(PU, 'give_all', 'GIVE EVERY POWER-UP', a_give_all,
        'All power-ups at once (no curse).', color=(0.3, 0.5, 0.3))
    for kind, lab in POWERUPS:
        reg(PU, 'box_' + kind, 'Box: ' + lab,
            lambda kind=kind: a_drop_box(kind), 'Drops a box next to the '
            'target.')
    reg(PU, 'box_circle', 'Circle of boxes', a_box_circle, 'All kinds.')
    reg(PU, 'box_rain', 'Power-up rain', a_box_rain, '5 s of boxes.')
    for key, lab, tip in (
            ('auto_pu', 'AUTO random power-up', 'Every 6 s.'),
            ('auto_heal', 'AUTO health', 'Health every second.'),
            ('auto_box', 'AUTO boxes on map', 'A box every 5 s.')):
        reg(PU, 'ex_' + key, lab, lambda key=key, lab=lab: ex_flip(key, lab),
            tip, lambda key=key: bool(EX.get(key)))

    EM = 'emotes'
    for lab, msg, ms in (('Celebrate 3 s', 'celebrate', 3000),
                         ('Celebrate 10 s', 'celebrate', 10000),
                         ('Sleep 4 s', 'knockout', 4000),
                         ('Sleep 12 s', 'knockout', 12000),
                         ('Flash', 'flash', 0)):
        reg(EM, 'em_' + lab, lab, lambda msg=msg, ms=ms: a_emote_node(msg, ms),
            'Plays the animation on the target.')
    reg(EM, 'em_dance', 'DANCE 10 s', a_dance, 'Repeats celebrate.')
    reg(EM, 'em_spin', 'Twirl', a_twirl, 'Twirls the character.')
    reg(EM, 'em_curse', 'Curse (timer)', a_curse_all,
        'Curse power-up: explodes in 5 s!', color=(0.6, 0.2, 0.3))
    for ph in PHRASES:
        reg(EM, 'say_' + ph, 'Float: ' + ph, lambda ph=ph: a_phrase(ph),
            'Coloured text over the target.')

    TP = 'teleport'
    for w in ('centre', 'sky', 'corner NW', 'corner NE', 'corner SW',
              'corner SE', 'left edge', 'right edge'):
        reg(TP, 'tp_' + w, 'To ' + w, lambda w=w: a_tp_to(w), 'Teleports '
            'the target.')
    reg(TP, 'tp_rand', 'Scatter randomly', a_tp_random, 'Random spots.')
    reg(TP, 'tp_line', 'Line up', a_tp_line, 'In a row at the centre.')
    reg(TP, 'tp_circle', 'Circle', a_tp_circle, 'Around the centre.')
    reg(TP, 'tp_tower', 'Tower', a_tp_tower, 'Stacked upwards.')
    reg(TP, 'tp_gather', 'Gather to ME', a_tp_gather, 'Everyone next '
        'to you.')
    reg(TP, 'tp_swap', 'Swap with random', a_tp_swap, 'You <-> somebody.')

    CM = 'camera'
    for mode in ('normal', 'follow', 'rotate', 'orbit'):
        reg(CM, 'cam_' + mode, 'Camera: ' + mode,
            lambda mode=mode: a_cam_mode(mode), 'Camera mode.')
    for v in (0.5, 1.0, 3.0, 8.0):
        reg(CM, 'shake' + str(v), 'Shake x' + str(v),
            lambda v=v: a_cam_shake(v), 'Camera shake.')
    reg(CM, 'cinema', 'CINEMA (rotate + slow)', a_cinema, 'Cool replay look.')
    for key in ('slowmo', 'vig_strong', 'vig_soft', 'night'):
        it = BY_KEY.get(key)
        if it is not None:
            reg(CM, 'cm_' + key, it.label, it.fn, it.tip, it.on, it.color)

    F = 'fun'
    reg(F, 'low_hp', 'Low HP (sudden death)', a_low_hp, 'One hit kills.')
    reg(F, 'snow', 'Snow burst', a_snow, '6 s.')
    for key, lab, tip in (
            ('snowfall', 'SNOWFALL (on/off)', 'Endless snow.'),
            ('lightshow', 'LIGHT SHOW (on/off)', 'Random coloured flashes.')):
        reg(F, 'ex_' + key, lab, lambda key=key, lab=lab: ex_flip(key, lab),
            tip, lambda key=key: bool(EX.get(key)))
# =====================================================================
#  v2.1: SPAWNER engine (image, colour, size, count) + SHAPES +
#        DISASTERS + ADMIN
# =====================================================================
BOMB_TEX: dict = {'normal': 'bombColor', 'ice': 'bombColorIce',
                  'sticky': 'bombStickyColor', 'impact': 'impactBombColor',
                  'land_mine': 'landMine', 'tnt': 'tnt'}
POWER_TEX: dict = {'triple_bombs': 'powerupBomb', 'ice_bombs':
                   'powerupIceBombs', 'punch': 'powerupPunch',
                   'impact_bombs': 'powerupImpactBombs',
                   'land_mines': 'powerupLandMines', 'sticky_bombs':
                   'powerupStickyBombs', 'shield': 'powerupShield',
                   'health': 'powerupHealth', 'curse': 'powerupCurse'}
SIZE_LEVELS: list = [0.5, 1.0, 2.0, 4.0, 8.0]
COUNT_LEVELS: list = [1, 3, 5, 10, 25, 50]
SP: dict = {}          # per-mode selection: {'spawn': {...}, ...}
TRACK: dict = {'bomb': [], 'powerup': [], 'bot': []}


def _mk_bomb(*a: Any) -> None:
    TRACK['bomb'].append(make_bomb(*a))


def _mk_pu(*a: Any) -> None:
    TRACK['powerup'].append(make_powerup(*a))


def sp_state(mode: str) -> dict:
    return SP.setdefault(mode, {'sel': 0, 'color': None, 'size': 1.0,
                                'count': 1})


def skin_icon(name: str) -> tuple:
    try:
        ap = babase.app.classic.spaz_appearances[name]
        return (getattr(ap, 'icon_texture', ''),
                getattr(ap, 'icon_mask_texture', ''))
    except Exception:
        return ('', '')


def spawn_entries(mode: str) -> list:
    """dict(label, kind, key, tex, mask, size_ok)  for the picker."""
    out: list = []
    if mode == 'spawn':
        for k, lab, _c in BOMB_TYPES:
            out.append({'label': lab + ' bomb', 'kind': 'bomb', 'key': k,
                        'tex': BOMB_TEX.get(k, ''), 'mask': '',
                        'size_ok': True})
        for k, lab in BLAST_TYPES:
            out.append({'label': 'Blast: ' + lab, 'kind': 'blast', 'key': k,
                        'tex': BOMB_TEX.get(k, ''), 'mask': '',
                        'size_ok': True})
        for k, lab in POWERUPS:
            out.append({'label': 'Box: ' + lab, 'kind': 'powerup', 'key': k,
                        'tex': POWER_TEX.get(k, ''), 'mask': '',
                        'size_ok': False})
    elif mode == 'bots':
        for name in BOT_NAMES:
            cls = getattr(_sb, name, None) if _sb is not None else None
            ch = str(getattr(cls, 'character', 'Spaz')) if cls else 'Spaz'
            tex, mask = skin_icon(ch)
            out.append({'label': name.replace('Bot', ' bot'),
                        'kind': 'bot', 'key': name, 'tex': tex,
                        'mask': mask, 'size_ok': True})
        for nm in all_skins():
            tex, mask = skin_icon(nm)
            out.append({'label': 'Clone: ' + nm, 'kind': 'skinbot',
                        'key': nm, 'tex': tex, 'mask': mask,
                        'size_ok': True})
    else:                                   # skins (wear)
        for nm in all_skins():
            tex, mask = skin_icon(nm)
            out.append({'label': nm, 'kind': 'wear', 'key': nm,
                        'tex': tex, 'mask': mask, 'size_ok': False})
    return out


def _color_pair(idx: Any) -> tuple | None:
    if idx is None:
        return None
    i = int(idx) % len(PALETTE)
    return PALETTE[i][1], PALETTE[(i + 7) % len(PALETTE)][1]


def _scale_node(obj: Any, size: float) -> None:
    if abs(size - 1.0) < 0.01:
        return
    for holder in (obj, getattr(obj, 'node', None)):
        if holder is None:
            continue
        for attr in ('scale', 'mesh_scale', 'model_scale'):
            try:
                setattr(holder, attr, size)
                return
            except Exception:
                continue


@game
def a_spawner(act: Any, e: dict, color: Any, size: float, n: int) -> None:
    kind, key = e['kind'], e['key']
    pair = _color_pair(color)
    if kind == 'wear':
        tg = targets(act)
        for p in tg:
            flags_of(p)['skin'] = key
            flags_of(p)['spaz'] = 0
            if pair:
                flags_of(p)['color'] = pair
        count_msg('wear ' + key, len(tg))
        return
    tg = targets(act) or pick(act, 'all')
    if kind == 'bomb':
        for p in tg:
            for i in range(n):
                pos = pos_near(p, 1.0 + 0.6 * n ** 0.5, 1.5)
                later(0.1 * i, PCall(_mk_bomb, key, pos, (0, 0, 0),
                                     2.0 * size, None, p))
    elif kind == 'blast':
        for p in tg:
            for i in range(n):
                pos = pos_near(p, 1.0 + 0.6 * n ** 0.5, 0.5)
                later(0.15 * i, PCall(make_blast, key, pos, 2.5 * size, p))
    elif kind == 'powerup':
        for p in tg:
            for i in range(n):
                pos = pos_near(p, 2.0 + 0.4 * n ** 0.5, 0.8)
                later(0.1 * i, PCall(_mk_pu, key, pos))
    else:                                   # bot / skinbot
        cls = getattr(_sb, 'BomberBot' if kind == 'skinbot' else key, None)
        if cls is None:
            say('bot class missing', (1.0, 0.5, 0.4))
            return
        bots = bot_set(act)
        for i in range(n):
            if tg:
                pos = pos_near(tg[i % len(tg)], 6.0, 0.5)
            else:
                r = rand_in_map(act)
                pos = (r[0], 3.0, r[2])
            bot = bots.spawn_bot(cls, pos=pos, spawn_time=0.4)
            TRACK['bot'].append(bot)
            later(0.7, PCall(_dress_bot, bot, e, pair, size))
        try:
            bots.start_moving()
        except Exception:
            pass
    say('spawned %dx %s' % (n, e['label']), (0.6, 1.0, 0.7))


@game
def a_remove(act: Any, e: dict) -> None:
    kind = e['kind']
    if kind == 'wear':
        a_skin_restore()
        return
    grp = {'bomb': 'bomb', 'blast': 'bomb', 'powerup': 'powerup',
           'bot': 'bot', 'skinbot': 'bot'}.get(kind, 'bomb')
    n = 0
    for obj in list(TRACK[grp]):
        try:
            obj.handlemessage(bs.DieMessage())
            n += 1
        except Exception:
            pass
    TRACK[grp].clear()
    say('removed %d spawned %s' % (n, grp), (1.0, 0.8, 0.5))


def _dress_bot(bot: Any, e: dict, pair: Any, size: float) -> None:
    try:
        if e['kind'] == 'skinbot':
            apply_skin(bot, e['key'])
        if pair:
            apply_color(bot, pair[0], pair[1])
        _scale_node(bot, size)
    except Exception:
        pass


# ----- SHAPES ----------------------------------------------------------
SHAPES: list = ['circle', 'square', 'spiral', 'heart', 'line', 'grid',
                'pyramid']
SHAPE_ITEMS: list = [('tnt', 'TNT'), ('land_mine', 'mines'),
                     ('ice', 'ice bombs'), ('sticky', 'sticky bombs'),
                     ('box', 'power-up boxes')]


def shape_pts(shape: str) -> list:
    pts: list = []
    if shape == 'circle':
        for i in range(16):
            a = 6.2832 * i / 16
            pts.append((math.cos(a) * 4.5, 0.0, math.sin(a) * 4.5))
    elif shape == 'square':
        for i in range(-4, 5):
            for j in (-4, 4):
                pts.append((i, 0.0, j))
                pts.append((j, 0.0, i))
    elif shape == 'spiral':
        for i in range(30):
            a, r = i * 0.55, 0.6 + i * 0.16
            pts.append((math.cos(a) * r, 0.0, math.sin(a) * r))
    elif shape == 'heart':
        for i in range(28):
            t = 6.2832 * i / 28
            x = 16 * math.sin(t) ** 3
            z = (13 * math.cos(t) - 5 * math.cos(2 * t) -
                 2 * math.cos(3 * t) - math.cos(4 * t))
            pts.append((x * 0.32, 0.0, z * 0.32))
    elif shape == 'line':
        for i in range(-8, 9):
            pts.append((i * 1.3, 0.0, 0.0))
    elif shape == 'grid':
        for i in range(-2, 3):
            for j in range(-2, 3):
                pts.append((i * 2.2, 0.0, j * 2.2))
    else:                                   # pyramid
        for lvl in range(5):
            for i in range(5 - lvl):
                pts.append(((i - (4 - lvl) / 2.0) * 1.6, lvl * 1.3, 0.0))
    return pts


@game
def a_shape(act: Any, shape: str, item: str) -> None:
    tg = targets(act)
    for p in tg:
        x, y, z = pos_of(spaz_of(p))
        for i, (dx, dy, dz) in enumerate(shape_pts(shape)):
            pos = (x + dx, y + 1.0 + dy, z + dz)
            if item == 'box':
                later(0.03 * i, PCall(
                    make_powerup, random.choice(POWERUPS)[0], pos))
            else:
                later(0.03 * i, PCall(make_bomb, item, pos, (0, 0, 0),
                                        2.0, None, p))
    count_msg(shape + ' of ' + item, len(tg))


# ----- DISASTERS -------------------------------------------------------
def _shake(power: float) -> None:
    try:
        bs.camerashake(power)
    except Exception:
        pass


@game
def a_earthquake(act: Any) -> None:
    for i in range(24):
        later(0.25 * i, PCall(_quake_step, act))
    say('EARTHQUAKE!', (1.0, 0.6, 0.3))


def _quake_step(act: Any) -> None:
    _shake(2.0)
    for p in players_of(act):
        sp = spaz_of(p)
        if sp is None:
            continue
        x, y, z = pos_of(sp)
        try:
            sp.node.position = (x + random.uniform(-0.6, 0.6), y + 0.4,
                                z + random.uniform(-0.6, 0.6))
        except Exception:
            pass


@game
def a_blackhole(act: Any) -> None:
    cx, cz = _mid(act)
    for i in range(60):
        later(0.08 * i, PCall(_pull, act, cx, cz))
    later(5.0, PCall(make_blast, 'tnt', (cx, 1.5, cz), 6.0))
    say('BLACK HOLE (5 s)', (0.7, 0.5, 1.0))


def _pull(act: Any, cx: float, cz: float) -> None:
    for p in players_of(act):
        sp = spaz_of(p)
        if sp is None:
            continue
        x, y, z = pos_of(sp)
        try:
            sp.node.position = (x + (cx - x) * 0.12, y + 0.05,
                                z + (cz - z) * 0.12)
        except Exception:
            pass
    _emit((cx, 1.5, cz), 'metal', 6, 0.5)


@game
def a_lightning(act: Any) -> None:
    for i in range(12):
        pos = rand_in_map(act, 0.5)
        later(0.35 * i, PCall(_bolt, pos))
    say('LIGHTNING STORM', (0.9, 0.9, 1.0))


def _bolt(pos: Sequence[float]) -> None:
    _shake(1.0)
    try:
        lt = bs.newnode('light', attrs={
            'position': (pos[0], pos[1] + 2, pos[2]),
            'color': (0.8, 0.9, 1.0), 'radius': 1.4, 'intensity': 2.0,
            'volume_intensity_scale': 8.0})
        bs.animate(lt, 'intensity', {0: 0, 0.05: 6.0, 0.4: 0})
        bs.timer(0.5, lt.delete)
    except Exception:
        pass
    try:
        make_blast('normal', pos, 2.0)
    except Exception:
        pass


@game
def a_tsunami(act: Any) -> None:
    x0, y0, z0, x1, y1, z1 = bounds(act)
    for i in range(20):
        x = x0 + (x1 - x0) * i / 19.0
        for j in range(5):
            z = z0 + (z1 - z0) * j / 4.0
            later(0.18 * i, PCall(make_blast, 'ice', (x, 0.8, z), 2.2))
    say('TSUNAMI of ice', (0.5, 0.85, 1.0))


@game
def a_hail(act: Any) -> None:
    for i in range(60):
        pos = rand_in_map(act, 12.0)
        later(0.1 * i, PCall(make_bomb, 'ice', pos, (0, -6, 0), 1.5))
    say('HAIL STORM', (0.7, 0.9, 1.0))


@game
def a_volcano(act: Any) -> None:
    cx, cz = _mid(act)
    for i in range(40):
        v = (random.uniform(-6, 6), random.uniform(10, 16),
             random.uniform(-6, 6))
        later(0.12 * i, PCall(make_bomb, random.choice(BOMB_KEYS),
                                (cx, 1.0, cz), v, 2.0))
    say('VOLCANO', (1.0, 0.5, 0.2))


@game
def a_mine_storm(act: Any) -> None:
    for i in range(40):
        pos = rand_in_map(act, 10.0)
        later(0.1 * i, PCall(make_bomb, 'land_mine', pos, (0, -4, 0), 2.0))
    say('MINE STORM', (1.0, 0.9, 0.4))


@game
def a_apocalypse(act: Any) -> None:
    a_earthquake()
    later(1.0, a_lightning)
    later(2.0, a_volcano)
    later(3.0, a_hail)
    later(4.0, a_tsunami)
    say('APOCALYPSE', (1.0, 0.2, 0.2))


# ----- ADMIN (works when YOU host) ------------------------------------
def _client_id(p: Any) -> Any:
    try:
        return p.sessionplayer.inputdevice.client_id
    except Exception:
        return None


def _kick_players(pl: list, ban: int) -> int:
    n = 0
    for p in pl:
        cid = _client_id(p)
        if cid is None or cid == -1 or is_local(p):
            continue
        try:
            bs.disconnect_client(cid, ban_time=ban)
            n += 1
        except Exception:
            pass
    return n


@game
def a_kick_target(act: Any, ban: int = 0) -> None:
    n = _kick_players(targets(act, False), ban)
    say('kicked %d (only remote players on a server you host)' % n,
        (1.0, 0.8, 0.5))


@game
def a_kick_others(act: Any) -> None:
    n = _kick_players([p for p in players_of(act) if not is_local(p)], 0)
    say('kicked %d' % n, (1.0, 0.8, 0.5))


@game
def a_list_ids(act: Any) -> None:
    for p in players_of(act):
        say('%s  id=%s' % (pname(p), _client_id(p)), (0.8, 0.9, 1.0))


@game
def a_say_rules(act: Any) -> None:
    for t in ('RULES: no spam', 'be nice', 'have fun!'):
        bs.broadcastmessage(t, color=(1, 0.9, 0.3))


def register_v21() -> None:
    SH = 'shapes'
    for shape in SHAPES:
        for item, lab in SHAPE_ITEMS:
            reg(SH, 'shape_%s_%s' % (shape, item),
                shape.title() + ' of ' + lab,
                lambda shape=shape, item=item: a_shape(shape, item),
                'Builds a ' + shape + ' of ' + lab + ' around the target.')
    DS = 'disasters'
    for key, lab, fn, tip in (
            ('quake', 'EARTHQUAKE', a_earthquake, 'Shakes everybody 6 s.'),
            ('hole', 'BLACK HOLE', a_blackhole, 'Pulls to the centre.'),
            ('storm', 'LIGHTNING STORM', a_lightning, 'Bolts + blasts.'),
            ('tsunami', 'TSUNAMI', a_tsunami, 'A wave of ice blasts.'),
            ('hail', 'HAIL STORM', a_hail, 'Ice bombs fall.'),
            ('volcano', 'VOLCANO', a_volcano, 'Bombs erupt up.'),
            ('minestorm', 'MINE STORM', a_mine_storm, 'Mines rain.'),
            ('apoc', 'APOCALYPSE', a_apocalypse, 'Everything at once.')):
        reg(DS, 'dis_' + key, lab, fn, tip, color=(0.55, 0.2, 0.2),
            confirm=(key == 'apoc'))
    AD = 'admin'
    reg(AD, 'ad_kick', 'Kick target', lambda: a_kick_target(0),
        'Remote players only.', confirm=True, color=(0.6, 0.2, 0.2))
    reg(AD, 'ad_ban', 'Ban target 5 min', lambda: a_kick_target(300),
        'Kick + 5 min ban.', confirm=True, color=(0.6, 0.2, 0.2))
    reg(AD, 'ad_kick_all', 'Kick ALL others', a_kick_others,
        'Everyone except you.', confirm=True, color=(0.6, 0.2, 0.2))
    reg(AD, 'ad_ids', 'Show client ids', a_list_ids, 'Chat of ids.')
    reg(AD, 'ad_rules', 'Announce rules', a_say_rules, 'To everybody.')
    for k in ('end_game', 'kill_all', 'revive_all', 'heal_all', 'freeze_all'):
        it = BY_KEY.get(k)
        if it is not None:
            reg(AD, 'ad_' + k, it.label, it.fn, it.tip, it.on, it.color,
                it.confirm)
# =====================================================================
#  RANK SYSTEM  +  CHAT COMMANDS  (levels, holders by ID, 150+ commands)
# =====================================================================
#  key, label, level, max holders (None = unlimited), crown spec, icons
RANK_DEFS: list = [
    ('bd7', 'ByDafuqBoom7', 100, None, 'text:ByDafuqBoom7',
     ('TROPHY1', 'TICKET')),
    ('creator', 'CREATOR', 90, 5, 'creator', ('TROPHY2', 'LOGO_FLAT')),
    ('owner', 'OWNER', 80, None, 'owner', ('TROPHY3', 'PARTY_ICON')),
    ('coowner', 'CO-OWNER', 70, None, 'coowner', ('TICKET', 'MUSIC_NOTE')),
    ('sadmin', 'SUPER ADMIN', 60, None, 'sadmin', ('LOGO_FLAT', 'TICKET')),
    ('admin', 'ADMIN', 50, None, 'admin', ('PARTY_ICON', 'TROPHY4')),
    ('mod', 'MODERATOR', 40, None, 'mod', ('MUSIC_NOTE', 'TICKET')),
    ('helper', 'HELPER', 30, None, 'helper', ('TICKET', 'PARTY_ICON')),
    ('vip', 'VIP', 20, None, 'vip', ('LOGO_FLAT', 'MUSIC_NOTE')),
    ('elite', 'ELITE', 15, None, 'elite', ('TICKET', 'TICKET')),
    ('pro', 'PRO', 10, None, 'pro', ('MUSIC_NOTE', 'MUSIC_NOTE')),
]
RDEF: dict = {r[0]: r for r in RANK_DEFS}
HOST_LEVEL = 100
MUTED: set = set()
WARNS: dict = {}


def holders() -> dict:
    h = CFG.get('rank_holders')
    if not isinstance(h, dict):
        h = {}
        CFG['rank_holders'] = h
    return h


def norm_id(s: Any) -> str:
    return str(s).strip().lower()


def add_holder(rank: str, ident: str) -> str:
    ident = norm_id(ident)
    if not ident:
        return 'type an id / name first'
    d = RDEF.get(rank)
    if d is None:
        return 'unknown rank'
    h = holders()
    for k in list(h):                       # one rank per id
        if ident in h[k]:
            h[k].remove(ident)
    lst = h.setdefault(rank, [])
    if d[3] is not None and len(lst) >= d[3]:
        return d[1] + ' is full (max %d)' % d[3]
    lst.append(ident)
    save_cfg()
    return 'added ' + ident + ' to ' + d[1]


def remove_holder(rank: str, ident: str | None = None) -> str:
    lst = holders().get(rank, [])
    if not lst:
        return 'nobody has that rank'
    if ident:
        ident = norm_id(ident)
        if ident in lst:
            lst.remove(ident)
        else:
            return 'not found'
    else:
        lst.pop()
    save_cfg()
    return 'removed from ' + RDEF[rank][1]


def roster() -> list:
    try:
        return list(bs.get_game_roster())
    except Exception:
        return []


def ids_of_client(cid: Any) -> set:
    out: set = set()
    if cid is None:
        return out
    out.add(norm_id(cid))
    for r in roster():
        if r.get('client_id') == cid:
            out.add(norm_id(r.get('account_id', '')))
            out.add(norm_id(r.get('display_string', '')))
            for pl in r.get('players', []):
                out.add(norm_id(pl.get('name', '')))
                out.add(norm_id(pl.get('name_full', '')))
    out.discard('')
    out.discard('none')
    return out


def _variants(ids: Any) -> set:
    """pb-XXXX and XXXX are the same account id."""
    out: set = set()
    for x in ids:
        x = norm_id(x)
        if not x:
            continue
        out.add(x)
        if x.startswith('pb-'):
            out.add(x[3:])
        else:
            out.add('pb-' + x)
    return out


def ids_of_player(p: Any) -> set:
    out = ids_of_client(_client_id(p))
    try:
        dev = p.sessionplayer.inputdevice
        for fn in ('get_v1_account_id', 'get_account_id'):
            try:
                out.add(norm_id(getattr(dev, fn)()))
            except Exception:
                pass
    except Exception:
        pass
    out.add(norm_id(pname(p)))
    try:
        out.add(norm_id(p.getname()))
    except Exception:
        pass
    return out


def rank_of_ids(ids: set) -> Any:
    best = None
    ids = _variants(ids)
    for key, lst in holders().items():
        if key in RDEF and any(_variants([i]) & ids for i in lst):
            if best is None or RDEF[key][2] > RDEF[best][2]:
                best = key
    return best


def level_of_ids(ids: set) -> int:
    r = rank_of_ids(ids)
    return RDEF[r][2] if r else 0


def level_of_player(p: Any) -> int:
    if is_local(p):
        return HOST_LEVEL
    return level_of_ids(ids_of_player(p))


def rank_label(level: int) -> str:
    best = 'member'
    for key, d in RDEF.items():
        if d[2] <= level and (best == 'member' or d[2] > RDEF[best][2]):
            best = key
    return RDEF[best][1] if best in RDEF else 'MEMBER'


# ---- sync crowns of ranked players -----------------------------------
def sync_rank_crowns(act: Any) -> None:
    if not holders():
        return
    for p in players_of(act):
        key = rank_of_ids(ids_of_player(p)) if not is_local(p) else \
            rank_of_ids(ids_of_player(p))
        f = flags_of(p) if (key or POWERS.get(id(p))) else None
        if f is None:
            continue
        spec = RDEF[key][4] if key else None
        if spec and f.get('rank_auto') != spec:
            f['rank'] = spec
            f['rank_auto'] = spec
            f['spaz'] = 0
        elif not key and f.get('rank_auto'):
            f.pop('rank', None)
            f.pop('rank_auto', None)
            f['spaz'] = 0
            clear_rank(p)


# =====================================================================
#  COMMAND ENGINE
# =====================================================================
CMDS: dict = {}


def reply(ctx: dict, text: str,
          color: Sequence[float] = (0.6, 1.0, 0.7)) -> None:
    try:
        if ctx['cid'] in (-1, None):
            bs.broadcastmessage(text, color=tuple(color))
        else:
            bs.broadcastmessage(text, color=tuple(color),
                                clients=[ctx['cid']], transient=True)
    except Exception:
        say(text, color)


def C(name: str, level: int, desc: str, fn: Callable,
      usage: str = '') -> None:
    CMDS[name] = {'name': name, 'level': level, 'desc': desc, 'fn': fn,
                  'usage': usage}


def caller_players(act: Any, ctx: dict) -> list:
    if ctx['cid'] in (-1, None):
        return [p for p in players_of(act) if is_local(p)]
    return [p for p in players_of(act) if _client_id(p) == ctx['cid']]


def resolve(act: Any, ctx: dict, arg: str | None) -> list:
    me = caller_players(act, ctx)
    arg = (arg or 'me').strip()
    low = arg.lower()
    allp = [p for p in players_of(act) if spaz_of(p) is not None]
    if low in ('me', 'self', ''):
        out = [p for p in me if spaz_of(p) is not None]
    elif low == 'all':
        out = allp
    elif low == 'others':
        out = [p for p in allp if p not in me]
    else:
        out = [p for p in allp if low in pname(p).lower() or
               low in ids_of_player(p)]
    keep = []
    for p in out:
        if p in me or ctx['level'] >= HOST_LEVEL or \
                level_of_player(p) < ctx['level']:
            keep.append(p)
    return keep


def run_on(players: list, fn: Callable) -> None:
    old = STATE['mode']
    try:
        for p in players:
            STATE['mode'] = 'p:' + pname(p)
            fn()
    finally:
        STATE['mode'] = old


def tcmd(name: str, level: int, desc: str, fn: Callable,
         usage: str = '[player|all|others]') -> None:
    """Command applied to the chosen players."""
    def h(ctx: dict, args: list) -> None:
        act = get_act()
        if act is None:
            reply(ctx, 'no game running', (1, 0.6, 0.4))
            return
        ts = resolve(act, ctx, args[0] if args else 'me')
        if not ts:
            reply(ctx, 'no valid target (higher ranks are protected)',
                  (1, 0.7, 0.4))
            return
        run_on(ts, fn)
        reply(ctx, '/' + name + ' -> ' + ', '.join(
            short(pname(p), 10) for p in ts[:4]) +
            (' +%d' % (len(ts) - 4) if len(ts) > 4 else ''))
    C(name, level, desc, h, usage)


def gcmd(name: str, level: int, desc: str, fn: Callable,
         usage: str = '') -> None:
    """Command without a player target (world / spawn)."""
    def h(ctx: dict, args: list) -> None:
        act = get_act()
        if act is None:
            reply(ctx, 'no game running', (1, 0.6, 0.4))
            return
        me = caller_players(act, ctx)
        old = STATE['mode']
        try:
            STATE['mode'] = ('p:' + pname(me[0])) if me else 'me'
            fn(*args) if usage else fn()
        finally:
            STATE['mode'] = old
        reply(ctx, '/' + name + ' done')
    C(name, level, desc, h, usage)


def _num(a: Any, default: float, lo: float, hi: float) -> float:
    try:
        return max(lo, min(hi, float(a)))
    except Exception:
        return default


def _fmt_cmds(level: int, page: int = 0, per: int = 14) -> str:
    names = sorted(n for n, c in CMDS.items() if c['level'] <= level)
    pages = max(1, (len(names) + per - 1) // per)
    page = max(0, min(page, pages - 1))
    chunk = names[page * per:(page + 1) * per]
    return 'cmds %d/%d (%d): ' % (page + 1, pages, len(names)) + \
        ' '.join('/' + n for n in chunk)


def build_commands() -> None:
    CMDS.clear()
    # ------------------------------------------------------ level 0
    C('help', 0, 'List the commands you may use', lambda c, a: reply(
        c, _fmt_cmds(c['level'], int(_num(a[0] if a else 1, 1, 1, 99)) - 1)),
      '[page]')
    C('cmds', 0, 'Same as /help', CMDS['help']['fn'], '[page]')
    C('ranks', 0, 'Show every rank and its level', lambda c, a: reply(
        c, '  '.join('%s=%d' % (d[1], d[2]) for d in RANK_DEFS)))
    C('myrank', 0, 'Your rank and level', lambda c, a: reply(
        c, 'you are %s (level %d)' % (rank_label(c['level']), c['level'])))
    C('id', 0, 'Your client id', lambda c, a: reply(
        c, 'your id: ' + str(c['cid'])))
    C('list', 0, 'Players and their ids', lambda c, a: reply(
        c, '  '.join('%s=%s' % (short(pname(p), 9), _client_id(p))
                      for p in players_of(get_act()))
        if get_act() else 'no game'))
    C('rules', 0, 'Show the rules', lambda c, a: reply(
        c, 'be nice - no spam - have fun'))
    C('discord', 0, 'Mod discord', lambda c, a: reply(
        c, 'CRX SQUAD  ' + DISCORD, (0.6, 0.8, 1.0)))
    C('credits', 0, 'Who made the mod', lambda c, a: reply(
        c, 'PRIME BOX by ' + CREDIT, (1, 0.9, 0.4)))
    C('about', 0, 'About', CMDS['credits']['fn'])
    C('time', 0, 'Clock', lambda c, a: reply(
        c, time.strftime('%H:%M:%S')))
    C('roll', 0, 'Roll a die', lambda c, a: reply(
        c, 'you rolled ' + str(random.randint(1, int(_num(
            a[0] if a else 6, 6, 2, 1000))))), '[sides]')
    C('flip', 0, 'Flip a coin', lambda c, a: reply(
        c, random.choice(['HEADS', 'TAILS'])))
    C('8ball', 0, 'Ask the ball', lambda c, a: reply(c, random.choice(
        ['yes', 'no', 'maybe', 'ask later', 'definitely', 'never'])),
      '<question>')
    C('hello', 0, 'Say hello', lambda c, a: reply(c, 'hello ' + ' '.join(
        a or ['world'])))
    for i, ph in enumerate(PHRASES):
        gcmd('say_' + ph.lower().strip('!: )(').replace(' ', ''), 0,
             'Float "' + ph + '"', lambda ph=ph: a_phrase(ph))
    # ------------------------------------------------------ level 10-20
    tcmd('dance', 10, 'Dance 10 s', a_dance)
    tcmd('celebrate', 10, 'Celebrate', lambda: a_emote_node('celebrate', 3000))
    tcmd('spin', 10, 'Spin around', a_twirl)
    tcmd('flash', 10, 'Flash', lambda: a_emote_node('flash', 0))
    for nm, rgb in FX_COLORS:
        tcmd('flash_' + nm, 15, 'Flash ' + nm,
             lambda rgb=rgb: a_fx_flash(rgb))
    for k in TRAIL_KINDS:
        tcmd('trail_' + k, 20, 'Trail: ' + k,
             lambda k=k: set_flag('trail', k, 'trail ' + k))
    tcmd('rainbow', 20, 'Rainbow body', lambda: set_flag(
        'rainbow', None, 'rainbow'))
    for i, (nm, rgb) in enumerate(PALETTE):
        tcmd('c_' + nm, 20, 'Body colour ' + nm,
             lambda i=i: a_color(i))
    tcmd('colorrandom', 20, 'Random colour', lambda: a_color(0, True))
    for k in TRAIL_KINDS:
        tcmd('fx_' + k, 20, 'Particle burst ' + k,
             lambda k=k: a_fx_burst(k))
    tcmd('fireworks', 20, 'Fireworks', a_fx_fireworks)
    tcmd('ring', 20, 'Shock ring', a_fx_ring)

    def _skin(c: dict, a: list) -> None:
        act = get_act()
        if act is None or not a:
            reply(c, 'usage: /skin <character name> [player]', (1, .7, .4))
            return
        ts = resolve(act, c, a[1] if len(a) > 1 else 'me')
        names = all_skins()
        want = a[0].lower()
        nm = next((n for n in names if n.lower() == want), None) or next(
            (n for n in names if want in n.lower()), None)
        if nm is None:
            reply(c, 'no such skin', (1, .7, .4))
            return
        run_on(ts, lambda: a_skin(nm))
        reply(c, 'skin ' + nm)
    C('skin', 20, 'Wear a character skin', _skin, '<name> [player]')
    tcmd('skinrandom', 20, 'Random skin', a_skin_random)
    tcmd('skinreset', 20, 'Original skin', a_skin_restore)
    # ------------------------------------------------------ level 30
    tcmd('heal', 30, 'Full health', lambda: a_heal('target'))
    tcmd('shield', 30, 'Shield', lambda: a_shield('target'))
    tcmd('revive', 30, 'Bring back a dead player', lambda: a_respawn(
        'target'))
    tcmd('gloves', 30, 'Boxing gloves', lambda: set_flag(
        'gloves', None, 'gloves'))
    tcmd('infbomb', 30, 'Infinite bombs', lambda: set_flag(
        'infbomb', None, 'infinite bombs'))
    tcmd('mix', 30, 'Random bomb type every throw', lambda: set_flag(
        'mix', None, 'mix'))
    tcmd('regen', 30, 'Regeneration', lambda: set_flag(
        'regen', None, 'regen'))
    tcmd('giveall', 30, 'Every power-up', a_give_all)
    tcmd('randompu', 30, 'Random power-up', lambda: a_random_powerup(
        'target'))
    for k, lab in POWERUPS:
        tcmd('p_' + k, 30, 'Power-up ' + lab, lambda k=k: a_give(k))
    for k, lab, _c in BOMB_TYPES:
        tcmd('b_' + k, 30, 'Throw ' + lab + ' bombs',
             lambda k=k: set_flag('bomb', k, 'bombs ' + k))
    tcmd('emote_sleep', 30, 'Make sleep 4 s',
         lambda: a_emote_node('knockout', 4000))
    # ------------------------------------------------------ level 40
    tcmd('kill', 40, 'Kill', lambda: a_kill('target'))
    tcmd('freeze', 40, 'Freeze', lambda: a_freeze('target'))
    tcmd('thaw', 40, 'Unfreeze', lambda: a_freeze('target', True))
    tcmd('curse', 40, 'Curse (explodes)', lambda: a_curse('target'))
    tcmd('launch', 40, 'Launch into the sky', lambda: a_launch('target'))
    tcmd('sleep', 40, 'Sleep 12 s',
         lambda: a_emote_node('knockout', 12000))
    for w in ('centre', 'sky', 'corner NW', 'corner NE', 'corner SW',
              'corner SE', 'left edge', 'right edge'):
        tcmd('tp_' + w.replace(' ', '').lower(), 40, 'Teleport to ' + w,
             lambda w=w: a_tp_to(w))
    tcmd('scatter', 40, 'Random spots', a_tp_random)
    tcmd('line', 40, 'Line up', a_tp_line)
    tcmd('circle', 40, 'Circle', a_tp_circle)
    tcmd('tower', 40, 'Tower', a_tp_tower)

    def _bring(c: dict, a: list) -> None:
        act = get_act()
        me = caller_players(act, c) if act else []
        if not me or spaz_of(me[0]) is None:
            reply(c, 'you are not alive', (1, .7, .4))
            return
        x, y, z = pos_of(spaz_of(me[0]))
        ts = [p for p in resolve(act, c, a[0] if a else 'others')
              if p not in me]
        for i, p in enumerate(ts):
            ang = 6.2832 * i / max(1, len(ts))
            _tp(spaz_of(p), (x + math.cos(ang) * 2, y + .5,
                             z + math.sin(ang) * 2))
        reply(c, 'brought %d' % len(ts))
    C('bring', 40, 'Bring players to you', _bring, '[player|all]')

    def _goto(c: dict, a: list) -> None:
        act = get_act()
        me = caller_players(act, c) if act else []
        ts = resolve(act, c, a[0] if a else 'others') if act else []
        if not me or not ts or spaz_of(me[0]) is None:
            reply(c, 'nobody to go to', (1, .7, .4))
            return
        x, y, z = pos_of(spaz_of(ts[0]))
        _tp(spaz_of(me[0]), (x + 1.8, y + .5, z))
        reply(c, 'went to ' + pname(ts[0]))
    C('goto', 40, 'Go to a player', _goto, '<player>')

    def _mute(c: dict, a: list) -> None:
        act = get_act()
        for p in (resolve(act, c, a[0]) if act and a else []):
            MUTED.update(ids_of_player(p))
        reply(c, 'muted')
    C('mute', 40, 'Mute a player in chat', _mute, '<player>')

    def _unmute(c: dict, a: list) -> None:
        act = get_act()
        for p in (resolve(act, c, a[0]) if act and a else []):
            MUTED.difference_update(ids_of_player(p))
        reply(c, 'unmuted')
    C('unmute', 40, 'Unmute', _unmute, '<player>')

    def _warn(c: dict, a: list) -> None:
        act = get_act()
        for p in (resolve(act, c, a[0]) if act and a else []):
            k = pname(p)
            WARNS[k] = WARNS.get(k, 0) + 1
            bs.broadcastmessage('WARNING %d/3 for %s' % (WARNS[k], k),
                                color=(1, .6, .2))
            if WARNS[k] >= 3 and not is_local(p):
                _kick_players([p], 60)
        reply(c, 'warned')
    C('warn', 40, '3 warnings = kick', _warn, '<player>')
    C('clearwarns', 40, 'Forget all warnings', lambda c, a: (
        WARNS.clear(), reply(c, 'cleared')))

    def _say(c: dict, a: list) -> None:
        bs.broadcastmessage(' '.join(a), color=(1, .9, .3))
    C('say', 40, 'Announce to everybody', _say, '<text>')
    C('announce', 40, 'Same as /say', _say, '<text>')
    # ------------------------------------------------------ level 50
    def _speed(c: dict, a: list) -> None:
        act = get_act()
        v = int(_num(a[0] if a else 4, 4, 2, 32))
        v = min(SPEED_LEVELS, key=lambda s: abs(s - v)) if SPEED_LEVELS \
            else v
        ts = resolve(act, c, a[1] if len(a) > 1 else 'me') if act else []
        run_on(ts, lambda: set_flag('speed', v, 'speed'))
        reply(c, 'speed x%s' % v)
    C('speed', 50, 'Speed (2..32)', _speed, '<n> [player]')
    tcmd('speedoff', 50, 'Normal speed', lambda: set_flag(
        'speed', 1, 'speed'))
    tcmd('god', 50, 'God mode on/off', lambda: set_flag(
        'god', None, 'god'))
    tcmd('fly', 50, '3D fly on/off', lambda: set_flag('fly', None, 'fly'))
    tcmd('hockey', 50, 'Slippery', lambda: set_flag(
        'hockey', None, 'hockey'))
    tcmd('autoshield', 50, 'Always shielded', lambda: set_flag(
        'shield', None, 'shield'))
    tcmd('jump', 50, 'High jump', lambda: set_flag('jump', 4, 'jump'))
    tcmd('punch', 50, 'Mega punch', lambda: set_flag('punch', 4, 'punch'))
    for v in (2, 4, 8):
        tcmd('radius%d' % v, 50, 'Blast size x%d' % v,
             lambda v=v: set_flag('radius', v, 'radius'))
    tcmd('clearpowers', 50, 'Remove all powers', a_clear_powers)
    for k, lab, _c in BOMB_TYPES:
        gcmd('drop_' + k, 50, 'Drop ' + lab + ' bomb near you',
             lambda k=k, *_: a_spawn_bomb(k, 1))
        gcmd('x5_' + k, 50, '5 ' + lab + ' bombs',
             lambda k=k, *_: a_spawn_bomb(k, 5))
    gcmd('tnt', 50, 'TNT near you', lambda *a: a_spawn_bomb(
        'tnt', int(_num(a[0] if a else 1, 1, 1, 50))), '[n]')
    gcmd('mines', 50, 'Mine field', lambda *a: a_mine_field('land_mine'))
    for k, lab in BLAST_TYPES:
        gcmd('blast_' + k, 50, 'Blast ' + lab,
             lambda k=k, *_: a_spawn_blast(k))
    for k, lab in POWERUPS:
        gcmd('box_' + k, 50, 'Box ' + lab,
             lambda k=k, *_: a_spawn_powerup(k))
    for name in BOT_NAMES:
        gcmd('bot_' + name.replace('Bot', '').lower() + (
            'pro' if name.endswith('Pro') else '') +
            ('sh' if name.endswith('Shielded') else ''), 50,
             'Spawn ' + name, lambda name=name, *_: a_spawn_bot(name, 1))
    gcmd('killbots', 50, 'Remove all bots', lambda *a: a_kill_bots())
    gcmd('botmix', 50, 'Mixed squad', lambda *a: a_bot_mix())
    for i, w in enumerate(WORLDS):
        gcmd('world_' + str(w[0]).lower().replace(' ', ''), 50,
             'Light preset ' + str(w[0]), lambda i=i, *_: a_world(i))
    gcmd('gather', 50, 'Everybody to the centre', lambda *a: a_gather())
    gcmd('swap', 50, 'Swap positions', lambda *a: a_swap())
    gcmd('rain', 50, 'Bomb rain', lambda *a: a_rain('mix'))
    gcmd('tntrain', 50, 'TNT rain', lambda *a: a_rain('tnt'))
    gcmd('carpet', 50, 'Carpet of bombs', lambda *a: a_carpet('mix'))
    gcmd('boxrain', 50, 'Power-up rain', lambda *a: a_box_rain())
    # ------------------------------------------------------ level 60
    for key, lab, fn, _t in (
            ('quake', 'Earthquake', a_earthquake, ''),
            ('blackhole', 'Black hole', a_blackhole, ''),
            ('lightning', 'Lightning storm', a_lightning, ''),
            ('tsunami', 'Tsunami', a_tsunami, ''),
            ('hail', 'Hail storm', a_hail, ''),
            ('volcano', 'Volcano', a_volcano, ''),
            ('minestorm', 'Mine storm', a_mine_storm, '')):
        gcmd('dis_' + key, 60, lab, lambda fn=fn, *_: fn())
    gcmd('nuke', 60, 'Nuke', lambda *a: a_nuke())
    gcmd('tornado', 60, 'Tornado', lambda *a: a_tornado())
    gcmd('airstrike', 60, 'Air strike', lambda *a: a_airstrike())
    gcmd('chaintnt', 60, 'Chain of TNT', lambda *a: a_chain_tnt())
    gcmd('slowmo', 60, 'Slow motion on/off', lambda *a: a_slowmo())
    gcmd('night', 60, 'Night', lambda *a: a_world(0))
    gcmd('vignette', 60, 'Dark corners', lambda *a: a_vignette(True))
    for mode in ('normal', 'follow', 'rotate', 'orbit'):
        gcmd('cam_' + mode, 60, 'Camera ' + mode,
             lambda mode=mode, *_: a_cam_mode(mode))
    gcmd('shake', 60, 'Camera shake', lambda *a: a_cam_shake(
        _num(a[0] if a else 3, 3, .1, 20)), '[power]')
    gcmd('cinema', 60, 'Cinema mode', lambda *a: a_cinema())
    gcmd('snow', 60, 'Snow burst', lambda *a: a_snow())
    for shape in SHAPES:
        gcmd('shape_' + shape, 60, 'Shape: ' + shape,
             lambda *a, shape=shape: a_shape(
                 shape, (a[0] if a and a[0] in ('tnt', 'land_mine', 'ice',
                                                'sticky', 'box')
                         else 'tnt')), '[tnt|land_mine|ice|sticky|box]')
    gcmd('endgame', 60, 'End the round', lambda *a: a_end_game())
    tcmd('kick', 60, 'Kick (remote players)', lambda: a_kick_target(0))
    for key, fn in (('moon', a_moon), ('hotpotato', a_hot_potato),
                    ('bombtag', a_bomb_tag), ('colorparty', a_color_party),
                    ('skinparty', a_skin_party),
                    ('giantparty', a_giant_party),
                    ('randomlaunch', a_random_launch)):
        gcmd(key, 60, 'Mini game ' + key, lambda fn=fn, *_: fn())
    # ------------------------------------------------------ level 70-100
    def _rank(c: dict, a: list, add: bool) -> None:
        if len(a) < 2:
            reply(c, 'usage: /%s <rank> <id|name>' % (
                'rankadd' if add else 'rankdel'), (1, .7, .4))
            return
        key = a[0].lower()
        d = RDEF.get(key)
        if d is None:
            reply(c, 'ranks: ' + ' '.join(RDEF), (1, .7, .4))
            return
        if d[2] >= c['level'] and c['level'] < HOST_LEVEL:
            reply(c, 'you can only manage ranks below yours', (1, .5, .4))
            return
        if d[3] is not None and c['level'] < HOST_LEVEL and \
                c['level'] < 90:
            reply(c, 'only a CREATOR can handle ' + d[1], (1, .5, .4))
            return
        reply(c, add_holder(key, a[1]) if add else
              remove_holder(key, a[1]))
    C('rankadd', 70, 'Give a rank (below yours)',
      lambda c, a: _rank(c, a, True), '<rank> <id|name>')
    C('rankdel', 70, 'Take a rank away',
      lambda c, a: _rank(c, a, False), '<rank> <id|name>')
    C('rankwho', 70, 'Who holds a rank', lambda c, a: reply(
        c, ' | '.join('%s: %s' % (RDEF[k][1], ','.join(v))
                      for k, v in holders().items() if v) or 'nobody'))
    gcmd('godall', 70, 'God mode for everybody', lambda *a: run_on(
        [p for p in players_of(get_act()) if spaz_of(p)],
        lambda: set_flag('god', True, 'god')))
    tcmd('flyall', 70, 'Fly for the target', lambda: set_flag(
        'fly', True, 'fly'))
    gcmd('apocalypse', 80, 'Every disaster', lambda *a: a_apocalypse())

    def _kickall(c: dict, a: list) -> None:
        act = get_act()
        n = _kick_players([p for p in players_of(act)
                           if level_of_player(p) < c['level']], 0) \
            if act else 0
        reply(c, 'kicked %d' % n)
    C('kickall', 80, 'Kick everybody below your rank', _kickall)

    def _ban(c: dict, a: list) -> None:
        act = get_act()
        mins = int(_num(a[1] if len(a) > 1 else 10, 10, 1, 10080))
        ts = resolve(act, c, a[0] if a else '') if act else []
        n = _kick_players([p for p in ts if p not in caller_players(
            act, c)], mins * 60)
        reply(c, 'banned %d for %d min' % (n, mins))
    C('ban', 90, 'Ban for N minutes (CREATOR only)', _ban,
      '<player> [minutes]')

    def _banid(c: dict, a: list) -> None:
        try:
            bs.disconnect_client(int(a[0]), ban_time=int(_num(
                a[1] if len(a) > 1 else 60, 60, 1, 10080)) * 60)
            reply(c, 'banned id ' + a[0])
        except Exception:
            reply(c, 'usage: /banid <client id> [minutes]', (1, .7, .4))
    C('banid', 90, 'Ban by client id (CREATOR only)', _banid,
      '<id> [minutes]')

    def _setrank(c: dict, a: list) -> None:
        if len(a) < 2 or a[0].lower() not in RDEF:
            reply(c, 'usage: /setrank <rank> <id|name>', (1, .7, .4))
            return
        reply(c, add_holder(a[0].lower(), a[1]))
    C('setrank', 90, 'Give ANY rank up to CREATOR', _setrank,
      '<rank> <id|name>')
    C('resetranks', 90, 'Remove all rank holders', lambda c, a: (
        holders().clear(), save_cfg(), reply(c, 'all ranks cleared')))
    C('credit', 100, 'Rank of the mod author', lambda c, a: reply(
        c, 'PRIME BOX - ' + CREDIT + ' - CRX SQUAD',
        (1, .9, .4)))
    add_more_commands()
    add_more_commands2()
    add_more_commands3()
    C('masteroff', 100, 'Remove every power from everybody',
      lambda c, a: (a_clear_powers(), reply(c, 'all powers removed')))


# ---- chat hook -------------------------------------------------------
def run_command(msg: str, cid: Any) -> bool:
    """True if msg was a command (and was handled)."""
    if not msg or msg[0] not in '/!':
        return False
    parts = msg[1:].strip().split()
    if not parts:
        return False
    name, args = parts[0].lower(), parts[1:]
    cmd = CMDS.get(name)
    if cid in (-1, None):
        level = HOST_LEVEL
    else:
        level = level_of_ids(ids_of_client(cid))
    ctx = {'cid': cid, 'level': level}
    if cmd is None:
        if msg[0] == '/':
            reply(ctx, 'unknown command - try /help', (1, .6, .4))
            return True
        return False
    if level < cmd['level']:
        need = rank_label(cmd['level'])
        reply(ctx, '/%s needs rank %s (level %d)' % (
            name, need, cmd['level']), (1, .5, .4))
        return True
    try:
        cmd['fn'](ctx, args)
    except Exception as exc:
        reply(ctx, 'error: ' + str(exc)[:60], (1, .4, .4))
    return True


def chat_filter(msg: str, cid: Any) -> bool:
    """False -> the message must NOT be shown."""
    try:
        if run_command(msg, cid):
            return False
        if cid not in (-1, None) and ids_of_client(cid) & MUTED:
            return False
    except Exception:
        pass
    try:
        chat_from_filter(msg, cid)
    except Exception:
        pass
    return True


HOOK: dict = {'done': False}


def install_chat_hook() -> None:
    if HOOK['done']:
        return
    HOOK['done'] = True
    try:
        import bascenev1._hooks as H
        old = getattr(H, 'filter_chat_message', None)

        def new(msg: str, client_id: int) -> Any:
            if not chat_filter(msg, client_id):
                return None
            return old(msg, client_id) if old else msg
        H.filter_chat_message = new
        try:
            bs.filter_chat_message = new
        except Exception:
            pass
    except Exception:
        pass
    try:
        oldc = bs.chatmessage

        def chatmsg(message: Any, *a: Any, **k: Any) -> Any:
            try:
                if isinstance(message, str) and message[:1] in '/!' and \
                        run_command(message, -1):
                    return None
            except Exception:
                pass
            return oldc(message, *a, **k)
        bs.chatmessage = chatmsg
    except Exception:
        pass


def rank_sync_tick(act: Any, k: int) -> None:
    if k % 40 == 0:
        sync_rank_crowns(act)
# =====================================================================
#  VOLUMES (size of anything), NEWS, + 200 more commands
# =====================================================================
NEWS: list = [
    # (text, scale, colour)  <- put every new announcement here
    ('Stay tuned for the Prime Box update,', 1.0, (1.0, 0.95, 0.6)),
    ('which will be released soon.', 1.0, (1.0, 0.95, 0.6)),
    ('', 0.5, (1, 1, 1)),
    ('DafuqBoom7', 1.3, (0.6, 0.9, 1.0)),
    ('He loves you', 1.0, (1.0, 0.45, 0.65)),
]
NEWS_PLAIN: str = ('Stay tuned for the Prime Box update, which will be '
                   'released soon. DafuqBoom7 He loves you')

SCALE_ATTRS: tuple = ('mesh_scale', 'model_scale', 'scale')
SIZE_PRESETS: list = [0.25, 0.5, 0.75, 1.5, 2.0, 3.0, 5.0, 8.0, 15.0]
VOL: dict = {'bomb': 1.0, 'prop': 1.0, 'bot': 1.0}
VOL_STAT: dict = {'ok': 0, 'fail': 0}


def apply_size(obj: Any, size: float) -> bool:
    """Set every scale-like attribute the node accepts."""
    done = False
    for holder in (obj, getattr(obj, 'node', None)):
        if holder is None:
            continue
        for attr in SCALE_ATTRS:
            try:
                setattr(holder, attr, float(size))
                done = True
            except Exception:
                continue
    VOL_STAT['ok' if done else 'fail'] += 1
    return done


def size_label(v: float) -> str:
    return ('x%g' % v)


@game
def a_size(act: Any, v: float) -> None:
    tg = targets(act)
    ok = 0
    for p in tg:
        f = flags_of(p)
        if abs(v - 1.0) < 0.01:
            f.pop('size', None)
        else:
            f['size'] = v
        sp = spaz_of(p)
        if sp is not None and apply_size(sp, v):
            ok += 1
    if tg and not ok:
        say('this game version does not let characters be scaled',
            (1.0, 0.6, 0.4))
    else:
        count_msg('size ' + size_label(v), len(tg))


@game
def a_size_random(act: Any) -> None:
    tg = targets(act)
    for p in tg:
        v = random.choice([0.3, 0.5, 2.0, 3.0, 5.0, 8.0])
        flags_of(p)['size'] = v
        apply_size(spaz_of(p), v)
    count_msg('random size', len(tg))


@game
def a_size_wave(act: Any) -> None:
    allp = [p for p in players_of(act) if spaz_of(p)]
    for i, p in enumerate(allp):
        v = 0.4 + 5.0 * i / max(1, len(allp) - 1)
        flags_of(p)['size'] = v
        apply_size(spaz_of(p), v)
    say('size wave x%d' % len(allp), (0.6, 1.0, 0.7))


@game
def a_size_grow(act: Any, to: float = 8.0) -> None:
    tg = targets(act)
    for p in tg:
        for i in range(31):
            later(0.1 * i, PCall(_grow_step, p, 1.0 + (to - 1.0) * i / 30))
        flags_of(p)['size'] = to
    count_msg('grow to x%g' % to, len(tg))


def _grow_step(p: Any, v: float) -> None:
    sp = spaz_of(p)
    if sp is not None:
        apply_size(sp, v)


@game
def a_size_pulse(act: Any) -> None:
    tg = targets(act)
    for p in tg:
        f = flags_of(p)
        f['pulse'] = not f.get('pulse')
        if not f['pulse']:
            apply_size(spaz_of(p), f.get('size', 1.0))
    count_msg('pulse', len(tg))


def _world_nodes(kind: str) -> list:
    out: list = []
    try:
        nodes = bs.getnodes()
    except Exception:
        return out
    act = get_act()
    mine: set = set()
    if act is not None:
        for p in players_of(act):
            sp = spaz_of(p)
            if sp is not None:
                mine.add(id(sp.node))
    for n in nodes:
        try:
            t = n.getnodetype()
        except Exception:
            continue
        if kind == 'players' and t == 'spaz' and id(n) in mine:
            out.append(n)
        elif kind == 'bots' and t == 'spaz' and id(n) not in mine:
            out.append(n)
        elif kind == 'bombs' and t == 'bomb':
            out.append(n)
        elif kind == 'props' and t == 'prop':
            out.append(n)
        elif kind == 'all' and t in ('spaz', 'bomb', 'prop', 'flag'):
            out.append(n)
    return out


@game
def a_size_world(act: Any, kind: str, v: float) -> None:
    ns = _world_nodes(kind)
    ok = sum(1 for n in ns if apply_size(n, v))
    say('%s x%g : %d of %d resized' % (kind, v, ok, len(ns)),
        (0.6, 1.0, 0.7) if ok else (1.0, 0.7, 0.4))


def vol_auto_set(kind: str, v: float) -> None:
    VOL[kind] = v
    EX['vol_auto'] = any(abs(x - 1.0) > 0.01 for x in VOL.values())
    say('new %s will be x%g' % (kind, v), (0.6, 1.0, 0.7))


def vol_tick(act: Any, k: int, t: float) -> None:
    if k % 10 == 0:
        for p in players_of(act):
            f = POWERS.get(id(p))
            sp = spaz_of(p)
            if f and sp is not None and f.get('size') and \
                    not f.get('pulse'):
                apply_size(sp, f['size'])
    for p in players_of(act):
        f = POWERS.get(id(p))
        if f and f.get('pulse'):
            sp = spaz_of(p)
            if sp is not None:
                base = f.get('size', 1.0)
                apply_size(sp, base * (1.0 + 0.5 * math.sin(t * 3.0)))
    if EX.get('vol_auto') and k % 5 == 0:
        for kind, tp in (('bomb', 'bombs'), ('prop', 'props'),
                         ('bot', 'bots')):
            if abs(VOL[kind] - 1.0) > 0.01:
                for n in _world_nodes(tp):
                    apply_size(n, VOL[kind])


def register_volumes() -> None:
    V = 'volumes'
    for v in SIZE_PRESETS:
        reg(V, 'sz%g' % v, 'SIZE ' + size_label(v), lambda v=v: a_size(v),
            'Resize the target (stays after respawn).',
            color=(0.15, 0.25, 0.45) if v < 1 else (0.4, 0.2, 0.2))
    reg(V, 'sz_reset', 'NORMAL size', lambda: a_size(1.0),
        'Back to x1.', color=(0.2, 0.4, 0.2))
    reg(V, 'sz_rand', 'Random size', a_size_random, 'Tiny or huge.')
    reg(V, 'sz_wave', 'Size wave (all)', a_size_wave,
        'Everybody a different size.')
    reg(V, 'sz_grow', 'Grow to x8', lambda: a_size_grow(8.0), '3 s.')
    reg(V, 'sz_grow15', 'Grow to x15', lambda: a_size_grow(15.0), '3 s.')
    reg(V, 'sz_shrink', 'Shrink to x0.25', lambda: a_size_grow(0.25), '3 s.')
    reg(V, 'sz_pulse', 'PULSE (breathing)', a_size_pulse, 'On / off.')
    W = 'vol_world'
    for kind, lab in (('bots', 'BOTS'), ('bombs', 'BOMBS (now)'),
                      ('props', 'BOXES / MINES (now)'),
                      ('players', 'ALL PLAYERS'),
                      ('all', 'EVERYTHING')):
        for v in (0.3, 0.5, 2.0, 4.0, 8.0, 1.0):
            reg(W, 'vw_%s_%g' % (kind, v), '%s %s' % (lab, size_label(v)),
                lambda kind=kind, v=v: a_size_world(kind, v),
                'Resizes every ' + kind + ' in the map now.')
    for kind, lab in (('bomb', 'new BOMBS'), ('prop', 'new BOXES'),
                      ('bot', 'BOTS')):
        for v in (0.5, 2.0, 4.0, 8.0, 1.0):
            reg(W, 'va_%s_%g' % (kind, v),
                'AUTO %s %s' % (lab, size_label(v)),
                lambda kind=kind, v=v: vol_auto_set(kind, v),
                'Keeps resizing them as they appear.',
                lambda kind=kind, v=v: abs(VOL[kind] - v) < 0.01 and
                abs(v - 1.0) > 0.01, (0.3, 0.3, 0.5))


# ---- more commands ---------------------------------------------------
def add_more_commands() -> None:
    sizes = (('tiny', 0.4), ('small', 0.6), ('normal', 1.0), ('big', 2.0),
             ('giant', 4.0), ('huge', 8.0), ('mega', 15.0))
    for nm, v in sizes:
        tcmd(nm, 40, 'Size ' + nm + ' (x%g)' % v, lambda v=v: a_size(v))
    for v in SIZE_PRESETS:
        tcmd('sz_%g' % v, 40, 'Size x%g' % v, lambda v=v: a_size(v))

    def _size(c: dict, a: list) -> None:
        act = get_act()
        if act is None or not a:
            reply(c, 'usage: /size <0.2..30> [player]', (1, .7, .4))
            return
        v = _num(a[0], 1.0, 0.2, 30.0)
        ts = resolve(act, c, a[1] if len(a) > 1 else 'me')
        run_on(ts, lambda: a_size(v))
        reply(c, 'size x%g' % v)
    C('size', 40, 'Any size from 0.2 to 30', _size, '<n> [player]')
    tcmd('randomsize', 40, 'Random size', a_size_random)
    tcmd('grow', 40, 'Grow slowly to x8', lambda: a_size_grow(8.0))
    tcmd('shrink', 40, 'Shrink slowly', lambda: a_size_grow(0.25))
    tcmd('pulse', 40, 'Breathing size', a_size_pulse)
    gcmd('sizewave', 50, 'Everybody a different size',
         lambda *a: a_size_wave())
    for kind in ('bots', 'bombs', 'props', 'players', 'all'):
        def _w(c: dict, a: list, kind: str = kind) -> None:
            if get_act() is None:
                reply(c, 'no game running', (1, .6, .4))
                return
            a_size_world(kind, _num(a[0] if a else 2.0, 2.0, 0.2, 30.0))
            reply(c, '%s resized' % kind)
        C('size_' + kind, 50, 'Resize every ' + kind + ' in the map', _w,
          '<n>')
    for kind, tp in (('bomb', 'bombs'), ('prop', 'boxes'), ('bot', 'bots')):
        def _auto(c: dict, a: list, kind: str = kind) -> None:
            vol_auto_set(kind, _num(a[0] if a else 2.0, 2.0, 0.2, 30.0))
            reply(c, 'auto size set')
        C('auto_' + tp, 50, 'New %s keep this size (1 = off)' % tp, _auto,
          '<n>')
    # every character skin gets its own command
    for nm in all_skins():
        key = 'skin_' + ''.join(ch for ch in nm.lower() if ch.isalnum())
        tcmd(key, 20, 'Wear ' + nm, lambda nm=nm: a_skin(nm))
    # every shape x item
    for shape in SHAPES:
        for item, lab in SHAPE_ITEMS:
            gcmd('shape_%s_%s' % (shape, item), 60,
                 shape + ' of ' + lab,
                 lambda shape=shape, item=item: a_shape(shape, item))
    # sounds
    for nm in SOUND_NAMES:
        C('snd_' + nm.lower(), 10, 'Play sound ' + nm,
          lambda c, a, nm=nm: (play_sound(nm), reply(c, 'sound ' + nm)))
    # utilities
    C('news', 0, 'Latest news', lambda c, a: reply(
        c, NEWS_PLAIN, (1.0, 0.8, 0.9)))
    C('coords', 0, 'Your position', lambda c, a: reply(
        c, ' '.join('%.1f' % x for x in pos_of(spaz_of(
            caller_players(get_act(), c)[0]))) if get_act() and
        caller_players(get_act(), c) and spaz_of(
            caller_players(get_act(), c)[0]) else 'not alive'))
    C('alive', 0, 'How many are alive', lambda c, a: reply(
        c, str(sum(1 for p in players_of(get_act())
                   if spaz_of(p))) if get_act() else '0'))
    C('count', 0, 'Number of players', lambda c, a: reply(
        c, str(len(players_of(get_act()))) if get_act() else '0'))
    C('version', 0, 'Mod version', lambda c, a: reply(
        c, NAME + ' v' + VERSION))
    C('commands', 0, 'How many commands exist', lambda c, a: reply(
        c, '%d commands' % len(CMDS)))
    C('ping', 0, 'pong', lambda c, a: reply(c, 'pong'))
    C('love', 0, 'A message', lambda c, a: reply(
        c, CREDIT + ' loves you', (1.0, 0.45, 0.65)))
    gcmd('volumes', 50, 'Resize everything x2', lambda *a: a_size_world(
        'all', 2.0))
# =====================================================================
#  CHAT V2 (a coloured chat board on the edge of the screen), MUSIC,
#  ANNOUNCE
# =====================================================================
CHAT_DEF: dict = {'on': False, 'side': 'right', 'ypos': 0.5, 'w': 360,
                  'bg': 8, 'op': 0.6, 'tc': 14, 'lines': 8, 'secs': 20,
                  'sz': 1.0, 'style': 'panel', 'time': False,
                  'snd': False, 'title': True, 'ox': 0, 'oy': 0, 'bs': 1.0,
                  'nc': -2}
CHAT: dict = {'msgs': [], 'root': None, 'nodes': [], 'paint': [], 'prev': [], 'sig': None,
              'pending': None}


def ch(key: str) -> Any:
    d = CFG.get('chat2')
    if isinstance(d, dict) and key in d:
        return d[key]
    return CHAT_DEF[key]


def chset(key: str, value: Any) -> None:
    d = CFG.get('chat2')
    if not isinstance(d, dict):
        d = {}
        CFG['chat2'] = d
    if key == 'on' and value and not chat_turn_on():
        return
    d[key] = value
    save_cfg()
    CHAT['sig'] = None
    chat_render()


def chat_rgb(idx: int) -> tuple:
    if idx == -2:
        return (1.0, 0.92, 0.45)
    if idx < 0:
        return rainbow(time.time() * 0.15, 0.7, 0.8)
    return tuple(PALETTE[idx % len(PALETTE)][1])


def in_map() -> bool:
    return get_act() is not None


def _icon_of(name: str) -> Any:
    """(icon-dict, display-colour) of the player called `name`."""
    act = get_act()
    if act is None:
        return None
    for p in players_of(act):
        try:
            nm = [str(p.getname(full=True)), str(p.getname())]
        except Exception:
            continue
        if name not in nm and name.strip() not in nm:
            continue
        sp = getattr(p, 'sessionplayer', p)
        for fn in ('get_icon', 'get_icon_info'):
            try:
                d = getattr(sp, fn)()
                if isinstance(d, dict):
                    return d
            except Exception:
                pass
        try:
            ch_ = str(p.character)
            return {'texture': bs.gettexture(skin_icon(ch_)[0]),
                    'tint_texture': None,
                    'tint_color': tuple(p.color),
                    'tint2_color': tuple(p.highlight)}
        except Exception:
            return None
    return None


def chat_add(text: str) -> None:
    if not text:
        return
    stamp = time.strftime('%H:%M ') if ch('time') else ''
    name, msg = '', text
    if ': ' in text:
        name, msg = text.split(': ', 1)
        name = name.strip().lstrip('\ue063\ue064 ')
    now_ = time.time()
    for o in CHAT['msgs'][-8:]:
        if o['msg'] == stamp + msg and now_ - o['t'] < 2.5:
            return
    icon = _icon_of(name) if name else None
    CHAT['msgs'].append({'t': time.time(), 'name': name,
                         'msg': stamp + msg, 'icon': icon,
                         'raw': stamp + text})
    del CHAT['msgs'][:-60]
    if ch('snd'):
        try:
            bui.getsound('dingSmall').play()
        except Exception:
            pass
    CHAT['sig'] = None


def chat_from_filter(msg: str, cid: Any) -> None:
    """Every message (also our own) passes the chat filter: show it."""
    if not ch('on') or not isinstance(msg, str) or not msg.strip():
        return
    name = ''
    try:
        if cid in (-1, None):
            try:
                name = str(bui.app.plus.get_v1_account_display_string(
                    full=False))
            except Exception:
                name = ''
            if not name:
                name = 'you'
        else:
            for r in bs.get_game_roster():
                if r.get('client_id') == cid:
                    pl = r.get('players') or []
                    name = str(pl[0].get('name_full') if pl else
                               r.get('display_string', ''))
                    break
    except Exception:
        pass
    chat_add((name + ': ' if name else '') + msg)


def chat_poll() -> None:
    try:
        cur = [str(m) for m in bs.get_chat_messages()]
    except Exception:
        return
    prev = CHAT['prev']
    new: list = []
    if prev:
        j = -1
        for i in range(len(cur) - 1, -1, -1):
            if cur[i] == prev[-1] and (len(prev) < 2 or i == 0 or
                                       cur[i - 1] == prev[-2]):
                j = i
                break
        new = cur[j + 1:] if j >= 0 else cur[len(prev):]
    CHAT['prev'] = cur
    for m in new:
        chat_add(m)
        pend = CHAT['pending']
        if pend and m.endswith(pend[0]):
            CHAT['pending'] = None


def chat_send(text: str) -> None:
    text = text.strip()
    if not text:
        return
    if text[0] in '/!':
        run_command(text, -1)
        return
    try:
        bs.chatmessage(text)
        CHAT['pending'] = (text, time.time())
    except Exception:
        chat_add('you: ' + text)


def chat_close() -> None:
    nodes = CHAT.get('nodes') or []
    CHAT['nodes'] = []
    CHAT['root'] = None
    for n in nodes:
        try:
            n.delete()
        except Exception:
            pass


def chat_turn_on() -> bool:
    """The board lives inside the map (game nodes, never blocks the UI)."""
    if not in_map():
        say('Chat V2 error: enter a map / start playing first', (1, .3, .3))
        try:
            bui.getsound('error').play()
        except Exception:
            pass
        return False
    return True


def _gtex(name: str) -> Any:
    try:
        return bs.gettexture(name)
    except Exception:
        return None


def _mknode(kind: str, attrs: dict) -> Any:
    try:
        n = bs.newnode(kind, attrs=attrs, delegate=None)
    except Exception:
        return None
    CHAT.setdefault('nodes', []).append(n)
    return n


def chat_render(colors_only: bool = False) -> None:
    if not ch('on'):
        if CHAT.get('nodes'):
            chat_close()
        return
    act = get_act()
    if act is None:               # left the map: nothing to draw
        if CHAT.get('nodes'):
            CHAT['nodes'] = []
            CHAT['sig'] = None
        return
    now = time.time()
    rb_bg = int(ch('bg')) < 0
    rb_tx = int(ch('tc')) < 0 or int(ch('nc')) == -1
    if colors_only:
        if not (rb_bg or rb_tx):
            return
        c1 = chat_rgb(int(ch('bg')))
        c2 = chat_rgb(int(ch('tc')))
        c3 = chat_rgb(int(ch('nc')))
        try:
            for n, kind in CHAT.get('paint', []):
                n.color = c1 if kind == 'bg' else c3 if kind == 'nm' else c2
        except Exception:
            pass
        return
    secs = ch('secs')
    if secs:
        CHAT['msgs'] = [m for m in CHAT['msgs'] if now - m['t'] < secs]
    bsc = float(ch('bs'))
    sz = float(ch('sz')) * bsc
    ox, oy = float(ch('ox')), float(ch('oy'))
    eh = 54.0 * sz
    maxn = max(1, min(int(ch('lines')), int(280 / eh)))
    vis = CHAT['msgs'][-maxn:]
    sig = (tuple(m['raw'] for m in vis), id(act),
           tuple(sorted((CFG.get('chat2') or {}).items(),
                        key=lambda kv: kv[0])))
    if sig == CHAT['sig'] and CHAT.get('nodes'):
        return
    CHAT['sig'] = sig
    chat_close()
    CHAT['paint'] = []
    left = ch('side') == 'left'
    pw = float(ch('w')) * bsc
    th_ = 24.0 if ch('title') else 4.0
    bh = max(40.0, len(vis) * eh + th_ + 8)
    yo = -(26 + (0.85 - float(ch('ypos'))) / 0.65 * max(0.0, 300 - bh)) + oy
    sgn = 1.0 if left else -1.0
    att = 'topLeft' if left else 'topRight'
    hat = 'left' if left else 'right'
    rgb = chat_rgb(int(ch('bg')))
    tcol = chat_rgb(int(ch('tc')))
    op = float(ch('op'))
    white = _gtex('white') or _gtex('empty')
    with ctx(act):
        if ch('style') == 'panel':
            n = _mknode('image', {
                'texture': white, 'attach': att, 'opacity': op,
                'absolute_scale': True, 'scale': (pw, bh), 'color': rgb,
                'position': (sgn * (pw / 2 + 4) + ox, yo - bh / 2)})
            CHAT['paint'].append((n, 'bg'))
        if ch('title'):
            _mknode('text', {
                'text': 'CHAT V2', 'h_attach': hat, 'v_attach': 'top',
                'h_align': hat, 'v_align': 'center', 'scale': 0.55,
                'color': (1, 1, 1), 'flatness': 1.0, 'shadow': 0.5,
                'position': (sgn * 12 + ox, yo - 12)})
        isz = (eh - 6)
        for i, m in enumerate(vis):
            ry = yo - th_ - i * eh - eh / 2
            if ch('style') != 'panel':
                n = _mknode('image', {
                    'texture': white, 'attach': att, 'opacity': op,
                    'absolute_scale': True, 'scale': (pw, eh - 3),
                    'color': rgb, 'position': (sgn * (pw / 2 + 4) + ox, ry)})
                CHAT['paint'].append((n, 'bg'))
            ic = m['icon']
            ix = sgn * (isz / 2 + 10) + ox
            if ic:
                try:
                    _mknode('image', {
                        'texture': ic.get('texture'),
                        'tint_texture': ic.get('tint_texture'),
                        'tint_color': ic.get('tint_color'),
                        'tint2_color': ic.get('tint2_color'),
                        'attach': att, 'absolute_scale': True,
                        'scale': (isz, isz), 'position': (ix, ry)})
                except Exception:
                    pass
            tx = (sgn * (isz + 18) if ic else sgn * 12) + ox
            tw = pw - (isz + 28 if ic else 24)
            if m['name']:
                n = _mknode('text', {
                    'text': m['name'], 'h_attach': hat, 'v_attach': 'top',
                    'h_align': hat, 'v_align': 'center',
                    'scale': 0.62 * sz, 'color': chat_rgb(int(ch('nc'))),
                    'flatness': 1.0, 'shadow': 0.6, 'maxwidth': tw,
                    'position': (tx, ry + eh * 0.2)})
                CHAT['paint'].append((n, 'nm'))
            n = _mknode('text', {
                'text': m['msg'] if m['name'] else m['raw'],
                'h_attach': hat, 'v_attach': 'top', 'h_align': hat,
                'v_align': 'center', 'scale': 0.75 * sz, 'color': tcol,
                'flatness': 1.0, 'shadow': 0.6, 'maxwidth': tw,
                'position': (tx, ry - eh * 0.17 if m['name'] else ry)})
            CHAT['paint'].append((n, 'tx'))


def chat_tick() -> None:
    try:
        chat_poll()
        pend = CHAT['pending']
        if pend and time.time() - pend[1] > 1.5:
            CHAT['pending'] = None
            chat_add('you: ' + pend[0])
        chat_render()
    except Exception:
        pass


def chat_fast() -> None:
    try:
        chat_render(True)
    except Exception:
        pass


# ----- MUSIC -----------------------------------------------------------
MUSIC: list = [('Menu', 'MENU'), ('Epic', 'EPIC'), ('Survival', 'SURVIVAL'),
               ('Scary', 'SCARY'), ('Sports', 'SPORTS'),
               ('Hockey', 'HOCKEY'), ('Flying', 'FLYING'),
               ('Marching', 'MARCHING'), ('Race', 'RACE'),
               ('Epic race', 'EPIC_RACE'), ('Run away', 'RUN_AWAY'),
               ('Onslaught', 'ONSLAUGHT'), ('Keep away', 'KEEP_AWAY'),
               ('Grand romp', 'GRAND_ROMP'), ('To the death', 'TO_THE_DEATH'),
               ('Chosen one', 'CHOSEN_ONE'),
               ('Forward march', 'FORWARD_MARCH'),
               ('Flag catcher', 'FLAG_CATCHER')]


@game
def a_music(act: Any, key: str | None) -> None:
    mt = getattr(bs.MusicType, key, None) if key else None
    bs.setmusic(mt)
    say('music: ' + (key or 'off'), (0.7, 0.9, 1.0))


# ----- ANNOUNCE --------------------------------------------------------
ANN: dict = {'list': ['Welcome to the server!', 'Be nice to everybody',
                      'Follow us: CRX SQUAD'], 'secs': 60, 'i': 0}
ANN_PRESETS: list = ['GOOD LUCK!', 'GAME STARTS NOW', 'LAST ROUND',
                     'WELL PLAYED', 'NO CAMPING', 'HAVE FUN', 'GG',
                     'JOIN OUR DISCORD', 'VOTE FOR THE NEXT MAP',
                     'ADMIN IS WATCHING', 'FRIENDLY FIRE OFF',
                     'PRIME BOX BY ' + CREDIT.upper()]


def announce(text: str, color: Sequence[float] = (1.0, 0.9, 0.3)) -> None:
    try:
        bs.broadcastmessage(text, color=tuple(color), top=True)
    except Exception:
        say(text, color)


def a_countdown(n: int) -> None:
    for i in range(n, 0, -1):
        bui.apptimer(float(n - i), PCall(announce, str(i), (1, .5, .3)))
    bui.apptimer(float(n), PCall(announce, 'GO!', (0.3, 1.0, 0.4)))


def ann_tick(k: int) -> None:
    if EX.get('auto_ann') and ANN['list'] and k % max(
            20, int(ANN['secs'] * 20)) == 0:
        announce(ANN['list'][ANN['i'] % len(ANN['list'])])
        ANN['i'] += 1


def register_v3() -> None:
    M = 'music'
    for lab, key in MUSIC:
        reg(M, 'mu_' + key, lab, lambda key=key: a_music(key),
            'Plays this music in the game.')
    reg(M, 'mu_off', 'MUSIC OFF', lambda: a_music(None), 'Silence.',
        color=(0.6, 0.2, 0.2))
    A = 'announce'
    for n in (3, 5, 10):
        reg(A, 'cd%d' % n, 'Countdown %d' % n, lambda n=n: a_countdown(n),
            'Counts down on every screen, then GO!')
    for t in ANN_PRESETS:
        reg(A, 'an_' + t, t, lambda t=t: announce(t), 'Shows on every screen.')
    reg(A, 'an_auto', 'AUTO announce on/off',
        lambda: EX.__setitem__('auto_ann', not EX.get('auto_ann')),
        'Rotates the auto list.', lambda: bool(EX.get('auto_ann')))
    for s in (15, 30, 60, 120, 300):
        reg(A, 'an_int%d' % s, 'Every %d s' % s,
            lambda s=s: ANN.__setitem__('secs', s), 'Auto interval.',
            lambda s=s: ANN['secs'] == s, (0.3, 0.3, 0.5))
    reg(A, 'an_clear', 'Clear auto list', lambda: ANN['list'].clear(),
        'Removes all auto messages.', color=(0.6, 0.2, 0.2))


def add_more_commands2() -> None:
    for lab, key in MUSIC:
        gcmd('music_' + key.lower(), 50, 'Music ' + lab,
             lambda key=key: a_music(key))
    gcmd('musicoff', 50, 'Stop the music', lambda *a: a_music(None))
    for n in (3, 5, 10):
        C('countdown%d' % n, 40, 'Countdown %d' % n,
          lambda c, a, n=n: a_countdown(n))
    C('ann', 40, 'Show a message on every screen', lambda c, a: announce(
        ' '.join(a)), '<text>')
    C('annadd', 60, 'Add to the auto-announce list', lambda c, a: (
        ANN['list'].append(' '.join(a)), reply(c, 'added')), '<text>')
    C('annauto', 60, 'Auto-announce on/off', lambda c, a: (
        EX.__setitem__('auto_ann', not EX.get('auto_ann')),
        reply(c, 'auto announce: ' + str(bool(EX.get('auto_ann'))))))
    # chat board (changes the HOST screen, so level 100)
    C('chat', 100, 'Chat V2 board on/off', lambda c, a: (
        chset('on', (a[0].lower() in ('on', '1')) if a else not ch('on')),
        reply(c, 'chat board: ' + str(ch('on')))), '[on|off]')
    C('chatside', 100, 'left or right', lambda c, a: (
        chset('side', 'left' if a and a[0].lower().startswith('l')
              else 'right'), reply(c, 'side: ' + ch('side'))),
      '<left|right>')
    C('chatclear', 100, 'Clear the board', lambda c, a: (
        CHAT['msgs'].clear(), CHAT.__setitem__('sig', None),
        reply(c, 'cleared')))

    def _cc(c: dict, a: list) -> None:
        nm = (a[0] if a else '').lower()
        for i, (n2, _r) in enumerate(PALETTE):
            if n2 == nm:
                chset('bg', i)
                reply(c, 'board colour ' + nm)
                return
        if nm == 'rainbow':
            chset('bg', -1)
            return
        reply(c, 'colours: ' + ' '.join(n for n, _ in PALETTE[:12]) +
              ' rainbow', (1, .7, .4))
    C('chatcolor', 100, 'Board background colour', _cc, '<name|rainbow>')
    C('chatop', 100, 'Board opacity 0.1-1', lambda c, a: (
        chset('op', _num(a[0] if a else 0.6, 0.6, 0.1, 1.0)),
        reply(c, 'opacity set')), '<n>')
    C('chatw', 100, 'Board width 200-700', lambda c, a: (
        chset('w', _num(a[0] if a else 360, 360, 200, 700)),
        reply(c, 'width set')), '<n>')
# =====================================================================
#  v3: TINTS, NAMES, CLASSES, ARSENAL, SQUADS, HEALTH
# =====================================================================
ORIG: dict = {}
NAME_PRESETS: list = ['OWNER', 'KING', 'PRO', 'NOOB', 'GHOST', 'BOSS',
                      'CREATOR', 'ByDafuqBoom7', 'CRX SQUAD', 'LEGEND',
                      'ADMIN', 'VIP', 'PRIME BOX', 'HACKER', 'MVP', 'GOD']


def _g_save(g: Any, attr: str) -> None:
    key = (id(g), attr)
    if key not in ORIG:
        try:
            ORIG[key] = tuple(getattr(g, attr))
        except Exception:
            pass


@game
def a_tint(act: Any, attr: str, rgb: Sequence[float] | None,
           mix: float = 0.35) -> None:
    g = act.globalsnode
    _g_save(g, attr)
    if rgb is None:
        old = ORIG.get((id(g), attr))
        if old is not None:
            setattr(g, attr, old)
        say(attr + ' restored', (0.6, 1.0, 0.7))
        return
    val = tuple(mix + (1.0 - mix) * c for c in rgb)
    setattr(g, attr, val)
    say(attr + ' changed', (0.6, 1.0, 0.7))


@game
def a_tint_rainbow(act: Any) -> None:
    EX['tint_rb'] = not EX.get('tint_rb')
    say('rainbow world: ' + ('ON' if EX['tint_rb'] else 'off'),
        (0.7, 0.9, 1.0))


@game
def a_name_color(act: Any, rgb: Sequence[float]) -> None:
    tg = targets(act)
    for p in tg:
        try:
            flags_of(p).pop('namerb', None)
            spaz_of(p).node.name_color = tuple(rgb)
        except Exception:
            pass
    count_msg('name colour', len(tg))


@game
def a_name_text(act: Any, text: str | None) -> None:
    tg = targets(act)
    for p in tg:
        try:
            f = flags_of(p)
            n = spaz_of(p).node
            f.setdefault('name0', n.name)
            n.name = f['name0'] if text is None else text
        except Exception:
            pass
    count_msg('name', len(tg))


@game
def a_name_rainbow(act: Any) -> None:
    tg = targets(act)
    for p in tg:
        f = flags_of(p)
        f['namerb'] = not f.get('namerb')
    count_msg('rainbow name', len(tg))


@game
def a_hp(act: Any, v: float) -> None:
    tg = targets(act)
    for p in tg:
        sp = spaz_of(p)
        try:
            sp.hitpoints_max = max(float(v), 1.0)
            sp.hitpoints = float(v)
        except Exception:
            pass
    count_msg('hp %g' % v, len(tg))


@game
def a_invincible(act: Any, secs: float) -> None:
    tg = targets(act)
    for p in tg:
        sp = spaz_of(p)
        try:
            sp.node.invincible = True
            later(secs, PCall(_vulnerable, p))
        except Exception:
            pass
    count_msg('invincible %gs' % secs, len(tg))


def _vulnerable(p: Any) -> None:
    sp = spaz_of(p)
    if sp is not None and not (flags_of(p).get('god')):
        try:
            sp.node.invincible = False
        except Exception:
            pass


CLASSES: dict = {
    'TANK': dict(size=2.5, flags=[('punch', 4), ('shield', True)],
                 tip='Big, shielded, hits hard.'),
    'NINJA': dict(size=0.6, flags=[('speed', 8), ('jump', 4),
                                   ('trail', 'spark')], skin='Snake Shadow',
                  tip='Fast, small and high jumper.'),
    'FLASH': dict(size=1.0, flags=[('speed', 32), ('trail', 'spark')],
                  tip='Insane speed.'),
    'GIANT': dict(size=6.0, flags=[('punch', 8), ('radius', 4)],
                  tip='Huge with huge explosions.'),
    'GHOST': dict(size=0.5, flags=[('fly', True), ('god', True),
                                   ('trail', 'ice')],
                  tip='Flying, unkillable, small.'),
    'BOMBER': dict(size=1.0, flags=[('infbomb', True), ('mix', True),
                                    ('radius', 4)], tip='Endless bombs.'),
    'TITAN': dict(size=10.0, flags=[('god', True), ('punch', 8)],
                  tip='Unkillable colossus.'),
    'MOSQUITO': dict(size=0.25, flags=[('fly', True), ('speed', 16)],
                     tip='Tiny flying pest.'),
    'ANGEL': dict(size=1.2, flags=[('fly', True), ('god', True),
                                   ('shield', True), ('trail', 'spark')],
                  tip='Flying and protected.'),
    'ICE MAN': dict(size=1.0, flags=[('bomb', 'ice'), ('trail', 'ice'),
                                     ('infbomb', True)],
                    tip='Ice bombs forever.'),
    'STICKY': dict(size=1.0, flags=[('bomb', 'sticky'), ('infbomb', True)],
                   tip='Sticky bombs forever.'),
    'MINER': dict(size=1.0, flags=[('bomb', 'land_mine'),
                                   ('infbomb', True)],
                  tip='Mines forever.'),
    'DEMOLITION': dict(size=1.5, flags=[('bomb', 'tnt'), ('infbomb', True),
                                        ('radius', 3)], tip='TNT forever.'),
    'PARTY': dict(size=1.0, flags=[('rainbow', True), ('trail', 'spark')],
                  tip='Rainbow body + sparks.'),
    'ROBOT': dict(size=1.3, flags=[('trail', 'metal'), ('punch', 4)],
                  skin='B-9000', tip='Metal punch.'),
    'IMMORTAL': dict(size=1.0, flags=[('god', True), ('regen', True)],
                     tip='Cannot die.'),
}


@game
def a_class(act: Any, name: str) -> None:
    spec = CLASSES[name]
    tg = targets(act)
    for p in tg:
        f = flags_of(p)
        for k in list(f):
            if k in ('god', 'speed', 'fly', 'jump', 'infbomb', 'mix',
                     'shield', 'regen', 'punch', 'radius', 'rainbow',
                     'trail', 'bomb', 'pulse'):
                f.pop(k, None)
        for k, v in spec['flags']:
            f[k] = v
        f['size'] = spec['size']
        if abs(spec['size'] - 1.0) < 0.01:
            f.pop('size', None)
        sk = spec.get('skin')
        if sk and sk in all_skins():
            f['skin'] = sk
            f['spaz'] = 0
        apply_size(spaz_of(p), spec['size'])
    count_msg('class ' + name, len(tg))


def tint_tick(act: Any, k: int, t: float) -> None:
    if EX.get('tint_rb') and k % 2 == 0:
        c = rainbow(t * 0.2, 0.6, 1.0)
        try:
            act.globalsnode.tint = tuple(0.5 + 0.5 * x for x in c)
        except Exception:
            pass
    for p in players_of(act):
        f = POWERS.get(id(p))
        if f and f.get('namerb'):
            sp = spaz_of(p)
            if sp is not None:
                try:
                    sp.node.name_color = rainbow(t * 0.5, 0.9, 1.0)
                except Exception:
                    pass


def register_v3b() -> None:
    T = 'tints'
    for nm, rgb in PALETTE:
        reg(T, 'tint_' + nm, 'Tint ' + nm,
            lambda rgb=rgb: a_tint('tint', rgb), 'Colours the whole scene.',
            color=tuple(c * 0.6 for c in rgb))
    for nm, rgb in PALETTE:
        reg(T, 'amb_' + nm, 'Light ' + nm,
            lambda rgb=rgb: a_tint('ambient_color', rgb, 0.2),
            'Colours the ambient light.', color=tuple(c * 0.45 for c in rgb))
    for nm, rgb in PALETTE[:12]:
        reg(T, 'vig_' + nm, 'Corners ' + nm,
            lambda rgb=rgb: a_tint('vignette_outer',
                                   tuple(c * 0.5 for c in rgb), 0.0),
            'Colours the screen corners.', color=tuple(c * 0.35 for c in rgb))
    reg(T, 'tint_rb', 'RAINBOW WORLD', a_tint_rainbow, 'Cycling tint.',
        lambda: bool(EX.get('tint_rb')), (0.4, 0.2, 0.5))
    for attr, lab in (('tint', 'tint'), ('ambient_color', 'light'),
                      ('vignette_outer', 'corners')):
        reg(T, 'reset_' + attr, 'RESET ' + lab,
            lambda attr=attr: a_tint(attr, None), 'Original value.',
            color=(0.2, 0.4, 0.2))
    N = 'names'
    for nm, rgb in PALETTE:
        reg(N, 'nc_' + nm, 'Name ' + nm,
            lambda rgb=rgb: a_name_color(rgb), 'Colour of the name above '
            'the head.', color=tuple(c * 0.6 for c in rgb))
    reg(N, 'nc_rb', 'RAINBOW name', a_name_rainbow, 'Cycling colour.',
        color=(0.4, 0.2, 0.5))
    for t in NAME_PRESETS:
        reg(N, 'nt_' + t, 'Name: ' + t, lambda t=t: a_name_text(t),
            'Shows this name above the head.')
    reg(N, 'nt_hide', 'Hide name', lambda: a_name_text(''), 'No name.')
    reg(N, 'nt_reset', 'RESET name', lambda: a_name_text(None),
        'Original name.', color=(0.2, 0.4, 0.2))
    K = 'classes'
    for nm, spec in CLASSES.items():
        reg(K, 'cl_' + nm, nm, lambda nm=nm: a_class(nm), spec['tip'],
            color=(0.25, 0.25, 0.45))
    reg(K, 'cl_clear', 'CLEAR all powers', lambda: a_clear_powers(),
        'Back to a normal character.', color=(0.5, 0.2, 0.2))
    R = 'arsenal'
    for n in (1, 2, 3, 5, 10, 20, 50):
        reg(R, 'ar_n%d' % n, 'Carry %d bombs' % n,
            lambda n=n: set_bomb_count(n), 'Bomb capacity.')
    for k, lab, _c in BOMB_TYPES:
        for rv in (1, 4, 8):
            reg(R, 'lab_%s_%d' % (k, rv), '%s r%d' % (lab, rv),
                lambda k=k, rv=rv: (set_flag('bomb', k, 'bomb ' + k),
                                    set_flag('radius', rv, 'radius')),
                'Bomb type + blast size in one tap.')
    for v in (2, 4, 8):
        reg(R, 'ar_punch%d' % v, 'Punch x%d' % v,
            lambda v=v: set_flag('punch', v, 'punch'), 'Punch power.')
    reg(R, 'ar_gloves', 'Boxing gloves', lambda: set_flag(
        'gloves', None, 'gloves'), 'Toggle.')
    reg(R, 'ar_shield', 'Shield', lambda: a_shield('target'), 'Shield now.')
    S = 'squads'
    for name in BOT_NAMES:
        for n in (3, 5, 10):
            reg(S, 'sq_%s_%d' % (name, n),
                '%s x%d' % (name.replace('Bot', ''), n),
                lambda name=name, n=n: a_spawn_bot(name, n),
                'A squad of ' + name + '.')
    H = 'health'
    for v in (1, 50, 100, 300, 500, 1000, 3000, 10000):
        reg(H, 'hp%d' % v, 'HP %d' % v, lambda v=v: a_hp(v),
            'Sets health and max health.',
            color=(0.5, 0.2, 0.2) if v < 100 else (0.2, 0.4, 0.2))
    for s in (5, 10, 30, 60):
        reg(H, 'inv%d' % s, 'Invincible %ds' % s,
            lambda s=s: a_invincible(s), 'Temporary immunity.')
    reg(H, 'hp_heal', 'Full heal', lambda: a_heal('target'), 'Heal now.')
    reg(H, 'hp_god', 'GOD MODE', lambda: set_flag('god', None, 'god'),
        'Toggle.')
    reg(H, 'hp_regen', 'Regeneration', lambda: set_flag(
        'regen', None, 'regen'), 'Toggle.')


def add_more_commands3() -> None:
    for nm, rgb in PALETTE:
        gcmd('tint_' + nm, 60, 'Scene tint ' + nm,
             lambda rgb=rgb: a_tint('tint', rgb))
        gcmd('light_' + nm, 60, 'Ambient light ' + nm,
             lambda rgb=rgb: a_tint('ambient_color', rgb, 0.2))
        tcmd('name_' + nm, 30, 'Name colour ' + nm,
             lambda rgb=rgb: a_name_color(rgb))
    gcmd('tintreset', 60, 'Reset tint', lambda: a_tint('tint', None))
    gcmd('lightreset', 60, 'Reset ambient', lambda: a_tint(
        'ambient_color', None))
    gcmd('rainbowworld', 60, 'Cycling world tint', lambda: a_tint_rainbow())
    tcmd('namerainbow', 30, 'Rainbow name', a_name_rainbow)
    tcmd('namereset', 30, 'Original name', lambda: a_name_text(None))
    tcmd('namehide', 30, 'Hide name', lambda: a_name_text(''))
    for t in NAME_PRESETS:
        tcmd('nick_' + ''.join(c for c in t.lower() if c.isalnum()), 30,
             'Name ' + t, lambda t=t: a_name_text(t))

    def _nick(c: dict, a: list) -> None:
        act = get_act()
        if act is None or not a:
            reply(c, 'usage: /nick <text> [player]', (1, .7, .4))
            return
        ts = resolve(act, c, a[1] if len(a) > 1 else 'me')
        run_on(ts, lambda: a_name_text(a[0]))
        reply(c, 'name set')
    C('nick', 30, 'Any name above the head', _nick, '<text> [player]')
    for nm in CLASSES:
        tcmd('class_' + nm.lower().replace(' ', ''), 40, 'Class ' + nm,
             lambda nm=nm: a_class(nm))
    for v in (1, 50, 100, 300, 500, 1000, 3000, 10000):
        tcmd('hp%d' % v, 50, 'Health %d' % v, lambda v=v: a_hp(v))
    for s in (5, 10, 30, 60):
        tcmd('invincible%d' % s, 50, 'Immune %d s' % s,
             lambda s=s: a_invincible(s))
    for n in (1, 2, 3, 5, 10, 20, 50):
        tcmd('bombs%d' % n, 50, 'Carry %d bombs' % n,
             lambda n=n: set_bomb_count(n))
    for name in BOT_NAMES:
        for n in (3, 5, 10):
            gcmd('squad_%s_%d' % (name.replace('Bot', '').lower(), n), 50,
                 '%d x %s' % (n, name),
                 lambda name=name, n=n: a_spawn_bot(name, n))
# =====================================================================
#  ICONS: every option gets a fitting picture
# =====================================================================
TAB_ICON: dict = {
    'players': 'cuteSpaz', 'cards': 'achievementTeamPlayer',
    'group': 'achievementTeamPlayer', 'bombs': 'bombColor',
    'combos': 'advancedIcon', 'skins': 'characterIconMask',
    'colors': 'shadow', 'powerups': 'powerupBomb', 'spawn': 'star',
    'bots': 'cuteSpaz', 'world': 'controllerIcon', 'map': 'rightButton',
    'chaos': 'nextLevelIcon', 'fun': 'startButton', 'effects': 'graphicsIcon',
    'emotes': 'achievementOutline', 'teleport': 'rightButton',
    'camera': 'replayIcon', 'shapes': 'buttonSquare',
    'disasters': 'crossOut', 'volumes': 'upButton', 'vol_world': 'upButton',
    'ranks': 'achievementEmpty', 'rankhold': 'achievementEmpty',
    'sounds': 'audioIcon', 'say': 'cursor', 'builds': 'inventoryIcon',
    'auto': 'replayIcon', 'quick': 'shadowSoft', 'info': 'menuIcon',
    'guide': 'menuIcon', 'look': 'settingsIcon', 'music': 'audioIcon',
    'announce': 'achievementOutline', 'tints': 'graphicsIcon',
    'names': 'cursor', 'classes': 'cuteSpaz', 'arsenal': 'advancedIcon',
    'squads': 'star', 'health': 'powerupHealth', 'admin': 'crossOut',
    'fx2': 'graphicsIcon', 'mixer': 'characterIconMask', 'hud': 'menuIcon',
    'cmds': 'achievementTeamPlayer', 'chat2': 'inventoryIcon',
}
KEY_ICON: list = [
    ('tnt', 'tnt'), ('land_mine', 'landMine'), ('mine', 'landMine'),
    ('sticky', 'bombStickyColor'), ('impact', 'impactBombColor'),
    ('ice', 'bombColorIce'), ('freeze', 'bombColorIce'),
    ('thaw', 'bombColorIce'), ('snow', 'bombColorIce'),
    ('hail', 'bombColorIce'), ('heal', 'powerupHealth'),
    ('health', 'powerupHealth'), ('hp', 'powerupHealth'),
    ('regen', 'powerupHealth'), ('shield', 'powerupShield'),
    ('god', 'powerupShield'), ('immortal', 'powerupShield'),
    ('invinc', 'powerupShield'), ('punch', 'powerupPunch'),
    ('glove', 'powerupPunch'), ('curse', 'powerupCurse'),
    ('kill', 'crossOut'), ('die', 'crossOut'), ('kick', 'crossOut'),
    ('ban', 'crossOut'), ('quake', 'crossOut'), ('nuke', 'crossOut'),
    ('apoc', 'crossOut'), ('speed', 'nextLevelIcon'),
    ('fly', 'upButton'), ('jump', 'upButton'), ('grow', 'upButton'),
    ('shrink', 'downButton'), ('sound', 'audioIcon'), ('snd', 'audioIcon'),
    ('mu_', 'audioIcon'), ('music', 'audioIcon'), ('tp_', 'rightButton'),
    ('goto', 'rightButton'), ('bring', 'leftButton'), ('cam', 'replayIcon'),
    ('shake', 'replayIcon'), ('cinema', 'replayIcon'),
    ('slow', 'replayIcon'), ('rain', 'bombColor'), ('carpet', 'bombColor'),
    ('bomb', 'bombColor'), ('flash', 'star'), ('fire', 'star'),
    ('burst', 'star'), ('spark', 'star'), ('rainbow', 'graphicsIcon'),
    ('tint', 'graphicsIcon'), ('light', 'graphicsIcon'),
    ('name', 'cursor'), ('nick', 'cursor'), ('say', 'cursor'),
    ('chat', 'inventoryIcon'), ('rank', 'achievementEmpty'),
    ('crown', 'achievementEmpty'), ('dance', 'achievementOutline'),
    ('celebrate', 'achievementOutline'), ('sleep', 'achievementOutline'),
    ('save', 'inventoryIcon'), ('load', 'inventoryIcon'),
    ('macro', 'replayIcon'), ('loop', 'replayIcon'),
    ('reset', 'backIcon'), ('clear', 'backIcon'), ('restore', 'backIcon'),
    ('end', 'crossOut'),
]


def char_icon(name: str) -> str:
    return skin_icon(name)[0]


def icon_for(it: Any) -> str:
    """Texture name for an option button."""
    key = str(getattr(it, 'key', '')).lower()
    tab = str(getattr(it, 'tab', ''))
    if key.startswith('skin_') or key.startswith('cl_skin'):
        ic = char_icon(key[5:]) if key.startswith('skin_') else ''
        if ic:
            return ic
    for k, tex in POWER_TEX.items():
        if k in key and (key.startswith(('give_', 'box_', 'p_'))):
            return tex
    for frag, tex in KEY_ICON:
        if frag in key:
            return tex
    return TAB_ICON.get(tab, 'star')
# =====================================================================
#  AUTOMATED FLIGHT: spawn something above you, hold it and FLY with
#  on-screen controls (up / down / forward / back / turn / strafe).
# =====================================================================
FL: dict = {'pl': {}, 'up': 0, 'fwd': 0, 'side': 0, 'yaw': 0.0,
            'spd': 6.0, 'turn': 0}
_orig_spawn_entries = spawn_entries


def spawn_entries(mode: str) -> list:       # noqa: F811
    if mode == 'aflight':
        a = [e for e in _orig_spawn_entries('spawn') if e['kind'] != 'blast']
        return a + _orig_spawn_entries('bots')
    return _orig_spawn_entries(mode)


def fl_status() -> str:
    parts = []
    parts.append({1: 'UP', -1: 'DOWN'}.get(FL['up'], ''))
    parts.append({1: 'FORWARD', -1: 'BACK'}.get(FL['fwd'], ''))
    parts.append({1: 'RIGHT', -1: 'LEFT'}.get(FL['side'], ''))
    parts.append({1: 'TURNING R', -1: 'TURNING L'}.get(FL['turn'], ''))
    s = ' + '.join(x for x in parts if x) or 'HOVER'
    return '%s   speed %g   riders %d' % (s, FL['spd'], len(FL['pl']))


def fl_move(axis: str, val: int) -> None:
    """Tap = start moving that way, tap again = stop."""
    FL[axis] = 0 if FL[axis] == val else val
    if axis == 'up' and FL['up']:
        pass
    ui_play()


def fl_stop() -> None:
    for k in ('up', 'fwd', 'side', 'turn'):
        FL[k] = 0


def fl_speed(d: float) -> None:
    FL['spd'] = clamp(FL['spd'] + d, 1.0, 40.0)


def _fl_obj(act: Any, e: dict, p: Any, pos: tuple, color: Any,
            size: float) -> Any:
    pair = _color_pair(color)
    kind, key = e['kind'], e['key']
    if kind == 'bomb':
        o = make_bomb(key, pos, (0, 0, 0), 2.0 * size, None, p)
        TRACK['bomb'].append(o)
        return o
    if kind == 'powerup':
        o = make_powerup(key, pos)
        TRACK['powerup'].append(o)
        return o
    cls = getattr(_sb, 'BomberBot' if kind == 'skinbot' else key, None)
    if cls is None:
        return None
    bots = bot_set(act)
    bot = bots.spawn_bot(cls, pos=pos, spawn_time=0.1)
    TRACK['bot'].append(bot)
    later(0.5, PCall(_dress_bot, bot, e, pair, size))
    return bot


@game
def a_fl_spawn(act: Any, e: dict, color: Any, size: float, n: int) -> None:
    if e['kind'] == 'wear':
        say('pick a bomb / powerup / bot', (1.0, 0.6, 0.4))
        return
    tg = targets(act) or pick(act, 'all')
    for p in tg:
        sp = spaz_of(p)
        if sp is None:
            continue
        x, y, z = pos_of(sp)
        top = (x, y + 3.0, z)
        obj = _fl_obj(act, e, p, (x, y + 4.3, z), color, size)
        FL['pl'][p] = {'pos': top, 'obj': obj}
        try:
            sp.node.position = top
            sp.node.velocity = (0, 0, 0)
            nd = getattr(obj, 'node', None)
            if nd is not None:
                sp.node.hold_node = nd
        except Exception:
            pass
    EX['aflight'] = bool(FL['pl'])
    say('flying with %s - use the pad' % e['label'], (0.6, 0.9, 1.0))


@game
def a_fl_land(act: Any, e: dict = None) -> None:
    n = len(FL['pl'])
    for p, d in list(FL['pl'].items()):
        try:
            spaz_of(p).node.hold_node = None
        except Exception:
            pass
        obj = d.get('obj')
        try:
            if obj is not None:
                obj.handlemessage(bs.DieMessage())
        except Exception:
            pass
    FL['pl'].clear()
    fl_stop()
    EX['aflight'] = False
    say('landed (%d)' % n, (0.7, 1.0, 0.7))


def fl_reset() -> None:
    fl_stop()
    FL['spd'] = 6.0
    FL['yaw'] = 0.0


def fl_tick(act: Any, k: int) -> None:
    if not FL['pl']:
        return
    dt = 0.05
    FL['yaw'] += FL['turn'] * 1.6 * dt
    yaw = FL['yaw']
    fx, fz = math.sin(yaw), -math.cos(yaw)
    rx, rz = math.cos(yaw), math.sin(yaw)
    spd = FL['spd'] * dt
    dx = (fx * FL['fwd'] + rx * FL['side']) * spd
    dz = (fz * FL['fwd'] + rz * FL['side']) * spd
    dy = FL['up'] * spd
    for p, d in list(FL['pl'].items()):
        sp = spaz_of(p)
        try:
            alive = sp is not None and sp.node and sp.node.exists()
        except Exception:
            alive = False
        if not alive:
            FL['pl'].pop(p, None)
            EX['aflight'] = bool(FL['pl'])
            continue
        x, y, z = d['pos']
        pos = (x + dx, max(-4.0, y + dy), z + dz)
        d['pos'] = pos
        try:
            sp.node.position = pos
            sp.node.velocity = (0, 0, 0)
            nd = getattr(d.get('obj'), 'node', None)
            if nd is not None and nd.exists():
                nd.position = (pos[0], pos[1] + 1.3, pos[2])
                nd.velocity = (0, 0, 0)
        except Exception:
            pass


def register_flight() -> None:
    pass

# =====================================================================
#  UI HELPERS
# =====================================================================
def screen_size() -> tuple:
    try:
        w, h = bui.get_virtual_screen_size()
        return float(w), float(h)
    except Exception:
        return 1280.0, 720.0


def ui_play(name: str = 'click01') -> None:
    if not CFG.get('sound', True):
        return
    try:
        bui.getsound(name).play()
    except Exception:
        pass


def mkbtn(parent: Any, x: float, y: float, w: float, h: float, label: str,
          call: Callable, color: Sequence[float] | None = None,
          scale: float = 0.8, textcolor: Sequence[float] = (1, 1, 1)) -> Any:
    th = theme()

    def run() -> None:
        ui_play()
        try:
            call()
        except Exception as exc:
            say('error: ' + short(repr(exc), 60), (1.0, 0.4, 0.4))
    return bui.buttonwidget(
        parent=parent, position=(x, y), size=(w, h), label=label,
        autoselect=True, color=tuple(color) if color else th['btn'],
        textcolor=tuple(textcolor), text_scale=scale,
        button_type='square', on_activate_call=run)


def mktext(parent: Any, x: float, y: float, text: str, scale: float = 0.8,
           color: Sequence[float] = (1, 1, 1), align: str = 'left',
           maxw: float = 400) -> Any:
    return bui.textwidget(parent=parent, position=(x, y), size=(0, 0),
                          h_align=align, v_align='center', text=text,
                          scale=scale, color=tuple(color), maxwidth=maxw)


def register_skins() -> None:
    for name in all_skins():
        reg('skins', 'skin_' + name, name, lambda name=name: a_skin(name),
            'Wear the "' + name + '" character.')


def build_all() -> None:
    build_catalog()
    register_skins()
    build_extra()
    register_builds()
    register_ranks()
    register_more()
    register_effects()
    register_v2()
    register_v21()
    register_volumes()
    register_v3()
    register_v3b()
    build_commands()


def items_of(tab: str) -> list:
    return [i for i in CATALOG if i.tab == tab]


def item_state(it: Item) -> bool:
    try:
        return bool(it.on()) if it.on else False
    except Exception:
        return False


def item_color(it: Item) -> tuple:
    th = theme()
    if it.on is not None:
        return th['on'] if item_state(it) else (it.color or th['btn'])
    return it.color or th['btn']


def item_label(it: Item) -> str:
    if it.on is not None and item_state(it):
        return '[ON] ' + it.label
    return it.label


# =====================================================================
#  CONFIRM POPUP
# =====================================================================
class Confirm:
    def __init__(self, text: str, yes: Callable) -> None:
        th = theme()
        self.yes = yes
        W, H = 420, 190
        self.root = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'), size=(W, H),
            scale=1.0, color=COOL_BG, transition='in_scale',
            on_outside_click_call=self.close, on_cancel_call=self.close)
        mktext(self.root, W / 2, H - 50, text, 1.0, (1, 0.95, 0.8),
               'center', W - 30)
        mkbtn(self.root, 30, 30, 170, 56, 'YES', self._yes, th['off'], 1.0)
        mkbtn(self.root, 220, 30, 170, 56, 'cancel', self.close, None, 1.0)

    def _yes(self) -> None:
        self.close()
        self.yes()

    def close(self) -> None:
        try:
            bui.containerwidget(edit=self.root, transition='out_scale')
        except Exception:
            pass


def run_item(it: Item) -> None:
    HISTORY.append(it.key)
    del HISTORY[:-12]
    macro_note(it.key)
    if it.confirm and CFG.get('confirm', True):
        Confirm('Really: ' + it.label + ' ?', it.fn)
    else:
        it.fn()


# =====================================================================
#  TARGET ROW (shared by the box and the quick menu)
# =====================================================================
def set_mode(mode: str) -> None:
    STATE['mode'] = mode
    CFG['last_target'] = mode
    save_cfg()


def player_names() -> list:
    act = get_act()
    if act is None:
        return []
    return [pname(p) for p in players_of(act)]


# =====================================================================
#  WINDOW FRAME  (dark panel, shadowed title, back / close)
# =====================================================================
COOL_BG = (0.13, 0.13, 0.13)
BLACK = (0.04, 0.04, 0.05)
RB: dict = {'roots': [], 'timer': None}


def rainbow_color(offset: float = 0.0) -> tuple:
    import colorsys
    h = (time.time() * 0.16 + offset) % 1.0
    return colorsys.hsv_to_rgb(h, 0.62, 0.42)


def rb_tick() -> None:
    alive = []
    col = rainbow_color()
    for r in RB['roots']:
        try:
            if r.exists():
                bui.containerwidget(edit=r, color=col)
                alive.append(r)
        except Exception:
            pass
    RB['roots'] = alive
    if not alive:
        RB['timer'] = None


def rb_add(root: Any) -> None:
    RB['roots'].append(root)
    if RB['timer'] is None:
        RB['timer'] = bui.AppTimer(0.07, rb_tick, repeat=True)


def base_scale() -> float:
    """scale per UI size: small 1.5, medium 1.1, large 0.8."""
    try:
        n = str(bui.app.ui_v1.uiscale.name).lower()
        return {'small': 1.5, 'medium': 1.1}.get(n, 0.8)
    except Exception:
        return 1.1


def fit_scale(W: float, H: float, base: float = 1.0) -> float:
    sw, sh = screen_size()
    return min(base, sw * 0.96 / W, sh * 0.96 / H)


def sch(name: str, fallback: str) -> str:
    try:
        return bui.charstr(getattr(bui.SpecialChar, name))
    except Exception:
        return fallback


def shadow_title(root: Any, text: str, x: float, y: float,
                 scale: float = 1.5, maxw: float = 400) -> None:
    for i in range(2):
        bui.textwidget(
            parent=root, text=text, scale=scale, h_align='center',
            v_align='center', size=(0, 0), maxwidth=maxw,
            color=(1, 1, 1) if i else (0.42, 0.42, 0.42),
            position=(x + i * 4, y + i * 2))


def cool_frame(W: float, H: float, title: str, on_back: Callable | None,
               on_close: Callable, scale: float, note: str | None = None,
               transition: str = 'in_scale') -> Any:
    root = bui.containerwidget(
        parent=bui.get_special_widget('overlay_stack'), size=(W, H),
        scale=scale, color=rainbow_color(), transition=transition)
    rb_add(root)
    cancel = None
    if on_back is not None:
        cancel = bui.buttonwidget(
            parent=root, position=(30, H - 76), size=(60, 54),
            scale=0.9, button_type='backSmall', autoselect=True,
            label=sch('BACK', '<'),
            on_activate_call=on_back)
    close = bui.buttonwidget(
        parent=root, position=(W - 73, H - 72), size=(43, 43),
        autoselect=True, color=(0.6, 0.22, 0.22), textcolor=(1, 1, 1),
        label=sch('CLOSE', 'X'),
        on_activate_call=on_close)
    bui.containerwidget(edit=root, cancel_button=cancel or close)
    shadow_title(root, title, W / 2 - 2, H - 52, 1.5, W - 220)
    if note:
        bui.textwidget(parent=root, position=(50, 15), size=(0, 0),
                       h_align='left', v_align='center', text='* ' + note,
                       scale=0.5, color=(1, 1, 1, 0.3), maxwidth=W - 100)
    return root


def kill(root: Any, anim: str = 'out_scale') -> None:
    try:
        bui.containerwidget(edit=root, transition=anim)
    except Exception:
        pass


# name, label, icon (game textures), tabs inside
CATS: list = [
    ('players', 'Players', 'cuteSpaz', ['players', 'cards', 'group']),
    ('bombs', 'Bombs', 'advancedIcon', ['bombs', 'combos']),
    ('skins', 'Skins', 'characterIconMask', ['skins']),
    ('colors', 'Colors', 'shadow', ['colors']),
    ('powerups', 'Powerups', 'powerupHealth', ['powerups']),
    ('spawn', 'Spawn', 'star', ['spawn', 'bots']),
    ('aflight', 'Automated flight', 'upButton', ['aflight']),
    ('world', 'World', 'controllerIcon', ['world', 'map']),
    ('chaos', 'Chaos', 'nextLevelIcon', ['chaos']),
    ('disasters', 'Disasters', 'crossOut', ['disasters']),
    ('shapes', 'Shapes', 'buttonSquare', ['shapes']),
    ('fun', 'Fun', 'startButton', ['fun']),
    ('effects', 'Effects', 'graphicsIcon', ['effects']),
    ('emotes', 'Emotes', 'achievementOutline', ['emotes']),
    ('teleport', 'Teleport', 'rightButton', ['teleport']),
    ('camera', 'Camera', 'replayIcon', ['camera']),
    ('volumes', 'Volumes', 'upButton', ['volumes', 'vol_world']),
    ('chat2', 'Chat V2', 'inventoryIcon', ['chat2']),
    ('classes', 'Classes', 'cuteSpaz', ['classes']),
    ('arsenal', 'Arsenal', 'advancedIcon', ['arsenal']),
    ('squads', 'Squads', 'star', ['squads']),
    ('health', 'Health', 'powerupHealth', ['health']),
    ('names', 'Names', 'cursor', ['names']),
    ('tints', 'Tints', 'graphicsIcon', ['tints']),
    ('music', 'Music', 'audioIcon', ['music']),
    ('announce', 'Announce', 'achievementOutline', ['announce']),
    ('commands', 'Commands', 'achievementTeamPlayer', ['cmds']),
    ('ranks', 'Ranks', 'achievementEmpty', ['rankhold', 'ranks', 'admin']),
    ('sounds', 'Sounds', 'audioIcon', ['sounds']),
    ('text', 'Text', 'cursor', ['say']),
    ('builds', 'Builds', 'inventoryIcon', ['builds', 'auto']),
    ('quick', 'Quick Set', 'shadowSoft', ['quick']),
    ('look', 'Look', 'settingsIcon', ['look']),
    ('guide', 'Guide', 'menuIcon', ['guide', 'info']),
    ('news', 'DafuqBoom New', 'heart', ['news']),
    ('about', 'About', 'logo', ['about']),
]
TAB_LABEL: dict = {}


def cat_of_tab(tab: str) -> str:
    for key, _l, _i, tabs in CATS:
        if tab in tabs:
            return key
    return 'players'


def gtex(name: str) -> Any:
    try:
        return bui.gettexture(name)
    except Exception:
        return None


MENU: Any = None


class ToolsMenu:
    """Main window: 3 x 5 icon buttons, icon grid."""

    def __init__(self) -> None:
        global MENU
        if MENU is not None:
            MENU.close(instant=True)
        MENU = self
        self.closed = False
        self.th = theme()
        W, H = 780, 560
        self.root = cool_frame(
            W, H, 'Prime Box', None, self.close,
            fit_scale(W, H, base_scale()),
            'by ' + CREDIT + '  |  CRX SQUAD  |  ' + str(len(CATS)) +
            ' sections')
        self.btns: list = []
        rows = (len(CATS) + 3) // 4
        sc = bui.scrollwidget(parent=self.root, position=(24, 44),
                              size=(W - 48, H - 140), border_opacity=0.2)
        gh = max(H - 140, rows * 70 + 10)
        grid = bui.containerwidget(parent=sc, size=(W - 74, gh),
                                   background=False)
        for n, (key, label, icon, tabs) in enumerate(CATS):
            k, j = divmod(n, 4)
            b = bui.buttonwidget(
                parent=grid, label=label,
                position=(6 + 175 * j, gh - 70 * (k + 1)),
                size=(173, 64), icon=gtex(icon), autoselect=True,
                color=BLACK, textcolor=(1, 1, 1),
                on_activate_call=PCall(self._open, key))
            self.btns.append(b)

    def _open(self, key: str) -> None:
        ui_play()
        if key == 'about':
            AboutWindow()
        elif key == 'news':
            NewsWindow()
        else:
            tabs = dict((c[0], c[3]) for c in CATS)[key]
            PBox(key, tabs[0] if key != 'look' else 'look')

    def close(self, instant: bool = False) -> None:
        global MENU
        if self.closed:
            return
        self.closed = True
        if MENU is self:
            MENU = None
        try:
            bui.containerwidget(edit=self.root,
                                transition='' if instant else 'out_scale')
            if instant:
                self.root.delete()
        except Exception:
            pass


class NewsWindow:
    """DafuqBoom New - edit NEWS (p3j) to post anything new here."""

    def __init__(self) -> None:
        W, H = 600, 450
        self.root = cool_frame(
            W, H, 'DafuqBoom New', self.back, self._close_all,
            fit_scale(W, H, base_scale()), None, 'in_right')
        bui.imagewidget(parent=self.root, position=(W / 2 - 35, H - 150),
                        size=(70, 70), texture=gtex('heart') or gtex('empty'),
                        color=(1.0, 0.45, 0.65))
        y = H - 190
        for text, sc, col in NEWS:
            if text:
                mktext(self.root, W / 2, y, text, sc, col, 'center', W - 60)
            y -= 40 * max(0.6, sc)
        mkbtn(self.root, W / 2 - 110, 30, 220, 50, 'Discord', self._url,
              None, 1.0)

    def _url(self) -> None:
        try:
            bui.open_url(DISCORD)
        except Exception:
            pass

    def back(self) -> None:
        kill(self.root, 'out_right')

    def _close_all(self) -> None:
        kill(self.root)
        if MENU is not None:
            MENU.close()


class SpawnPicker:
    """Grid of pictures: tap one to choose it."""

    def __init__(self, mode: str, ents: list, on_pick: Callable) -> None:
        W, H = 900, 640
        self.on_pick = on_pick
        title = {'spawn': 'Choose what to spawn', 'aflight': 'Choose your vehicle',
                 'bots': 'Choose a bot', 'skins': 'Choose a skin'}.get(
            mode, 'Choose')
        self.root = cool_frame(
            W, H, title, self.back, self._close_all,
            fit_scale(W, H, 1.0), None, 'in_scale')
        cell, cols = 124, 6
        rows = (len(ents) + cols - 1) // cols
        sc = bui.scrollwidget(parent=self.root, position=(30, 40),
                              size=(W - 60, H - 130), border_opacity=0.2)
        gh = max(H - 130, rows * cell + 10)
        grid = bui.containerwidget(parent=sc, size=(cols * cell + 30, gh),
                                   background=False)
        for i, e in enumerate(ents):
            r, c = divmod(i, cols)
            x, y = 8 + c * cell, gh - (r + 1) * cell
            call = PCall(self._choose, i)
            tex = gtex(e['tex']) if e['tex'] else None
            if tex is not None:
                kw: dict = {}
                if e['mask']:
                    kw = {'tint_texture': gtex(e['mask']),
                          'tint_color': (0.6, 0.85, 1.0),
                          'tint2_color': (1.0, 0.5, 0.25)}
                bui.buttonwidget(parent=grid, position=(x, y + 22),
                                 size=(92, 92), texture=tex,
                                 color=(1, 1, 1), autoselect=True,
                                 on_activate_call=call, **kw)
            else:
                mkbtn(grid, x, y + 22, 92, 92, '?', call, BLACK, 1.2)
            mktext(grid, x + 46, y + 10, short(e['label'], 16), 0.5,
                   (1, 1, 1), 'center', 110)

    def _choose(self, i: int) -> None:
        ui_play()
        self.on_pick(i)
        self.back()

    def back(self) -> None:
        kill(self.root, 'out_scale')

    def _close_all(self) -> None:
        self.back()


class AboutWindow:
    def __init__(self) -> None:
        W, H = 600, 450
        self.root = cool_frame(
            W, H, 'About', self.back, self._close_all,
            fit_scale(W, H, base_scale()), None, 'in_right')
        lines = [
            ('PRIME BOX', 1.3, (1.0, 0.95, 0.6)),
            ('made by ' + CREDIT, 0.9, (1, 1, 1)),
            ('CRX SQUAD', 0.9, (0.7, 0.9, 1.0)),
            (str(len(CATALOG)) + ' options  |  ' + str(len(TABS)) +
             ' pages', 0.7, (0.85, 0.85, 0.85)),
        ]
        y = H - 130
        for text, sc, col in lines:
            mktext(self.root, W / 2, y, text, sc, col, 'center', W - 60)
            y -= 44
        mkbtn(self.root, W / 2 - 110, 90, 220, 56, 'Discord',
              self._url, None, 1.0)

    def _url(self) -> None:
        try:
            bui.open_url(DISCORD)
        except Exception:
            pass

    def back(self) -> None:
        kill(self.root, 'out_right')

    def _close_all(self) -> None:
        kill(self.root)
        if MENU is not None:
            MENU.close()


# =====================================================================
#  CATEGORY WINDOW
# =====================================================================
class PBox:
    """One category window : back / close, target row,
    optional page row, then the grid of option buttons."""
    W, H = 900, 660
    COLS = 4

    def __init__(self, cat: str = 'players', tab: str | None = None) -> None:
        global BOX
        if BOX is not None:
            BOX.close(instant=True)
        BOX = self
        self.th = theme()
        self.cat = cat if cat in [c[0] for c in CATS] else 'players'
        self.tabs = [c[3] for c in CATS if c[0] == self.cat][0]
        self.label = [c[1] for c in CATS if c[0] == self.cat][0]
        self.tab = tab if tab in self.tabs else self.tabs[0]
        self.page = 0
        self.closed = False
        self.btns: list = []
        self.tab_btns: dict = {}
        self.chips: list = []
        self.status: Any = None
        self.main: Any = None
        self.multi = len(self.tabs) > 1
        top = self.H - (176 if self.multi else 128)
        self.PX, self.PY = 30, 58
        self.PW, self.PH = self.W - 60, top - 58
        self.scale = fit_scale(self.W, self.H, SCALE_VALUES[
            int(CFG.get('scale', 1)) % 3])
        self.root = cool_frame(
            self.W, self.H, self.label, self.back, self.close_all,
            self.scale, 'by ' + CREDIT + '  |  CRX SQUAD', 'in_right')
        self._frame()
        self.show_tab(self.tab)
        self.timer = bui.AppTimer(0.5, self._tick, repeat=True)

    # ---- frame: target row, page row
    def _frame(self) -> None:
        W, H = self.W, self.H
        th = self.th
        mktext(self.root, 34, H - 100, 'TARGET', 0.6, (0.8, 0.9, 1.0),
               'left', 80)
        self._chips()
        self.status = mktext(self.root, W / 2, 36, '', 0.7,
                             (1.0, 0.95, 0.7), 'center', W - 260)
        mkbtn(self.root, W - 150, 14, 120, 28, 'Discord', lambda: self._url(),
              None, 0.55)
        if self.multi:
            n = len(self.tabs)
            bw = (W - 60) / n - 6
            for i, key in enumerate(self.tabs):
                lab = dict(TABS).get(key, key)
                self.tab_btns[key] = mkbtn(
                    self.root, 30 + i * (bw + 6), H - 168, bw, 36, lab,
                    PCall(self.show_tab, key), th['btn'], 0.75)

    def back(self) -> None:
        self.close(anim='out_right')

    def close_all(self) -> None:
        self.close()
        if MENU is not None:
            MENU.close()

    def _url(self) -> None:
        try:
            bui.open_url(DISCORD)
        except Exception:
            pass

    def _chips(self) -> None:
        for c in self.chips:
            try:
                c.delete()
            except Exception:
                pass
        self.chips = []
        th = self.th
        names = player_names()
        opts = [('ME', 'me'), ('ALL', 'all'), ('OTHERS', 'others')]
        per = 4
        start = self.page * per
        for n in names[start:start + per]:
            opts.append((short(n, 9), 'p:' + n))
        x = 110
        for label, mode in opts:
            on = STATE['mode'] == mode
            self.chips.append(mkbtn(
                self.root, x, self.H - 118, 86, 36, label,
                PCall(self._pick, mode), th['on'] if on else th['btn'],
                0.7))
            x += 90
        if len(names) > per:
            self.chips.append(mkbtn(
                self.root, x, self.H - 118, 40, 36, '>',
                self._next_page, None, 0.8))

    def _next_page(self) -> None:
        names = player_names()
        pages = max(1, (len(names) + 3) // 4)
        self.page = (self.page + 1) % pages
        self._chips()

    def _pick(self, mode: str) -> None:
        set_mode(mode)
        self._chips()
        self.refresh_states()

    # ---- tabs
    def show_tab(self, key: str) -> None:
        self.tab = key
        CFG['last_tab'] = key
        save_cfg()
        for k, b in self.tab_btns.items():
            try:
                bui.buttonwidget(edit=b, color=self.th['on']
                                 if k == key else self.th['btn'])
            except Exception:
                pass
        try:
            if self.main is not None:
                self.main.delete()
        except Exception:
            pass
        self.btns = []
        if key == 'look':
            self._build_look()
        elif key == 'guide':
            self._build_guide()
        elif key == 'info':
            self._build_info()
        elif key == 'quick':
            self._build_quick_set()
        elif key == 'cards':
            self._build_cards()
        elif key == 'ranks':
            self._build_ranks()
        elif key == 'say':
            self._build_say()
        else:
            self._build_grid(key)
        self._chips()

    def _build_grid(self, tab: str) -> None:
        if tab == 'chat2':
            self._build_chat2()
            return
        if tab == 'announce':
            self._build_announce()
            return
        if tab == 'volumes':
            self._build_volumes()
            return
        if tab == 'rankhold':
            self._build_rankhold()
            return
        if tab == 'cmds':
            self._build_cmds()
            return
        if tab in ('spawn', 'bots', 'skins', 'aflight'):
            self._build_spawner(tab)
            return
        if tab == 'players':
            self._build_split(tab)
            return
        if tab == 'skins':
            self.main = bui.containerwidget(
                parent=self.root, position=(self.PX, self.PY),
                size=(self.PW, self.PH), background=False)
            self._skin_panel(self.main, 0, self.PW, self.PH, 10)
            return
        self.main = bui.containerwidget(
            parent=self.root, position=(self.PX, self.PY),
            size=(self.PW, self.PH), background=False)
        self._item_panel(self.main, 0, self.PW, self.PH, items_of(tab),
                         150, 34)

    def _build_volumes(self) -> None:
        self.main = bui.containerwidget(
            parent=self.root, position=(self.PX, self.PY),
            size=(self.PW, self.PH), background=False)
        self._item_panel(self.main, 0, self.PW, self.PH - 46,
                         items_of('volumes'), 150, 34, 46)
        mktext(self.main, 6, 30, 'CUSTOM SIZE', 0.6, (0.8, 0.9, 1.0),
               'left', 110)
        self.vol_box = bui.textwidget(
            parent=self.main, position=(120, 6), size=(120, 30), text='2.5',
            editable=True, description='0.2 - 30', maxwidth=110,
            h_align='left', v_align='center', color=(1, 1, 1),
            allow_clear_button=False)
        mkbtn(self.main, 250, 6, 200, 32, 'APPLY to target',
              self._vol_apply, self.th['on'], 0.7)
        mkbtn(self.main, 456, 6, 200, 32, 'APPLY to EVERYTHING',
              self._vol_all, (0.5, 0.2, 0.2), 0.7)

    def _vol_val(self) -> float:
        try:
            return max(0.2, min(30.0, float(bui.textwidget(
                query=self.vol_box))))
        except Exception:
            return 1.0

    def _vol_apply(self) -> None:
        a_size(self._vol_val())

    def _vol_all(self) -> None:
        a_size_world('all', self._vol_val())

    # ---- CHAT V2 settings
    def _opt_row(self, parent: Any, y: float, label: str, opts: list,
                 key: str, x0: float = 118, total: float | None = None) -> None:
        mktext(parent, 6, y + 14, label, 0.55, (0.8, 0.9, 1.0), 'left', 110)
        total = total or (self.PW - x0 - 236)
        w = total / len(opts)
        for i, (lab, val, rgb) in enumerate(opts):
            b = mkbtn(parent, x0 + i * w, y, w - 3, 28, lab,
                      PCall(self._chat_set, key, val),
                      rgb or BLACK, 0.55)
            self.ch_btns.append((key, val, b, lab, rgb))

    def _chat_set(self, key: str, val: Any) -> None:
        chset(key, val)
        self._chat_paint()

    def _chat_paint(self) -> None:
        for key, val, b, lab, rgb in self.ch_btns:
            sel = ch(key) == val
            try:
                if rgb is not None:
                    bui.buttonwidget(edit=b, label='*' if sel else lab)
                else:
                    bui.buttonwidget(edit=b, color=self.th['on'] if sel
                                     else BLACK)
            except Exception:
                pass

    def _build_chat2(self) -> None:
        self.main = bui.containerwidget(
            parent=self.root, position=(self.PX, self.PY),
            size=(self.PW, self.PH), background=False)
        m = self.main
        self.ch_btns: list = []
        y = self.PH - 34
        step = 35
        self._opt_row(m, y, 'BOARD', [('ON', True, None), ('OFF', False, None)],
                      'on', total=140)
        self._opt_row(m, y, '', [('LEFT', 'left', None),
                                 ('RIGHT', 'right', None)], 'side',
                      x0=270, total=150)
        self._opt_row(m, y, '', [('PANEL', 'panel', None),
                                 ('BUBBLES', 'bubbles', None)], 'style',
                      x0=430, total=170)
        y -= step
        sw = [('', -1, (0.9, 0.9, 0.9))] + [
            ('', i, tuple(PALETTE[i][1])) for i in range(len(PALETTE))]
        self._opt_row(m, y, 'BACKGROUND', [('R', -1, rainbow(0.0))] + [
            ('', i, tuple(PALETTE[i][1])) for i in range(len(PALETTE))],
            'bg')
        y -= step
        self._opt_row(m, y, 'TEXT COLOUR', [('R', -1, rainbow(0.3))] + [
            ('', i, tuple(PALETTE[i][1])) for i in range(len(PALETTE))],
            'tc')
        y -= step
        self._opt_row(m, y, 'NAME COLOUR', [('R', -1, rainbow(0.6)),
                                            ('Y', -2, (1, 0.92, 0.45))] + [
            ('', i, tuple(PALETTE[i][1])) for i in range(len(PALETTE))],
            'nc')
        y -= step
        self._opt_row(m, y, 'OPACITY', [(str(v), v, None) for v in (
            0.15, 0.3, 0.45, 0.6, 0.8, 1.0)], 'op')
        y -= step
        self._opt_row(m, y, 'WIDTH', [(str(v), float(v), None) for v in (
            220, 300, 360, 440, 540, 680)], 'w')
        y -= step
        self._opt_row(m, y, 'LINES', [(str(v), v, None) for v in (
            3, 5, 8, 12, 16)], 'lines')
        y -= step
        self._opt_row(m, y, 'SECONDS', [(('inf' if v == 0 else str(v)), v,
                                         None) for v in (5, 10, 20, 45, 90,
                                                         0)], 'secs')
        y -= step
        self._opt_row(m, y, 'TEXT SIZE', [(str(v), v, None) for v in (
            0.7, 0.9, 1.0, 1.25, 1.6)], 'sz')
        y -= step
        self._opt_row(m, y, 'HEIGHT', [('TOP', 0.85, None), ('MID', 0.5,
                                                              None),
                                       ('LOW', 0.2, None)], 'ypos',
                      total=220)
        self._opt_row(m, y, '', [('TIME ON', True, None),
                                 ('TIME OFF', False, None)], 'time',
                      x0=345, total=130)
        self._opt_row(m, y, '', [('SOUND', True, None),
                                 ('MUTE', False, None)], 'snd',
                      x0=480, total=120)
        y -= step
        self._chat_pad(m)
        self.chat_box = bui.textwidget(
            parent=m, position=(6, 6), size=(self.PW - 330, 30), text='',
            editable=True, description='type a message (or /command)',
            maxwidth=self.PW - 340, h_align='left', v_align='center',
            color=(1, 1, 1), allow_clear_button=False)
        mkbtn(m, self.PW - 320, 6, 100, 30, 'SEND', self._chat_send,
              self.th['on'], 0.7)
        mkbtn(m, self.PW - 216, 6, 100, 30, 'TEST', self._chat_test,
              (0.3, 0.3, 0.5), 0.7)
        mkbtn(m, self.PW - 112, 6, 100, 30, 'CLEAR', self._chat_clear,
              (0.5, 0.2, 0.2), 0.7)
        self._chat_paint()

    def _chat_pad(self, m: Any) -> None:
        x = self.PW - 226
        top = self.PH - 34
        mktext(m, x + 110, top + 18, 'MOVE THE BOARD', 0.65,
               (1, 0.95, 0.6), 'center', 220)
        b = 66

        def mv(dx: int, dy: int) -> Callable:
            return PCall(self._chat_move, dx, dy)

        mkbtn(m, x + 76, top - 50, b, 44, 'UP', mv(0, 30), BLACK, 0.8)
        mkbtn(m, x + 8, top - 98, b, 44, 'LEFT', mv(-30, 0), BLACK, 0.8)
        mkbtn(m, x + 76, top - 98, b, 44, 'MID', self._chat_center,
              (0.7, 0.5, 0.1), 0.8)
        mkbtn(m, x + 144, top - 98, b, 44, 'RIGHT', mv(30, 0), BLACK, 0.8)
        mkbtn(m, x + 76, top - 146, b, 44, 'DOWN', mv(0, -30), BLACK, 0.8)
        mktext(m, x + 110, top - 176, 'CORNERS', 0.55, (0.8, 0.9, 1), 'center',
               200)
        for i, (lab, side, yp) in enumerate(
                (('TOP L', 'left', 0.85), ('TOP R', 'right', 0.85),
                 ('LOW L', 'left', 0.2), ('LOW R', 'right', 0.2))):
            mkbtn(m, x + 8 + (i % 2) * 104, top - 222 - (i // 2) * 46, 98,
                  40, lab, PCall(self._chat_corner, side, yp), BLACK, 0.7)
        mktext(m, x + 110, top - 296, 'BOARD SIZE', 0.55, (0.8, 0.9, 1),
               'center', 200)
        mkbtn(m, x + 8, top - 340, 62, 40, '-', PCall(self._chat_scale, -0.15),
              (0.5, 0.2, 0.2), 1.2)
        self.ch_scale = mktext(m, x + 110, top - 320, '', 0.8, (1, 1, 1),
                               'center', 80)
        mkbtn(m, x + 148, top - 340, 62, 40, '+', PCall(self._chat_scale, 0.15),
              (0.2, 0.5, 0.2), 1.2)
        self._chat_scale(0.0)

    def _chat_move(self, dx: int, dy: int) -> None:
        chset('ox', clamp(float(ch('ox')) + dx, -700, 700))
        chset('oy', clamp(float(ch('oy')) + dy, -330, 330))

    def _chat_center(self) -> None:
        chset('ox', 0)
        chset('oy', 0)
        chset('ypos', 0.5)

    def _chat_corner(self, side: str, yp: float) -> None:
        chset('ox', 0)
        chset('oy', 0)
        chset('side', side)
        chset('ypos', yp)
        self._chat_paint()

    def _chat_scale(self, d: float) -> None:
        v = clamp(round(float(ch('bs')) + d, 2), 0.5, 2.5)
        if d:
            chset('bs', v)
        try:
            bui.textwidget(edit=self.ch_scale, text='x%.2f' % v)
        except Exception:
            pass

    def _chat_send(self) -> None:
        chat_send(bui.textwidget(query=self.chat_box))
        bui.textwidget(edit=self.chat_box, text='')

    def _chat_test(self) -> None:
        chat_add('PRIME BOX: ' + random.choice(
            ['hello there', 'chat board works!', 'nice colours',
             CREDIT + ' loves you']))
        chat_render()

    def _chat_clear(self) -> None:
        CHAT['msgs'].clear()
        CHAT['sig'] = None
        chat_render()

    # ---- ANNOUNCE
    def _build_announce(self) -> None:
        self.main = bui.containerwidget(
            parent=self.root, position=(self.PX, self.PY),
            size=(self.PW, self.PH), background=False)
        m = self.main
        self.ann_box = bui.textwidget(
            parent=m, position=(4, self.PH - 36), size=(self.PW - 420, 30),
            text='', editable=True, description='write an announcement',
            maxwidth=self.PW - 430, h_align='left', v_align='center',
            color=(1, 1, 1), allow_clear_button=False)
        mkbtn(m, self.PW - 410, self.PH - 36, 130, 30, 'SEND NOW',
              self._ann_now, self.th['on'], 0.7)
        mkbtn(m, self.PW - 276, self.PH - 36, 140, 30, 'ADD TO AUTO',
              self._ann_add, (0.3, 0.3, 0.5), 0.7)
        mkbtn(m, self.PW - 132, self.PH - 36, 128, 30, 'AUTO LIST?',
              lambda: say('auto list: ' + ' | '.join(ANN['list']) or '-',
                          (0.8, 0.9, 1.0)), BLACK, 0.7)
        self._item_panel(m, 0, self.PW, self.PH - 44, items_of('announce'),
                         150, 34)

    def _ann_now(self) -> None:
        announce(bui.textwidget(query=self.ann_box))

    def _ann_add(self) -> None:
        t = bui.textwidget(query=self.ann_box).strip()
        if t:
            ANN['list'].append(t)
            say('added to the auto list (%d)' % len(ANN['list']),
                (0.6, 1.0, 0.7))

    # ---- RANK HOLDERS: one row per rank, an ID box next to it
    def _build_rankhold(self) -> None:
        self.main = bui.containerwidget(
            parent=self.root, position=(self.PX, self.PY),
            size=(self.PW, self.PH), background=False)
        m = self.main
        self.rh_info = mktext(m, 6, self.PH - 14, '', 0.5,
                              (0.8, 0.95, 1.0), 'left', self.PW - 10)
        self._rh_online()
        rowh = 58
        gh = max(self.PH - 30, len(RANK_DEFS) * rowh + 10)
        sc = bui.scrollwidget(parent=m, position=(0, 0),
                              size=(self.PW, self.PH - 30),
                              border_opacity=0.25)
        grid = bui.containerwidget(parent=sc, size=(self.PW - 24, gh),
                                   background=False)
        self.rh_edit: dict = {}
        self.rh_cnt: dict = {}
        for i, (key, label, level, mx, spec, _ic) in enumerate(RANK_DEFS):
            y = gh - (i + 1) * rowh
            col = _C.get((RANK_BY.get(spec) or RANKS[0])[3][0],
                         (1, 1, 1)) if spec in RANK_BY else (1, .85, .1)
            mktext(grid, 8, y + 34, crown_glyph() + ' ' + label, 0.85, col,
                   'left', 220)
            mktext(grid, 8, y + 12, 'level %d  |  %s' % (
                level, 'max %d' % mx if mx else 'unlimited'), 0.45,
                (0.75, 0.75, 0.75), 'left', 220)
            self.rh_edit[key] = bui.textwidget(
                parent=grid, position=(236, y + 20), size=(210, 30),
                text='', editable=True, description='player id / name',
                maxwidth=200, h_align='left', v_align='center',
                color=(1, 1, 1), allow_clear_button=False)
            mkbtn(grid, 452, y + 20, 70, 30, 'ADD',
                  PCall(self._rh_add, key), self.th['on'], 0.7)
            mkbtn(grid, 526, y + 20, 70, 30, 'DEL',
                  PCall(self._rh_del, key), (0.5, 0.15, 0.15), 0.7)
            self.rh_cnt[key] = mktext(grid, 604, y + 35, '', 0.5,
                                      (0.9, 0.9, 0.6), 'left', 160)
        self._rh_refresh()

    def _rh_online(self) -> None:
        try:
            names = ['%s=%s' % (short(r.get('display_string', '?'), 12),
                                r.get('client_id'))
                     for r in roster()]
            txt = 'ONLINE (name=id):  ' + ('   '.join(names) or
                                           'nobody (start a game)')
            bui.textwidget(edit=self.rh_info, text=txt)
        except Exception:
            pass

    def _rh_add(self, key: str) -> None:
        w = self.rh_edit[key]
        msg = add_holder(key, bui.textwidget(query=w))
        say(msg, (0.6, 1.0, 0.7))
        bui.textwidget(edit=w, text='')
        self._rh_refresh()
        self._rh_online()
        act = get_act()
        if act is not None:
            try:
                with act.context:
                    sync_rank_crowns(act)
            except Exception:
                pass

    def _rh_del(self, key: str) -> None:
        w = self.rh_edit[key]
        typed = bui.textwidget(query=w).strip()
        say(remove_holder(key, typed or None), (1.0, 0.8, 0.5))
        bui.textwidget(edit=w, text='')
        self._rh_refresh()

    def _rh_refresh(self) -> None:
        for key, label, level, mx, spec, _ic in RANK_DEFS:
            lst = holders().get(key, [])
            txt = '%d%s: %s' % (len(lst), '/%d' % mx if mx else '',
                                ', '.join(lst) or '-')
            try:
                bui.textwidget(edit=self.rh_cnt[key], text=txt)
            except Exception:
                pass

    # ---- COMMANDS: reference list + a box to run one
    def _build_cmds(self) -> None:
        self.main = bui.containerwidget(
            parent=self.root, position=(self.PX, self.PY),
            size=(self.PW, self.PH), background=False)
        m = self.main
        cmds = sorted(CMDS.values(), key=lambda c: (c['level'], c['name']))
        rowh = 22
        gh = max(self.PH - 50, len(cmds) * rowh + 10)
        sc = bui.scrollwidget(parent=m, position=(0, 46),
                              size=(self.PW, self.PH - 46),
                              border_opacity=0.25)
        grid = bui.containerwidget(parent=sc, size=(self.PW - 24, gh),
                                   background=False)
        for i, c in enumerate(cmds):
            y = gh - (i + 1) * rowh
            mktext(grid, 6, y, 'L%d' % c['level'], 0.5,
                   (1.0, 0.85, 0.3), 'left', 50)
            mktext(grid, 52, y, '/' + c['name'] + ' ' + c['usage'], 0.55,
                   (1, 1, 1), 'left', 330)
            mktext(grid, 390, y, c['desc'], 0.5, (0.8, 0.85, 0.9), 'left',
                   self.PW - 420)
        self.cmd_box = bui.textwidget(
            parent=m, position=(4, 8), size=(self.PW - 150, 32),
            text='', editable=True, description='type /command',
            maxwidth=self.PW - 160, h_align='left', v_align='center',
            color=(1, 1, 1), allow_clear_button=False)
        mkbtn(m, self.PW - 140, 8, 134, 32, 'RUN (as host)', self._cmd_run,
              self.th['on'], 0.7)
        mktext(m, 8, 46 + self.PH - 46 - 2, '', 0.1, (1, 1, 1), 'left', 10)

    def _cmd_run(self) -> None:
        t = bui.textwidget(query=self.cmd_box).strip()
        if t and t[0] not in '/!':
            t = '/' + t
        run_command(t, -1)
        bui.textwidget(edit=self.cmd_box, text='')

    # ---- SPAWNER: ONE big picture in the middle (tap = pick list),
    #      colour / size / count under it, SPAWN | REMOVE | RESET below.
    def _build_spawner(self, mode: str) -> None:
        pw = self.PW - (250 if mode == 'aflight' else 0)
        self.main = bui.containerwidget(
            parent=self.root, position=(self.PX, self.PY),
            size=(self.PW, self.PH), background=False)
        m = self.main
        self.sp_mode = mode
        self.sp_ents = spawn_entries(mode)
        st = sp_state(mode)
        if st['sel'] >= len(self.sp_ents):
            st['sel'] = 0
        cx = pw / 2
        img = max(120, min(230, self.PH - 232))
        top = self.PH - 6
        iy = top - img
        self.sp_img = bui.buttonwidget(
            parent=m, position=(cx - img / 2, iy), size=(img, img),
            texture=gtex('empty'), color=(1, 1, 1), autoselect=True,
            on_activate_call=self._sp_open_picker)
        mkbtn(m, cx - img / 2 - 76, iy + img / 2 - 36, 64, 72,
              sch('LEFT_ARROW', '<'), PCall(self._sp_step, -1), BLACK, 1.6)
        mkbtn(m, cx + img / 2 + 12, iy + img / 2 - 36, 64, 72,
              sch('RIGHT_ARROW', '>'), PCall(self._sp_step, 1), BLACK, 1.6)
        self.sp_name = mktext(m, cx, iy - 16, '', 1.0, (1, 0.95, 0.6),
                              'center', pw - 40)
        mktext(m, cx, iy - 38, 'tap the picture to choose', 0.5,
               (1, 1, 1, 0.55), 'center', 300)
        # colour rows (2 x 13)
        y = 130
        mktext(m, 6, y + 44, 'COLOUR', 0.7, (0.8, 0.9, 1.0), 'left', 90)
        self.sp_col_btns: list = []
        sw_ = (pw - 110) / 13.0
        opts: list = [None] + list(range(len(PALETTE)))
        for n, idx in enumerate(opts):
            r, c = divmod(n, 13)
            rgb = (0.15, 0.15, 0.15) if idx is None else PALETTE[idx][1]
            b = mkbtn(m, 100 + c * sw_, y + 30 - r * 34, sw_ - 3, 30,
                      'x' if idx is None else '', PCall(self._sp_color, idx),
                      rgb, 0.8)
            self.sp_col_btns.append((idx, b))
        mktext(m, 6, 100, 'SIZE', 0.7, (0.8, 0.9, 1.0), 'left', 90)
        self.sp_size_btns: list = []
        bwid = (pw - 110) / len(SIZE_LEVELS)
        for i, v in enumerate(SIZE_LEVELS):
            b = mkbtn(m, 100 + i * bwid, 86, bwid - 4, 30, 'x' + str(v),
                      PCall(self._sp_size, v), BLACK, 0.8)
            self.sp_size_btns.append((v, b))
        mktext(m, 6, 66, 'COUNT', 0.7, (0.8, 0.9, 1.0), 'left', 90)
        self.sp_cnt_btns: list = []
        bwid = (pw - 110) / len(COUNT_LEVELS)
        for i, v in enumerate(COUNT_LEVELS):
            b = mkbtn(m, 100 + i * bwid, 52, bwid - 4, 30, str(v),
                      PCall(self._sp_count, v), BLACK, 0.8)
            self.sp_cnt_btns.append((v, b))
        w3 = (pw - 16) / 3.0
        first = 'WEAR' if mode == 'skins' else 'SPAWN'
        mkbtn(m, 0, 2, w3 - 4, 44, first, self._sp_go,
              (0.15, 0.5, 0.2), 1.1)
        mkbtn(m, w3, 2, w3 - 4, 44, 'REMOVE', self._sp_remove,
              (0.6, 0.18, 0.18), 1.1)
        mkbtn(m, 2 * w3, 2, w3 - 4, 44, 'RESET', self._sp_reset,
              (0.25, 0.25, 0.5), 1.1)
        if mode == 'aflight':
            self._fl_pad(m, pw + 8)
        self._sp_paint()

    def _fl_pad(self, m: Any, x: float) -> None:
        H = self.PH
        u = (H - 40) / 8.0
        h = u - 8
        bw = 76
        bui.imagewidget(parent=m, position=(x - 4, 2), size=(246, H - 4),
                        texture=gtex('white') or gtex('empty'),
                        color=(0, 0, 0), opacity=0.35)
        mktext(m, x + 120, H - 14, 'FLIGHT PAD', 0.8, (1, 0.95, 0.6),
               'center', 230)

        def row(i: int) -> float:
            return H - 30 - (i + 1) * u

        mkbtn(m, x, row(0), 238, h, 'UP', PCall(self._fl, 'up', 1),
              (0.15, 0.4, 0.95), 1.2)
        mkbtn(m, x, row(1), 238, h, 'DOWN', PCall(self._fl, 'up', -1),
              (0.55, 0.15, 0.15), 1.2)
        mkbtn(m, x, row(2), bw, h, 'TURN L', PCall(self._fl, 'turn', -1),
              BLACK, 0.7)
        mkbtn(m, x + bw + 5, row(2), bw, h, 'FWD',
              PCall(self._fl, 'fwd', 1), (0.15, 0.5, 0.2), 0.9)
        mkbtn(m, x + 2 * (bw + 5), row(2), bw, h, 'TURN R',
              PCall(self._fl, 'turn', 1), BLACK, 0.7)
        mkbtn(m, x, row(3), bw, h, 'LEFT', PCall(self._fl, 'side', -1),
              BLACK, 0.8)
        mkbtn(m, x + bw + 5, row(3), bw, h, 'STOP', self._fl_halt,
              (0.7, 0.5, 0.1), 0.9)
        mkbtn(m, x + 2 * (bw + 5), row(3), bw, h, 'RIGHT',
              PCall(self._fl, 'side', 1), BLACK, 0.8)
        mkbtn(m, x + bw + 5, row(4), bw, h, 'BACK',
              PCall(self._fl, 'fwd', -1), (0.15, 0.5, 0.2), 0.9)
        mkbtn(m, x, row(5), 118, h, 'SLOWER', PCall(self._fl_spd, -2),
              BLACK, 0.8)
        mkbtn(m, x + 122, row(5), 116, h, 'FASTER', PCall(self._fl_spd, 2),
              BLACK, 0.8)
        self.fl_lab = mktext(m, x + 120, row(6) + h / 2, fl_status(), 0.55,
                             (0.8, 0.95, 1.0), 'center', 236)

    def _fl(self, axis: str, val: int) -> None:
        fl_move(axis, val)
        self._fl_lab()

    def _fl_halt(self) -> None:
        fl_stop()
        self._fl_lab()

    def _fl_spd(self, d: float) -> None:
        fl_speed(d)
        self._fl_lab()

    def _fl_lab(self) -> None:
        try:
            bui.textwidget(edit=self.fl_lab, text=fl_status())
        except Exception:
            pass

    def _sp_open_picker(self) -> None:
        SpawnPicker(self.sp_mode, self.sp_ents, self._sp_pick)

    def _sp_step(self, d: int) -> None:
        st = sp_state(self.sp_mode)
        st['sel'] = (st['sel'] + d) % max(1, len(self.sp_ents))
        self._sp_paint()

    def _sp_pick(self, i: int) -> None:
        sp_state(self.sp_mode)['sel'] = i
        self._sp_paint()

    def _sp_color(self, idx: Any) -> None:
        sp_state(self.sp_mode)['color'] = idx
        self._sp_paint()

    def _sp_size(self, v: float) -> None:
        sp_state(self.sp_mode)['size'] = v
        self._sp_paint()

    def _sp_count(self, v: int) -> None:
        sp_state(self.sp_mode)['count'] = v
        self._sp_paint()

    def _sp_go(self) -> None:
        st = sp_state(self.sp_mode)
        e = self.sp_ents[st['sel']]
        if self.sp_mode == 'aflight':
            a_fl_spawn(e, st['color'], st['size'], st['count'])
            return
        a_spawner(e, st['color'], st['size'], st['count'])

    def _sp_remove(self) -> None:
        st = sp_state(self.sp_mode)
        if self.sp_mode == 'aflight':
            a_fl_land()
            self._fl_lab()
            return
        a_remove(self.sp_ents[st['sel']])

    def _sp_reset(self) -> None:
        SP[self.sp_mode] = {'sel': 0, 'color': None, 'size': 1.0,
                            'count': 1}
        if self.sp_mode == 'aflight':
            fl_reset()
            self._fl_lab()
        self._sp_paint()
        say('reset', (0.7, 0.9, 1.0))

    def _sp_paint(self) -> None:
        st = sp_state(self.sp_mode)
        e = self.sp_ents[st['sel']] if self.sp_ents else None
        on = self.th['on']
        pair = _color_pair(st['color'])
        try:
            if e is not None:
                kw: dict = {'texture': gtex(e['tex']) or gtex('empty')}
                if e['mask']:
                    kw['tint_texture'] = gtex(e['mask'])
                    kw['tint_color'] = pair[0] if pair else (0.6, 0.85, 1.0)
                    kw['tint2_color'] = pair[1] if pair else (1.0, 0.5, 0.25)
                bui.buttonwidget(edit=self.sp_img, **kw)
                note = e['label'] + ('' if e['size_ok'] or
                                     self.sp_mode == 'skins' else
                                     '   (size: n/a)')
                bui.textwidget(edit=self.sp_name, text=note)
        except Exception:
            pass
        for idx, b in self.sp_col_btns:
            try:
                bui.buttonwidget(edit=b, label=('*' if idx == st['color']
                                                else ('x' if idx is None
                                                      else '')))
            except Exception:
                pass
        for v, b in self.sp_size_btns:
            try:
                bui.buttonwidget(edit=b, color=on if v == st['size']
                                 else BLACK)
            except Exception:
                pass
        for v, b in self.sp_cnt_btns:
            try:
                bui.buttonwidget(edit=b, color=on if v == st['count']
                                 else BLACK)
            except Exception:
                pass

    def _item_panel(self, parent: Any, x0: float, pw: float, ph: float,
                    items: list, bw: float, bh: float,
                    y0: float = 0) -> None:
        gap = 6
        bw, bh = max(bw, 188), 50
        cols = max(1, int((pw - 24) // (bw + gap)))
        rows = (len(items) + cols - 1) // cols
        sc = bui.scrollwidget(parent=parent, position=(x0, y0),
                              size=(pw, ph), border_opacity=0.25)
        gh = max(ph, rows * (bh + gap) + 10)
        grid = bui.containerwidget(parent=sc,
                                   size=(cols * (bw + gap) + 6, gh),
                                   background=False)
        for i, it in enumerate(items):
            r, c = divmod(i, cols)
            b = mkbtn(grid, 4 + c * (bw + gap),
                      gh - (r + 1) * (bh + gap) + 2, bw, bh,
                      item_label(it), PCall(self._press, it),
                      item_color(it), 0.72)
            try:
                bui.buttonwidget(edit=b, icon=gtex(icon_for(it)),
                                 iconscale=1.0)
            except Exception:
                pass
            self.btns.append((it, b))
        if not items:
            mktext(grid, 20, gh - 30, 'nothing here', 0.9)

    def _skin_panel(self, parent: Any, x0: float, pw: float, ph: float,
                    cols: int) -> None:
        """Big character icons : tap = wear it."""
        names = all_skins()
        cell = 76
        cols = max(1, min(cols, int((pw - 24) // cell)))
        rows = (len(names) + cols - 1) // cols
        sc = bui.scrollwidget(parent=parent, position=(x0, 0),
                              size=(pw, ph), border_opacity=0.25)
        gh = max(ph, rows * cell + 10)
        grid = bui.containerwidget(parent=sc, size=(cols * cell + 8, gh),
                                   background=False)
        try:
            apps = babase.app.classic.spaz_appearances
        except Exception:
            apps = {}
        for i, nm in enumerate(names):
            r, c = divmod(i, cols)
            x, y = 6 + c * cell, gh - (r + 1) * cell
            key = 'skin_' + nm
            call = PCall(self._skin_press, key, nm)
            ap = apps.get(nm) if hasattr(apps, 'get') else None
            tex = mask = None
            if ap is not None:
                tex = gtex(getattr(ap, 'icon_texture', ''))
                mask = gtex(getattr(ap, 'icon_mask_texture', ''))
            if tex is not None and mask is not None:
                bui.buttonwidget(
                    parent=grid, position=(x, y), size=(68, 68),
                    texture=tex, tint_texture=mask,
                    tint_color=(0.6, 0.85, 1.0),
                    tint2_color=(1.0, 0.5, 0.25), color=(1, 1, 1),
                    autoselect=True, on_activate_call=call)
            else:
                mkbtn(grid, x, y, 68, 68, short(nm, 9), call, None, 0.5)

    def _skin_press(self, key: str, name: str) -> None:
        ui_play()
        it = BY_KEY.get(key)
        mktext_safe(self.status, 'skin: ' + name)
        if it is not None:
            self._press(it)

    def _build_split(self, tab: str) -> None:
        """Left: big skin icons.  Right: the power options."""
        self.main = bui.containerwidget(
            parent=self.root, position=(self.PX, self.PY),
            size=(self.PW, self.PH), background=False)
        lw = 340
        self._skin_panel(self.main, 0, lw, self.PH, 4)
        self._item_panel(self.main, lw + 8, self.PW - lw - 8, self.PH,
                         items_of(tab), 140, 34)

    def _press(self, it: Item) -> None:
        mktext_safe(self.status, it.label + (' - ' + it.tip if it.tip
                                             else ''))
        run_item(it)
        if CFG.get('autoclose') and not it.confirm:
            self.close()
            return
        self.refresh_states()

    def refresh_states(self) -> None:
        for it, b in self.btns:
            try:
                bui.buttonwidget(edit=b, color=item_color(it),
                                 label=item_label(it))
            except Exception:
                pass

    def _tick(self) -> None:
        if self.closed:
            return
        try:
            if not self.root.exists():
                self.closed = True
                return
        except Exception:
            return
        self.refresh_states()
        sig = tuple(player_names())
        if sig != getattr(self, '_sig', None):
            self._sig = sig
            self._chips()

    # ---- LOOK tab
    def _build_look(self) -> None:
        th = self.th
        pw, ph = self.PW, self.PH
        self.main = bui.containerwidget(
            parent=self.root, position=(self.PX, self.PY), size=(pw, ph),
            background=False)
        m = self.main
        mktext(m, 6, ph - 20, 'COLOUR THEME OF THE BOX', 0.8,
               (1, 0.95, 0.7))
        for i, t in enumerate(THEMES):
            r, c = divmod(i, 5)
            on = i == int(CFG.get('theme', 0))
            mkbtn(m, 6 + c * 150, ph - 74 - r * 50, 144, 42,
                  ('* ' if on else '') + t[0], PCall(self._set_theme, i),
                  t[2], 0.75)
        y = ph - 210
        mktext(m, 6, y + 14, 'SIZE OF THE BOX', 0.8, (1, 0.95, 0.7))
        for i, nm in enumerate(SCALE_NAMES):
            on = i == int(CFG.get('scale', 1))
            mkbtn(m, 6 + i * 150, y - 36, 144, 42,
                  ('* ' if on else '') + nm, PCall(self._set_scale, i),
                  th['on'] if on else None, 0.75)
        y -= 100
        mktext(m, 6, y + 14, 'WHERE THE OPTIONAL FLOATING BAR SITS', 0.8,
               (1, 0.95, 0.7))
        for i, nm in enumerate(SPOTS):
            r, c = divmod(i, 4)
            on = i == int(CFG.get('spot', 0))
            mkbtn(m, 6 + c * 150, y - 36 - r * 48, 144, 42,
                  ('* ' if on else '') + nm, PCall(self._set_spot, i),
                  th['on'] if on else None, 0.7)
        y -= 140
        mktext(m, 6, y + 14, 'OPTIONS', 0.8, (1, 0.95, 0.7))
        opts = [('autoclose', 'close after option'),
                ('sound', 'click sounds'),
                ('confirm', 'confirm dangerous')]
        for i, (k, nm) in enumerate(opts):
            on = bool(CFG.get(k, True))
            mkbtn(m, 6 + i * 200, y - 36, 194, 42,
                  nm + (': ON' if on else ': off'), PCall(self._flip, k),
                  th['on'] if on else th['off'], 0.7)
        mktext(m, 6 + 3 * 200 + 6, y - 14, 'speed / fly strength', 0.55,
               (0.8, 0.9, 1.0), 'left', 160)
        for i, v in enumerate((0.5, 1.0, 1.5, 2.0, 3.0)):
            on = abs(SPEED_POWER[0] - v) < 0.01
            mkbtn(m, 6 + i * 70, y - 90, 66, 38, 'x' + str(v),
                  PCall(self._set_power, v), th['on'] if on else None,
                  0.65)

    def _set_theme(self, i: int) -> None:
        CFG['theme'] = i
        save_cfg()
        self._reopen()

    def _set_scale(self, i: int) -> None:
        CFG['scale'] = i
        save_cfg()
        self._reopen()

    def _set_spot(self, i: int) -> None:
        CFG['spot'] = i
        save_cfg()
        rebuild_bar()
        self.show_tab('look')

    def _flip(self, key: str) -> None:
        CFG[key] = not CFG.get(key, True)
        save_cfg()
        if key == 'bar':
            rebuild_bar()
        self.show_tab('look')

    def _set_power(self, v: float) -> None:
        SPEED_POWER[0] = v
        CFG['power'] = v
        save_cfg()
        self.show_tab('look')

    def _reopen(self) -> None:
        tab, cat = self.tab, self.cat
        bui.apptimer(0.05, PCall(PBox, cat, tab))
        self.close(instant=True)

    # ---- GUIDE tab
    def _build_guide(self) -> None:
        pw, ph = self.PW, self.PH
        self.main = bui.scrollwidget(
            parent=self.root, position=(self.PX, self.PY), size=(pw, ph),
            border_opacity=0.25)
        lines = GUIDE_LINES
        h = max(ph, len(lines) * 26 + 20)
        col = bui.containerwidget(parent=self.main, size=(pw - 30, h),
                                  background=False)
        y = h - 18
        for ln in lines:
            head = ln.startswith('#')
            mktext(col, 6, y, ln.lstrip('# '), 0.85 if head else 0.62,
                   (1.0, 0.95, 0.6) if head else (0.92, 0.95, 1.0),
                   'left', pw - 50)
            y -= 28 if head else 22

    # ---- INFO tab: who has which powers
    def _build_info(self) -> None:
        pw, ph = self.PW, self.PH
        self.main = bui.scrollwidget(
            parent=self.root, position=(self.PX, self.PY), size=(pw, ph),
            border_opacity=0.25)
        act = get_act()
        rows: list = []
        if act is None:
            rows.append(('no game of yours is running', None))
        else:
            for p in players_of(act):
                f = POWERS.get(id(p), {})
                on = [k for k in sorted(f.keys())
                      if k not in ('name', 'spaz', 'safe', 'fy', 'rise',
                                   'infbomb_n')]
                sp = spaz_of(p)
                hp = ''
                if sp is not None:
                    try:
                        hp = '  hp ' + str(int(sp.hitpoints))
                    except Exception:
                        pass
                    x, y, z = pos_of(sp)
                    hp += '  at %.0f, %.0f, %.0f' % (x, y, z)
                rows.append((pname(p) + ('  (me)' if is_local(p) else '') +
                             ('' if sp is not None else '  [dead]') + hp,
                             ', '.join(on) if on else 'no powers'))
            try:
                rows.append(('map: ' + str(act.map.name), None))
            except Exception:
                pass
            on_g = [k for k, v in GLOBAL.items() if v]
            rows.append(('always-on: ' + (', '.join(on_g) if on_g else
                                          'none'), None))
        h = max(ph, len(rows) * 54 + 20)
        col = bui.containerwidget(parent=self.main, size=(pw - 30, h),
                                  background=False)
        y = h - 26
        for head, sub in rows:
            mktext(col, 8, y, head, 0.8, (1.0, 0.95, 0.6), 'left', pw - 60)
            if sub:
                mktext(col, 18, y - 22, sub, 0.6, (0.85, 0.95, 1.0),
                       'left', pw - 70)
            y -= 54

    # ---- RANKS tab: custom text box on top, rank grid below
    def _build_ranks(self) -> None:
        pw, ph = self.PW, self.PH
        self.main = bui.containerwidget(
            parent=self.root, position=(self.PX, self.PY), size=(pw, ph),
            background=False)
        m = self.main
        mktext(m, 6, ph - 14, 'YOUR OWN RANK TEXT', 0.7, (1, 0.95, 0.7),
               'left', 300)
        self.rank_in = bui.textwidget(
            parent=m, position=(6, ph - 62), size=(420, 40), editable=True,
            text='', description='rank text', max_chars=16,
            h_align='left', v_align='center', color=(1, 1, 1),
            maxwidth=400, padding=4)
        mkbtn(m, 434, ph - 62, 190, 40, 'APPLY MY TEXT', self._rank_custom,
              self.th['on'], 0.7)
        mktext(m, 640, ph - 42, 'tag shows over the head of the target.  '
               'Target ME = it also comes back every round.', 0.5,
               (0.8, 0.9, 1.0), 'left', pw - 650)
        items = items_of('ranks')
        sc = bui.scrollwidget(parent=m, position=(0, 0),
                              size=(pw, ph - 76), border_opacity=0.25)
        bw, bh, gap, cols = 150, 34, 6, 5
        rows = (len(items) + cols - 1) // cols
        gh = max(ph - 76, rows * (bh + gap) + 10)
        grid = bui.containerwidget(parent=sc, size=(cols * (bw + gap) + 6,
                                                    gh), background=False)
        for i, it in enumerate(items):
            r, c = divmod(i, cols)
            b = mkbtn(grid, 4 + c * (bw + gap), gh - (r + 1) * (bh + gap),
                      bw, bh, item_label(it), PCall(self._press, it),
                      item_color(it), 0.7)
            self.btns.append((it, b))

    def _rank_custom(self) -> None:
        try:
            text = str(bui.textwidget(query=self.rank_in)).strip()
        except Exception:
            text = ''
        if not text:
            say('write the rank text first', (1, 0.8, 0.5))
            return
        set_rank('text:' + text)

    # ---- TEXT tab: messages + floating text
    def _build_say(self) -> None:
        pw, ph = self.PW, self.PH
        self.main = bui.containerwidget(
            parent=self.root, position=(self.PX, self.PY), size=(pw, ph),
            background=False)
        m = self.main
        self.say_col = TEXT_COLORS[0][1]
        mktext(m, 6, ph - 16, 'YOUR TEXT', 0.8, (1, 0.95, 0.7))
        self.say_in = bui.textwidget(
            parent=m, position=(6, ph - 72), size=(pw - 20, 44),
            editable=True, text='', description='text', max_chars=90,
            h_align='left', v_align='center', color=(1, 1, 1),
            maxwidth=pw - 30, padding=4)
        mktext(m, 6, ph - 100, 'COLOUR', 0.7, (0.8, 0.9, 1.0))
        for i, (nm, rgb) in enumerate(TEXT_COLORS):
            mkbtn(m, 6 + i * 96, ph - 150, 90, 38, nm,
                  PCall(self._say_color, rgb), tuple(c * 0.6 for c in rgb),
                  0.65)
        acts = [('ON MY SCREEN', self._say_screen, None),
                ('TO EVERYBODY', self._say_all, self.th['on']),
                ('SEND IN CHAT', self._say_chat, None),
                ('FLOAT OVER TARGET', self._say_float, self.th['on'])]
        for i, (lab, fn, col) in enumerate(acts):
            mkbtn(m, 6 + i * 200, ph - 215, 192, 50, lab, fn, col, 0.7)
        mktext(m, 6, ph - 250, 'ON MY SCREEN = only you.  TO EVERYBODY = '
               'game message everybody sees.  FLOAT = coloured text '
               'hovering over the target for 15 s.', 0.55,
               (0.8, 0.9, 1.0), 'left', pw - 20)

    def _say_text(self) -> str:
        try:
            return str(bui.textwidget(query=self.say_in)).strip()
        except Exception:
            return ''

    def _say_color(self, rgb: Sequence[float]) -> None:
        self.say_col = rgb

    def _say_screen(self) -> None:
        t = self._say_text()
        if t:
            text_screen(t, self.say_col)

    def _say_all(self) -> None:
        t = self._say_text()
        if t:
            text_broadcast(t, self.say_col)

    def _say_chat(self) -> None:
        t = self._say_text()
        if t:
            text_chat(t)

    def _say_float(self) -> None:
        t = self._say_text()
        if t:
            a_float_text(t, self.say_col)

    # ---- PLAYER CARDS tab
    def _build_cards(self) -> None:
        pw, ph = self.PW, self.PH
        self.main = bui.scrollwidget(
            parent=self.root, position=(self.PX, self.PY), size=(pw, ph),
            border_opacity=0.25)
        act = get_act()
        names = player_names()
        per = 6
        bw = (pw - 40) / per - 4
        h = max(ph, len(names) * 140 + 30)
        col = bui.containerwidget(parent=self.main, size=(pw - 30, h),
                                  background=False)
        if not names:
            mktext(col, 10, h - 30, 'no game of yours is running', 0.9,
                   (1, 0.8, 0.5), 'left', pw - 60)
            return
        y = h - 12
        for n in names:
            me = False
            if act is not None:
                for p in players_of(act):
                    if pname(p) == n:
                        me = is_local(p)
            mktext(col, 8, y - 14, n + ('   (me)' if me else ''), 0.85,
                   (1.0, 0.95, 0.6), 'left', pw - 60)
            for i, (lab, _) in enumerate(CARD_ACTIONS):
                r, c = divmod(i, per)
                mkbtn(col, 6 + c * (bw + 4), y - 54 - r * 40, bw, 36, lab,
                      PCall(card_press, n, i),
                      self.th['off'] if lab == 'KILL' else None, 0.62)
            y -= 140

    # ---- QUICK SET tab: choose what the three-dots menu shows
    def _build_quick_set(self) -> None:
        pw, ph = self.PW, self.PH
        self.main = bui.containerwidget(
            parent=self.root, position=(self.PX, self.PY), size=(pw, ph),
            background=False)
        mktext(self.main, 6, ph - 14, 'Tap items to put them in (or take '
               'them out of) the ••• menu  -  max 12', 0.7, (1, 0.95, 0.7),
               'left', pw - 20)
        sc = bui.scrollwidget(parent=self.main, position=(0, 0),
                              size=(pw, ph - 34), border_opacity=0.25)
        items = [i for i in CATALOG if i.tab not in ('skins', 'colors')]
        bw, bh, gap, cols = 150, 32, 6, 5
        rows = (len(items) + cols - 1) // cols
        gh = rows * (bh + gap) + 10
        grid = bui.containerwidget(parent=sc, size=(cols * (bw + gap) + 6,
                                                    gh), background=False)
        self.qbtns = []
        q = CFG.get('quick', [])
        for i, it in enumerate(items):
            r, c = divmod(i, cols)
            b = mkbtn(grid, 4 + c * (bw + gap), gh - (r + 1) * (bh + gap),
                      bw, bh, ('* ' if it.key in q else '') + it.label,
                      PCall(self._quick_toggle, it.key),
                      self.th['on'] if it.key in q else None, 0.58)
            self.qbtns.append((it.key, it, b))

    def _quick_toggle(self, key: str) -> None:
        q = list(CFG.get('quick', []))
        if key in q:
            q.remove(key)
        elif len(q) < 12:
            q.append(key)
        else:
            say('the menu is full (12) - remove one first', (1, 0.7, 0.4))
            return
        CFG['quick'] = q
        save_cfg()
        for k, it, b in self.qbtns:
            try:
                bui.buttonwidget(
                    edit=b, label=('* ' if k in q else '') + it.label,
                    color=self.th['on'] if k in q else self.th['btn'])
            except Exception:
                pass

    def close(self, instant: bool = False, anim: str = 'out_scale') -> None:
        global BOX
        if self.closed:
            return
        self.closed = True
        self.timer = None
        if BOX is self:
            BOX = None
        try:
            bui.containerwidget(edit=self.root,
                                transition='' if instant else anim)
            if instant:
                self.root.delete()
        except Exception:
            pass


BOX: Any = None


def mktext_safe(widget: Any, text: str) -> None:
    try:
        bui.textwidget(edit=widget, text=text)
    except Exception:
        pass


# =====================================================================
#  QUICK MENU  (the three-dots button)
# =====================================================================
class QuickMenu:
    def __init__(self) -> None:
        global QUICK
        if QUICK is not None:
            QUICK.close(instant=True)
        QUICK = self
        th = theme()
        self.th = th
        keys = [k for k in CFG.get('quick', []) if k in BY_KEY]
        cols = 3
        rows = (len(keys) + cols - 1) // cols
        bw, bh, gap = 210, 50, 8
        W = cols * (bw + gap) + gap + 8
        H = rows * (bh + gap) + 140
        self.closed = False
        self.btns: list = []
        self.chips: list = []
        sw, sh = screen_size()
        self.root = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'), size=(W, H),
            scale=min(1.0, sw * 0.96 / W, sh * 0.96 / H), color=COOL_BG,
            transition='in_scale', on_outside_click_call=self.close,
            on_cancel_call=self.close)
        mktext(self.root, 14, H - 26, 'QUICK  ⋮', 1.0, (1, 0.95, 0.6),
               'left', 200)
        x = 190
        for label, mode in (('ME', 'me'), ('ALL', 'all'),
                            ('OTHERS', 'others')):
            self.chips.append((mode, mkbtn(
                self.root, x, H - 48, 100, 38, label,
                PCall(self._pick, mode), None, 0.7)))
            x += 104
        mkbtn(self.root, W - 62, H - 48, 50, 38, 'X', self.close,
              th['off'], 0.9)
        self.status = mktext(self.root, W / 2, H - 70, '', 0.6,
                             (1, 0.95, 0.7), 'center', W - 20)
        for i, k in enumerate(keys):
            it = BY_KEY[k]
            r, c = divmod(i, cols)
            b = mkbtn(self.root, gap + c * (bw + gap),
                      H - 124 - r * (bh + gap), bw, bh, item_label(it),
                      PCall(self._press, it), item_color(it), 0.65)
            self.btns.append((it, b))
        mkbtn(self.root, 14, 10, 150, 36, 'TOOLS',
              self._open_box, th['on'], 0.8)
        mkbtn(self.root, 174, 10, 150, 36, 'REPEAT LAST',
              self._repeat, None, 0.7)
        self._paint()
        self.timer = bui.AppTimer(0.5, self._tick, repeat=True)

    def _paint(self) -> None:
        for mode, b in self.chips:
            try:
                bui.buttonwidget(edit=b, color=self.th['on']
                                 if STATE['mode'] == mode else self.th['btn'])
            except Exception:
                pass
        for it, b in self.btns:
            try:
                bui.buttonwidget(edit=b, color=item_color(it),
                                 label=item_label(it))
            except Exception:
                pass

    def _pick(self, mode: str) -> None:
        set_mode(mode)
        self._paint()

    def _press(self, it: Item) -> None:
        mktext_safe(self.status, it.tip or it.label)
        run_item(it)
        self._paint()

    def _tick(self) -> None:
        if self.closed:
            return
        try:
            if not self.root.exists():
                self.closed = True
                return
        except Exception:
            return
        self._paint()

    def _repeat(self) -> None:
        if not HISTORY:
            say('nothing to repeat yet', (1, 0.8, 0.5))
            return
        it = BY_KEY.get(HISTORY[-1])
        if it is not None:
            mktext_safe(self.status, 'again: ' + it.label)
            run_item(it)
            self._paint()

    def _open_box(self) -> None:
        self.close()
        ToolsMenu()

    def close(self, instant: bool = False) -> None:
        global QUICK
        if self.closed:
            return
        self.closed = True
        self.timer = None
        if QUICK is self:
            QUICK = None
        try:
            bui.containerwidget(edit=self.root,
                                transition='' if instant else 'out_scale')
            if instant:
                self.root.delete()
        except Exception:
            pass


QUICK: Any = None


# =====================================================================
#  THE FLOATING BAR   [ ⋮ ] [ TOOLS ]
# =====================================================================
BAR: dict = {'root': None}
BAR_W, BAR_H = 214, 52


def bar_offset() -> tuple:
    """stack_offset (from the screen centre) of the bar for the chosen spot."""
    sw, sh = screen_size()
    m = 10.0
    hx = sw / 2.0 - BAR_W / 2.0 - m
    hy = sh / 2.0 - BAR_H / 2.0 - m
    spot = SPOTS[int(CFG.get('spot', 0)) % len(SPOTS)]
    x = -hx if 'left' in spot else hx if 'right' in spot else 0.0
    y = hy if spot.startswith('top') else -hy if spot.startswith('bottom') \
        else 0.0
    if spot == 'top-left':
        y -= 70.0                         # keep clear of the game menu
    elif spot == 'top-right':
        y -= 70.0
    return x, y


def rebuild_bar() -> None:
    try:
        if BAR['root'] is not None:
            BAR['root'].delete()
    except Exception:
        pass
    BAR['root'] = None
    if not CFG.get('bar', True):
        return
    th = theme()
    try:
        root = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(BAR_W, BAR_H), background=False,
            stack_offset=bar_offset(), scale=SCALE_VALUES[
                int(CFG.get('scale', 1)) % 3])
        mkbtn(root, 0, 0, 62, BAR_H, '•••',
              lambda: QuickMenu(), th['btn'], 1.1)
        mkbtn(root, 68, 0, 146, BAR_H, 'TOOLS',
              lambda: ToolsMenu(), th['on'], 0.85)
        BAR['root'] = root
    except Exception:
        BAR['root'] = None


def bar_alive() -> bool:
    try:
        return BAR['root'] is not None and BAR['root'].exists()
    except Exception:
        return False


def bar_check() -> None:
    if CFG.get('bar', True) and not bar_alive():
        rebuild_bar()


# =====================================================================
#  GUIDE TEXT
# =====================================================================
GUIDE_LINES: list = [
    '# HOW TO USE',
    '1.  Open the PAUSE menu: [Tools] = everything, [Quick] = the 12',
    '    favourites. Every grid button opens its own page.',
    '2.  Top row = TARGET: ME, ALL, OTHERS or one player\'s name.',
    '    Every option is applied to that target.',
    '3.  Options that can be switched on/off show [ON] when active.',
    '    Tap again to switch off. SPEED / PUNCH / JUMP levels: tap the',
    '    same level again to switch off, or another level to change.',
    '# IMPORTANT',
    'It controls the game YOU run: single player, co-op, local game or',
    'a server YOU host. On other people\'s servers nothing can be moved.',
    '# PLAYERS',
    'GOD MODE: cannot die, cannot be hurt, cannot fall out of the map.',
    '3D FLY: JUMP = up, PUNCH = down, release = hover. Move to go',
    '   forward. Speed of the flight = "speed / fly strength" in LOOK.',
    'SPEED x2..x32: you run that many times faster (moves the body',
    '   in steps, so walls are not a limit - use with care).',
    'INFINITE BOMBS: 40 bombs at all times.',
    'ALL BOMB TYPES: every throw is random - normal / ice / sticky /',
    '   impact / land mine / TNT.',
    'MEGA PUNCH, gloves, auto shield, hockey slide, regeneration,',
    'HIGH JUMP, rainbow body, particle trails, bomb AURA (a bomb every',
    '1.2 s around you), bomb TRAIL (drops TNT / mines behind you),',
    'bomb FOUNTAIN (shoots bombs up).',
    '# BOMBS',
    'Pick the bomb type of the next throws, the bomb count (3..99), the',
    'blast size (x1..x8) or drop a single bomb of any type.',
    '# SKINS',
    'Every character of the game (and the ones other mods add).',
    'Applied to the target; it stays after you die and respawn.',
    '"BACK TO MY SKIN" restores the original look.',
    '# COLORS',
    '24 body colours, colour pairs (body / highlight), random colour',
    'and a rainbow cycle.',
    '# SPAWN',
    'Drop any bomb next to the target, 5x clusters, TNT piles (3x3,',
    '5x5), TNT / mine walls, fields over the map, every blast type, a',
    'power-up box of every kind or all of them in a ring.',
    '# BOTS',
    'All bot types of the game, one or in squads of five, a mixed bot',
    'party and a button to kill the bots this box created.',
    '# WORLD',
    'Light presets (day, night, sunset, neon, toxic, blood, ice, gold',
    '...), slow motion, camera mode, vignette, end the round.',
    '# CHAOS',
    'Bomb rain (every type), meteors, rain on the target, carpets,',
    'rings, fountain, air strike, TNT chain, NUKE, earthquake, tornado.',
    '# GROUP',
    'Kill / revive / respawn / heal / freeze / launch / curse /',
    'shield, gather everybody at you, scatter, swap places, spin,',
    'teleport to a player, give any power-up.',
    '# COMBOS',
    '17 ready characters: SUPERMAN, TANK, BOMBER KING, NINJA, GHOST,',
    'DISCO, ICE LORD, FIRE LORD, MINER, TNT MAN, TROLL, RUNNER, TITAN,',
    'SKY BOMBER, ZOMBIE, SANTA, SNIPER, TEAM MEDIC. One tap sets all.',
    '# FUN',
    'Always-on helpers (auto revive, auto heal, rainbow world, box rain,',
    'bomb storm), hot potato, random launches, colour / skin party,',
    'MOON mode, bomb tag and 5 SHOWS (several buttons in a row).',
    '# MAP',
    'Save 6 spots and teleport back to them, jump to the centre / sky',
    '/ edges of the map.',
    '# INFO',
    'Who has which powers, health, position, always-on helpers.',
    '# QUICK SET',
    'Choose which 12 options live in the ••• quick menu.',
    '# PLAYER CARDS',
    'One row per player with 12 buttons that act on THAT player only:',
    'GOD, FLY, SPD, INF, MIX, HEAL, FREEZE, LAUNCH, KILL, BRING (pull',
    'him to you), GO TO (teleport to him), TNT (drop one on him).',
    '# MY BUILDS',
    'Save the powers of the target in 6 slots (kept after restart) and',
    'load them later on anybody. Great after you tuned a perfect mix.',
    '# AMOUNT',
    'In SPAWN pick AMOUNT x1..x25: the DROP buttons then create that',
    'many bombs at once. ••• menu has REPEAT LAST.',
    '# RANKS',
    '20 ranks (OWNER, CO-OWNER, FOUNDER, ADMIN, MOD, DEV, KING, QUEEN,',
    'LEGEND, VIP, ELITE, PRO, HELPER, CRX SQUAD, BOSS, GOD, YOUTUBER...)',
    'or your OWN text. A floating crown + a colourful decorated title',
    'whose colours keep changing, with sparkles. Target ME: it comes',
    'back every round automatically. Give ranks to other players too.',
    '# TEXT',
    'Write a message, pick a colour, show it on your screen, to',
    'everybody, in the chat, or as coloured text floating over a player.',
    '# MACRO / LOOP',
    'RECORD, press options, SAVE into a slot, PLAY later with the same',
    'timing. LOOP repeats the option you pressed last every 2-30 s.',
    '# SOUNDS',
    '60 game sounds to play (explosions, bells, cheers...).',
    '# WHERE IS THE BUTTON',
    'Open the PAUSE menu: top-left you see [chest Tools] (top-left',
    'corner) and under it [Quick]. The box never floats over',
    'the game any more. "close after option" in LOOK hides the box after',
    'each press so you see the game.',
    '# LOOK',
    'Colour theme of the box (10), size, where the bar sits (8 spots),',
    'hide the bar, sounds, confirmation of dangerous buttons.',
    '# CREDIT',
    'PRIME BOX by ' + CREDIT + '   -   discord CRX SQUAD',
    DISCORD,
]


# =====================================================================
#  THE PLUGIN
# =====================================================================
# =====================================================================
#  PAUSE-MENU BUTTON  (top-left, 100 x 40)
# =====================================================================
PATCH: dict = {'done': False, 'btn': None}


def chest(open_: bool) -> None:
    try:
        if PATCH['btn'] is not None and PATCH['btn'].exists():
            bui.buttonwidget(edit=PATCH['btn'], icon=bui.gettexture(
                'chestOpenIcon' if open_ else 'chestIcon'))
    except Exception:
        pass


def open_tools() -> None:
    if not CATALOG:
        build_all()
    chest(True)
    ToolsMenu()
    bui.apptimer(0.6, PCall(chest, False))


def patch_pause_menu() -> bool:
    """Add [chest Tools] + [Quick] to the in-game (pause) menu."""
    if PATCH['done']:
        return True
    try:
        from bauiv1lib.ingamemenu import InGameMenuWindow as igm
    except Exception:
        return False
    og = igm._refresh_in_game

    def entry(self: Any, *a: Any, **k: Any) -> Any:
        r = og(self, *a, **k)
        try:
            w = bui.buttonwidget(
                parent=self._root_widget, position=(-80, self._height - 2),
                label='Cmd', icon=bui.gettexture('chestIcon'),
                iconscale=0.8, scale=1.0, size=(100, 40), color=BLACK,
                textcolor=(1, 1, 1), on_activate_call=open_tools)
            PATCH['btn'] = w
        except Exception:
            pass
        return r
    igm._refresh_in_game = entry
    PATCH['done'] = True
    return True


# =====================================================================
#  ULTRACMD RANKS v2: new ladder, one icon on each side of the title,
#  green MEMBER tag for everybody else, blue command replies.
# =====================================================================
#  key, label, level, max, spec, candidate icons (first one that exists)
_NEW_RANKS: list = [
    ('bd7', 'ByDafuqBoom7', 100, None, 'text:ByDafuqBoom7',
     ['CROWN', 'TROPHY1']),
    ('creator', 'CREATOR', 90, 5, 'creator', ['CROWN', 'TROPHY1']),
    ('cocreator', 'CO CREATOR', 88, None, 'cocreator',
     ['TROPHY1', 'CROWN']),
    ('prime', 'PRIME', 86, None, 'prime', ['TROPHY2', 'LOGO_FLAT']),
    ('king', 'KING', 84, None, 'king', ['CROWN', 'TROPHY2']),
    ('primeowner', 'PRIME OWNER', 82, None, 'primeowner',
     ['TROPHY3', 'CROWN']),
    ('owner', 'OWNER', 80, None, 'owner', ['TROPHY4', 'CROWN']),
    ('coowner', 'CO OWNER', 70, None, 'coowner', ['PARTY_ICON']),
    ('sysadmin', 'SYSTEM ADMIN', 65, None, 'sysadmin', ['LOGO_FLAT']),
    ('primeadmin', 'PRIME ADMIN', 62, None, 'primeadmin',
     ['TEST_ACCOUNT', 'LOGO_FLAT']),
    ('sadmin', 'SUPER ADMIN', 60, None, 'sadmin', ['TICKET']),
    ('admin', 'ADMIN', 50, None, 'admin', ['MUSIC_NOTE']),
    ('vippro', 'VIP PROFESSIONAL', 40, None, 'vippro',
     ['LOCAL_ACCOUNT', 'TICKET']),
    ('vip', 'VIP', 30, None, 'vip', ['TICKET']),
    ('primeplayer', 'PRIME PLAYER', 10, None, 'primeplayer',
     ['PARTY_ICON', 'MUSIC_NOTE']),
]
RANK_DEFS[:] = [(k, lab, lv, mx, spec, ('', '')) for
                k, lab, lv, mx, spec, _i in _NEW_RANKS]
RDEF.clear()
RDEF.update({r[0]: r for r in RANK_DEFS})
RICON: dict = {r[4]: r[5] for r in _NEW_RANKS}
RICON['member'] = ['CONTROLLER', 'GAME_CONTROLLER', 'GAMEPAD', 'GAME_PAD',
                   'GAME_CENTER_LOGO', 'LOGO_FLAT']

for _k, _lab, _dec, _cols in (
        ('cocreator', 'CO CREATOR', '*', ['gold', 'orange', 'white']),
        ('prime', 'PRIME', '*', ['cyan', 'white', 'blue']),
        ('primeowner', 'PRIME OWNER', '*', ['gold', 'pink', 'purple']),
        ('sysadmin', 'SYSTEM ADMIN', '=', ['red', 'white', 'cyan']),
        ('primeadmin', 'PRIME ADMIN', '=', ['pink', 'red', 'orange']),
        ('vippro', 'VIP PROFESSIONAL', '+', ['gold', 'green', 'white']),
        ('primeplayer', 'PRIME PLAYER', '+', ['cyan', 'lime']),
        ('member', 'MEMBER', '.', ['green', 'lime', 'green'])):
    RANKS.append((_k, _lab, _dec, _cols))
RANK_BY.update({r[0]: r for r in RANKS})
BLUE = (0.35, 0.6, 1.0)


def glyph_any(names: list) -> str:
    for n in names:
        for mod in (babase, bui):
            try:
                return str(mod.charstr(getattr(mod.SpecialChar, n)))
            except Exception:
                continue
    return '*'


def icon_of_spec(spec: str) -> str:
    return glyph_any(RICON.get(spec, ['CROWN', 'LOGO_FLAT']))


def spec_of_level(level: int) -> str:
    best = 'member'
    for r in RANK_DEFS:
        if r[2] <= level and (best == 'member' or r[2] > RDEF[
                [d[0] for d in RANK_DEFS if d[4] == best][0]][2]):
            best = r[4]
    return best


def attach_rank(p: Any, sp: Any, spec: str) -> bool:    # noqa: F811
    """[icon] RANK [icon] floating over the head, colours cycling."""
    clear_rank(p)
    label, deco, cols = rank_text(spec)
    for r in RANK_DEFS:
        if r[4] == spec:
            label = r[1]
    ic = icon_of_spec(spec)
    text = ic + ' ' + label + ' ' + ic
    n = sp.node
    yoff = 1.7 + RANK_FX['y'] - 1.0
    m = bs.newnode('math', owner=n, attrs={'input1': (0.0, yoff, 0.0),
                                           'operation': 'add'})
    n.connectattr('torso_position', m, 'input2')
    t = bs.newnode('text', owner=n, attrs={
        'text': text, 'in_world': True, 'shadow': 1.0, 'flatness': 1.0,
        'color': cols[0], 'scale': 0.016, 'h_align': 'center'})
    m.connectattr('output', t, 'position')
    if len(cols) > 1:
        keys: dict = {}
        for i, c in enumerate(cols):
            keys[i * 0.6] = tuple(c)
        keys[len(cols) * 0.6] = tuple(cols[0])
        bs.animate_array(t, 'color', 3, keys, loop=True)
    TAGS[id(p)] = [m, t]
    return True


def sync_rank_crowns(act: Any) -> None:                 # noqa: F811
    for p in players_of(act):
        try:
            key = rank_of_ids(ids_of_player(p))
        except Exception:
            key = None
        spec = RDEF[key][4] if key else 'member'
        f = flags_of(p)
        if f.get('rank_auto') != spec:
            f['rank'] = spec
            f['rank_auto'] = spec
            f['spaz'] = 0


_reply_orig = reply
REPLIES: list = [0]


def reply(ctx: dict, text: str,                         # noqa: F811
          color: Sequence[float] = (0.6, 1.0, 0.7)) -> None:
    """Every command answer: blue, with the rank icon on both sides."""
    REPLIES[0] += 1
    ic = icon_of_spec(spec_of_level(int(ctx.get('level', 0) or 0)))
    _reply_orig(ctx, ic + ' ' + str(text) + ' ' + ic, BLUE)


_run_orig = run_command


def run_command(msg: str, cid: Any) -> bool:            # noqa: F811
    before = REPLIES[0]
    ok = _run_orig(msg, cid)
    if ok and REPLIES[0] == before:
        if cid in (-1, None):
            lv = HOST_LEVEL
        else:
            lv = level_of_ids(ids_of_client(cid))
        name = msg[1:].strip().split()[0].lower() if msg[1:].strip() else ''
        reply({'cid': cid, 'level': lv}, '/' + name + '  done')
    return ok


# =====================================================================
#  ULTRACMD WINDOW: register YOUR id + browse / run every command
# =====================================================================
def my_ids() -> list:
    """Every id / name this device can be recognised by."""
    out: list = []

    def add(v: Any) -> None:
        v = str(v or '').strip()
        if v and v.lower() not in ('none', '?') and v not in out:
            out.append(v)
    try:
        plus = bui.app.plus
        for fn in ('get_v1_account_public_login_id',
                   'get_v1_account_display_string',
                   'get_v1_account_name'):
            try:
                add(getattr(plus, fn)())
            except Exception:
                pass
    except Exception:
        pass
    try:
        for r in roster():
            if r.get('client_id') in (-1, None, 0) or r.get('is_local'):
                add(r.get('account_id'))
                add(r.get('display_string'))
    except Exception:
        pass
    act = get_act()
    if act is not None:
        for p in players_of(act):
            try:
                if is_local(p):
                    dev = p.sessionplayer.inputdevice
                    for fn in ('get_v1_account_id', 'get_account_id'):
                        try:
                            add(getattr(dev, fn)())
                        except Exception:
                            pass
                    add(p.getname(full=True))
                    add(p.getname())
            except Exception:
                pass
    return out


ULTRA: dict = {'rank': 'creator', 'query': '', 'page': 0}


class UltraWin:
    W, H = 900, 660
    PER = 14

    def __init__(self) -> None:
        self.root = cool_frame(
            self.W, self.H, 'UltraCmd', None, self.close,
            fit_scale(self.W, self.H, 1.0), None, 'in_scale')
        self.rk_btns: dict = {}
        self.hold_lines: list = []
        self._left()
        self._right()
        self._hold_paint()
        self._cmd_paint()

    def close(self) -> None:
        kill(self.root, 'out_scale')

    # ---------------- left: ids ----------------
    def _left(self) -> None:
        r = self.root
        mktext(r, 30, self.H - 86, 'PB-ID  /  ACCOUNT ID  /  NAME', 0.8,
               (1, 0.95, 0.6), 'left', 380)
        self.id_box = bui.textwidget(
            parent=r, position=(30, self.H - 136), size=(390, 40), text='',
            editable=True, description='pb-xxxx account id or player name',
            maxwidth=380, h_align='left', v_align='center',
            color=(1, 1, 1), allow_clear_button=True)
        mktext(r, 30, self.H - 156, 'RANK', 0.6, (0.8, 0.9, 1), 'left', 100)
        for i, d in enumerate(RANK_DEFS):
            row, col = divmod(i, 5)
            b = mkbtn(r, 30 + col * 79, self.H - 196 - row * 38, 76, 34,
                      d[1].replace('SUPER ADMIN', 'S-ADMIN'),
                      PCall(self._rank, d[0]), BLACK, 0.5)
            self.rk_btns[d[0]] = b
        mkbtn(r, 30, self.H - 342, 126, 44, 'ADD ID', self._add,
              (0.15, 0.5, 0.2), 0.9)
        mkbtn(r, 162, self.H - 342, 126, 44, 'ADD MY IDS', self._add_mine,
              (0.15, 0.3, 0.6), 0.8)
        mkbtn(r, 294, self.H - 342, 126, 44, 'REMOVE', self._remove,
              (0.6, 0.18, 0.18), 0.9)
        self.mine = mktext(r, 30, self.H - 366, 'detected: ' + (
            ', '.join(my_ids()) or 'none (enter a map, then press again)'),
            0.5, (0.7, 1, 0.8), 'left', 390)
        mktext(r, 30, self.H - 392, 'REGISTERED  (host is always level 100)',
               0.6, (0.8, 0.9, 1), 'left', 390)
        self.hold_box = bui.containerwidget(
            parent=r, position=(30, 70), size=(390, self.H - 480),
            background=False)
        self.msg = mktext(r, 30, 40, '', 0.6, (1, 0.9, 0.6), 'left', 390)

    def _rank(self, key: str) -> None:
        ULTRA['rank'] = key
        self._hold_paint()

    def _say(self, t: str) -> None:
        mktext_safe(self.msg, t)

    def _add(self) -> None:
        ident = bui.textwidget(query=self.id_box)
        self._say(add_holder(ULTRA['rank'], ident))
        self._hold_paint()

    def _add_mine(self) -> None:
        ids = my_ids()
        if not ids:
            self._say('no id detected - type it in the box')
            return
        for i in ids:
            add_holder(ULTRA['rank'], i)
        self._say('added %d ids to %s' % (len(ids), RDEF[ULTRA['rank']][1]))
        self._hold_paint()

    def _remove(self) -> None:
        ident = bui.textwidget(query=self.id_box).strip()
        if not ident:
            self._say('type the id to remove')
            return
        for k in list(holders()):
            remove_holder(k, ident) if norm_id(ident) in holders()[k] \
                else None
        self._say('removed ' + ident)
        self._hold_paint()

    def _hold_paint(self) -> None:
        for k, b in self.rk_btns.items():
            try:
                bui.buttonwidget(edit=b, color=(0.15, 0.5, 0.2)
                                 if k == ULTRA['rank'] else BLACK)
            except Exception:
                pass
        for w in self.hold_lines:
            try:
                w.delete()
            except Exception:
                pass
        self.hold_lines = []
        rows = [(RDEF[k][1], i) for k, l in holders().items()
                if k in RDEF for i in l]
        rows.sort(key=lambda t: -[d[2] for d in RANK_DEFS
                                  if d[1] == t[0]][0])
        top = self.H - 480
        for n, (lab, ident) in enumerate(rows[:7]):
            self.hold_lines.append(mktext(
                self.hold_box, 4, top - 14 - n * 22, '%s   %s' % (lab, ident),
                0.55, (1, 1, 1), 'left', 380))
        if len(rows) > 7:
            self.hold_lines.append(mktext(
                self.hold_box, 4, top - 14 - 7 * 22,
                '+ %d more' % (len(rows) - 7), 0.5, (1, 1, 1, 0.6), 'left',
                380))
        if not rows:
            self.hold_lines.append(mktext(
                self.hold_box, 4, top - 20, 'nobody yet', 0.6,
                (1, 1, 1, 0.5), 'left', 380))

    # ---------------- right: commands ----------------
    def _right(self) -> None:
        r = self.root
        x = 450
        self.cnt = mktext(r, x, self.H - 86, '', 0.8, (1, 0.95, 0.6),
                          'left', 400)
        self.q_box = bui.textwidget(
            parent=r, position=(x, self.H - 136), size=(300, 40), text='',
            editable=True, description='search commands', maxwidth=290,
            h_align='left', v_align='center', color=(1, 1, 1),
            allow_clear_button=True)
        mkbtn(r, x + 306, self.H - 136, 130, 40, 'SEARCH', self._search,
              (0.15, 0.3, 0.6), 0.8)
        self.list_box = bui.containerwidget(
            parent=r, position=(x, 150), size=(440, self.H - 300),
            background=False)
        mkbtn(r, x, 100, 100, 40, 'PREV', PCall(self._pg, -1), BLACK, 0.8)
        mkbtn(r, x + 340, 100, 100, 40, 'NEXT', PCall(self._pg, 1), BLACK,
              0.8)
        self.pg_lab = mktext(r, x + 220, 120, '', 0.7, (1, 1, 1), 'center',
                             200)
        self.run_box = bui.textwidget(
            parent=r, position=(x, 40), size=(300, 44), text='',
            editable=True, description='/command args', maxwidth=290,
            h_align='left', v_align='center', color=(1, 1, 1),
            allow_clear_button=True)
        mkbtn(r, x + 306, 40, 130, 44, 'RUN', self._run,
              (0.15, 0.5, 0.2), 1.0)
        self.cmd_btns: list = []

    def _search(self) -> None:
        ULTRA['query'] = bui.textwidget(query=self.q_box).strip().lower()
        ULTRA['page'] = 0
        self._cmd_paint()

    def _pg(self, d: int) -> None:
        ULTRA['page'] += d
        self._cmd_paint()

    def _matches(self) -> list:
        q = ULTRA['query']
        out = [c for c in CMDS.values()
               if not q or q in c['name'] or q in c['desc'].lower()]
        out.sort(key=lambda c: (c['level'], c['name']))
        return out

    def _cmd_paint(self) -> None:
        for b in self.cmd_btns:
            try:
                b.delete()
            except Exception:
                pass
        self.cmd_btns = []
        ms = self._matches()
        pages = max(1, (len(ms) + self.PER - 1) // self.PER)
        ULTRA['page'] = int(clamp(ULTRA['page'], 0, pages - 1))
        mktext_safe(self.cnt, '%d COMMANDS' % len(CMDS))
        mktext_safe(self.pg_lab, '%d / %d  (%d found)' % (
            ULTRA['page'] + 1, pages, len(ms)))
        part = ms[ULTRA['page'] * self.PER:(ULTRA['page'] + 1) * self.PER]
        bh = (self.H - 300) / float(self.PER)
        for i, c in enumerate(part):
            lab = '/%s %s  [L%d]  %s' % (c['name'], c['usage'], c['level'],
                                         c['desc'])
            b = mkbtn(self.list_box, 0, self.H - 300 - (i + 1) * bh + 2,
                      440, bh - 3, lab[:64], PCall(self._pick, c),
                      BLACK, 0.5)
            self.cmd_btns.append(b)

    def _pick(self, c: dict) -> None:
        bui.textwidget(edit=self.run_box,
                       text='/' + c['name'] + (' ' if c['usage'] else ''))

    def _run(self) -> None:
        t = bui.textwidget(query=self.run_box).strip()
        if not t:
            return
        if t[0] not in '/!':
            t = '/' + t
        run_command(t, -1)


ToolsMenu = UltraWin               # the pause-menu button opens this window


# ba_meta export babase.Plugin
class UltraCmd(babase.Plugin):
    """ULTRACMD - by ByDafuqBoom7."""

    def __init__(self) -> None:
        super().__init__()
        try:
            patch_pause_menu()          # patch the pause menu early
        except Exception:
            pass

    def on_app_running(self) -> None:
        CFG.clear()
        CFG.update(load_cfg())
        SPEED_POWER[0] = float(CFG.get('power', 1.0) or 1.0)
        STATE['mode'] = str(CFG.get('last_target', 'me'))
        build_all()
        install_chat_hook()
        patch_pause_menu()
        self._engine = bui.AppTimer(0.05, engine_tick, repeat=True)
        self._chat = bui.AppTimer(0.25, chat_tick, repeat=True)
        self._chatf = bui.AppTimer(0.08, chat_fast, repeat=True)
        self._barcheck = bui.AppTimer(2.0, bar_check, repeat=True)
        if CFG.get('bar', False):
            bui.apptimer(1.0, rebuild_bar)

    def has_settings_ui(self) -> bool:
        return True

    def show_settings_ui(self, source_widget: Any | None) -> None:
        if not CATALOG:
            CFG.update(load_cfg())
            build_all()
        UltraWin()
