# -*- coding: utf-8 -*-
# ba_meta require api 9
# =====================================================================
#  ULTRA PRO MAX  -  v4.0   (BombSquad 1.7.x / API 9)
#  by ByDafuqBoom7   -   discord: CRX SQUAD
# =====================================================================
#  WHAT IS NEW IN ULTRA PRO MAX (v4.0)
#   * The side INFO window is GONE (it blocked every tap). Server info and
#     the players now live in the 'server' tab INSIDE the chat window.
#   * Smaller window by default; tabs in 2 columns on the left.
#   * 72 effect layers (32 new) and 17 presets.
#   * NEW TABS: server (info + players + ping), people (join / leave log,
#     remembered players + tags, chat activity graph), party (random
#     player, teams, 3-2-1 GO, chat poll, quick lines), auto (keyword
#     auto-replies, auto greeter, variables) - all with anti-spam limits.
#
#  WHAT WAS NEW IN ULTRA PRO
#   * LAYOUT: one group of buttons on TOP (close, flip, size, shape, move,
#     info, color, fx) and one group on the LEFT (all the tabs).
#   * INFO WINDOW: a tall, narrow window on the LEFT of the chat with the
#     server (name + nickname, address, first join, visits, time spent,
#     players, PING BARS green/yellow/red) and a PLAYERS tab (select,
#     add to friends, kick / ban).
#   * MESSAGE BOX: wide and tall, at the very bottom of the window. The
#     group above it (fun commands, quick messages, icon palette) can be
#     hidden with the "tray" button - nothing is deleted.
#   * COLOR: strong EMERALD theme by default (+ peridot and 18 more).
#   * BUTTON ICONS: simple symbols (white heart, folder, star...) on
#     every button. No shop / ticket / crown glyphs. Tools -> "icons:" can
#     switch to the old game glyphs or to none.
#   * FRIENDS: a request goes only to people who run this mod. If he does
#     not have it (no answer) you get a clear red ERROR.
#   * 40 EFFECT LAYERS (10 new: neon grid, helix, warp, scanline, lava
#     blobs, vortex, balloons, embers, prism, planets).
#   * NEW TABS: notes (+ stopwatch + countdown), filters (ignore list,
#     keyword alerts, away auto-reply), profiles (4 design slots, copy /
#     paste a settings code, reset).
#   * Everything from ultra plus v2: ICONS picker, REPLY (quote + answer),
#     MOVE arrows, 4 shapes (square / rectangle / circle / trapezoid),
#     my-log of sent messages, ping, DMs, friends, servers, macros...
#
#   CHAT      rainbow chat view with filter + mention highlight, text
#             styles (UPPER, mOcK, l33t, ...), fun commands (coin, dice,
#             8ball ...), quick messages, 300+ icons in 9 categories
#             with a "recent" row, capped repeat, chat-log export
#   MESSAGES  private conversations with people who ALSO run this
#             plugin (bubbles, unread badges, toasts)
#   FRIENDS   friend list: online status, last server (one tap to
#             join), favourites, notes, invite, ping. Friend requests
#             only go to people the plugin has DETECTED as plugin users
#   PLAYERS   live server list with search + sort; tap a player for a
#             menu (copy, message, friend request, server commands,
#             vote kick) - plugin users get a check mark
#   SERVERS   history of every server: join, re-join with auto retry,
#             share, copy, pin, search, sort, import / export
#   MACROS    saved messages and multi-line sequences, one tap to send
#   STATS     session statistics: top talkers, top words, counters
#   EFFECTS   20 layers + presets, themes, window size, FLIP 180
#   DESIGN    shape / skin / corners / halo / themes / looks
#   TOOLS     dozens of toggles / counters / helpers
#   ABOUT     credits - ByDafuqBoom7
#
#  HOW IT OPENS
#    * Press the in-game chat button - this window replaces the normal
#      chat window (turn that off in Tools; a "BD7+" button is then
#      added to the old window instead).
#    * Or Settings > Advanced > Plugins > "chat ultra" > settings icon.
#
#  HOW PLUGIN USERS ARE DETECTED  (friend requests / messages)
#    BombSquad has no private-message or friend backend for mods, so
#    plugin users talk through short tagged chat lines such as
#      [bd7:dm>Name] hello        [bd7:hi>*] 2.0
#    Everyone running this plugin hides those lines. On joining a
#    server the plugin announces itself once ("hi"); other plugin
#    users answer ("hp"). That is how it knows who has the plugin, and
#    messages / friend requests are ONLY sent to detected plugin users
#    (or to friends who already accepted). If you host the server the
#    plugin sends true private whispers instead. People without the
#    plugin never get a request (turn the announcement off in Tools).
#
#  UPGRADING FROM "chat plus v5"
#    Same settings / friends / messages are reused. Please DISABLE the
#    old chat plus plugin - two chat windows cannot share the chat key.
#
#  INSTALL: copy to the BombSquad "mods" folder, restart the game and
#  enable the plugin in Settings > Advanced > Plugins.
#  (Colours are local - other players cannot see your rainbow.)
# =====================================================================

from __future__ import annotations

import base64
import colorsys
import json
import math
import os
import random
import re
import time
import zlib
from collections import Counter
from typing import TYPE_CHECKING

import babase
import bascenev1 as bs
import bauiv1 as bui

if TYPE_CHECKING:
    from typing import Any, Callable, Sequence

VERSION = '4.0'
EDITION = 'ULTRA PRO MAX'
TITLE_TEXT = 'ULTRA PRO MAX'
CREDIT = 'ByDafuqBoom7'

CFG_SERVERS = 'bd7_servers'
CFG_FX = 'bd7_fx'
CFG_FRIENDS = 'bd7_friends'
CFG_DM = 'bd7_dm'
CFG_MACROS = 'bd7_macros'
CFG_RECENT = 'bd7_recent'
CFG_SENT = 'bd7_sent'
CFG_NOTES = 'bd7_notes'
CFG_PROFILES = 'bd7_profiles'
MAX_SENT = 1500

# ---- PUT YOUR DISCORD INVITE LINK HERE (or set it inside the game with
# ---- the "discord" button -> "set link"). Example: 'https://discord.gg/xxxxxx'
DISCORD_URL = 'https://discord.gg/TQg2jf2H3'
DISCORD_NAME = 'CRX SQUAD'
MAX_SERVERS = 120
MAX_FRIENDS = 200
MAX_DM_PER_PEER = 150
MAX_MACROS = 30
MAX_RECENT = 28

# safety caps (so servers do not kick you for flooding)
MAX_REPEAT = 5
MIN_REPEAT_DELAY = 1.5
MAX_TRIES = 20
MIN_TRY_DELAY = 3.0
DM_CHUNK_DELAY = 1.3
MAX_DM_CHUNKS = 4
MACRO_GAP = 1.6
MAX_MACRO_PARTS = 4
MOVE_STEPS = [10, 25, 40, 80, 160]
SCAN_COOLDOWN = 25.0
PRESENCE_REPLY_COOLDOWN = 120.0

WIN_W = 940
WIN_H = 620
WIN_SCALES = [0.54, 0.66, 0.78, 0.90]    # M = the original window size
WIN_NAMES = ['S', 'M', 'L', 'XL']
BTN_TEXT_BOOST = 1.3                        # bigger button text
BTN_GROW_W, BTN_GROW_H = 4, 6               # buttons are bigger than their slot
SHAPE_NAMES = ['square', 'rectangle', 'circle', 'trapezoid']
SHAPE_SIZE = [(780, 780), (960, 620), (1060, 1060), (1120, 620)]
TRAP_WING = 80                         # slant of the trapezoid, per side
SHAPE_SCALE = [0.86, 1.0, 0.66, 0.9]       # keeps every shape on screen
CORNER_RADII = [0, 12, 24, 36]
SKIN_NAMES = ['flat', 'glass', 'glow']
LEVEL_MULT = [0.5, 1.0, 1.6]
LEVEL_NAMES = ['light', 'normal', 'heavy']

EFFECT_KEYS = ['bubbles', 'sparkles', 'bars', 'border', 'wash', 'aurora',
               'comets', 'confetti', 'matrix', 'rings', 'equalizer',
               'hearts', 'fireworks', 'waves', 'title', 'tabs', 'orbit',
               'snow', 'stars', 'shine', 'petals', 'fireflies', 'spiral',
               'core', 'flash', 'bokeh', 'rain', 'ripples', 'lasers',
               'glitch', 'grid', 'helix', 'warp', 'scan', 'blobs',
               'vortex', 'balloons', 'embers', 'prism', 'planets']
EFFECT_DEFAULT_ON = ['bubbles', 'sparkles', 'bars', 'border', 'wash',
                     'aurora', 'title', 'orbit', 'shine']

PRESETS: dict = {
    'calm': ['bubbles', 'sparkles', 'border', 'wash', 'title'],
    'party': ['bubbles', 'confetti', 'fireworks', 'comets', 'border',
              'wash', 'equalizer', 'title', 'tabs', 'hearts'],
    'matrix': ['matrix', 'border', 'rings', 'title', 'bars'],
    'ultra': list(EFFECT_KEYS),
    'neon': ['border', 'orbit', 'stars', 'shine', 'title', 'wash', 'rings'],
    'snow': ['snow', 'stars', 'border', 'orbit', 'title', 'sparkles'],
    'cosmos': ['stars', 'warp', 'planets', 'vortex', 'core', 'border',
               'title', 'orbit'],
    'fire': ['embers', 'blobs', 'flash', 'border', 'title', 'wash', 'comets'],
    'dream': ['petals', 'balloons', 'bokeh', 'prism', 'fireflies', 'border',
              'title', 'helix'],
    'none': [],
}

EFFECT_KEYS.extend(['coins', 'ash', 'neonrain', 'fizz', 'glitter', 'drift',
                    'jelly', 'meteors', 'streamers', 'lanterns', 'twinkle',
                    'neondots', 'diamonds', 'satellites', 'halo', 'swarm',
                    'snake', 'snake2', 'binary', 'notes', 'starfall',
                    'letters', 'mathrain', 'flowers', 'pops', 'bigpops',
                    'checker', 'tiles2', 'corners', 'ticker', 'sidebars',
                    'sweepv'])
PRESETS['ultra'] = list(EFFECT_KEYS)
PRESETS.update({
    'hacker': ['binary', 'mathrain', 'matrix', 'scan', 'border', 'title',
               'tiles2', 'ticker'],
    'gold': ['coins', 'lanterns', 'glitter', 'border', 'title', 'corners',
             'diamonds', 'shine'],
    'storm': ['neonrain', 'meteors', 'flash', 'lasers', 'border', 'title',
              'sweepv'],
    'ocean': ['fizz', 'waves', 'snake2', 'jelly', 'bubbles', 'border',
              'title', 'corners'],
    'candy': ['streamers', 'confetti', 'balloons', 'flowers', 'pops',
              'neondots', 'border', 'title', 'tabs'],
    'disco': ['checker', 'sidebars', 'satellites', 'halo', 'neondots',
              'pops', 'border', 'title', 'tabs', 'notes'],
    'night': ['twinkle', 'meteors', 'ash', 'planets', 'stars', 'corners',
              'border', 'title'],
    'music': ['notes', 'equalizer', 'sidebars', 'snake', 'swarm', 'border',
              'title'],
})

# one-tap looks: shape + theme + skin + effects preset
LOOKS: dict = {
    'neon circle': {'shape': 2, 'theme': 'neon', 'skin': 2, 'corners': 2,
                    'preset': 'neon'},
    'ice square': {'shape': 0, 'theme': 'ice', 'skin': 1, 'corners': 2,
                   'preset': 'snow'},
    'party wide': {'shape': 1, 'theme': 'candy', 'skin': 2, 'corners': 3,
                   'preset': 'party'},
    'matrix': {'shape': 1, 'theme': 'forest', 'skin': 1, 'corners': 1,
               'preset': 'matrix'},
    'gold plate': {'shape': 0, 'theme': 'gold', 'skin': 2, 'corners': 3,
                   'preset': 'calm'},
    'ultra orb': {'shape': 2, 'theme': 'cyber', 'skin': 2, 'corners': 2,
                  'preset': 'ultra'},
    'slant neon': {'shape': 3, 'theme': 'neon', 'skin': 2, 'corners': 0,
                   'preset': 'neon'},
    'slant party': {'shape': 3, 'theme': 'candy', 'skin': 2, 'corners': 0,
                    'preset': 'party'},
}

DEFAULT_FX: dict = {
    'rainbow': True, 'speed': 1, 'scale': 0.8,
    'style': 0, 'wrap': False, 'wrap_idx': 0,
    'rep_count': 3, 'rep_delay': 2.0,
    'try_count': 5, 'try_delay': 5.0,
    'theme': 'violet', 'bubble_count': 16, 'mirror': False,
    'size': 1, 'level': 1, 'wash': 1,
    'shape': 1, 'corners': 2, 'skin': 2, 'halo': True,
    'icon_style': 'symbols', 'tray': True, 'afk_on': False,
    'afk_text': 'I am away, back soon', 'keywords': '', 'ignored': '',
    'ox': 0, 'oy': 0, 'step': 40, 'info_open': False, 'auto_ping': False, 'outside_close': True, 'discord': '', 'quote': True,
    'whisper': True, 'notify': True, 'my_name': '',
    'replace_party': True, 'hide_tags': True,
    'sounds': True, 'toasts': True, 'announce': True,
    'filter_mentions': False, 'sort_servers': 0, 'sort_players': 0,
    'friends_only': False,
}
DEFAULT_FX.update({'join_alert': True, 'greeter': False,
                   'greet_text': 'welcome {name}!', 'autoresp': False})
for _k in EFFECT_KEYS:
    DEFAULT_FX['e_' + _k] = _k in EFFECT_DEFAULT_ON

WRAP_SYMBOLS = ['★', '♥', '♦', '♪', '☠', '⚡', '✿', '>>']
SPEED_NAMES = ['slow', 'normal', 'fast']
SPEED_STEP = [0.004, 0.010, 0.025]
BUBBLE_COUNTS = [8, 16, 24, 32]
SERVER_SORTS = ['recent', 'most used', 'name']
PLAYER_SORTS = ['server order', 'name', 'id']

QUICK_MESSAGES = [
    'gg', 'wp', 'hi', 'bye', 'lol', 'nice', 'thx', 'sorry', 'afk', 'brb',
    'ready?', 'ok', 'no', 'plz', 'help!', 'run!', 'mine!', 'gl hf',
    'wow', 'rip', 'lets go', 'my bad', 'good game', 'one more?', 'gj',
    'noob', 'pro', 'easy', 'close one', 'rematch?',
]
DM_QUICK = ['hi', 'hey!', 'yes', 'no', 'ok', 'thanks', 'lol', 'brb',
            'join me', 'one sec', 'gg', 'nice']

# ---------------------------------------------------------------------
#  themes (all square, strong colours)
# ---------------------------------------------------------------------
THEMES: dict = {
    'emerald': {'bg': (0.00, 0.26, 0.12), 'btn': (0.02, 0.58, 0.28),
                'on': (0.15, 0.95, 0.45), 'off': (0.78, 0.15, 0.22),
                'mine': (0.05, 0.72, 0.34), 'theirs': (0.04, 0.46, 0.46)},
    'peridot': {'bg': (0.10, 0.24, 0.02), 'btn': (0.45, 0.72, 0.05),
                'on': (0.75, 1.00, 0.20), 'off': (0.72, 0.18, 0.20),
                'mine': (0.55, 0.80, 0.08), 'theirs': (0.20, 0.50, 0.30)},
    'violet': {'bg': (0.14, 0.05, 0.26), 'btn': (0.36, 0.20, 0.58),
               'on': (0.22, 0.66, 0.38), 'off': (0.62, 0.24, 0.32),
               'mine': (0.20, 0.58, 0.40), 'theirs': (0.46, 0.26, 0.72)},
    'ocean': {'bg': (0.04, 0.13, 0.24), 'btn': (0.14, 0.36, 0.60),
              'on': (0.16, 0.66, 0.52), 'off': (0.62, 0.24, 0.32),
              'mine': (0.14, 0.52, 0.62), 'theirs': (0.24, 0.34, 0.70)},
    'sunset': {'bg': (0.26, 0.08, 0.10), 'btn': (0.62, 0.30, 0.20),
               'on': (0.30, 0.64, 0.30), 'off': (0.60, 0.20, 0.30),
               'mine': (0.62, 0.40, 0.14), 'theirs': (0.70, 0.24, 0.40)},
    'forest': {'bg': (0.05, 0.18, 0.10), 'btn': (0.20, 0.46, 0.30),
               'on': (0.30, 0.70, 0.40), 'off': (0.58, 0.28, 0.28),
               'mine': (0.22, 0.58, 0.34), 'theirs': (0.30, 0.42, 0.54)},
    'midnight': {'bg': (0.03, 0.03, 0.08), 'btn': (0.18, 0.18, 0.34),
                 'on': (0.20, 0.55, 0.40), 'off': (0.50, 0.20, 0.28),
                 'mine': (0.16, 0.44, 0.40), 'theirs': (0.30, 0.22, 0.52)},
    'candy': {'bg': (0.30, 0.10, 0.26), 'btn': (0.76, 0.34, 0.62),
              'on': (0.30, 0.72, 0.60), 'off': (0.70, 0.28, 0.38),
              'mine': (0.34, 0.64, 0.74), 'theirs': (0.78, 0.40, 0.66)},
    'neon': {'bg': (0.02, 0.02, 0.03), 'btn': (0.05, 0.35, 0.40),
             'on': (0.10, 0.80, 0.30), 'off': (0.85, 0.15, 0.35),
             'mine': (0.05, 0.60, 0.35), 'theirs': (0.55, 0.10, 0.75)},
    'ice': {'bg': (0.08, 0.16, 0.26), 'btn': (0.30, 0.52, 0.72),
            'on': (0.30, 0.76, 0.66), 'off': (0.66, 0.34, 0.40),
            'mine': (0.28, 0.62, 0.70), 'theirs': (0.40, 0.46, 0.80)},
    'aurora': {'bg': (0.03, 0.12, 0.16), 'btn': (0.12, 0.42, 0.50),
               'on': (0.20, 0.72, 0.48), 'off': (0.66, 0.26, 0.40),
               'mine': (0.14, 0.56, 0.56), 'theirs': (0.40, 0.26, 0.70)},
    'cyber': {'bg': (0.05, 0.02, 0.14), 'btn': (0.40, 0.10, 0.62),
              'on': (0.10, 0.72, 0.62), 'off': (0.80, 0.14, 0.40),
              'mine': (0.08, 0.56, 0.66), 'theirs': (0.72, 0.16, 0.62)},
    'gold': {'bg': (0.16, 0.11, 0.03), 'btn': (0.62, 0.46, 0.12),
             'on': (0.36, 0.64, 0.24), 'off': (0.62, 0.24, 0.22),
             'mine': (0.58, 0.50, 0.16), 'theirs': (0.62, 0.34, 0.20)},
    'lava': {'bg': (0.20, 0.04, 0.02), 'btn': (0.72, 0.28, 0.06),
             'on': (0.90, 0.62, 0.10), 'off': (0.50, 0.08, 0.10),
             'mine': (0.80, 0.40, 0.08), 'theirs': (0.55, 0.14, 0.10)},
    'toxic': {'bg': (0.05, 0.12, 0.02), 'btn': (0.36, 0.62, 0.08),
              'on': (0.55, 0.90, 0.10), 'off': (0.60, 0.20, 0.45),
              'mine': (0.45, 0.78, 0.12), 'theirs': (0.38, 0.30, 0.62)},
    'royal': {'bg': (0.08, 0.05, 0.22), 'btn': (0.30, 0.20, 0.70),
              'on': (0.85, 0.70, 0.20), 'off': (0.62, 0.18, 0.30),
              'mine': (0.60, 0.50, 0.15), 'theirs': (0.38, 0.28, 0.78)},
    'mint': {'bg': (0.04, 0.20, 0.18), 'btn': (0.20, 0.62, 0.55),
             'on': (0.40, 0.90, 0.65), 'off': (0.70, 0.30, 0.40),
             'mine': (0.25, 0.75, 0.60), 'theirs': (0.28, 0.50, 0.72)},
    'rose': {'bg': (0.26, 0.06, 0.14), 'btn': (0.82, 0.32, 0.50),
             'on': (0.45, 0.80, 0.55), 'off': (0.62, 0.16, 0.26),
             'mine': (0.85, 0.45, 0.58), 'theirs': (0.62, 0.28, 0.70)},
    'steel': {'bg': (0.10, 0.12, 0.15), 'btn': (0.40, 0.46, 0.54),
              'on': (0.30, 0.66, 0.60), 'off': (0.62, 0.30, 0.30),
              'mine': (0.34, 0.58, 0.62), 'theirs': (0.46, 0.46, 0.66)},
    'sand': {'bg': (0.24, 0.17, 0.08), 'btn': (0.72, 0.56, 0.32),
             'on': (0.45, 0.70, 0.38), 'off': (0.66, 0.30, 0.24),
             'mine': (0.74, 0.60, 0.30), 'theirs': (0.55, 0.40, 0.55)},
    'galaxy': {'bg': (0.05, 0.02, 0.14), 'btn': (0.45, 0.18, 0.75),
               'on': (0.20, 0.75, 0.85), 'off': (0.80, 0.20, 0.50),
               'mine': (0.25, 0.60, 0.85), 'theirs': (0.70, 0.25, 0.85)},
    'crimson': {'bg': (0.20, 0.02, 0.04), 'btn': (0.62, 0.12, 0.18),
                'on': (0.28, 0.58, 0.30), 'off': (0.34, 0.10, 0.14),
                'mine': (0.58, 0.30, 0.16), 'theirs': (0.50, 0.14, 0.34)},
}
THEME_ORDER = list(THEMES.keys())

# ---------------------------------------------------------------------
#  icons: button glyphs and the big palette
# ---------------------------------------------------------------------
ICONS: dict = {
    'chat': 'PARTY_ICON', 'dms': 'TICKET', 'friends': 'HEART',
    'players': 'HELMET', 'servers': 'DRAGON', 'macros': 'FEDORA',
    'stats': 'TROPHY1', 'effects': 'FIREBALL', 'tools': 'NINJA_STAR',
    'about': 'LOGO', 'close': 'BACK', 'flip': 'YIN_YANG',
    'send': 'RIGHT_ARROW', 'clear': 'DELETE', 'copy': 'TOP_BUTTON',
    'paste': 'BOTTOM_BUTTON', 'style': 'UP_ARROW', 'wrap': 'LOGO_FLAT',
    'repeat': 'REWIND_BUTTON', 'rainbow': 'MUSHROOM',
    'quick': 'FAST_FORWARD_BUTTON', 'join': 'PLAY_BUTTON',
    'rejoin': 'REWIND_BUTTON', 'stop': 'PAUSE_BUTTON', 'pin': 'TROPHY4',
    'del': 'SKULL', 'add': 'HEART', 'req': 'TICKET', 'accept': 'PLAY_BUTTON',
    'decline': 'SKULL', 'kick': 'SKULL', 'share': 'RIGHT_ARROW',
    'cmd': 'VIKING_HELMET', 'name': 'EYE_BALL', 'refresh': 'REWIND_BUTTON',
    'moon': 'MOON', 'spider': 'SPIDER', 'hal': 'HAL', 'whisper': 'EYE_BALL',
    'leave': 'LEFT_ARROW', 'reset': 'DELETE', 'bubble': 'MOON',
    'glow': 'FIREBALL', 'spark': 'NINJA_STAR', 'theme': 'FEDORA',
    'size': 'UP_ARROW', 'speed': 'FAST_FORWARD_BUTTON', 'notify': 'TICKET',
    'save': 'TROPHY1', 'trophy': 'TROPHY2', 'mirror': 'YIN_YANG',
    'scan': 'EYE_BALL', 'log': 'TROPHY3', 'fav': 'TROPHY0A', 'note': 'FEDORA',
    'invite': 'RIGHT_ARROW', 'ping': 'FAST_FORWARD_BUTTON', 'sort': 'UP_ARROW',
    'import': 'BOTTOM_BUTTON', 'export': 'TOP_BUTTON', 'fun': 'MUSHROOM',
    'time': 'DICE_BUTTON1', 'dice': 'DICE_BUTTON3', 'mention': 'TICKET',
    'edit': 'FEDORA', 'play': 'PLAY_BUTTON', 'bolt': 'FIREBALL',
    'star': 'TROPHY1', 'plugin': 'LOGO', 'design': 'LOGO',
    'shape': 'DPAD_CENTER_BUTTON', 'move': 'UP_ARROW',
    'discord': 'LOCAL_ACCOUNT', 'history': 'TROPHY2', 'reply': 'BACK',
    'icons': 'MUSHROOM',
}

# Picture icons from the game's own textures (a folder, a file, a cross...).
# They are drawn on the left of wide buttons; if a texture is missing the
# button just keeps its glyph icon.
ICON_TEX: dict = {
    'export': 'folder', 'import': 'folder', 'log': 'folder',
    'history': 'folder', 'copy': 'file', 'paste': 'file', 'note': 'file',
    'save': 'file', 'clear': 'crossOut', 'decline': 'crossOut',
    'rejoin': 'replayIcon', 'refresh': 'replayIcon', 'repeat': 'replayIcon',
    'reset': 'replayIcon',
}

# words in a button label -> logical icon (so EVERY button gets one)
AUTO_ICON: list = [
    ('search', 'scan'), ('scan', 'scan'), ('export', 'export'),
    ('import', 'import'), ('copy', 'copy'), ('paste', 'paste'),
    ('send', 'send'), ('delete', 'del'), ('wipe', 'del'), ('clear', 'clear'),
    ('reset', 'reset'), ('re-join', 'rejoin'), ('join', 'join'),
    ('stop', 'stop'), ('repeat', 'repeat'), ('size', 'size'),
    ('style', 'style'), ('wrap', 'wrap'), ('log', 'log'), ('save', 'save'),
    ('add', 'add'), ('edit', 'edit'), ('refresh', 'refresh'),
    ('sort', 'sort'), ('share', 'share'), ('close', 'close'),
    ('cancel', 'close'), ('flip', 'flip'), ('shape', 'shape'),
    ('move', 'move'), ('discord', 'discord'), ('notify', 'notify'),
    ('leave', 'leave'), ('theme', 'theme'), ('mirror', 'mirror'),
    ('home', 'shape'), ('center', 'shape'), ('step', 'speed'),
    ('undo', 'reset'), ('sound', 'notify'), ('toast', 'notify'),
    ('tap', 'quick'), ('yes', 'accept'), ('reply', 'reply'),
    ('icons', 'icons'), ('whisper', 'whisper'), ('announce', 'plugin'),
    ('text', 'style'), ('effect', 'glow'), ('invite', 'invite'),
    ('accept', 'accept'), ('decline', 'decline'), ('kick', 'kick'),
    ('pin', 'pin'), ('chat', 'chat'), ('hide', 'whisper'),
    ('unread', 'clear'), ('stats', 'stats'), ('friend', 'friends'),
    ('player', 'players'), ('server', 'servers'), ('macro', 'macros'),
]
FALLBACK_ICONS = ['SKULL', 'DRAGON', 'FIREBALL', 'MOON', 'MUSHROOM',
                  'NINJA_STAR', 'SPIDER', 'VIKING_HELMET', 'HELMET',
                  'EYE_BALL', 'YIN_YANG', 'FEDORA', 'HAL', 'TROPHY1']


def auto_icon_name(label: str) -> str:
    low = label.lower()
    if sum(ch.isalpha() for ch in low) < 3:
        return ''                              # arrow-only buttons etc.
    for word, name in AUTO_ICON:
        if word in low:
            return name
    return ''


def fallback_glyph(label: str) -> str:
    low = label.lower()
    if sum(ch.isalpha() for ch in low) < 3 or ICON_STYLE[0] == 'none':
        return ''
    if ICON_STYLE[0] == 'symbols':
        return FALLBACK_SYMBOLS[sum(map(ord, low)) %
                                len(FALLBACK_SYMBOLS)] + ' '
    name = FALLBACK_ICONS[sum(map(ord, low)) % len(FALLBACK_ICONS)]
    member = getattr(bui.SpecialChar, name, None)
    try:
        return bui.charstr(member) + ' ' if member is not None else ''
    except Exception:
        return ''


# game glyphs (SpecialChar members; missing ones are skipped safely)
GAME_ICON_NAMES = [
    'SKULL', 'HEART', 'CROWN', 'DRAGON', 'FIREBALL', 'MOON', 'MUSHROOM',
    'NINJA_STAR', 'SPIDER', 'VIKING_HELMET', 'HELMET', 'EYE_BALL',
    'YIN_YANG', 'FEDORA', 'HAL', 'TROPHY0A', 'TROPHY0B', 'TROPHY1',
    'TROPHY2', 'TROPHY3', 'TROPHY4', 'TICKET', 'TICKET_BACKING', 'LOGO',
    'LOGO_FLAT', 'PARTY_ICON', 'TEST_ACCOUNT', 'LOCAL_ACCOUNT',
    'UP_ARROW', 'DOWN_ARROW', 'LEFT_ARROW', 'RIGHT_ARROW', 'BACK',
    'TOP_BUTTON', 'BOTTOM_BUTTON', 'LEFT_BUTTON', 'RIGHT_BUTTON',
    'DICE_BUTTON1', 'DICE_BUTTON2', 'DICE_BUTTON3', 'DICE_BUTTON4',
    'PLAY_BUTTON', 'PAUSE_BUTTON', 'REWIND_BUTTON', 'FAST_FORWARD_BUTTON',
    'PLAY_PAUSE_BUTTON', 'DPAD_CENTER_BUTTON', 'DELETE', 'SHIFT',
    'PLAY_STATION_CROSS_BUTTON', 'PLAY_STATION_CIRCLE_BUTTON',
    'PLAY_STATION_TRIANGLE_BUTTON', 'PLAY_STATION_SQUARE_BUTTON',
    'OUYA_BUTTON_O', 'OUYA_BUTTON_U', 'OUYA_BUTTON_Y', 'OUYA_BUTTON_A',
    'OUYA_LOGO', 'GAME_CENTER_LOGO', 'GOOGLE_PLAY_GAMES_LOGO',
    'GAME_CIRCLE_LOGO', 'ALIBABA_LOGO', 'MIKIROG',
]
FLAG_NAMES = [
    'FLAG_UNITED_STATES', 'FLAG_MEXICO', 'FLAG_GERMANY', 'FLAG_BRAZIL',
    'FLAG_RUSSIA', 'FLAG_CHINA', 'FLAG_UNITED_KINGDOM', 'FLAG_CANADA',
    'FLAG_INDIA', 'FLAG_JAPAN', 'FLAG_FRANCE', 'FLAG_INDONESIA',
    'FLAG_ITALY', 'FLAG_SOUTH_KOREA', 'FLAG_NETHERLANDS',
    'FLAG_UAE', 'FLAG_QATAR', 'FLAG_EGYPT', 'FLAG_KUWAIT', 'FLAG_ALGERIA',
    'FLAG_SAUDI_ARABIA', 'FLAG_MALAYSIA', 'FLAG_CZECH_REPUBLIC',
    'FLAG_AUSTRALIA', 'FLAG_SINGAPORE', 'FLAG_IRAN', 'FLAG_POLAND',
    'FLAG_ARGENTINA', 'FLAG_PHILIPPINES', 'FLAG_CHILE', 'FLAG_SPAIN',
    'FLAG_TURKEY', 'FLAG_MOROCCO', 'FLAG_TUNISIA', 'FLAG_IRAQ',
    'FLAG_JORDAN', 'FLAG_LEBANON', 'FLAG_PALESTINE', 'FLAG_SYRIA',
]
SYMBOL_ICONS = [
    '★', '☆', '♥', '♡', '♦', '♢', '♣', '♧', '♠', '♤', '☺', '☻', '☹', '✔',
    '✖', '✘', '✓', '✗', '☠', '⚡', '☀', '☁', '☂', '☃', '☄', '☎', '☏', '☮',
    '☯', '☢', '☣', '☤', '☥', '☦', '☧', '☨', '☩', '☪', '☫', '☬', '☭', '♨',
    '♻', '⚓', '⚔', '⚑', '⚐', '⚙', '⚛', '⚜', '⚠', '⚽', '⚾', '⛄', '⛅', '⛔',
    '✂', '✈', '✉', '✌', '✍', '✎', '✏', '✐', '✒', '✿', '❀', '❁', '❂', '❃',
    '❄', '❅', '❆', '❇', '❈', '❉', '❊', '❋', '❤', '❥', '❣', '☘', '☕', '☝',
    '☞', '☜', '☟', '☚', '☛', '⌚', '⌛', '⏰', '⏳', '✨', '❓', '❗', '❕',
    '❔', '➕', '➖', '➗', '✅', '❌', '❎', '⭐', '⭕',
]
FACE_ICONS = [
    ':)', ':D', ';)', ':P', ':(', ':\'(', 'xD', 'XD', '<3', '</3', ':O',
    ':o', ':3', ':*', ':|', ':/', ':\\', '>:(', '>:)', 'B)', '8)', '=)',
    '=D', '-_-', '^_^', '^^', 'o_O', 'O_o', 'T_T', 'ToT', '>_<', '@_@',
    '*_*', '$_$', '._.', 'u_u', 'n_n', '(:', 'D:', 'DX', ':^)', ':-)',
    ':-D', ';-)', ':-P', ':-(', '(^_^)', '(-_-)', '(o_o)', '(>_<)',
    '(T_T)', '(^o^)', '(*_*)', '(;_;)', '(._.)', '(~_~)', '\\o/', '/o\\',
    '\\o', 'o/', '\\m/', '(y)', '(n)', 'orz', 'OTL', '=_=', '=.=', '-.-',
    '^.^', '>.<', 'o.O', 'O.o', ':v', ':V', ':c', ':C', ':s', ':S',
]
ARROW_ICONS = [
    '←', '→', '↑', '↓', '↔', '↕', '↖', '↗', '↘', '↙', '⇐', '⇒', '⇑', '⇓',
    '⇔', '⇕', '➔', '➘', '➙', '➚', '➛', '➜', '➝', '➞', '➟', '➠', '➡', '➢',
    '➣', '➤', '➥', '➦', '➧', '➨', '➩', '➪', '➫', '➬', '➭', '➮', '➯', '➱',
    '↩', '↪', '↰', '↱', '↲', '↳', '↴', '↵', '↶', '↷', '↺', '↻', '⟲', '⟳',
    '⇄', '⇅', '⇆', '⇇', '⇈', '⇉', '⇊', '⇋', '⇌', '⇚', '⇛', '⇜', '⇝', '»',
    '«', '›', '‹', '▸', '▹', '►', '▻', '◂', '◃', '◄', '◅',
]
SHAPE_ICONS = [
    '■', '□', '▪', '▫', '▲', '△', '▴', '▵', '▼', '▽', '▾', '▿', '◆', '◇',
    '◈', '○', '●', '◎', '◉', '◌', '◍', '◐', '◑', '◒', '◓', '◔', '◕', '◖',
    '◗', '◘', '◙', '◚', '◛', '◜', '◝', '◞', '◟', '◠', '◡', '◢', '◣', '◤',
    '◥', '◦', '◯', '◰', '◱', '◲', '◳', '◴', '◵', '◶', '◷', '▀', '▄', '█',
    '▌', '▐', '░', '▒', '▓', '▬', '▭', '▮', '▯', '▰', '▱', '⬛', '⬜', '⬤',
    '✦', '✧', '✩', '✪', '✫', '✬', '✭', '✮', '✯', '✰', '✱', '✲', '✳', '✴',
    '✵', '✶', '✷', '✸', '✹', '✺', '✻', '✼', '✽', '✾', '❖', '❘', '❙', '❚',
]
MUSIC_MATH_ICONS = [
    '♩', '♪', '♫', '♬', '♭', '♮', '♯', '∞', '≈', '≠', '≡', '≤', '≥', '±',
    '×', '÷', '√', '∑', '∏', '∫', '∂', '∆', '∇', '∈', '∉', '∩', '∪', '⊂',
    '⊃', '⊕', '⊗', '∴', '∵', 'π', 'Ω', 'α', 'β', 'γ', 'δ', 'θ', 'λ', 'μ',
    'σ', 'φ', 'ψ', '°', '²', '³', '½', '¼', '¾', '‰', '€', '£', '¥', '¢',
    '©', '®', '™', '§', '¶', '†', '‡', '•', '·', '‣', '※', '‼', '⁉',
]
ART_ICONS = [
    '¯\\_(ツ)_/¯', '(╯°□°)╯︵ ┻━┻', '┬─┬ノ( º _ ºノ)', '( ͡° ͜ʖ ͡°)',
    '(づ｡◕‿‿◕｡)づ', '☜(ﾟヮﾟ☜)', '(☞ﾟヮﾟ)☞', '♥‿♥', 'ʕ•ᴥ•ʔ', '(ง •̀_•́)ง',
    '(ノ°ο°)ノ', '٩(◕‿◕)۶', '(•̀ᴗ•́)و', '(ʘ‿ʘ)', '(⊙_⊙)', '(◕‿◕)',
    '(ಥ_ಥ)', '(ಠ_ಠ)', '(¬‿¬)', '(︶︹︺)', '(ᵔᴥᵔ)', '(●´ω｀●)', '(｡♥‿♥｡)',
    '(＾▽＾)', '(;´Д`)', '(╬ಠ益ಠ)', 'ヽ(´▽`)/', '(^o^)/', '☆彡',
    '★彡', '✿◕ ‿ ◕✿', '♪(´ε｀ )', '(~‾▿‾)~', '┌(▀Ĺ̯▀)┐', 'ლ(ಠ益ಠლ)',
    '(҂◡_◡) ᕤ', '┗(＾0＾)┓', '♡(>ᴗ•)', '(≧◡≦)', '(*^‿^*)',
]
ICON_CATEGORIES = ['recent', 'all', 'game', 'flags', 'symbols', 'faces', 'arrows',
                   'shapes', 'math', 'art']

SERVER_COMMANDS = [
    ('kick', '/kick {id}'), ('ban', '/ban {id}'), ('mute', '/mute {id}'),
    ('unmute', '/unmute {id}'), ('freeze', '/freeze {id}'),
    ('thaw', '/thaw {id}'), ('kill', '/kill {id}'), ('heal', '/heal {id}'),
    ('curse', '/curse {id}'), ('teleport', '/tp {id}'),
    ('info', '/info {id}'), ('whois', '/whois {id}'),
    ('warn', '/warn {id}'), ('spec', '/spec {id}'),
]

PROTO_RE = re.compile(
    r'^\[bd7:(dm|fr|ok|no|hi|hp|pg|pi|po|sp)>([^\]]{1,40})\]\s?(.*)$', re.S)

STOP_WORDS = {'the', 'and', 'you', 'for', 'are', 'was', 'have', 'that',
              'this', 'with', 'not', 'but', 'its', 'your', 'from', 'they',
              'what', 'just', 'like', 'all', 'can', 'get', 'out', 'who'}


# ---------------------------------------------------------------------
#  small helpers
# ---------------------------------------------------------------------
def rainbow(h: float, s: float = 0.85, v: float = 1.0) -> tuple:
    return colorsys.hsv_to_rgb(h % 1.0, s, v)


def say(text: str, color: Sequence[float] = (1.0, 1.0, 1.0)) -> None:
    try:
        bui.screenmessage(text, color=tuple(color))
    except Exception:
        pass


def short(text: str, n: int = 40) -> str:
    return text if len(text) <= n else text[:max(1, n - 1)] + '…'


# Plain symbols (white heart, star, envelope...). No shop / ticket / crown
# glyphs. 'icon_style' in the tools tab: symbols / game / none.
UNI_ICONS: dict = {
    'chat': '\u270e', 'dms': '\u2709', 'friends': '\u2661',
    'players': '\u263a', 'servers': '\u2302', 'macros': '\u2318',
    'stats': '\u25a6', 'effects': '\u2726', 'tools': '\u2699',
    'design': '\u2740', 'history': '\u25a4', 'about': '\u2630',
    'notes': '\u270f', 'filters': '\u2298', 'profiles': '\u2605',
    'close': '\u2716', 'flip': '\u21c5', 'send': '\u27a4',
    'clear': '\u2716', 'copy': '\u2750', 'paste': '\u2751',
    'style': '\u2712', 'wrap': '\u2759', 'repeat': '\u21bb',
    'rainbow': '\u2740', 'quick': '\u26a1', 'join': '\u25b6',
    'rejoin': '\u21ba', 'stop': '\u25a0', 'pin': '\u2691',
    'del': '\u2716', 'add': '\u271a', 'req': '\u2661', 'accept': '\u2714',
    'decline': '\u2716', 'kick': '\u2718', 'share': '\u27a6',
    'cmd': '\u2318', 'name': '\u263b', 'refresh': '\u21bb',
    'moon': '\u263e', 'spider': '\u2735', 'hal': '\u25c9',
    'whisper': '\u263d', 'leave': '\u25c0', 'reset': '\u21ba',
    'bubble': '\u25cb', 'glow': '\u2600', 'spark': '\u2728',
    'theme': '\u2740', 'size': '\u2195', 'speed': '\u26a1',
    'notify': '\u266a', 'save': '\u2713', 'trophy': '\u2606',
    'mirror': '\u21c6', 'scan': '\u2315', 'log': '\u25a4',
    'fav': '\u2665', 'note': '\u270e', 'invite': '\u2709',
    'ping': '\u25ce', 'sort': '\u21c5', 'import': '\u2193',
    'export': '\u2191', 'fun': '\u263a', 'time': '\u231a',
    'dice': '\u2684', 'mention': '\u0040', 'edit': '\u270f',
    'play': '\u25b6', 'bolt': '\u26a1', 'star': '\u2605',
    'plugin': '\u2699', 'shape': '\u25c7', 'move': '\u2725',
    'discord': '\u260e', 'reply': '\u21a9', 'icons': '\u263a',
    'folder': '\u25a4', 'heart': '\u2661', 'ignore': '\u2298',
    'timer': '\u231b', 'afk': '\u263e', 'key': '\u2328',
    'profile': '\u2605', 'code': '\u2318',
    'info': '\u2302', 'people': '\u263a', 'party': '\u2726',
    'auto': '\u21bb', 'bell': '\u266a', 'bot': '\u2699',
    'planet': '\u25cb', 'sound': '\u266b',
}
FALLBACK_SYMBOLS = ['\u2661', '\u2606', '\u2726', '\u25c7', '\u2740',
                    '\u2665', '\u2605', '\u2736', '\u2756', '\u273f']
ICON_STYLE = ['symbols']


def ic(name: str) -> str:
    """Icon glyph (+ space) for a logical button icon, '' if missing."""
    style = ICON_STYLE[0]
    if style == 'none':
        return ''
    if style == 'symbols':
        sym = UNI_ICONS.get(name, '')
        return sym + ' ' if sym else ''
    member = getattr(bui.SpecialChar, ICONS.get(name, ''), None)
    if member is None:
        return ''
    try:
        return bui.charstr(member) + ' '
    except Exception:
        return ''


def arrow_glyphs() -> tuple:
    """(up, down, left, right) glyphs; plain ASCII if the game lacks them."""
    out = []
    for name, alt in (('UP_ARROW', '^'), ('DOWN_ARROW', 'v'),
                      ('LEFT_ARROW', '<'), ('RIGHT_ARROW', '>')):
        member = getattr(bui.SpecialChar, name, None)
        try:
            out.append(bui.charstr(member) if member is not None else alt)
        except Exception:
            out.append(alt)
    return tuple(out)


def tex(name: str) -> Any:
    try:
        return bui.gettexture(name)
    except Exception:
        return None


def play(name: str) -> None:
    try:
        bui.getsound(name).play()
    except Exception:
        pass


def copy_text(text: str, what: str = '') -> None:
    try:
        if bui.clipboard_is_supported():
            bui.clipboard_set_text(text)
            notify('copied ' + what + ': ' + short(text), (0.6, 1.0, 0.6))
            return
    except Exception:
        pass
    notify(what + ': ' + text, (1.0, 0.9, 0.5))


def paste_text() -> str:
    try:
        if bui.clipboard_is_supported() and bui.clipboard_has_text():
            return bui.clipboard_get_text()
    except Exception:
        pass
    return ''


def ago(ts: float) -> str:
    d = max(0, int(time.time() - ts))
    if d < 60:
        return str(d) + 's ago'
    if d < 3600:
        return str(d // 60) + 'm ago'
    if d < 86400:
        return str(d // 3600) + 'h ago'
    return str(d // 86400) + 'd ago'


def hms(seconds: float) -> str:
    s = max(0, int(seconds))
    return '%d:%02d:%02d' % (s // 3600, (s % 3600) // 60, s % 60)


def norm(name: str) -> str:
    return ''.join(ch for ch in name.lower() if ch.isalnum())


def notify(text: str, color: Sequence[float] = (1.0, 1.0, 1.0)) -> None:
    """Toast inside the window when it is open, else a screen message."""
    win = _open_window
    if win is not None:
        try:
            win.toast(text, color)
            return
        except Exception:
            pass
    say(text, color)


# ---------------------------------------------------------------------
#  settings storage
# ---------------------------------------------------------------------
def get_fx() -> dict:
    fx = dict(DEFAULT_FX)
    try:
        stored = babase.app.config.get(CFG_FX, {})
        if isinstance(stored, dict):
            fx.update(stored)
    except Exception:
        pass
    if int(fx.get('ui_ver', 0)) < 6:          # v3.0: emerald + normal size
        fx['theme'] = 'emerald'
        fx['shape'] = 1
    if int(fx.get('ui_ver', 0)) < 7:          # MAX: smaller window
        fx['ui_ver'] = 7
        fx['size'] = 1
        fx['info_open'] = False
    return fx


def save_fx(fx: dict) -> None:
    try:
        cfg = babase.app.config
        cfg[CFG_FX] = dict(fx)
        cfg.commit()
    except Exception:
        pass


def cfg_list(key: str) -> list:
    try:
        lst = babase.app.config.get(key, [])
        return [x for x in lst] if isinstance(lst, list) else []
    except Exception:
        return []


def cfg_save(key: str, value: Any) -> None:
    try:
        cfg = babase.app.config
        cfg[key] = value
        cfg.commit()
    except Exception:
        pass


# ---------------------------------------------------------------------
#  text styles and fun commands
# ---------------------------------------------------------------------
TEXT_STYLES = ['normal', 'UPPER', 'lower', 'Title', 'spaced', 'dotted',
               'reverse', 'mOcK', 'l33t', 'clap', 'stutter']
LEET = {'a': '4', 'e': '3', 'i': '1', 'o': '0', 's': '5', 't': '7',
        'A': '4', 'E': '3', 'I': '1', 'O': '0', 'S': '5', 'T': '7'}


def style_text(text: str, idx: int) -> str:
    style = TEXT_STYLES[idx % len(TEXT_STYLES)]
    if style == 'UPPER':
        return text.upper()
    if style == 'lower':
        return text.lower()
    if style == 'Title':
        return text.title()
    if style == 'spaced':
        return ' '.join(list(text.replace(' ', '  ')))
    if style == 'dotted':
        return '.'.join(list(text.replace(' ', '_')))
    if style == 'reverse':
        return text[::-1]
    if style == 'mOcK':
        out, up = [], False
        for ch in text:
            if ch.isalpha():
                out.append(ch.upper() if up else ch.lower())
                up = not up
            else:
                out.append(ch)
        return ''.join(out)
    if style == 'l33t':
        return ''.join(LEET.get(ch, ch) for ch in text)
    if style == 'clap':
        return ' *clap* '.join(text.split())
    if style == 'stutter':
        first = text.split(' ', 1)
        if first and first[0]:
            w = first[0]
            return w[0] + '-' + w[0] + '-' + text
    return text


def apply_text_fx(text: str, fx: dict) -> str:
    text = style_text(text, int(fx.get('style', 0)))
    if fx.get('wrap'):
        sym = WRAP_SYMBOLS[int(fx.get('wrap_idx', 0)) % len(WRAP_SYMBOLS)]
        text = sym + ' ' + text + ' ' + sym
    return text


def _me() -> str:
    names = my_names()
    return names[0] if names else 'me'


def _server_name() -> str:
    info = host_info()
    return info['name'] if info else 'this server'


EIGHT_BALL = ['yes', 'no', 'maybe', 'definitely', 'never', 'ask again',
              'looks good', 'not sure', 'obviously', 'no way', 'for sure',
              'doubtful']


def fun_coin() -> str:
    return 'coin flip: ' + random.choice(['heads', 'tails'])


def fun_d6() -> str:
    return 'rolled a d6: ' + str(random.randint(1, 6))


def fun_d20() -> str:
    return 'rolled a d20: ' + str(random.randint(1, 20))


def fun_8ball() -> str:
    return '8ball says: ' + random.choice(EIGHT_BALL)


def fun_num() -> str:
    return 'random number (1-100): ' + str(random.randint(1, 100))


def fun_rps() -> str:
    return 'rock paper scissors: ' + random.choice(
        ['rock', 'paper', 'scissors'])


def fun_rate() -> str:
    return 'I rate this ' + str(random.randint(5, 10)) + '/10'


def fun_time() -> str:
    return 'time: ' + time.strftime('%H:%M')


def fun_players() -> str:
    return 'players here: ' + str(len(get_roster()))


def fun_server() -> str:
    return 'server: ' + _server_name()


def fun_me() -> str:
    return _me()


def fun_gg() -> str:
    return random.choice(['gg all', 'gg wp', 'good game everyone',
                          'well played!'])


def fun_shrug() -> str:
    return '¯\\_(ツ)_/¯'


def fun_flip() -> str:
    return '(╯°□°)╯︵ ┻━┻'


def fun_lenny() -> str:
    return '( ͡° ͜ʖ ͡°)'


FUN_ITEMS = [
    ('coin', 'fun', fun_coin), ('d6', 'dice', fun_d6),
    ('d20', 'dice', fun_d20), ('8ball', 'fun', fun_8ball),
    ('1-100', 'dice', fun_num), ('rps', 'fun', fun_rps),
    ('rate', 'star', fun_rate), ('time', 'time', fun_time),
    ('players', 'players', fun_players), ('server', 'servers', fun_server),
    ('my name', 'name', fun_me), ('gg all', 'quick', fun_gg),
    ('shrug', 'fun', fun_shrug), ('table', 'fun', fun_flip),
    ('lenny', 'fun', fun_lenny),
]


# ---------------------------------------------------------------------
#  recent icons
# ---------------------------------------------------------------------
def load_sent() -> list:
    out = []
    for e in cfg_list(CFG_SENT):
        if isinstance(e, dict) and e.get('m'):
            out.append(e)
    return out


def log_sent(text: str) -> None:
    """Remember a message I sent (kept across restarts)."""
    text = str(text).strip()
    if not text or text.startswith('[bd7:'):
        return
    now = time.time()
    lst = load_sent()
    if lst and lst[-1].get('m') == text and now - float(
            lst[-1].get('t', 0)) < 60:
        lst[-1]['n'] = int(lst[-1].get('n', 1)) + 1
        lst[-1]['t'] = now
    else:
        info = host_info()
        lst.append({'t': now, 'm': text[:100], 'n': 1,
                    's': (info['name'] if info else '')[:30]})
    cfg_save(CFG_SENT, lst[-MAX_SENT:])


_CHAT_PATCHED = False


def _patch_chatmessage() -> None:
    """Every PUBLIC message I send goes into the log (not whispers/tags)."""
    global _CHAT_PATCHED
    if _CHAT_PATCHED:
        return
    original = getattr(bs, 'chatmessage', None)
    if original is None or getattr(original, '_bd7_logged', False):
        _CHAT_PATCHED = True
        return

    def logged(*args: Any, **kwargs: Any) -> Any:
        result = original(*args, **kwargs)
        try:
            msg = args[0] if args else kwargs.get('message')
            clients = kwargs.get('clients', args[1] if len(args) > 1
                                 else None)
            if isinstance(msg, str) and not clients:
                log_sent(msg)
        except Exception:
            pass
        return result

    logged._bd7_logged = True            # type: ignore[attr-defined]
    try:
        bs.chatmessage = logged
        _CHAT_PATCHED = True
    except Exception:
        pass


def push_recent(icon: str) -> None:
    lst = [x for x in cfg_list(CFG_RECENT) if x != icon]
    lst.insert(0, icon)
    cfg_save(CFG_RECENT, lst[:MAX_RECENT])


_SPECIAL_CACHE: dict = {}


def special_icons(flags: bool) -> list[str]:
    """EVERY glyph of bui.SpecialChar (flags separately), cached."""
    if flags in _SPECIAL_CACHE:
        return _SPECIAL_CACHE[flags]
    out: list = []
    seen: set = set()
    try:
        names = [n for n in dir(bui.SpecialChar)
                 if n.isupper() and not n.startswith('_')]
    except Exception:
        names = []
    for name in sorted(names):
        if name.startswith('FLAG_') != flags:
            continue
        member = getattr(bui.SpecialChar, name, None)
        if member is None:
            continue
        try:
            ch = bui.charstr(member)
        except Exception:
            continue
        if ch and ch not in seen:
            seen.add(ch)
            out.append(ch)
    _SPECIAL_CACHE[flags] = out
    return out


def build_palette(cat: str) -> list[str]:
    if cat == 'recent':
        return [str(x) for x in cfg_list(CFG_RECENT)]
    if cat == 'all':
        out: list = []
        for c in ('game', 'flags', 'symbols', 'faces', 'arrows', 'shapes',
                  'math'):
            out += build_palette(c)
        return out
    if cat in ('game', 'flags'):
        full = special_icons(cat == 'flags')
        if full:
            return list(full)
        out = []
        for name in (GAME_ICON_NAMES if cat == 'game' else FLAG_NAMES):
            member = getattr(bui.SpecialChar, name, None)
            if member is None:
                continue
            try:
                out.append(bui.charstr(member))
            except Exception:
                pass
        return out
    return {'symbols': SYMBOL_ICONS, 'faces': FACE_ICONS,
            'arrows': ARROW_ICONS, 'shapes': SHAPE_ICONS,
            'math': MUSIC_MATH_ICONS, 'art': ART_ICONS}.get(cat, [])


# ---------------------------------------------------------------------
#  chat log + stats (collected by the Inbox)
# ---------------------------------------------------------------------
CHATLOG: list[tuple] = []
STATS: dict = {
    'start': time.time(), 'seen': 0, 'sent': 0, 'dm_in': 0, 'dm_out': 0,
    'talkers': Counter(), 'words': Counter(), 'joined': time.time(),
    'mentions': 0,
}


def reset_stats() -> None:
    STATS.update({'start': time.time(), 'seen': 0, 'sent': 0, 'dm_in': 0,
                  'dm_out': 0, 'talkers': Counter(), 'words': Counter(),
                  'joined': time.time(), 'mentions': 0})


def export_log() -> str:
    base = ''
    try:
        base = str(getattr(babase.app.env, 'python_directory_user', '')
                   or '')
    except Exception:
        pass
    path = os.path.join(base or '.', 'bd7_chatlog.txt')
    try:
        with open(path, 'a', encoding='utf-8') as f:
            f.write('--- ' + time.strftime('%Y-%m-%d %H:%M:%S') + ' ---\n')
            for ts, m in CHATLOG[-500:]:
                f.write(time.strftime('%H:%M:%S', time.localtime(ts)) +
                        '  ' + m + '\n')
        return path
    except Exception:
        return ''


def send_chat(text: str) -> None:
    text = text.strip()
    if not text:
        return
    try:
        bs.chatmessage(text[:100])
        STATS['sent'] += 1
    except Exception:
        say('could not send message', (1.0, 0.4, 0.4))


# ---------------------------------------------------------------------
#  roster (players currently in the server)
# ---------------------------------------------------------------------
def get_roster() -> list[dict]:
    try:
        return list(bs.get_game_roster())
    except Exception:
        return []


def roster_ingame_name(entry: dict) -> str:
    players = entry.get('players') or []
    if players:
        p = players[0]
        return str(p.get('name_full') or p.get('name') or '?')
    return str(entry.get('display_string', '?'))


def roster_account_name(entry: dict) -> str:
    return str(entry.get('display_string', '?'))


def roster_all_names(entry: dict) -> list[str]:
    names = [roster_ingame_name(entry), roster_account_name(entry)]
    for pl in entry.get('players') or []:
        names.append(str(pl.get('name', '')))
        names.append(str(pl.get('name_full', '')))
    return [n for n in names if n]


def find_roster_entry(sender: str) -> dict | None:
    key = norm(sender)
    if not key:
        return None
    for entry in get_roster():
        for n in roster_all_names(entry):
            nk = norm(n)
            if nk and (nk == key or nk in key or key in nk):
                return entry
    return None


# ---------------------------------------------------------------------
#  server history + re-join
# ---------------------------------------------------------------------
def load_servers() -> list[dict]:
    return [dict(x) for x in cfg_list(CFG_SERVERS) if isinstance(x, dict)]


def save_servers(servers: list[dict]) -> None:
    servers = sorted(servers, key=lambda s: (not s.get('pin', False),
                                             -float(s.get('last', 0))))
    cfg_save(CFG_SERVERS, servers[:MAX_SERVERS])


def host_info() -> dict | None:
    for fn in ('get_connection_to_host_info_2',
               'get_connection_to_host_info'):
        func = getattr(bs, fn, None)
        if func is None:
            continue
        try:
            info = func()
        except Exception:
            continue
        if not info:
            continue
        if isinstance(info, dict):
            return {'name': str(info.get('name', '')),
                    'address': str(info.get('address', '') or ''),
                    'port': info.get('port')}
        return {'name': str(getattr(info, 'name', '') or ''),
                'address': str(getattr(info, 'address', '') or ''),
                'port': getattr(info, 'port', None)}
    return None


def record_server(info: dict) -> None:
    name = info.get('name') or '?'
    addr = info.get('address') or ''
    servers = load_servers()
    for s in servers:
        same = ((addr and s.get('address') == addr
                 and s.get('port') == info.get('port'))
                or (not addr and s.get('name') == name))
        if same:
            s['name'] = name
            s['count'] = int(s.get('count', 1)) + 1
            s['last'] = time.time()
            if addr:
                s['address'] = addr
                s['port'] = info.get('port')
            save_servers(servers)
            return
    servers.append({'name': name, 'address': addr,
                    'port': info.get('port'), 'count': 1,
                    'first': time.time(), 'last': time.time(),
                    'pin': False, 'secs': 0, 'alias': '', 'note': ''})
    save_servers(servers)


def find_server(info: dict | None) -> dict | None:
    """The saved record of the server I am connected to (or None)."""
    if not info:
        return None
    addr = info.get('address') or ''
    for sv in load_servers():
        if addr and sv.get('address') == addr and \
                sv.get('port') == info.get('port'):
            return sv
        if not addr and sv.get('name') == info.get('name'):
            return sv
    return None


def update_server(info: dict | None, **fields: Any) -> None:
    if not info:
        return
    addr = info.get('address') or ''
    servers = load_servers()
    for sv in servers:
        same = ((addr and sv.get('address') == addr and
                 sv.get('port') == info.get('port')) or
                (not addr and sv.get('name') == info.get('name')))
        if same:
            sv.update(fields)
            save_servers(servers)
            return


def fmt_secs(sec: float) -> str:
    sec = int(max(0, sec))
    h, rem = divmod(sec, 3600)
    m, sc = divmod(rem, 60)
    if h:
        return str(h) + 'h ' + str(m).zfill(2) + 'm'
    return str(m) + 'm ' + str(sc).zfill(2) + 's'


def fmt_date(ts: float) -> str:
    if not ts:
        return 'unknown (before v2.6)'
    return time.strftime('%Y-%m-%d %H:%M', time.localtime(ts)) + \
        '  (' + ago(ts) + ')'


# ---- server ping: the time my own chat line needs to come back
SRV_PING: list = []                    # (when, ms) of the current server
ECHO_PENDING: dict[str, float] = {}
_LAST_ECHO = [0.0]
PING_FAST, PING_MID = 150, 350         # green < 150 ms < yellow < 350 ms


def ping_color(ms: float) -> tuple:
    if ms < PING_FAST:
        return (0.25, 0.9, 0.35)
    if ms < PING_MID:
        return (1.0, 0.85, 0.2)
    return (1.0, 0.3, 0.25)


def measure_server_ping(quiet: bool = False) -> bool:
    now = time.time()
    if now - _LAST_ECHO[0] < 8.0:
        if not quiet:
            notify('wait a few seconds between measurements',
                   (1.0, 0.8, 0.4))
        return False
    if host_info() is None:
        if not quiet:
            notify('join a server first', (1.0, 0.7, 0.4))
        return False
    _LAST_ECHO[0] = now
    tag = str(int(now * 1000) % 100000)
    ECHO_PENDING[tag] = now
    for key in [k for k, v in ECHO_PENDING.items() if now - v > 20]:
        ECHO_PENDING.pop(key, None)
    send_chat('[bd7:sp>*] ' + tag)
    return True


def _on_echo(text: str) -> None:
    tag = text.strip()
    started = ECHO_PENDING.pop(tag, 0.0)
    if not started:
        return
    ms = (time.time() - started) * 1000.0
    SRV_PING.append((time.time(), ms))
    del SRV_PING[:-40]


def join_server(entry: dict) -> bool:
    if not entry.get('address'):
        notify('no address saved for this server', (1.0, 0.5, 0.5))
        return False
    try:
        if host_info():
            bs.disconnect_from_host()
        if entry.get('port'):
            bs.connect_to_party(entry['address'], port=int(entry['port']))
        else:
            bs.connect_to_party(entry['address'])
        notify('joining ' + short(str(entry.get('name', '?')), 24),
               (0.7, 0.9, 1.0))
        return True
    except Exception:
        notify('could not join', (1.0, 0.4, 0.4))
        return False


def server_line(s: dict) -> str:
    text = str(s.get('name', '?')) + '|' + str(s.get('address', ''))
    return text + '|' + str(s.get('port') or '')


def import_servers(text: str) -> int:
    """Import lines 'name|address|port' (as made by copy all)."""
    servers = load_servers()
    added = 0
    for raw in re.split(r'[\n;]+', text):
        parts = [p.strip() for p in raw.split('|')]
        if len(parts) < 2 or not parts[1]:
            continue
        port = None
        if len(parts) > 2 and parts[2].isdigit():
            port = int(parts[2])
        if any(x.get('address') == parts[1] and x.get('port') == port
               for x in servers):
            continue
        servers.append({'name': parts[0] or parts[1], 'address': parts[1],
                        'port': port, 'count': 0, 'last': time.time(),
                        'pin': False})
        added += 1
    if added:
        save_servers(servers)
    return added


class ServerLogger:
    """Records every server you connect to and announces the plugin."""

    def __init__(self) -> None:
        self._last_key: tuple | None = None
        self._last_info: dict | None = None
        self._acc = 0.0
        self._timer: Any = None

    def _flush(self, info: dict | None) -> None:
        """Add the time spent on this server to its record."""
        target = info or self._last_info
        acc, self._acc = self._acc, 0.0
        if target and acc > 0:
            sv = find_server(target)
            if sv is not None:
                update_server(target, secs=int(sv.get('secs', 0) + acc))

    def start(self) -> None:
        self._timer = bui.AppTimer(2.0, self._poll, repeat=True)

    def _poll(self) -> None:
        info = host_info()
        if info is None:
            if self._last_key is not None:
                self._flush(None)
                MODUSERS.clear()
                SRV_PING.clear()
            self._last_key = None
            return
        try:
            track_roster()
        except Exception:
            pass
        key = (info.get('name'), info.get('address'), info.get('port'))
        self._acc += 2.0
        if self._acc >= 30.0 and key == self._last_key:
            self._flush(info)
        if key != self._last_key:
            if self._last_key is not None:
                self._flush(None)
            self._last_key = key
            self._last_info = dict(info)
            SRV_PING.clear()
            MODUSERS.clear()
            STATS['joined'] = time.time()
            try:
                record_server(info)
            except Exception:
                pass
            if get_fx().get('announce'):
                bui.apptimer(5.0, announce_presence)


class Rejoiner:
    """Keeps trying to join a server (capped tries, minimum delay)."""

    def __init__(self) -> None:
        self.active = False
        self._gen = 0
        self._left = 0
        self._delay = 5.0
        self._entry: dict = {}

    def start(self, entry: dict, tries: int, delay: float) -> None:
        if not entry.get('address'):
            notify('no address saved for this server', (1.0, 0.5, 0.5))
            return
        self._gen += 1
        self._entry = entry
        self._left = max(1, min(int(tries), MAX_TRIES))
        self._delay = max(MIN_TRY_DELAY, float(delay))
        self.active = True
        notify('re-join started: ' + short(str(entry.get('name', '?'))),
               (0.7, 0.9, 1.0))
        self._attempt(self._gen)

    def stop(self, quiet: bool = False) -> None:
        if self.active and not quiet:
            notify('re-join stopped', (1.0, 0.8, 0.4))
        self.active = False
        self._gen += 1

    def _connected_here(self) -> bool:
        info = host_info()
        if not info:
            return False
        return bool(info.get('address') == self._entry.get('address')
                    or info.get('name') == self._entry.get('name'))

    def _attempt(self, gen: int) -> None:
        if not self.active or gen != self._gen:
            return
        if self._connected_here():
            notify('connected!', (0.5, 1.0, 0.5))
            self.stop(quiet=True)
            return
        if self._left <= 0:
            notify('gave up joining', (1.0, 0.5, 0.5))
            self.stop(quiet=True)
            return
        self._left -= 1
        notify('joining ' + short(str(self._entry.get('name', '?')), 24) +
               ' (' + str(self._left) + ' tries left)', (0.8, 0.8, 1.0))
        join_server(self._entry)
        bui.apptimer(self._delay, lambda g=gen: self._attempt(g))


class Repeater:
    """Sends one message a few times (capped, minimum delay)."""

    def __init__(self) -> None:
        self.active = False
        self._gen = 0
        self._left = 0
        self._delay = 2.0
        self._text = ''

    def start(self, text: str, count: int, delay: float) -> None:
        text = text.strip()
        if not text:
            notify('type a message first', (1.0, 0.6, 0.4))
            return
        self._gen += 1
        self._text = text
        self._left = max(1, min(int(count), MAX_REPEAT))
        self._delay = max(MIN_REPEAT_DELAY, float(delay))
        self.active = True
        self._send(self._gen)

    def stop(self) -> None:
        self.active = False
        self._gen += 1

    def _send(self, gen: int) -> None:
        if not self.active or gen != self._gen:
            return
        send_chat(self._text)
        self._left -= 1
        if self._left <= 0:
            self.active = False
            return
        bui.apptimer(self._delay, lambda g=gen: self._send(g))


# ---------------------------------------------------------------------
#  macros (saved messages; '||' separates a multi-message sequence)
# ---------------------------------------------------------------------
def load_macros() -> list[dict]:
    return [dict(x) for x in cfg_list(CFG_MACROS) if isinstance(x, dict)]


def save_macros(items: list[dict]) -> None:
    cfg_save(CFG_MACROS, items[:MAX_MACROS])


def add_macro(text: str, name: str = '') -> bool:
    text = text.strip()
    if not text:
        return False
    items = load_macros()
    if len(items) >= MAX_MACROS:
        return False
    items.append({'name': name or short(text, 14), 'text': text})
    save_macros(items)
    return True


def run_macro(text: str, fx: dict) -> None:
    parts = [p.strip() for p in text.split('||') if p.strip()]
    parts = parts[:MAX_MACRO_PARTS]
    for i, part in enumerate(parts):
        out = apply_text_fx(part, fx)
        if i == 0:
            send_chat(out)
        else:
            bui.apptimer(MACRO_GAP * i, lambda o=out: send_chat(o))


# ---------------------------------------------------------------------
#  friends + private messages + plugin-user detection
# ---------------------------------------------------------------------
UNREAD: dict[str, int] = {}
PENDING: list[str] = []          # incoming friend requests
ONLINE: dict[str, dict] = {}     # friend key -> server info seen in
MODUSERS: dict[str, dict] = {}   # detected plugin users in this server
REPLIED: dict[str, float] = {}   # presence replies already sent
DM_VERSION = [0]                 # bumped on every change (UI refresh)
_LAST_SCAN = [0.0]
PING_PENDING: dict[str, float] = {}    # who I pinged -> when
PING_REPLIED: dict[str, float] = {}    # answers I already gave
PING_RESULTS: dict[str, int] = {}      # last measured ms per player
PING_STAR = [0.0]                      # when I pinged everybody
_LAST_ANNOUNCE = [0.0]


def my_names() -> list[str]:
    names = []
    fx = get_fx()
    if fx.get('my_name'):
        names.append(str(fx['my_name']))
    plus = getattr(babase.app, 'plus', None)
    for fn in ('get_v1_account_name', 'get_v1_account_display_string'):
        try:
            n = getattr(plus, fn)()
            if n:
                names.append(str(n))
        except Exception:
            pass
    return [n for n in names if n and not n.startswith('<')]


def is_me(name: str) -> bool:
    key = norm(name)
    if not key:
        return False
    for n in my_names():
        nk = norm(n)
        if nk and (nk == key or nk in key):
            return True
    return False


def find_modder(name: str) -> dict | None:
    """The detected plugin user that matches a name, or None."""
    key = norm(name)
    if not key:
        return None
    for k, v in MODUSERS.items():
        if k == key or (k and (k in key or key in k)):
            return v
    return None


def is_modder(name: str) -> bool:
    return find_modder(name) is not None


def load_friends() -> list[dict]:
    return [dict(x) for x in cfg_list(CFG_FRIENDS) if isinstance(x, dict)]


def save_friends(friends: list[dict]) -> None:
    friends = sorted(friends, key=lambda f: (not f.get('fav', False),
                                             str(f.get('name', '')).lower()))
    cfg_save(CFG_FRIENDS, friends[:MAX_FRIENDS])


def get_friend(name: str) -> dict | None:
    for f in load_friends():
        if norm(f.get('name', '')) == norm(name):
            return f
    return None


def add_friend(name: str) -> bool:
    name = name.strip()
    if not name or is_friend(name):
        return False
    friends = load_friends()
    friends.append({'name': name, 'added': time.time(), 'last_seen': 0,
                    'server': None, 'fav': False, 'note': ''})
    save_friends(friends)
    DM_VERSION[0] += 1
    return True


def update_friend(name: str, **fields: Any) -> None:
    friends = load_friends()
    for f in friends:
        if norm(f.get('name', '')) == norm(name):
            f.update(fields)
    save_friends(friends)
    DM_VERSION[0] += 1


def remove_friend(name: str) -> None:
    save_friends([f for f in load_friends()
                  if norm(f.get('name', '')) != norm(name)])
    DM_VERSION[0] += 1


def is_friend(name: str) -> bool:
    return get_friend(name) is not None


def load_dm() -> dict:
    try:
        d = babase.app.config.get(CFG_DM, {})
        return dict(d) if isinstance(d, dict) else {}
    except Exception:
        return {}


def save_dm(d: dict) -> None:
    cfg_save(CFG_DM, d)


def append_dm(peer: str, text: str, mine: bool) -> None:
    d = load_dm()
    lst = list(d.get(peer, []))
    lst.append({'t': text, 'me': bool(mine), 'ts': time.time()})
    d[peer] = lst[-MAX_DM_PER_PEER:]
    save_dm(d)
    if mine:
        STATS['dm_out'] += 1
    else:
        STATS['dm_in'] += 1
        UNREAD[peer] = UNREAD.get(peer, 0) + 1
    DM_VERSION[0] += 1


def clear_dm(peer: str) -> None:
    d = load_dm()
    d.pop(peer, None)
    save_dm(d)
    UNREAD.pop(peer, None)
    DM_VERSION[0] += 1


def unread_total() -> int:
    return sum(UNREAD.values()) + len(PENDING)


def can_reach(name: str) -> bool:
    """Messages / requests only go to plugin users (or old friends)."""
    return is_modder(name) or is_friend(name)


def _raw_send(body: str, peer: str) -> None:
    """Send a tagged line - private whisper if we host, else chat."""
    fx = get_fx()
    if fx.get('whisper') and host_info() is None:
        entry = find_roster_entry(peer)
        if entry is not None and entry.get('client_id') is not None:
            try:
                bs.chatmessage(body[:100], clients=[int(entry['client_id'])])
                return
            except Exception:
                pass
    send_chat(body)


def send_proto(kind: str, target: str, text: str = '') -> None:
    _raw_send('[bd7:' + kind + '>' + target + '] ' + text, target)


def send_dm(peer: str, text: str) -> bool:
    text = text.strip()
    if not text:
        return False
    if not can_reach(peer):
        notify(short(peer, 18) + ' has no chat plus (scan first)',
               (1.0, 0.6, 0.4))
        return False
    prefix_len = len('[bd7:dm>' + peer + '] ')
    room = max(10, 100 - prefix_len)
    chunks = [text[i:i + room] for i in range(0, len(text), room)]
    chunks = chunks[:MAX_DM_CHUNKS]
    append_dm(peer, text[:room * MAX_DM_CHUNKS], True)
    for i, part in enumerate(chunks):
        if i == 0:
            send_proto('dm', peer, part)
        else:
            bui.apptimer(DM_CHUNK_DELAY * i,
                         lambda p=part: send_proto('dm', peer, p))
    return True


FR_WAIT: dict[str, float] = {}         # friend requests waiting for 'has the mod?'


def error_notice(text: str) -> None:
    """A clearly visible error (red, sound, on screen + in the toast)."""
    notify('ERROR: ' + text, (1.0, 0.25, 0.25))
    say('ERROR: ' + text, (1.0, 0.3, 0.3))
    try:
        if get_fx().get('sounds'):
            play('error')
    except Exception:
        pass


def request_friend(name: str) -> bool:
    """Friend request: only people who run this mod can get one. If we do
    not know yet, ask him first; no answer = a clear error for you."""
    if is_friend(name):
        notify(short(name, 20) + ' is already your friend', (1.0, 0.9, 0.5))
        return False
    if host_info() is None and not get_roster():
        error_notice('join a server first')
        return False
    if is_modder(name):
        send_proto('fr', name, 'friend request')
        notify('friend request sent to ' + short(name, 20), (0.7, 0.9, 1.0))
        return True
    key = norm(name)
    if key in FR_WAIT and time.time() - FR_WAIT[key] < 7.0:
        notify('still checking ' + short(name, 18) + ' ...', (1.0, 0.9, 0.5))
        return False
    started = time.time()
    FR_WAIT[key] = started
    send_proto('pg', name, VERSION)
    notify('checking if ' + short(name, 18) + ' has ' + TITLE_TEXT + ' ...',
           (0.7, 0.9, 1.0))
    bui.apptimer(7.5, lambda: _friend_probe_timeout(key, name, started))
    return True


def _friend_probe_timeout(key: str, name: str, started: float) -> None:
    if FR_WAIT.get(key) == started:
        FR_WAIT.pop(key, None)
        error_notice(short(name, 18) + ' does not have the mod - friend '
                     'request NOT sent')


def _friend_probe_answered(sender: str) -> None:
    key = norm(sender)
    if FR_WAIT.pop(key, None) is not None:
        send_proto('fr', sender, 'friend request')
        notify(short(sender, 18) + ' has the mod - friend request sent',
               (0.5, 1.0, 0.6))


def accept_friend(name: str) -> None:
    add_friend(name)
    send_proto('ok', name, 'accepted')
    PENDING[:] = [p for p in PENDING if norm(p) != norm(name)]
    DM_VERSION[0] += 1
    notify('you and ' + short(name, 20) + ' are friends now',
           (0.5, 1.0, 0.5))


def decline_friend(name: str) -> None:
    send_proto('no', name, 'declined')
    PENDING[:] = [p for p in PENDING if norm(p) != norm(name)]
    DM_VERSION[0] += 1


def announce_presence() -> None:
    """One-time 'hi' so other plugin users can detect us."""
    if time.time() - _LAST_ANNOUNCE[0] < 20 or host_info() is None:
        return
    _LAST_ANNOUNCE[0] = time.time()
    send_chat('[bd7:hi>*] ' + VERSION)


def scan_for_plugin_users() -> bool:
    """Ask everyone in the server with the plugin to answer."""
    if time.time() - _LAST_SCAN[0] < SCAN_COOLDOWN:
        notify('wait a bit before scanning again', (1.0, 0.8, 0.4))
        return False
    if host_info() is None and not get_roster():
        notify('join a server first', (1.0, 0.7, 0.4))
        return False
    _LAST_SCAN[0] = time.time()
    send_chat('[bd7:pg>*] ' + VERSION)
    notify('scanning for plugin users...', (0.7, 0.9, 1.0))
    return True


def send_ping(target: str) -> bool:
    """Ping one player (needs the plugin on his side) and time the answer."""
    key = norm(target)
    now = time.time()
    if now - PING_PENDING.get(key, 0) < 2.0:
        return False
    if host_info() is None and not get_roster():
        notify('join a server first', (1.0, 0.7, 0.4))
        return False
    PING_PENDING[key] = now
    send_proto('pi', target, str(int(now * 1000) % 100000))
    notify('ping -> ' + short(target, 18) + ' ...', (0.7, 0.9, 1.0))
    bui.apptimer(7.0, lambda: _ping_timeout(key, target, now))
    return True


def send_ping_all() -> bool:
    now = time.time()
    if now - PING_STAR[0] < 10.0:
        notify('wait a bit before pinging everybody', (1.0, 0.8, 0.4))
        return False
    if host_info() is None and not get_roster():
        notify('join a server first', (1.0, 0.7, 0.4))
        return False
    PING_STAR[0] = now
    send_chat('[bd7:pi>*] ' + str(int(now * 1000) % 100000))
    notify('ping -> everybody with the plugin ...', (0.7, 0.9, 1.0))
    return True


def _ping_timeout(key: str, name: str, started: float) -> None:
    if PING_PENDING.get(key) == started:
        PING_PENDING.pop(key, None)
        notify('no pong from ' + short(name, 18) + ' (no plugin / lag?)',
               (1.0, 0.7, 0.4))


def _on_ping(sender: str, text: str) -> None:
    """Somebody pinged me: answer at once (max once per 2 seconds)."""
    key = norm(sender)
    now = time.time()
    if now - PING_REPLIED.get(key, 0) < 2.0:
        return
    PING_REPLIED[key] = now
    send_proto('po', sender, text.strip())


def _on_pong(sender: str) -> None:
    key = norm(sender)
    now = time.time()
    started = PING_PENDING.pop(key, 0.0)
    if not started and now - PING_STAR[0] < 8.0:
        started = PING_STAR[0]
    if not started:
        return
    ms = int((now - started) * 1000)
    PING_RESULTS[key] = ms
    color = (0.5, 1.0, 0.5) if ms < 400 else (
        (1.0, 0.9, 0.4) if ms < 900 else (1.0, 0.5, 0.4))
    notify('pong from ' + short(sender, 18) + ': ' + str(ms) + ' ms', color)


def _reply_presence(sender: str, force: bool = False) -> None:
    key = norm(sender)
    if not force and time.time() - REPLIED.get(key, 0) < \
            PRESENCE_REPLY_COOLDOWN:
        return
    REPLIED[key] = time.time()
    delay = random.uniform(0.3, 1.0) if force else random.uniform(0.6, 3.5)
    bui.apptimer(delay, lambda s=sender: send_proto('hp', s, VERSION))


class Inbox:
    """Reads the chat: tagged lines for us, plus the log and stats."""

    def __init__(self) -> None:
        self._started = False
        self._prev_len = 0
        self._tail = ''
        self._timer: Any = None

    def start(self) -> None:
        self._timer = bui.AppTimer(0.6, self._poll, repeat=True)

    def _poll(self) -> None:
        try:
            msgs = list(bs.get_chat_messages())
        except Exception:
            return
        if not self._started:
            self._started = True
            self._prev_len = len(msgs)
            self._tail = msgs[-1] if msgs else ''
            return
        if len(msgs) > self._prev_len:
            new = msgs[self._prev_len:]
        elif len(msgs) < self._prev_len:
            new = []
        elif msgs and msgs[-1] != self._tail:
            idx = -1
            for i in range(len(msgs) - 1, -1, -1):
                if msgs[i] == self._tail:
                    idx = i
                    break
            new = msgs[idx + 1:] if idx >= 0 else msgs[-3:]
        else:
            new = []
        self._prev_len = len(msgs)
        self._tail = msgs[-1] if msgs else ''
        for m in new:
            try:
                self._handle(m)
            except Exception:
                pass

    def _count(self, sender: str, body: str) -> None:
        STATS['seen'] += 1
        STATS['talkers'][sender or '?'] += 1
        for w in re.findall(r"[a-zA-Z0-9']{3,}", body.lower()):
            if w not in STOP_WORDS:
                STATS['words'][w] += 1
        if is_ignored(sender):
            return
        for n in my_names():
            if norm(n) and norm(n) in norm(body) and not is_me(sender):
                STATS['mentions'] += 1
                maybe_afk_reply(sender)
                return
        if sender and not is_me(sender) and has_keyword(body):
            STATS['mentions'] += 1
            notify('keyword: ' + short(sender, 12) + ': ' + short(body, 40),
                   (1.0, 0.9, 0.4))
            try:
                if get_fx().get('sounds'):
                    play('ding')
            except Exception:
                pass

    def _handle(self, msg: str) -> None:
        sender, sep, body = msg.partition(':')
        sender = sender.strip()
        body = body.strip() if sep else msg
        m = PROTO_RE.match(body) if sep else None
        if m is None:
            CHATLOG.append((time.time(), msg))
            del CHATLOG[:-600]
            self._count(sender if sep else '', body)
            ACT[-1] += 1
            if sep:
                auto_respond(sender, body)
                poll_vote(sender, body)
            return
        kind, target, text = m.group(1), m.group(2).strip(), m.group(3)
        if kind == 'sp':                     # my own line coming back
            _on_echo(text)
            return
        if is_me(sender):
            return
        broadcast = (target == '*')
        if not broadcast and not is_me(target):
            return
        fx = get_fx()
        # anybody who sends a tag line has the plugin
        MODUSERS[norm(sender)] = {'name': sender, 'ver': text.strip(),
                                  'ts': time.time()}
        DM_VERSION[0] += 1
        if kind in ('hi', 'pg'):
            _reply_presence(sender, force=not broadcast)
        elif kind == 'pi':
            _on_ping(sender, text)
        elif kind == 'po':
            _on_pong(sender)
        elif kind == 'sp':
            pass
        elif kind == 'hp':
            _friend_probe_answered(sender)
        elif kind == 'dm':
            append_dm(sender, text, False)
            if fx.get('notify'):
                if fx.get('sounds'):
                    play('ding')
                notify('✉ ' + short(sender, 16) + ': ' + short(text, 40),
                       (0.8, 0.9, 1.0))
        elif kind == 'fr':
            if is_friend(sender):
                send_proto('ok', sender, 'accepted')
                return
            if not any(norm(p) == norm(sender) for p in PENDING):
                PENDING.append(sender)
            if fx.get('sounds'):
                play('ding')
            notify('♥ friend request from ' + short(sender, 20),
                   (1.0, 0.7, 0.9))
            win = _open_window
            if win is not None:
                try:
                    win.on_friend_request(sender)
                except Exception:
                    pass
        elif kind == 'ok':
            if add_friend(sender):
                if fx.get('sounds'):
                    play('ding')
                notify(short(sender, 20) + ' accepted your friend request',
                       (0.5, 1.0, 0.5))
        elif kind == 'no':
            notify(short(sender, 20) + ' declined your friend request',
                   (1.0, 0.7, 0.5))


class FriendTracker:
    """Marks friends online and remembers the server they were in."""

    def __init__(self) -> None:
        self._timer: Any = None

    def start(self) -> None:
        self._timer = bui.AppTimer(2.5, self._poll, repeat=True)

    def _poll(self) -> None:
        friends = load_friends()
        if not friends:
            ONLINE.clear()
            return
        info = host_info()
        roster = get_roster() if info else []
        names = set()
        for entry in roster:
            for n in roster_all_names(entry):
                names.add(norm(n))
        changed = False
        ONLINE.clear()
        for f in friends:
            key = norm(f.get('name', ''))
            if key and any(key == n or key in n for n in names):
                ONLINE[key] = info or {}
                srv = {'name': (info or {}).get('name'),
                       'address': (info or {}).get('address'),
                       'port': (info or {}).get('port')}
                if f.get('server') != srv or \
                        time.time() - float(f.get('last_seen', 0)) > 60:
                    f['server'] = srv
                    f['last_seen'] = time.time()
                    changed = True
        if changed:
            save_friends(friends)


SERVER_LOGGER = ServerLogger()
REJOINER = Rejoiner()
REPEATER = Repeater()
INBOX = Inbox()
TRACKER = FriendTracker()


# ---------------------------------------------------------------------
#  EFFECT LAYERS  (each one is a small self-contained animation)
#  Every layer knows the window SHAPE (0 square, 1 rectangle, 2 circle)
#  and keeps its animation inside it.
# ---------------------------------------------------------------------
def _ie(widget: Any, **kw: Any) -> None:
    """Edit an image widget, ignoring errors."""
    try:
        bui.imagewidget(edit=widget, **kw)
    except Exception:
        pass


def _te(widget: Any, **kw: Any) -> None:
    """Edit a text widget, ignoring errors."""
    try:
        bui.textwidget(edit=widget, **kw)
    except Exception:
        pass


def lift(col: Sequence[float], d: float) -> tuple:
    """Make a colour lighter (d > 0) or darker (d < 0)."""
    return tuple(max(0.0, min(1.0, c + d)) for c in tuple(col)[:3])


_PERIM_CACHE: dict = {}


def perimeter_points(shape: int, W: float, H: float, r: float, n: int,
                     inset: float = 6.0) -> list:
    """n points spread evenly along the window outline (clockwise from
    the top). Works for circle and (rounded) rectangles."""
    key = (shape, W, H, round(r, 1), n, inset)
    if key in _PERIM_CACHE:
        return _PERIM_CACHE[key]
    pts: list = []
    if shape == 3:
        dense3: list = []
        wing = float(TRAP_WING)
        poly = [(inset, inset), (W - inset, inset),
                (W - wing - inset * 0.4, H - inset),
                (wing + inset * 0.4, H - inset)]
        for k in range(4):
            ax, ay = poly[k]
            bx, by = poly[(k + 1) % 4]
            steps = max(1, int(math.hypot(bx - ax, by - ay) / 3.0))
            for q in range(steps):
                f = q / float(steps)
                dense3.append((ax + (bx - ax) * f, ay + (by - ay) * f))
        total3 = len(dense3)
        for k in range(n):
            pts.append(dense3[int(k * total3 / float(n)) % total3])
    elif shape == 2:
        rad = W / 2.0 - inset
        for k in range(n):
            a = math.pi / 2.0 - 2.0 * math.pi * k / float(n)
            pts.append((W / 2.0 + rad * math.cos(a),
                        H / 2.0 + rad * math.sin(a)))
    else:
        x0, y0, x1, y1 = inset, inset, W - inset, H - inset
        rr = max(0.0, min(r - inset * 0.3, (x1 - x0) / 2.0 - 1,
                          (y1 - y0) / 2.0 - 1))
        dense: list = []

        def edge(ax: float, ay: float, bx: float, by: float) -> None:
            length = math.hypot(bx - ax, by - ay)
            steps = max(1, int(length / 3.0))
            for s in range(steps):
                f = s / float(steps)
                dense.append((ax + (bx - ax) * f, ay + (by - ay) * f))

        def arc(cx: float, cy: float, a0: float, a1: float) -> None:
            if rr <= 0:
                return
            steps = 14
            for s in range(steps):
                a = a0 + (a1 - a0) * s / float(steps)
                dense.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))

        edge(x0 + rr, y1, x1 - rr, y1)                      # top
        arc(x1 - rr, y1 - rr, math.pi / 2.0, 0.0)
        edge(x1, y1 - rr, x1, y0 + rr)                      # right
        arc(x1 - rr, y0 + rr, 0.0, -math.pi / 2.0)
        edge(x1 - rr, y0, x0 + rr, y0)                      # bottom
        arc(x0 + rr, y0 + rr, -math.pi / 2.0, -math.pi)
        edge(x0, y0 + rr, x0, y1 - rr)                      # left
        arc(x0 + rr, y1 - rr, math.pi, math.pi / 2.0)
        total = len(dense)
        for k in range(n):
            pts.append(dense[int(k * total / float(n)) % total])
    _PERIM_CACHE[key] = pts
    return pts


class RR:
    """A rounded rectangle (or disc) made of image widgets. Opaque."""

    def __init__(self, parent: Any, x: float, y: float, w: float, h: float,
                 r: float, color: Sequence[float], circle: bool = False):
        self.parts: list = []
        white, circ = tex('white'), tex('circle')

        def add(px: float, py: float, pw: float, ph: float,
                texture: Any) -> None:
            try:
                self.parts.append(bui.imagewidget(
                    parent=parent, position=(px, py), size=(pw, ph),
                    texture=texture, color=tuple(color)))
            except Exception:
                pass

        if circle:
            add(x, y, w, h, circ)
            return
        r = max(0.0, min(float(r), w / 2.0, h / 2.0))
        if r < 2.0:
            add(x, y, w, h, white)
            return
        add(x + r, y, w - 2 * r, h, white)
        add(x, y + r, r + 1, h - 2 * r, white)
        add(x + w - r - 1, y + r, r + 1, h - 2 * r, white)
        for cx, cy in ((x, y), (x + w - 2 * r, y), (x, y + h - 2 * r),
                       (x + w - 2 * r, y + h - 2 * r)):
            add(cx, cy, 2 * r, 2 * r, circ)

    def set(self, color: Sequence[float]) -> None:
        for p in self.parts:
            _ie(p, color=tuple(color))


class Layer:
    """Base class for an effect layer."""

    key = ''
    label = ''
    icon = 'spark'
    every = 1                  # tick every N frames (frame = 0.05 s)
    shapes = (0, 1, 2)         # window shapes this layer works in
    trap_ok = True             # works inside the trapezoid window

    def __init__(self, win: Any) -> None:
        self.win = win
        self.W = win.W
        self.H = win.H
        self.shape = win.shape
        self.trap = bool(getattr(win, 'trap', False))
        self.wing = float(TRAP_WING) if self.trap else 0.0
        self.r = win.radius
        self.items: list = []

    def n(self, base: int) -> int:
        return max(1, int(base * LEVEL_MULT[self.win.level]))

    def img(self, **kw: Any) -> Any:
        return bui.imagewidget(parent=self.win.root, **kw)

    def txt(self, **kw: Any) -> Any:
        base = {'size': (0, 0), 'h_align': 'center', 'v_align': 'center'}
        base.update(kw)
        return bui.textwidget(parent=self.win.root, **base)

    # --- shape helpers -------------------------------------------------
    def inside(self, x: float, y: float, inset: float = 0.0) -> bool:
        if self.shape == 2:
            rad = self.W / 2.0 - inset
            return rad > 0 and math.hypot(x - self.W / 2.0,
                                          y - self.H / 2.0) <= rad
        if self.trap:
            ix = self.wing * max(0.0, min(1.0, y / float(self.H)))
            return (inset <= y <= self.H - inset and
                    ix + inset <= x <= self.W - ix - inset)
        return (inset <= x <= self.W - inset and
                inset <= y <= self.H - inset)

    def rand_xy(self, inset: float = 10.0) -> tuple:
        for _ in range(40):
            x = random.uniform(inset, self.W - inset)
            y = random.uniform(inset, self.H - inset)
            if self.inside(x, y, inset):
                return x, y
        return self.W / 2.0, self.H / 2.0

    def top_xy(self, inset: float = 6.0) -> tuple:
        if self.shape == 2:
            rad = self.W / 2.0 - inset
            dx = random.uniform(-rad * 0.85, rad * 0.85)
            return (self.W / 2.0 + dx,
                    self.H / 2.0 + math.sqrt(max(0.0, rad * rad - dx * dx)))
        if self.trap:
            return (random.uniform(self.wing + inset,
                                   self.W - self.wing - inset),
                    self.H - inset)
        return random.uniform(inset, self.W - inset), self.H - inset

    def bottom_xy(self, inset: float = 6.0) -> tuple:
        x, y = self.top_xy(inset)
        return x, self.H - y

    def perim(self, n: int, inset: float = 6.0) -> list:
        return perimeter_points(3 if self.trap else self.shape, self.W,
                                self.H, self.r, n, inset)

    def build(self) -> None:
        pass

    def tick(self, t: float, hue: float) -> None:
        pass


class WashLayer(Layer):
    """The whole window gets a slow rainbow wash."""
    key, label, icon, every = 'wash', 'rainbow wash', 'rainbow', 2

    def build(self) -> None:
        self.w = self.img(position=(self.wing, 0),
                          size=(self.W - 2 * self.wing, self.H),
                          texture=tex('circle' if self.shape == 2
                                      else 'softRect'),
                          color=rainbow(0.0), opacity=0.1)

    def tick(self, t: float, hue: float) -> None:
        level = int(self.win.fx.get('wash', 1))
        op = [0.0, 0.14, 0.28][level % 3]
        _ie(self.w, color=rainbow(hue * 1.5, 0.8, 0.9), opacity=op)


class AuroraLayer(Layer):
    """Soft glowing bands drifting across the window."""
    trap_ok = False
    key, label, icon, every = 'aurora', 'aurora', 'moon', 2
    shapes = (0, 1)

    def build(self) -> None:
        soft = tex('softRect')
        self.bw = self.W * 0.66
        for i in range(3):
            y = self.H * 0.14 + i * self.H * 0.27
            w = self.img(position=(0, y), size=(self.bw, 120), texture=soft,
                         color=rainbow(i / 3.0), opacity=0.14)
            self.items.append({'w': w, 'y': y, 'ph': i * 2.1,
                               'hue': i / 3.0})

    def tick(self, t: float, hue: float) -> None:
        for it in self.items:
            x = (self.W - self.bw) / 2.0 + \
                math.sin(t * 0.3 + it['ph']) * self.W * 0.2
            y = it['y'] + math.sin(t * 0.5 + it['ph']) * 24
            _ie(it['w'], position=(x, y),
                color=rainbow(hue * 2 + it['hue']),
                opacity=0.13 + 0.06 * math.sin(t * 0.8 + it['ph']))


class BubblesLayer(Layer):
    """Rainbow bubbles floating up."""
    key, label, icon, every = 'bubbles', 'bubbles', 'bubble', 1

    def build(self) -> None:
        circ = tex('circleOutline')
        count = int(self.win.fx.get('bubble_count', 16))
        count = max(2, int(count * LEVEL_MULT[self.win.level]))
        for i in range(count):
            size = random.uniform(16, 52)
            x, y = self.rand_xy(size)
            try:
                w = self.img(position=(x, y), size=(size, size),
                             texture=circ, color=rainbow(random.random()),
                             opacity=random.uniform(0.25, 0.6))
            except Exception:
                break
            self.items.append({
                'w': w, 'x': x, 'y': y, 'size': size,
                'v': random.uniform(14, 42), 'ph': random.random() * 6.28,
                'amp': random.uniform(6, 24), 'hue': random.random()})

    def tick(self, t: float, hue: float) -> None:
        for b in self.items:
            b['y'] += b['v'] * 0.05
            x = b['x'] + math.sin(t * 0.8 + b['ph']) * b['amp']
            if not self.inside(x + b['size'] / 2, b['y'] + b['size'] / 2,
                               -b['size'] * 0.5) and b['y'] > self.H / 2:
                b['x'], b['y'] = self.bottom_xy(b['size'])
                b['y'] -= b['size']
                x = b['x']
            _ie(b['w'], position=(x, b['y']),
                color=rainbow(hue * 2 + b['hue']))


class SparklesLayer(Layer):
    """Twinkling dots."""
    key, label, icon, every = 'sparkles', 'sparkles', 'spark', 2

    def build(self) -> None:
        dot = tex('circle')
        for i in range(self.n(14)):
            size = random.uniform(4, 9)
            x, y = self.rand_xy(10)
            try:
                w = self.img(position=(x, y), size=(size, size),
                             texture=dot, color=(1, 1, 1), opacity=0.5)
            except Exception:
                break
            self.items.append({'w': w, 'ph': random.random() * 6.28,
                               'sp': random.uniform(1.5, 4.0),
                               'hue': random.random()})

    def tick(self, t: float, hue: float) -> None:
        for s in self.items:
            o = 0.15 + 0.6 * abs(math.sin(t * s['sp'] + s['ph']))
            _ie(s['w'], opacity=o,
                color=rainbow(hue + s['hue'], 0.35, 1.0))


class BarsLayer(Layer):
    """Glowing rainbow bars under the header and above the watermark."""
    trap_ok = False
    key, label, icon, every = 'bars', 'glow bars', 'glow', 2
    shapes = (0, 1)

    def build(self) -> None:
        white, soft = tex('white'), tex('softRect')
        n = 34
        seg = (self.W - 28) / float(n)
        self.n_seg = n
        self.top, self.bottom, self.glow = [], [], []
        top_y, bottom_y = self.win.geo['bars']
        for yy, store, with_glow in ((top_y, self.top, True),
                                     (bottom_y, self.bottom, False)):
            for i in range(n):
                try:
                    if with_glow:
                        self.glow.append(self.img(
                            position=(14 + i * seg - 4, yy - 7),
                            size=(seg + 8, 18), texture=soft,
                            color=rainbow(i / float(n)), opacity=0.35))
                    store.append(self.img(
                        position=(14 + i * seg, yy), size=(seg + 1, 4),
                        texture=white, color=rainbow(i / float(n))))
                except Exception:
                    break

    def tick(self, t: float, hue: float) -> None:
        for i, w in enumerate(self.top):
            c = rainbow(hue * 3 + i / float(self.n_seg))
            _ie(w, color=c)
            if i < len(self.glow):
                _ie(self.glow[i], color=c)
            if i < len(self.bottom):
                _ie(self.bottom[i], color=c)


class BorderLayer(Layer):
    """A rainbow bead frame that follows the window outline."""
    key, label, icon, every = 'border', 'rainbow border', 'rainbow', 3

    def build(self) -> None:
        dot = tex('circle')
        n = 150
        self.total = float(n)
        self.segs: list = []
        for i, (x, y) in enumerate(self.perim(n, 5.0)):
            try:
                self.segs.append(self.img(
                    position=(x - 4.5, y - 4.5), size=(9, 9), texture=dot,
                    color=rainbow(i / float(n))))
            except Exception:
                break

    def tick(self, t: float, hue: float) -> None:
        for i, w in enumerate(self.segs):
            _ie(w, color=rainbow(hue * 4 + i / self.total, 0.9, 1.0))


class OrbitLayer(Layer):
    """Glowing comets racing around the window outline."""
    key, label, icon, every = 'orbit', 'orbit lights', 'bolt', 1

    TAIL = 8
    N = 240

    def build(self) -> None:
        dot = tex('circle')
        self.pts = self.perim(self.N, 12.0)
        for c in range(self.n(3)):
            parts = []
            for k in range(self.TAIL):
                size = 14 - k * 1.3
                try:
                    parts.append(self.img(position=(-40, -40),
                                          size=(size, size), texture=dot,
                                          color=(1, 1, 1), opacity=0))
                except Exception:
                    break
            self.items.append({'parts': parts,
                               'pos': c * self.N / 3.0,
                               'sp': random.uniform(26, 44) *
                               (1 if c % 2 == 0 else -1),
                               'hue': c / 3.0})

    def tick(self, t: float, hue: float) -> None:
        for c in self.items:
            c['pos'] = (c['pos'] + c['sp'] * 0.05) % self.N
            sign = 1 if c['sp'] > 0 else -1
            for k, p in enumerate(c['parts']):
                idx = int(c['pos'] - sign * k * 2) % self.N
                x, y = self.pts[idx]
                size = 14 - k * 1.3
                _ie(p, position=(x - size / 2, y - size / 2),
                    color=rainbow(hue * 3 + c['hue'] + k * 0.025, 0.7, 1.0),
                    opacity=max(0.05, 0.95 - k * 0.11))


class CometsLayer(Layer):
    """Shooting stars with a glowing tail."""
    trap_ok = False
    key, label, icon, every = 'comets', 'comets', 'bolt', 1
    shapes = (0, 1)

    TAIL = 5

    def build(self) -> None:
        dot = tex('circle')
        for i in range(self.n(3)):
            parts = []
            for k in range(self.TAIL + 1):
                size = 11 - k * 1.5
                try:
                    parts.append(self.img(position=(-50, -50),
                                          size=(size, size), texture=dot,
                                          color=(1, 1, 1), opacity=0))
                except Exception:
                    break
            self.items.append({'parts': parts, **self._spawn()})

    def _spawn(self) -> dict:
        return {'x': random.uniform(-40, self.W * 0.8),
                'y': random.uniform(self.H * 0.6, self.H + 40),
                'vx': random.uniform(160, 260),
                'vy': -random.uniform(80, 160),
                'hue': random.random(),
                'wait': random.uniform(0, 3)}

    def tick(self, t: float, hue: float) -> None:
        for c in self.items:
            if c['wait'] > 0:
                c['wait'] -= 0.05
                continue
            c['x'] += c['vx'] * 0.05
            c['y'] += c['vy'] * 0.05
            if c['x'] > self.W + 30 or c['y'] < -30:
                for p in c['parts']:
                    _ie(p, opacity=0)
                c.update(self._spawn())
                continue
            for k, p in enumerate(c['parts']):
                _ie(p, position=(c['x'] - k * c['vx'] * 0.03,
                                 c['y'] - k * c['vy'] * 0.03),
                    color=rainbow(hue * 2 + c['hue'] + k * 0.03),
                    opacity=max(0.05, 0.9 - k * 0.17))


class ConfettiLayer(Layer):
    """Colourful squares falling down."""
    key, label, icon, every = 'confetti', 'confetti', 'star', 2

    def build(self) -> None:
        white = tex('white')
        for i in range(self.n(34)):
            size = random.uniform(5, 10)
            x, y = self.rand_xy(6)
            try:
                w = self.img(position=(x, y),
                             size=(size, size * random.uniform(0.6, 1.4)),
                             texture=white,
                             color=rainbow(random.random(), 0.9, 1.0),
                             opacity=0.85)
            except Exception:
                break
            self.items.append({'w': w, 'x': x, 'y': y,
                               'v': random.uniform(30, 90),
                               'ph': random.random() * 6.28})

    def tick(self, t: float, hue: float) -> None:
        for c in self.items:
            c['y'] -= c['v'] * 0.1
            if not self.inside(c['x'], c['y'], -12) and c['y'] < self.H / 2:
                c['x'], c['y'] = self.top_xy(6)
            _ie(c['w'], position=(c['x'] + math.sin(t * 1.5 + c['ph']) * 14,
                                  c['y']))


class SnowLayer(Layer):
    """Soft snow falling."""
    key, label, icon, every = 'snow', 'snow', 'moon', 2

    def build(self) -> None:
        dot = tex('circle')
        for i in range(self.n(36)):
            size = random.uniform(3, 8)
            x, y = self.rand_xy(6)
            try:
                w = self.img(position=(x, y), size=(size, size),
                             texture=dot, color=(0.92, 0.96, 1.0),
                             opacity=random.uniform(0.45, 0.9))
            except Exception:
                break
            self.items.append({'w': w, 'x': x, 'y': y,
                               'v': random.uniform(18, 46),
                               'ph': random.random() * 6.28})

    def tick(self, t: float, hue: float) -> None:
        for s in self.items:
            s['y'] -= s['v'] * 0.1
            if not self.inside(s['x'], s['y'], -12) and s['y'] < self.H / 2:
                s['x'], s['y'] = self.top_xy(6)
            _ie(s['w'], position=(s['x'] + math.sin(t * 0.9 + s['ph']) * 18,
                                  s['y']))


class StarsLayer(Layer):
    """A warp-speed star field flying out from the middle."""
    key, label, icon, every = 'stars', 'star warp', 'star', 1

    def build(self) -> None:
        dot = tex('circle')
        for i in range(self.n(26)):
            try:
                w = self.img(position=(-20, -20), size=(3, 3), texture=dot,
                             color=(1, 1, 1), opacity=0)
            except Exception:
                break
            self.items.append({'w': w, **self._spawn(True)})

    def _spawn(self, scatter: bool = False) -> dict:
        return {'a': random.uniform(0, 6.283),
                'd': random.uniform(10, 260) if scatter
                else random.uniform(6, 30),
                'v': random.uniform(40, 130),
                'hue': random.random()}

    def tick(self, t: float, hue: float) -> None:
        cx, cy = self.W / 2.0, self.H / 2.0
        for s in self.items:
            s['d'] += s['v'] * 0.05 * (0.5 + s['d'] / 220.0)
            x = cx + math.cos(s['a']) * s['d']
            y = cy + math.sin(s['a']) * s['d'] * 0.8
            if not self.inside(x, y, 8):
                s.update(self._spawn())
                continue
            size = 2 + s['d'] / 60.0
            _ie(s['w'], position=(x - size / 2, y - size / 2),
                size=(size, size),
                color=rainbow(hue + s['hue'], 0.3, 1.0),
                opacity=min(0.9, s['d'] / 90.0))


class ShineLayer(Layer):
    """A soft light beam sweeps across the window now and then."""
    trap_ok = False
    key, label, icon, every = 'shine', 'shine sweep', 'glow', 1
    shapes = (0, 1)

    def build(self) -> None:
        self.w = self.img(position=(-200, 0), size=(130, self.H),
                          texture=tex('softRect'), color=(1, 1, 1),
                          opacity=0)

    def tick(self, t: float, hue: float) -> None:
        ph = (t % 7.0) / 7.0
        if ph > 0.45:
            _ie(self.w, opacity=0)
            return
        f = ph / 0.45
        x = -150 + (self.W + 170) * f
        _ie(self.w, position=(x, 0),
            opacity=0.16 * math.sin(f * math.pi),
            color=rainbow(hue * 2, 0.15, 1.0))


class MatrixLayer(Layer):
    """Falling green characters."""
    key, label, icon, every = 'matrix', 'matrix rain', 'hal', 2

    CHARS = '01abcdefghijklmnopqrstuvwxyz#$%&*+=<>?'

    def build(self) -> None:
        for i in range(self.n(12)):
            x, y = self.rand_xy(10)
            try:
                w = self.txt(position=(x, y),
                             text=random.choice(self.CHARS), scale=0.9,
                             color=(0.2, 1.0, 0.4, 0.6))
            except Exception:
                break
            self.items.append({'w': w, 'x': x, 'y': y,
                               'v': random.uniform(60, 140)})

    def tick(self, t: float, hue: float) -> None:
        for m in self.items:
            m['y'] -= m['v'] * 0.1
            if not self.inside(m['x'], m['y'], -10) and m['y'] < self.H / 2:
                m['x'], m['y'] = self.top_xy(6)
            _te(m['w'], position=(m['x'], m['y']),
                text=random.choice(self.CHARS),
                color=(0.2, 1.0, 0.4, 0.25 + 0.5 * (m['y'] / self.H)))


class RingsLayer(Layer):
    """Pulse rings expanding from the middle."""
    key, label, icon, every = 'rings', 'pulse rings', 'glow', 1

    def build(self) -> None:
        circ = tex('circleOutline')
        for i in range(3):
            try:
                w = self.img(position=(0, 0), size=(10, 10), texture=circ,
                             color=rainbow(i / 3.0), opacity=0)
            except Exception:
                break
            self.items.append({'w': w, 'off': i * 2.0})

    def tick(self, t: float, hue: float) -> None:
        cx, cy = self.W / 2.0, self.H / 2.0
        reach = min(self.W, self.H) - 70
        for r in self.items:
            ph = ((t + r['off']) % 6.0) / 6.0
            size = 60 + ph * reach
            _ie(r['w'], position=(cx - size / 2, cy - size / 2),
                size=(size, size), color=rainbow(hue * 2 + ph),
                opacity=max(0.0, 0.55 * (1.0 - ph)))


class EqualizerLayer(Layer):
    """Dancing rainbow bars along the bottom."""
    trap_ok = False
    key, label, icon, every = 'equalizer', 'equalizer', 'speed', 2
    shapes = (0, 1)

    def build(self) -> None:
        white = tex('white')
        n = self.n(26)
        self.cnt = n
        seg = (self.W - 60) / float(n)
        self.seg = seg
        for i in range(n):
            try:
                w = self.img(position=(30 + i * seg, 8),
                             size=(seg - 3, 8), texture=white,
                             color=rainbow(i / float(n)), opacity=0.7)
            except Exception:
                break
            self.items.append(w)

    def tick(self, t: float, hue: float) -> None:
        for i, w in enumerate(self.items):
            h = 6 + 34 * abs(math.sin(t * 3.0 + i * 0.5) *
                             math.sin(t * 1.7 + i * 0.9))
            _ie(w, size=(self.seg - 3, h),
                color=rainbow(hue * 2 + i / float(self.cnt)))


class HeartsLayer(Layer):
    """Hearts floating up."""
    key, label, icon, every = 'hearts', 'hearts', 'add', 2

    def build(self) -> None:
        heart = '♥'
        member = getattr(bui.SpecialChar, 'HEART', None)
        if member is not None:
            try:
                heart = bui.charstr(member)
            except Exception:
                pass
        for i in range(self.n(10)):
            x, y = self.rand_xy(14)
            try:
                w = self.txt(position=(x, y), text=heart,
                             scale=random.uniform(0.9, 1.8),
                             color=(1.0, 0.4, 0.6, 0.7))
            except Exception:
                break
            self.items.append({'w': w, 'x': x, 'y': y,
                               'v': random.uniform(25, 60),
                               'ph': random.random() * 6.28})

    def tick(self, t: float, hue: float) -> None:
        for h in self.items:
            h['y'] += h['v'] * 0.1
            if not self.inside(h['x'], h['y'], -10) and h['y'] > self.H / 2:
                h['x'], h['y'] = self.bottom_xy(6)
            fade = 1.0 - max(0.0, (h['y'] - self.H * 0.7) / (self.H * 0.3))
            _te(h['w'], position=(h['x'] + math.sin(t + h['ph']) * 12,
                                  h['y']),
                color=(1.0, 0.35 + 0.3 * math.sin(t + h['ph']), 0.6,
                       0.75 * max(0.0, fade)))


class FireworksLayer(Layer):
    """Colourful bursts that pop up now and then."""
    key, label, icon, every = 'fireworks', 'fireworks', 'bolt', 1

    BURST = 20

    def build(self) -> None:
        dot = tex('circle')
        self.pool = []
        for i in range(self.n(2) * self.BURST):
            try:
                self.pool.append({'w': self.img(position=(-20, -20),
                                                size=(6, 6), texture=dot,
                                                opacity=0),
                                  'life': 0.0})
            except Exception:
                break
        self.next_burst = 1.0

    def tick(self, t: float, hue: float) -> None:
        self.next_burst -= 0.05
        if self.next_burst <= 0 and self.pool:
            self.next_burst = random.uniform(0.8, 1.8)
            cx, cy = self.rand_xy(min(self.W, self.H) * 0.22)
            h = random.random()
            free = [p for p in self.pool if p['life'] <= 0][:self.BURST]
            for i, p in enumerate(free):
                a = (i / float(max(1, len(free)))) * math.pi * 2
                sp = random.uniform(70, 190)
                p.update(life=1.1, x=cx, y=cy, vx=math.cos(a) * sp,
                         vy=math.sin(a) * sp, hue=h + random.uniform(0, .1))
        for p in self.pool:
            if p['life'] <= 0:
                continue
            p['life'] -= 0.05
            p['x'] += p['vx'] * 0.05
            p['y'] += p['vy'] * 0.05
            p['vy'] -= 150 * 0.05
            if p['life'] <= 0:
                _ie(p['w'], opacity=0)
                continue
            _ie(p['w'], position=(p['x'], p['y']),
                color=rainbow(p['hue'], 0.8, 1.0),
                opacity=min(1.0, p['life'] * 1.4))


class WavesLayer(Layer):
    """A rainbow sine wave rolling across the window."""
    trap_ok = False
    key, label, icon, every = 'waves', 'waves', 'speed', 2
    shapes = (0, 1)

    def build(self) -> None:
        dot = tex('circle')
        n = self.n(34)
        self.cnt = n
        self.seg = (self.W - 60) / float(n)
        for i in range(n):
            try:
                w = self.img(position=(30 + i * self.seg, 60),
                             size=(7, 7), texture=dot,
                             color=rainbow(i / float(n)), opacity=0.7)
            except Exception:
                break
            self.items.append(w)

    def tick(self, t: float, hue: float) -> None:
        for i, w in enumerate(self.items):
            y = 70 + math.sin(t * 2.0 + i * 0.35) * 14 + \
                math.sin(t * 0.9 + i * 0.12) * 8
            _ie(w, position=(30 + i * self.seg, y),
                color=rainbow(hue * 3 + i / float(self.cnt)))


class TitleLayer(Layer):
    """The title letters wave and shimmer."""
    key, label, icon, every = 'title', 'wave title', 'star', 1

    def build(self) -> None:
        text = TITLE_TEXT
        tx, ty, align = self.win.geo['title']
        step = 23
        total = step * len(text)
        if align == 'right':
            x0 = tx - total
        elif align == 'center':
            x0 = tx - total / 2.0
        else:
            x0 = tx
        self.base_y = ty
        for i, ch in enumerate(text):
            try:
                w = self.txt(position=(x0 + i * step + step / 2,
                                       self.base_y), text=ch, scale=1.8,
                             color=rainbow(i / 9.0))
            except Exception:
                break
            self.items.append({'w': w, 'x': x0 + i * step + step / 2,
                               'i': i})

    def tick(self, t: float, hue: float) -> None:
        for it in self.items:
            _te(it['w'], position=(it['x'], self.base_y +
                                   math.sin(t * 3.0 + it['i'] * 0.7) * 5),
                color=rainbow(hue * 3 + it['i'] * 0.09))


class TabsLayer(Layer):
    """The tab buttons shimmer in rainbow colours."""
    key, label, icon, every = 'tabs', 'rainbow tabs', 'rainbow', 3

    def tick(self, t: float, hue: float) -> None:
        for i, (key, btn) in enumerate(self.win.tab_buttons.items()):
            if key == self.win.tab:
                col = (0.95, 0.95, 0.95)
            else:
                col = rainbow(hue * 3 + i * 0.1, 0.55, 0.7)
            try:
                bui.buttonwidget(edit=btn, color=col)
            except Exception:
                pass


class PetalsLayer(Layer):
    """Pink petals drifting down and swaying."""
    key, label, icon, every = 'petals', 'petals', 'heart', 2

    def build(self) -> None:
        for i in range(self.n(18)):
            x, y = self.rand_xy(10)
            w = random.uniform(8, 15)
            try:
                img = self.img(position=(x, y), size=(w, w * 0.6),
                               texture=tex('circle'),
                               color=rainbow(random.uniform(0.85, 1.0),
                                             0.35, 1.0),
                               opacity=random.uniform(0.5, 0.9))
            except Exception:
                break
            self.items.append({'w': img, 'x': x, 'y': y, 'sz': w,
                               'v': random.uniform(14, 34),
                               'ph': random.random() * 6.28})

    def tick(self, t: float, hue: float) -> None:
        for p in self.items:
            p['y'] -= p['v'] * 0.1
            if not self.inside(p['x'], p['y'], -10) and p['y'] < self.H / 2:
                p['x'], p['y'] = self.top_xy(6)
            sway = math.sin(t * 1.3 + p['ph'])
            _ie(p['w'], position=(p['x'] + sway * 24, p['y']),
                size=(p['sz'] * (0.7 + 0.3 * abs(sway)), p['sz'] * 0.6))


class FirefliesLayer(Layer):
    """Warm lights wandering and blinking."""
    key, label, icon, every = 'fireflies', 'fireflies', 'glow', 2

    def build(self) -> None:
        for i in range(self.n(14)):
            x, y = self.rand_xy(30)
            try:
                w = self.img(position=(x, y), size=(14, 14),
                             texture=tex('circle'),
                             color=(1.0, 0.95, 0.45), opacity=0.0)
            except Exception:
                break
            self.items.append({'w': w, 'x': x, 'y': y,
                               'a': random.random() * 6.28,
                               'ph': random.random() * 6.28})

    def tick(self, t: float, hue: float) -> None:
        for f in self.items:
            f['a'] += random.uniform(-0.25, 0.25)
            nx = f['x'] + math.cos(f['a']) * 2.2
            ny = f['y'] + math.sin(f['a']) * 2.2
            if self.inside(nx, ny, 22):
                f['x'], f['y'] = nx, ny
            else:
                f['a'] += 3.14
            glow = 0.5 + 0.5 * math.sin(t * 2.2 + f['ph'])
            _ie(f['w'], position=(f['x'], f['y']),
                color=rainbow(0.14 + hue * 0.3, 0.7, 1.0),
                opacity=0.15 + 0.75 * glow)


class SpiralLayer(Layer):
    """A rainbow spiral of dots turning around the middle."""
    key, label, icon, every = 'spiral', 'spiral', 'spark', 1

    def build(self) -> None:
        for i in range(self.n(34)):
            try:
                w = self.img(position=(0, 0), size=(7, 7),
                             texture=tex('circle'), color=rainbow(i / 34.0),
                             opacity=0.0)
            except Exception:
                break
            self.items.append({'w': w, 'i': i})

    def tick(self, t: float, hue: float) -> None:
        cx, cy = self.W / 2.0, self.H / 2.0
        reach = min(self.W, self.H) * 0.42
        count = max(1, len(self.items))
        for d in self.items:
            f = d['i'] / float(count)
            ang = t * 0.8 + f * 9.0
            rad = 30 + f * reach
            sz = 4 + f * 7
            _ie(d['w'], position=(cx + math.cos(ang) * rad - sz / 2,
                                  cy + math.sin(ang) * rad * 0.8 - sz / 2),
                size=(sz, sz), color=rainbow(hue * 2 + f),
                opacity=0.18 + 0.3 * f)


class CoreLayer(Layer):
    """A soft rainbow orb breathing in the middle of the window."""
    key, label, icon, every = 'core', 'core orb', 'bolt', 1

    def build(self) -> None:
        try:
            self.w = self.img(position=(0, 0), size=(10, 10),
                              texture=tex('circle'), color=rainbow(0.0),
                              opacity=0.0)
            self.items.append(self.w)
        except Exception:
            pass

    def tick(self, t: float, hue: float) -> None:
        if not self.items:
            return
        size = 260 + 70 * math.sin(t * 1.4)
        _ie(self.w, position=(self.W / 2.0 - size / 2,
                              self.H / 2.0 - size / 2),
            size=(size, size), color=rainbow(hue * 1.2 + 0.5, 0.7, 1.0),
            opacity=0.07 + 0.04 * math.sin(t * 1.4))


class FlashLayer(Layer):
    """Now and then a quick rainbow flash lights the border."""
    key, label, icon, every = 'flash', 'flash', 'bolt', 1

    def build(self) -> None:
        try:
            self.w = self.img(position=(self.wing, 0),
                              size=(self.W - 2 * self.wing, self.H),
                              texture=tex('softRect'), color=rainbow(0.0),
                              opacity=0.0)
            self.items.append(self.w)
        except Exception:
            pass
        self.next = 4.0
        self.start = -9.0

    def tick(self, t: float, hue: float) -> None:
        if not self.items:
            return
        if t >= self.next:
            self.start = t
            self.next = t + random.uniform(5.0, 11.0)
        age = t - self.start
        op = max(0.0, 0.32 * (1.0 - age / 0.7)) if age < 0.7 else 0.0
        _ie(self.w, color=rainbow(hue * 3), opacity=op)


class BokehLayer(Layer):
    """Big soft colour discs floating slowly."""
    key, label, icon, every = 'bokeh', 'bokeh', 'glow', 2

    def build(self) -> None:
        for i in range(self.n(9)):
            x, y = self.rand_xy(40)
            size = random.uniform(50, 110)
            try:
                w = self.img(position=(x, y), size=(size, size),
                             texture=tex('circle'),
                             color=rainbow(random.random(), 0.6, 1.0),
                             opacity=0.07)
            except Exception:
                break
            self.items.append({'w': w, 'x': x, 'y': y, 'sz': size,
                               'a': random.random() * 6.28,
                               'h': random.random()})

    def tick(self, t: float, hue: float) -> None:
        for b in self.items:
            nx = b['x'] + math.cos(b['a']) * 0.6
            ny = b['y'] + math.sin(b['a']) * 0.6
            if self.inside(nx, ny, 30):
                b['x'], b['y'] = nx, ny
            else:
                b['a'] += 2.4
            _ie(b['w'], position=(b['x'] - b['sz'] / 2,
                                  b['y'] - b['sz'] / 2),
                color=rainbow(hue + b['h'], 0.6, 1.0),
                opacity=0.05 + 0.05 * math.sin(t + b['h'] * 6))


class RainLayer(Layer):
    """Thin coloured streaks of rain."""
    key, label, icon, every = 'rain', 'rain', 'speed', 1

    def build(self) -> None:
        for i in range(self.n(26)):
            x, y = self.rand_xy(8)
            try:
                w = self.img(position=(x, y), size=(2, random.uniform(10, 22)),
                             texture=tex('white'),
                             color=rainbow(random.random(), 0.4, 1.0),
                             opacity=random.uniform(0.25, 0.6))
            except Exception:
                break
            self.items.append({'w': w, 'x': x, 'y': y,
                               'v': random.uniform(70, 150)})

    def tick(self, t: float, hue: float) -> None:
        for d in self.items:
            d['y'] -= d['v'] * 0.05
            if not self.inside(d['x'], d['y'], -6) and d['y'] < self.H / 2:
                d['x'], d['y'] = self.top_xy(6)
            _ie(d['w'], position=(d['x'], d['y']))


class RipplesLayer(Layer):
    """Small rings popping up everywhere and spreading out."""
    key, label, icon, every = 'ripples', 'ripples', 'rings', 1

    def build(self) -> None:
        for i in range(self.n(6)):
            try:
                w = self.img(position=(0, 0), size=(4, 4),
                             texture=tex('circleOutline'),
                             color=rainbow(i / 6.0), opacity=0.0)
            except Exception:
                break
            x, y = self.rand_xy(60)
            self.items.append({'w': w, 'x': x, 'y': y,
                               'age': random.random() * 2.0})

    def tick(self, t: float, hue: float) -> None:
        for r in self.items:
            r['age'] += 0.05
            if r['age'] > 2.2:
                r['age'] = 0.0
                r['x'], r['y'] = self.rand_xy(60)
            f = r['age'] / 2.2
            size = 6 + f * 90
            _ie(r['w'], position=(r['x'] - size / 2, r['y'] - size / 2),
                size=(size, size), color=rainbow(hue * 2 + f),
                opacity=max(0.0, 0.7 * (1 - f)))


class LasersLayer(Layer):
    """Thin rainbow beams sweeping across the window."""
    key, label, icon, every = 'lasers', 'lasers', 'bolt', 1
    trap_ok = False

    def build(self) -> None:
        for i in range(4):
            try:
                w = self.img(position=(0, 0), size=(3, self.H - 60),
                             texture=tex('white'), color=rainbow(i / 4.0),
                             opacity=0.0)
            except Exception:
                break
            self.items.append({'w': w, 'ph': i * 1.7})

    def tick(self, t: float, hue: float) -> None:
        for L in self.items:
            f = (math.sin(t * 0.7 + L['ph']) + 1.0) / 2.0
            x = 30 + f * (self.W - 60)
            _ie(L['w'], position=(x, 30), color=rainbow(hue * 2 + L['ph']),
                opacity=0.28)


class GlitchLayer(Layer):
    """Random thin glitch bars flickering on and off."""
    key, label, icon, every = 'glitch', 'glitch', 'shuffle', 1

    def build(self) -> None:
        for i in range(5):
            try:
                w = self.img(position=(0, 0), size=(40, 3),
                             texture=tex('white'), color=rainbow(0.5),
                             opacity=0.0)
            except Exception:
                break
            self.items.append({'w': w, 'until': 0.0})

    def tick(self, t: float, hue: float) -> None:
        for g in self.items:
            if t >= g['until']:
                if random.random() < 0.08:
                    x, y = self.rand_xy(30)
                    g['until'] = t + random.uniform(0.1, 0.3)
                    _ie(g['w'], position=(x, y),
                        size=(random.uniform(30, 160), random.uniform(2, 5)),
                        color=rainbow(random.random()), opacity=0.5)
                else:
                    _ie(g['w'], opacity=0.0)


class GridLayer(Layer):
    """A neon floor grid scrolling towards you."""
    key, label, icon, every = 'grid', 'neon grid', 'spark', 2
    trap_ok = False

    def build(self) -> None:
        self.cols = []
        for i in range(9):
            try:
                self.cols.append(self.img(
                    position=(0, 0), size=(2, 10), texture=tex('white'),
                    color=rainbow(0.6), opacity=0.0))
            except Exception:
                return
        self.rows = []
        for i in range(6):
            try:
                self.rows.append(self.img(
                    position=(0, 0), size=(10, 2), texture=tex('white'),
                    color=rainbow(0.6), opacity=0.0))
            except Exception:
                return
        self.items = self.cols + self.rows

    def tick(self, t: float, hue: float) -> None:
        if not self.items:
            return
        h = self.H * 0.38
        for i, c in enumerate(self.cols):
            f = i / 8.0
            x = 20 + f * (self.W - 40)
            _ie(c, position=(x, 20), size=(2, h), color=rainbow(hue + f * .3),
                opacity=0.22)
        for j, r in enumerate(self.rows):
            f = ((j / 6.0) + t * 0.25) % 1.0
            y = 20 + (f ** 1.8) * h
            _ie(r, position=(20, y), size=(self.W - 40, 2),
                color=rainbow(hue + f), opacity=0.12 + 0.2 * f)


class HelixLayer(Layer):
    """A DNA-like double helix of rainbow dots."""
    key, label, icon, every = 'helix', 'helix', 'spark', 1

    def build(self) -> None:
        for strand in (0, 1):
            for i in range(self.n(18)):
                try:
                    w = self.img(position=(0, 0), size=(8, 8),
                                 texture=tex('circle'), color=rainbow(i / 18.),
                                 opacity=0.0)
                except Exception:
                    return
                self.items.append({'w': w, 'i': i, 's': strand})

    def tick(self, t: float, hue: float) -> None:
        count = max(1, len(self.items) // 2)
        cx = self.W / 2.0
        for d in self.items:
            f = d['i'] / float(count)
            y = 40 + f * (self.H - 80)
            ph = t * 1.4 + f * 9.0 + d['s'] * math.pi
            x = cx + math.sin(ph) * min(150.0, self.W * 0.28)
            sz = 6 + 4 * (math.cos(ph) + 1) / 2
            if not self.inside(x, y, 12):
                _ie(d['w'], opacity=0.0)
                continue
            _ie(d['w'], position=(x - sz / 2, y - sz / 2), size=(sz, sz),
                color=rainbow(hue * 2 + f), opacity=0.2 + 0.2 * math.cos(ph) ** 2)


class WarpLayer(Layer):
    """Stars flying out of the middle (hyperspace)."""
    key, label, icon, every = 'warp', 'warp', 'speed', 1

    def build(self) -> None:
        for i in range(self.n(26)):
            try:
                w = self.img(position=(0, 0), size=(3, 3),
                             texture=tex('circle'), color=(1, 1, 1),
                             opacity=0.0)
            except Exception:
                return
            self.items.append({'w': w, 'a': random.random() * 6.28,
                               'r': random.random()})

    def tick(self, t: float, hue: float) -> None:
        cx, cy = self.W / 2.0, self.H / 2.0
        reach = min(self.W, self.H) * 0.48
        for d in self.items:
            d['r'] += 0.012 + d['r'] * 0.03
            if d['r'] > 1.0:
                d['r'] = random.random() * 0.1
                d['a'] = random.random() * 6.28
            x = cx + math.cos(d['a']) * d['r'] * reach
            y = cy + math.sin(d['a']) * d['r'] * reach
            sz = 2 + d['r'] * 6
            _ie(d['w'], position=(x - sz / 2, y - sz / 2), size=(sz, sz),
                color=rainbow(hue + d['a'] / 6.28, 0.3, 1.0),
                opacity=0.15 + 0.5 * d['r'])


class ScanLayer(Layer):
    """A soft horizontal scan line moving up and down."""
    key, label, icon, every = 'scan', 'scanline', 'scan', 1
    trap_ok = False

    def build(self) -> None:
        try:
            self.w = self.img(position=(10, 0), size=(self.W - 20, 6),
                              texture=tex('softRect'), color=rainbow(0.3),
                              opacity=0.0)
            self.items.append(self.w)
        except Exception:
            pass

    def tick(self, t: float, hue: float) -> None:
        if not self.items:
            return
        f = (math.sin(t * 0.9) + 1) / 2.0
        _ie(self.w, position=(10, 30 + f * (self.H - 60)),
            color=rainbow(hue * 2), opacity=0.35)


class BlobsLayer(Layer):
    """Lava-lamp blobs rising and sinking."""
    key, label, icon, every = 'blobs', 'lava blobs', 'glow', 2

    def build(self) -> None:
        for i in range(self.n(6)):
            x, y = self.rand_xy(40)
            sz = random.uniform(40, 80)
            try:
                w = self.img(position=(x, y), size=(sz, sz),
                             texture=tex('circle'),
                             color=rainbow(random.random(), 0.8, 1.0),
                             opacity=0.12)
            except Exception:
                return
            self.items.append({'w': w, 'x': x, 'y': y, 'sz': sz,
                               'ph': random.random() * 6.28,
                               'h': random.random()})

    def tick(self, t: float, hue: float) -> None:
        for b in self.items:
            ny = b['y'] + math.sin(t * 0.6 + b['ph']) * 1.4
            nx = b['x'] + math.cos(t * 0.4 + b['ph']) * 0.7
            if self.inside(nx, ny, 36):
                b['x'], b['y'] = nx, ny
            k = 1.0 + 0.15 * math.sin(t * 1.3 + b['ph'])
            sz = b['sz'] * k
            _ie(b['w'], position=(b['x'] - sz / 2, b['y'] - sz / 2),
                size=(sz, sz), color=rainbow(hue + b['h'], 0.8, 1.0))


class VortexLayer(Layer):
    """Dots sucked into a swirl in the middle."""
    key, label, icon, every = 'vortex', 'vortex', 'spark', 1

    def build(self) -> None:
        for i in range(self.n(24)):
            try:
                w = self.img(position=(0, 0), size=(6, 6),
                             texture=tex('circle'), color=rainbow(i / 24.),
                             opacity=0.0)
            except Exception:
                return
            self.items.append({'w': w, 'a': random.random() * 6.28,
                               'r': random.random()})

    def tick(self, t: float, hue: float) -> None:
        cx, cy = self.W / 2.0, self.H / 2.0
        reach = min(self.W, self.H) * 0.45
        for d in self.items:
            d['r'] -= 0.008 + (1.0 - d['r']) * 0.01
            d['a'] += 0.04 + (1.0 - d['r']) * 0.08
            if d['r'] < 0.03:
                d['r'] = 1.0
            sz = 3 + d['r'] * 6
            x = cx + math.cos(d['a']) * d['r'] * reach
            y = cy + math.sin(d['a']) * d['r'] * reach * 0.85
            _ie(d['w'], position=(x - sz / 2, y - sz / 2), size=(sz, sz),
                color=rainbow(hue * 2 + d['r']),
                opacity=0.1 + 0.4 * (1.0 - d['r']))


class BalloonsLayer(Layer):
    """Colourful balloons floating up."""
    key, label, icon, every = 'balloons', 'balloons', 'heart', 2

    def build(self) -> None:
        for i in range(self.n(9)):
            x, y = self.rand_xy(30)
            sz = random.uniform(20, 34)
            try:
                w = self.img(position=(x, y), size=(sz, sz * 1.2),
                             texture=tex('circle'),
                             color=rainbow(random.random(), 0.75, 1.0),
                             opacity=0.5)
            except Exception:
                return
            self.items.append({'w': w, 'x': x, 'y': y, 'sz': sz,
                               'v': random.uniform(0.5, 1.3),
                               'ph': random.random() * 6.28})

    def tick(self, t: float, hue: float) -> None:
        for b in self.items:
            b['y'] += b['v']
            if not self.inside(b['x'], b['y'], -10) and b['y'] > self.H / 2:
                b['x'], b['y'] = self.bottom_xy(10)
                b['x'] = min(max(b['x'], 40), self.W - 40)
            sw = math.sin(t + b['ph']) * 10
            _ie(b['w'], position=(b['x'] + sw, b['y']),
                size=(b['sz'], b['sz'] * 1.2))


class EmbersLayer(Layer):
    """Glowing embers drifting up from the bottom."""
    key, label, icon, every = 'embers', 'embers', 'glow', 1

    def build(self) -> None:
        for i in range(self.n(22)):
            x, y = self.rand_xy(10)
            try:
                w = self.img(position=(x, y), size=(5, 5),
                             texture=tex('circle'),
                             color=(1.0, random.uniform(0.3, 0.7), 0.1),
                             opacity=0.0)
            except Exception:
                return
            self.items.append({'w': w, 'x': x, 'y': y,
                               'v': random.uniform(0.6, 1.8),
                               'ph': random.random() * 6.28})

    def tick(self, t: float, hue: float) -> None:
        for e in self.items:
            e['y'] += e['v']
            e['x'] += math.sin(t * 2 + e['ph']) * 0.6
            if not self.inside(e['x'], e['y'], -6):
                e['x'], e['y'] = self.bottom_xy(8)
            f = max(0.0, 1.0 - e['y'] / float(self.H))
            _ie(e['w'], position=(e['x'], e['y']),
                opacity=0.2 + 0.6 * f * random.uniform(0.7, 1.0))


class PrismLayer(Layer):
    """Wide soft colour bands slowly sweeping across."""
    key, label, icon, every = 'prism', 'prism', 'rainbow', 2
    trap_ok = False

    def build(self) -> None:
        for i in range(5):
            try:
                w = self.img(position=(0, 0), size=(60, self.H - 20),
                             texture=tex('softRect'), color=rainbow(i / 5.),
                             opacity=0.0)
            except Exception:
                return
            self.items.append({'w': w, 'i': i})

    def tick(self, t: float, hue: float) -> None:
        for d in self.items:
            f = (t * 0.06 + d['i'] / 5.0) % 1.0
            x = -60 + f * (self.W + 60)
            _ie(d['w'], position=(x, 10), color=rainbow(hue + d['i'] / 5.0),
                opacity=0.10)


class PlanetsLayer(Layer):
    """Little planets with moons orbiting the window centre."""
    key, label, icon, every = 'planets', 'planets', 'moon', 1

    def build(self) -> None:
        for i in range(4):
            try:
                w = self.img(position=(0, 0), size=(14 + i * 4, 14 + i * 4),
                             texture=tex('circle'), color=rainbow(i / 4.),
                             opacity=0.0)
                m = self.img(position=(0, 0), size=(5, 5),
                             texture=tex('circle'), color=(1, 1, 1),
                             opacity=0.0)
            except Exception:
                return
            self.items.append({'w': w, 'm': m, 'i': i})

    def tick(self, t: float, hue: float) -> None:
        cx, cy = self.W / 2.0, self.H / 2.0
        base = min(self.W, self.H) * 0.5
        for d in self.items:
            i = d['i']
            rad = base * (0.45 + i * 0.16)
            ang = t * (0.5 - i * 0.08) + i * 1.7
            x = cx + math.cos(ang) * rad
            y = cy + math.sin(ang) * rad * 0.7
            sz = 14 + i * 4
            _ie(d['w'], position=(x - sz / 2, y - sz / 2),
                color=rainbow(hue + i / 4.0), opacity=0.3)
            mx = x + math.cos(ang * 4) * (sz + 6)
            my = y + math.sin(ang * 4) * (sz + 6)
            _ie(d['m'], position=(mx - 2.5, my - 2.5), opacity=0.5)


# creation order = z-order (first = furthest back)
# ---------------------------------------------------------------------
#  MAX: parametric effect families (28 more layers)
# ---------------------------------------------------------------------
def _fx_color(p: dict, hue: float, h: float, base: float = 0.0) -> tuple:
    mode = p.get('col', 'rainbow')
    if mode == 'rainbow':
        return rainbow(hue + h + base, p.get('sat', 0.55), 1.0)
    if mode == 'pal':
        pal = p['pal']
        return pal[int(h * 997) % len(pal)]
    return mode


class _Fall(Layer):
    """Particles that fall / rise / drift (many looks, one engine)."""
    P: dict = {}

    def _edge(self, y: float, left: bool) -> float:
        if self.shape == 2:
            rad = self.W / 2.0
            dy = max(-rad, min(rad, y - self.H / 2.0))
            dx = math.sqrt(max(0.0, rad * rad - dy * dy))
            return self.W / 2.0 + (-dx if left else dx)
        return 2.0 if left else self.W - 2.0

    def build(self) -> None:
        p = self.P
        tx = tex(p.get('tex', 'circle'))
        lo, hi = p.get('size', (3, 7))
        for i in range(self.n(p.get('n', 20))):
            x, y = self.rand_xy(6)
            s = random.uniform(lo, hi)
            sz = (s * p.get('ax', 1.0), s * p.get('ay', 1.0))
            h = random.random()
            try:
                w = self.img(position=(x, y), size=sz, texture=tx,
                             color=_fx_color(p, 0.0, h),
                             opacity=random.uniform(*p.get('op', (0.4, 0.9))))
            except Exception:
                break
            self.items.append({'w': w, 'x': x, 'y': y, 'sz': sz, 'h': h,
                               'v': random.uniform(*p.get('v', (20, 50))),
                               'ph': random.random() * 6.28})

    def tick(self, t: float, hue: float) -> None:
        p = self.P
        d = p.get('dir', -1)
        vx = p.get('vx', 0.0)
        sway = p.get('sway', 0.0)
        step = 0.05 * self.every
        col = p.get('col', 'rainbow')
        for s in self.items:
            s['y'] += d * s['v'] * step
            s['x'] += vx * s['v'] * step
            if not self.inside(s['x'], s['y'], -14):
                if vx > 0:
                    s['y'] = random.uniform(10, self.H - 10)
                    s['x'] = self._edge(s['y'], True)
                elif vx < 0:
                    s['y'] = random.uniform(10, self.H - 10)
                    s['x'] = self._edge(s['y'], False)
                elif d < 0:
                    s['x'], s['y'] = self.top_xy(6)
                else:
                    s['x'], s['y'] = self.bottom_xy(6)
            kw: dict = {'position': (s['x'] + math.sin(t * 0.9 + s['ph']) *
                                     sway, s['y'])}
            if col == 'rainbow' or p.get('animcol'):
                kw['color'] = _fx_color(p, hue, s['h'])
            if p.get('twinkle'):
                kw['opacity'] = 0.2 + 0.7 * abs(math.sin(t * 3 + s['ph']))
            _ie(s['w'], **kw)


class _Twinkle(Layer):
    """Fixed spots that pulse (size + glow)."""
    P: dict = {}

    def build(self) -> None:
        p = self.P
        tx = tex(p.get('tex', 'circle'))
        lo, hi = p.get('size', (6, 14))
        for i in range(self.n(p.get('n', 16))):
            x, y = self.rand_xy(12)
            s = random.uniform(lo, hi)
            try:
                w = self.img(position=(x - s / 2, y - s / 2), size=(s, s),
                             texture=tx, color=(1, 1, 1), opacity=0.4)
            except Exception:
                break
            self.items.append({'w': w, 'x': x, 'y': y, 's': s,
                               'ph': random.random() * 6.28,
                               'sp': random.uniform(*p.get('sp', (1.2, 3.5))),
                               'h': random.random()})

    def tick(self, t: float, hue: float) -> None:
        p = self.P
        grow = p.get('grow', 0.5)
        for s in self.items:
            k = abs(math.sin(t * s['sp'] + s['ph']))
            z = s['s'] * (1.0 - grow + grow * 1.6 * k)
            _ie(s['w'], position=(s['x'] - z / 2, s['y'] - z / 2),
                size=(z, z), opacity=0.12 + 0.75 * k,
                color=_fx_color(p, hue, s['h']))


class _Satellites(Layer):
    """Dots circling the middle of the window."""
    P: dict = {}

    def build(self) -> None:
        p = self.P
        tx = tex(p.get('tex', 'circle'))
        n = self.n(p.get('n', 6))
        for i in range(n):
            s = p.get('size', 12)
            try:
                w = self.img(position=(-30, -30), size=(s, s), texture=tx,
                             color=(1, 1, 1), opacity=0.8)
            except Exception:
                break
            self.items.append({'w': w, 'a': 6.283 * i / n, 'i': i,
                               'k': 1.0 + 0.0 * i})

    def tick(self, t: float, hue: float) -> None:
        p = self.P
        cx, cy = self.W / 2.0, self.H / 2.0
        rx = (self.W / 2.0 - 40) * p.get('rx', 0.9)
        ry = ((self.W if self.shape == 2 else self.H) / 2.0 - 40) * \
            p.get('ry', 0.9)
        sp = p.get('sp', 0.8)
        s = p.get('size', 12)
        for it in self.items:
            a = it['a'] + t * sp * (1 if it['i'] % 2 == 0 or
                                     not p.get('alt') else -1)
            r = 1.0 + p.get('wob', 0.0) * math.sin(t * 2 + it['i'])
            _ie(it['w'], position=(cx + math.cos(a) * rx * r - s / 2,
                                   cy + math.sin(a) * ry * r - s / 2),
                color=_fx_color(p, hue, it['i'] / max(1, len(self.items))),
                opacity=0.5 + 0.4 * math.sin(a * 2 + t))


class _Snake(Layer):
    """A chain of dots riding a moving sine wave."""
    P: dict = {}

    def build(self) -> None:
        p = self.P
        tx = tex('circle')
        for i in range(self.n(p.get('n', 22))):
            s = p.get('size', 9) * (0.6 + 0.4 * (i % 5) / 4.0)
            try:
                w = self.img(position=(-20, -20), size=(s, s), texture=tx,
                             color=(1, 1, 1), opacity=0.8)
            except Exception:
                break
            self.items.append({'w': w, 'i': i, 's': s})

    def tick(self, t: float, hue: float) -> None:
        p = self.P
        n = len(self.items)
        yc = self.H * p.get('y', 0.5)
        amp = self.H * p.get('amp', 0.12)
        for it in self.items:
            u = it['i'] / max(1.0, n - 1.0)
            x = 24 + u * (self.W - 48)
            y = yc + math.sin(u * p.get('freq', 9) + t * p.get('sp', 3)) * amp
            if not self.inside(x, y, 6):
                _ie(it['w'], opacity=0)
                continue
            _ie(it['w'], position=(x - it['s'] / 2, y - it['s'] / 2),
                color=rainbow(hue + u, 0.6, 1.0), opacity=0.85)


class _TextFall(Layer):
    """Falling / rising glyphs (binary, notes, letters, ...)."""
    P: dict = {}

    def build(self) -> None:
        p = self.P
        chars = p.get('chars', '01')
        lo, hi = p.get('size', (0.5, 0.9))
        for i in range(self.n(p.get('n', 14))):
            x, y = self.rand_xy(10)
            sc = random.uniform(lo, hi)
            h = random.random()
            try:
                w = self.txt(position=(x, y), text=random.choice(chars),
                             scale=sc, color=_fx_color(p, 0.0, h))
            except Exception:
                break
            self.items.append({'w': w, 'x': x, 'y': y, 'h': h,
                               'v': random.uniform(*p.get('v', (25, 60))),
                               'ph': random.random() * 6.28})

    def tick(self, t: float, hue: float) -> None:
        p = self.P
        d = p.get('dir', -1)
        chars = p.get('chars', '01')
        step = 0.05 * self.every
        for s in self.items:
            s['y'] += d * s['v'] * step
            kw: dict = {}
            if not self.inside(s['x'], s['y'], -10):
                s['x'], s['y'] = self.top_xy(8) if d < 0 \
                    else self.bottom_xy(8)
                kw['text'] = random.choice(chars)
            kw['position'] = (s['x'] + math.sin(t + s['ph']) *
                              p.get('sway', 4), s['y'])
            if p.get('col', 'rainbow') == 'rainbow':
                kw['color'] = _fx_color(p, hue, s['h'])
            try:
                bui.textwidget(edit=s['w'], **kw)
            except Exception:
                pass


class _Pops(Layer):
    """Circles that pop open at random places and fade."""
    P: dict = {}

    def build(self) -> None:
        p = self.P
        tx = tex(p.get('tex', 'circleOutline'))
        for i in range(self.n(p.get('n', 8))):
            try:
                w = self.img(position=(-40, -40), size=(4, 4), texture=tx,
                             color=(1, 1, 1), opacity=0)
            except Exception:
                break
            self.items.append({'w': w, 'age': random.random(), 'x': 0.0,
                               'y': 0.0, 'h': random.random(),
                               'sp': random.uniform(0.4, 0.9)})
            self._respawn(self.items[-1])

    def _respawn(self, s: dict) -> None:
        s['x'], s['y'] = self.rand_xy(30)
        s['age'] = 0.0
        s['h'] = random.random()

    def tick(self, t: float, hue: float) -> None:
        mx = self.P.get('max', 70)
        for s in self.items:
            s['age'] += 0.05 * self.every * s['sp']
            if s['age'] >= 1.0:
                self._respawn(s)
            z = 6 + mx * s['age']
            _ie(s['w'], position=(s['x'] - z / 2, s['y'] - z / 2),
                size=(z, z), opacity=0.8 * (1.0 - s['age']),
                color=rainbow(hue + s['h'], 0.55, 1.0))


class _Checker(Layer):
    """A grid of tiles that light up in travelling waves."""
    P: dict = {}

    def build(self) -> None:
        tx = tex('softRect')
        cols = self.P.get('cols', 9)
        rows = self.P.get('rows', 6)
        cw, ch = self.W / cols, self.H / rows
        for r in range(rows):
            for c in range(cols):
                x, y = c * cw + cw / 2, r * ch + ch / 2
                if not self.inside(x, y, 8):
                    continue
                try:
                    w = self.img(position=(x - cw * 0.4, y - ch * 0.4),
                                 size=(cw * 0.8, ch * 0.8), texture=tx,
                                 color=(1, 1, 1), opacity=0)
                except Exception:
                    return
                self.items.append({'w': w, 'c': c, 'r': r})

    def tick(self, t: float, hue: float) -> None:
        sp = self.P.get('sp', 2.0)
        for s in self.items:
            k = math.sin(t * sp + (s['c'] + s['r']) * 0.7)
            _ie(s['w'], opacity=max(0.0, k) * 0.2,
                color=rainbow(hue + (s['c'] + s['r']) * 0.05, 0.6, 1.0))


class CornersLayer(Layer):
    """Coloured glows breathing in the four corners."""
    key, label, icon, every = 'corners', 'corner glow', 'glow', 2

    def build(self) -> None:
        tx = tex('circle')
        for i, (x, y) in enumerate(((0, 0), (self.W, 0), (0, self.H),
                                    (self.W, self.H))):
            s = min(self.W, self.H) * 0.55
            try:
                w = self.img(position=(x - s / 2, y - s / 2), size=(s, s),
                             texture=tx, color=(1, 1, 1), opacity=0.1)
            except Exception:
                break
            self.items.append({'w': w, 'i': i, 's': s, 'x': x, 'y': y})

    def tick(self, t: float, hue: float) -> None:
        for s in self.items:
            z = s['s'] * (0.9 + 0.12 * math.sin(t * 1.3 + s['i']))
            _ie(s['w'], size=(z, z),
                position=(s['x'] - z / 2, s['y'] - z / 2),
                opacity=0.12 + 0.06 * math.sin(t * 2 + s['i']),
                color=rainbow(hue + s['i'] * 0.25, 0.8, 1.0))


class TickerLayer(Layer):
    """A scrolling line of text near the bottom (credit + server)."""
    key, label, icon, every = 'ticker', 'ticker', 'title', 1
    shapes = (0, 1)
    trap_ok = False

    def build(self) -> None:
        text = ('   ' + ' • '.join((
            'by ' + CREDIT, 'CRX SQUAD', 'ULTRA PRO MAX',
            'discord.gg/TQg2jf2H3')) + '   ')
        try:
            w = self.txt(position=(0, 46), text=text, scale=0.55,
                         color=(1, 1, 1), h_align='left', maxwidth=2000)
        except Exception:
            return
        self.items.append({'w': w, 'x': float(self.W)})

    def tick(self, t: float, hue: float) -> None:
        for s in self.items:
            s['x'] -= 2.4
            if s['x'] < -700:
                s['x'] = float(self.W)
            try:
                bui.textwidget(edit=s['w'], position=(s['x'], 46),
                               color=rainbow(hue * 2, 0.5, 1.0))
            except Exception:
                pass


class SideBarsLayer(Layer):
    """Equalizer columns dancing on the left and right edges."""
    key, label, icon, every = 'sidebars', 'side bars', 'glow', 2
    shapes = (0, 1)
    trap_ok = False

    def build(self) -> None:
        tx = tex('white')
        for side in (0, 1):
            for i in range(self.n(10)):
                y = 70 + i * (self.H - 140) / 10.0
                x = 3 if side == 0 else self.W - 3
                try:
                    w = self.img(position=(x, y), size=(4, 8), texture=tx,
                                 color=(1, 1, 1), opacity=0.6)
                except Exception:
                    return
                self.items.append({'w': w, 'x': x, 'y': y, 'side': side,
                                   'i': i, 'ph': random.random() * 6})

    def tick(self, t: float, hue: float) -> None:
        for s in self.items:
            ln = 6 + 16 * abs(math.sin(t * 2.2 + s['ph']))
            x = s['x'] if s['side'] == 0 else s['x'] - ln + 4
            _ie(s['w'], size=(ln, 8), position=(x, s['y']),
                color=rainbow(hue + s['i'] * 0.06, 0.7, 1.0))


class SweepLayer(Layer):
    """A thin glowing line sweeping left <-> right."""
    key, label, icon, every = 'sweepv', 'side sweep', 'bolt', 1

    def build(self) -> None:
        for i, wd in enumerate((2, 10)):
            try:
                w = self.img(position=(0, 20), size=(wd, self.H - 40),
                             texture=tex('white' if i == 0 else 'softRect'),
                             color=(1, 1, 1), opacity=0.5 if i == 0 else 0.15)
            except Exception:
                return
            self.items.append({'w': w, 'wd': wd})

    def tick(self, t: float, hue: float) -> None:
        k = 0.5 + 0.5 * math.sin(t * 0.9)
        x = 20 + k * (self.W - 40)
        for s in self.items:
            _ie(s['w'], position=(x - s['wd'] / 2, 20),
                color=rainbow(hue + k, 0.6, 1.0))


def _mk(base: type, key: str, label: str, icon: str, every: int,
        **p: Any) -> type:
    return type(key.capitalize() + 'Layer', (base,),
                {'key': key, 'label': label, 'icon': icon, 'every': every,
                 'P': p, '__doc__': label})


_NEW_LAYERS = [
    _mk(_Fall, 'coins', 'gold coins', 'spark', 2, n=18, size=(5, 10),
        col=(1.0, 0.82, 0.2), v=(30, 70), sway=10, twinkle=True),
    _mk(_Fall, 'ash', 'ash rising', 'moon', 2, n=26, size=(2, 5),
        col=(0.75, 0.75, 0.8), v=(10, 28), dir=1, sway=12),
    _mk(_Fall, 'neonrain', 'neon rain', 'bolt', 1, n=22, size=(2, 3),
        ay=7.0, v=(90, 160), tex='white', col='rainbow', sat=0.8),
    _mk(_Fall, 'fizz', 'fizz bubbles', 'spark', 2, n=30, size=(2, 6),
        col=(0.85, 0.95, 1.0), v=(40, 90), dir=1, sway=6, twinkle=True),
    _mk(_Fall, 'glitter', 'glitter', 'spark', 2, n=34, size=(2, 5),
        col='rainbow', v=(30, 80), sway=8, twinkle=True, sat=0.7),
    _mk(_Fall, 'drift', 'side drift', 'rainbow', 2, n=24, size=(3, 7),
        col='rainbow', v=(20, 60), vx=1.0, dir=0, sway=14),
    _mk(_Fall, 'jelly', 'jelly orbs', 'glow', 2, n=8, size=(26, 54),
        col='rainbow', v=(8, 20), dir=1, op=(0.08, 0.2), sat=0.6,
        animcol=True, sway=16),
    _mk(_Fall, 'meteors', 'meteors', 'bolt', 1, n=6, size=(3, 6),
        col=(1.0, 0.9, 0.7), v=(120, 220), vx=-0.5, dir=-1),
    _mk(_Fall, 'streamers', 'streamers', 'rainbow', 2, n=16, size=(3, 4),
        ay=6.0, tex='white', col='rainbow', v=(18, 40), sway=14, sat=0.85),
    _mk(_Fall, 'lanterns', 'lanterns', 'glow', 2, n=7, size=(14, 24),
        tex='softRect', col=(1.0, 0.65, 0.2), v=(8, 20), dir=1,
        op=(0.25, 0.5), sway=10, twinkle=True),
    _mk(_Twinkle, 'twinkle', 'twinkle', 'spark', 2, n=40, size=(3, 6),
        grow=0.8),
    _mk(_Twinkle, 'neondots', 'neon dots', 'glow', 2, n=14, size=(10, 22),
        grow=0.6, sat=0.9),
    _mk(_Twinkle, 'diamonds', 'diamonds', 'spark', 3, n=10, size=(12, 24),
        tex='softRect', grow=0.7, sat=0.45),
    _mk(_Satellites, 'satellites', 'satellites', 'planet', 1, n=6, size=12,
        sp=0.8),
    _mk(_Satellites, 'halo', 'halo ring', 'glow', 1, n=28, size=7, sp=0.5,
        rx=1.0, ry=1.0),
    _mk(_Satellites, 'swarm', 'swarm', 'spark', 1, n=14, size=8, sp=1.3,
        rx=0.7, ry=0.7, wob=0.25, alt=True),
    _mk(_Snake, 'snake', 'wave snake', 'waves', 1, n=24, size=10, y=0.5,
        amp=0.14),
    _mk(_Snake, 'snake2', 'low wave', 'waves', 1, n=30, size=8, y=0.18,
        amp=0.05, freq=14, sp=4),
    _mk(_TextFall, 'binary', 'binary rain', 'code', 3, n=18, chars='01',
        col=(0.2, 1.0, 0.45), size=(0.5, 0.8)),
    _mk(_TextFall, 'notes', 'music notes', 'sound', 3, n=12,
        chars='♪♫', col='rainbow', size=(0.8, 1.3), dir=1),
    _mk(_TextFall, 'starfall', 'star symbols', 'star', 3, n=12,
        chars='★✶✦', col='rainbow', size=(0.6, 1.1)),
    _mk(_TextFall, 'letters', 'letter rain', 'title', 3, n=16,
        chars='ABCDEFGHIJKLMNOPQRSTUVWXYZ', col='rainbow', size=(0.5, 0.9),
        dir=1),
    _mk(_TextFall, 'mathrain', 'math rain', 'code', 3, n=14,
        chars='+-×÷=%$#@', col=(0.5, 0.85, 1.0), size=(0.6, 1.0)),
    _mk(_TextFall, 'flowers', 'flowers', 'spark', 3, n=10,
        chars='✿❀❁', col='rainbow', size=(0.9, 1.4)),
    _mk(_Pops, 'pops', 'ring pops', 'spark', 2, n=8, max=70),
    _mk(_Pops, 'bigpops', 'big pops', 'glow', 2, n=4, max=190),
    _mk(_Checker, 'checker', 'tile waves', 'grid', 3, cols=9, rows=6),
    _mk(_Checker, 'tiles2', 'fine tiles', 'grid', 3, cols=16, rows=11,
        sp=3.0),
    CornersLayer, TickerLayer, SideBarsLayer, SweepLayer,
]


LAYER_CLASSES = [WashLayer, AuroraLayer, WavesLayer, EqualizerLayer,
                 CoreLayer, RingsLayer, StarsLayer, SpiralLayer,
                 BubblesLayer, SnowLayer, PetalsLayer, FirefliesLayer,
                 HeartsLayer, MatrixLayer, ConfettiLayer, SparklesLayer,
                 ShineLayer, FireworksLayer, CometsLayer, OrbitLayer,
                 FlashLayer, BokehLayer, RainLayer, RipplesLayer,
                 LasersLayer, GlitchLayer, PrismLayer, GridLayer,
                 HelixLayer, WarpLayer, ScanLayer, BlobsLayer,
                 VortexLayer, BalloonsLayer, EmbersLayer, PlanetsLayer,
                 BarsLayer, BorderLayer, TitleLayer, TabsLayer] + _NEW_LAYERS
LAYER_BY_KEY = {c.key: c for c in LAYER_CLASSES}


# ---------------------------------------------------------------------
#  popups
# ---------------------------------------------------------------------
def _ui_scale_for_popup() -> float:
    uiscale = bui.app.ui_v1.uiscale
    return (1.5 if uiscale is bui.UIScale.SMALL else
            1.2 if uiscale is bui.UIScale.MEDIUM else 1.0)


class Popup:
    """A small rounded floating menu: title, subtitle, grid of buttons."""

    def __init__(self, title: str, rows: list[tuple], subtitle: str = '',
                 theme: str = 'violet'):
        cols = 2 if len(rows) > 8 else 1
        per_col = (len(rows) + cols - 1) // cols
        bw = 330
        width = 30 + cols * (bw + 10)
        height = 120 + per_col * 46 + (24 if subtitle else 0)
        th = THEMES.get(theme, THEMES['violet'])

        self._root = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(width, height), scale=_ui_scale_for_popup(),
            transition='in_scale', background=False,
            on_outside_click_call=self.close, on_cancel_call=self.close)
        RR(self._root, 0, 0, width, height, 22, rainbow(0.78))
        RR(self._root, 4, 4, width - 8, height - 8, 19, th['bg'])
        bui.textwidget(parent=self._root, position=(width / 2, height - 32),
                       size=(0, 0), h_align='center', v_align='center',
                       text=short(title, 36), scale=1.1,
                       color=(1.0, 0.85, 1.0), maxwidth=width - 40)
        top = height - 62
        if subtitle:
            bui.textwidget(parent=self._root, position=(width / 2, top),
                           size=(0, 0), h_align='center', v_align='center',
                           text=short(subtitle, 60), scale=0.65,
                           color=(0.8, 0.8, 0.9), maxwidth=width - 40)
            top -= 24
        for i, row in enumerate(rows):
            label, call, color = (list(row) + [None, None])[:3]
            col = i // per_col
            r = i % per_col
            bui.buttonwidget(
                parent=self._root,
                position=(20 + col * (bw + 10), top - 44 - r * 46),
                size=(bw, 40), label=label, autoselect=True,
                color=color or th['btn'], textcolor=(1, 1, 1),
                text_scale=0.85, button_type='square',
                on_activate_call=bui.Call(self._run, call))
        bui.buttonwidget(parent=self._root, position=(width / 2 - 60, 14),
                         size=(120, 36), label=ic('close') + 'close',
                         autoselect=True, color=th['off'],
                         textcolor=(1, 1, 1), button_type='square',
                         on_activate_call=self.close)

    def _run(self, call: Callable | None) -> None:
        self.close()
        if call is not None:
            try:
                call()
            except Exception:
                say('action failed', (1.0, 0.4, 0.4))

    def close(self) -> None:
        try:
            if self._root:
                bui.containerwidget(edit=self._root, transition='out_scale')
        except Exception:
            pass


class InputPopup:
    """A small popup with one text box (notes, macros...)."""

    def __init__(self, title: str, initial: str,
                 on_ok: Callable[[str], None], theme: str = 'violet',
                 max_chars: int = 100):
        th = THEMES.get(theme, THEMES['violet'])
        width, height = 460, 180
        self._on_ok = on_ok
        self._root = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(width, height), scale=_ui_scale_for_popup(),
            transition='in_scale', background=False,
            on_outside_click_call=self.close, on_cancel_call=self.close)
        RR(self._root, 0, 0, width, height, 22, rainbow(0.78))
        RR(self._root, 4, 4, width - 8, height - 8, 19, th['bg'])
        bui.textwidget(parent=self._root, position=(width / 2, height - 28),
                       size=(0, 0), h_align='center', v_align='center',
                       text=short(title, 40), scale=1.0,
                       color=(1.0, 0.85, 1.0), maxwidth=width - 30)
        self._input = bui.textwidget(
            parent=self._root, position=(20, 80), size=(width - 40, 44),
            editable=True, text=initial, description=title,
            max_chars=max_chars, h_align='left', v_align='center',
            color=(1, 1, 1), maxwidth=width - 60, padding=4)
        bui.buttonwidget(parent=self._root, position=(20, 18),
                         size=(200, 44), label=ic('save') + 'save',
                         autoselect=True, color=th['on'],
                         textcolor=(1, 1, 1), button_type='square',
                         on_activate_call=self._ok)
        bui.buttonwidget(parent=self._root, position=(240, 18),
                         size=(200, 44), label=ic('close') + 'cancel',
                         autoselect=True, color=th['off'],
                         textcolor=(1, 1, 1), button_type='square',
                         on_activate_call=self.close)

    def _ok(self) -> None:
        try:
            text = bui.textwidget(query=self._input)
        except Exception:
            text = ''
        self.close()
        try:
            self._on_ok(text)
        except Exception:
            say('action failed', (1.0, 0.4, 0.4))

    def close(self) -> None:
        try:
            if self._root:
                bui.containerwidget(edit=self._root, transition='out_scale')
        except Exception:
            pass


# ---------------------------------------------------------------------
#  discord, reply, icon picker
# ---------------------------------------------------------------------
def discord_url(fx: dict) -> str:
    url = str(fx.get('discord') or DISCORD_URL or '').strip()
    if url and not url.lower().startswith(('http://', 'https://')):
        url = 'https://' + url
    return url


def open_discord(fx: dict) -> None:
    url = discord_url(fx)
    if not url:
        say('set your discord link first (discord -> set link)',
            (1.0, 0.8, 0.4))
        return
    try:
        bui.open_url(url)
        say('opening discord...', (0.6, 0.7, 1.0))
    except Exception:
        copy_text(url, 'discord link')


def reply_lines(sender: str, body: str, text: str,
                quote: bool = True) -> list[str]:
    """The chat lines a reply turns into: the quote, then the answer."""
    sender = sender.strip()
    lines = []
    if quote:
        lines.append(short('\u21aa ' + short(sender, 16) + ': ' +
                           body.strip(), 100))
    lines.append(short('@' + sender + ' ' + text.strip(), 100)
                 if sender else text.strip()[:100])
    return lines


def send_reply(sender: str, body: str, text: str, fx: dict) -> bool:
    """Send the reply as two messages (quote + answer), 1.3 s apart."""
    if not text.strip():
        return False
    lines = reply_lines(sender, body, apply_text_fx(text, fx),
                        bool(fx.get('quote', True)))
    for i, line in enumerate(lines):
        if i == 0:
            send_chat(line)
        else:
            bui.apptimer(1.3 * i, bui.Call(send_chat, line))
    return True


class ReplyWindow:
    """Reply to one chat message: shows it, asks for the answer, then
    sends the quote line and the answer as two messages."""

    def __init__(self, sender: str, body: str, fx: dict,
                 theme: str = 'violet'):
        th = THEMES.get(theme, THEMES['violet'])
        self.sender, self.body, self.fx, self.th = sender, body, fx, th
        width, height = 600, 330
        self._root = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(width, height), scale=_ui_scale_for_popup(),
            transition='in_scale', background=False,
            on_outside_click_call=self.close, on_cancel_call=self.close)
        RR(self._root, 0, 0, width, height, 24, rainbow(0.62))
        RR(self._root, 4, 4, width - 8, height - 8, 21, th['bg'])
        bui.textwidget(parent=self._root, position=(width / 2, height - 30),
                       size=(0, 0), h_align='center', v_align='center',
                       text=ic('reply') + 'reply to ' + short(sender, 24),
                       scale=1.15, color=(1.0, 0.85, 1.0),
                       maxwidth=width - 40)
        RR(self._root, 20, height - 112, width - 40, 56, 12,
           tuple(c * 0.4 for c in th['bg']))
        bui.textwidget(parent=self._root, position=(32, height - 84),
                       size=(0, 0), h_align='left', v_align='center',
                       text='\u21aa ' + short(sender, 18) + ': ' +
                       short(body, 70), scale=0.78, color=(0.85, 0.95, 1.0),
                       maxwidth=width - 66)
        bui.textwidget(parent=self._root, position=(24, height - 140),
                       size=(0, 0), h_align='left', v_align='center',
                       text='your reply:', scale=0.7,
                       color=(0.85, 0.85, 1.0))
        self._input = bui.textwidget(
            parent=self._root, position=(20, height - 196),
            size=(width - 40, 46), editable=True, text='',
            description='reply', max_chars=90, h_align='left',
            v_align='center', color=(1, 1, 1), maxwidth=width - 60,
            padding=4)
        self._quote_btn = bui.buttonwidget(
            parent=self._root, position=(20, height - 250),
            size=(width - 40, 38), autoselect=True, button_type='square',
            label='', color=th['btn'], textcolor=(1, 1, 1), text_scale=0.75,
            on_activate_call=self._toggle_quote)
        self._paint_quote()
        bui.buttonwidget(parent=self._root, position=(20, 18),
                         size=(width // 2 - 30, 46),
                         label=ic('send') + 'SEND REPLY', autoselect=True,
                         color=th['on'], textcolor=(1, 1, 1),
                         button_type='square', on_activate_call=self._ok)
        bui.buttonwidget(parent=self._root, position=(width // 2 + 10, 18),
                         size=(width // 2 - 30, 46),
                         label=ic('close') + 'cancel', autoselect=True,
                         color=th['off'], textcolor=(1, 1, 1),
                         button_type='square', on_activate_call=self.close)

    def _paint_quote(self) -> None:
        on = bool(self.fx.get('quote', True))
        try:
            bui.buttonwidget(
                edit=self._quote_btn,
                label=('2 messages: quote line + your reply   [ON]' if on
                       else 'only your reply (1 message)   [quote off]'),
                color=self.th['on'] if on else self.th['btn'])
        except Exception:
            pass

    def _toggle_quote(self) -> None:
        self.fx['quote'] = not self.fx.get('quote', True)
        save_fx(self.fx)
        self._paint_quote()

    def _ok(self) -> None:
        try:
            text = bui.textwidget(query=self._input)
        except Exception:
            text = ''
        if not text.strip():
            say('write your reply first', (1.0, 0.8, 0.4))
            return
        self.close()
        send_reply(self.sender, self.body, text, self.fx)

    def close(self) -> None:
        try:
            if self._root:
                bui.containerwidget(edit=self._root, transition='out_scale')
        except Exception:
            pass


class IconPicker:
    """Every game icon (and more) in one big window. Tap an icon to
    collect it, then SEND it to the chat or ADD it to your message box.
    'tap = send' mode sends each icon right away."""

    PER_ROW = 13

    def __init__(self, win: Any, theme: str = 'violet'):
        self.win = win
        th = THEMES.get(theme, THEMES['violet'])
        self.th = th
        self.cat = 'game'
        self.buffer = ''
        self.instant = False
        self.cells: list = []
        width, height = 800, 640
        self._root = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(width, height), scale=_ui_scale_for_popup() * 0.8,
            transition='in_scale', background=False,
            on_outside_click_call=self.close, on_cancel_call=self.close)
        RR(self._root, 0, 0, width, height, 26, rainbow(0.1))
        RR(self._root, 4, 4, width - 8, height - 8, 23, th['bg'])
        self._title = bui.textwidget(
            parent=self._root, position=(width / 2, height - 30),
            size=(0, 0), h_align='center', v_align='center',
            text=ic('icons') + 'ALL ICONS  -  by ' + CREDIT, scale=1.25,
            color=(1.0, 0.85, 1.0))
        cs = bui.hscrollwidget(parent=self._root, position=(16, height - 76),
                               size=(width - 32, 34), border_opacity=0.2,
                               highlight=False)
        cw = 8 + len(ICON_CATEGORIES) * 84
        cc = bui.containerwidget(parent=cs, size=(cw, 28), background=False)
        self._cat_btns: dict = {}
        for i, cat in enumerate(ICON_CATEGORIES):
            self._cat_btns[cat] = bui.buttonwidget(
                parent=cc, position=(4 + i * 84, 1), size=(80, 26),
                label=cat, autoselect=True, button_type='square',
                color=(0.30, 0.20, 0.50), textcolor=(1, 1, 1),
                text_scale=0.65,
                on_activate_call=bui.Call(self.set_cat, cat))
        self._count = bui.textwidget(
            parent=self._root, position=(24, height - 94), size=(0, 0),
            h_align='left', v_align='center', text='', scale=0.62,
            color=(0.8, 0.8, 0.95))
        self._scroll = bui.scrollwidget(
            parent=self._root, position=(16, 170), size=(width - 32,
                                                          height - 276),
            border_opacity=0.3)
        self._grid: Any = None
        # message being built
        RR(self._root, 16, 108, width - 32, 50, 12,
           tuple(c * 0.4 for c in th['bg']))
        self._preview = bui.textwidget(
            parent=self._root, position=(28, 133), size=(0, 0),
            h_align='left', v_align='center', text='', scale=0.95,
            color=(1, 1, 1), maxwidth=width - 60)
        y = 52
        bw = (width - 32 - 5 * 8) // 6
        specs = [
            (ic('send') + 'SEND', self.send, th['on']),
            ('add to box', self.add_to_box, None),
            ('undo', self.undo, None),
            ('clear', self.clear, th['off']),
            ('copy', self.copy, None),
            ('tap=ask', self.toggle_instant, None),
        ]
        self._btns: list = []
        for i, (label, call, color) in enumerate(specs):
            self._btns.append(bui.buttonwidget(
                parent=self._root, position=(16 + i * (bw + 8), y),
                size=(bw, 44), label=label, autoselect=True,
                button_type='square', color=color or th['btn'],
                textcolor=(1, 1, 1), text_scale=0.8, on_activate_call=call))
        bui.buttonwidget(parent=self._root, position=(width / 2 - 70, 6),
                         size=(140, 38), label=ic('close') + 'close',
                         autoselect=True, color=th['off'],
                         textcolor=(1, 1, 1), button_type='square',
                         on_activate_call=self.close)
        self.set_cat('game')
        self._show()

    # ---- grid
    def set_cat(self, cat: str) -> None:
        self.cat = cat
        for c, b in self._cat_btns.items():
            try:
                bui.buttonwidget(edit=b, color=(0.70, 0.30, 0.90)
                                 if c == cat else (0.30, 0.20, 0.50))
            except Exception:
                pass
        icons = build_palette(cat)
        try:
            if self._grid is not None:
                self._grid.delete()
        except Exception:
            pass
        art = cat == 'art'
        cw = 150 if art else 52
        per = 4 if art else self.PER_ROW
        rows = max(1, (len(icons) + per - 1) // per)
        rh = 40
        width = 8 + per * (cw + 4)
        self._grid = bui.containerwidget(
            parent=self._scroll, size=(width, rows * rh + 8),
            background=False)
        _te(self._count, text=cat + ': ' + str(len(icons)) + ' icons')
        if not icons:
            bui.textwidget(parent=self._grid, position=(10, 10),
                           size=(0, 0), h_align='left', v_align='center',
                           text='nothing here yet - use some icons first',
                           scale=0.8, color=(0.8, 0.8, 0.9))
            return
        for i, icon in enumerate(icons):
            r, c = divmod(i, per)
            try:
                bui.buttonwidget(
                    parent=self._grid,
                    position=(4 + c * (cw + 4), rows * rh - (r + 1) * rh + 6),
                    size=(cw, rh - 4), label=icon, autoselect=True,
                    color=(0.30, 0.20, 0.50), textcolor=(1, 1, 1),
                    text_scale=0.55 if art else 0.95,
                    button_type='square',
                    on_activate_call=bui.Call(self.pick, icon))
            except Exception:
                break

    # ---- actions
    def _alive(self) -> bool:
        try:
            return bool(self._root) and self._root.exists()
        except Exception:
            return False

    def pick(self, icon: str) -> None:
        push_recent(icon)
        if self.win.fx.get('sounds'):
            play('click01')
        if self.instant:
            send_chat(icon)
            return
        if len(self.buffer) + len(icon) <= 100:
            self.buffer += icon
        else:
            say('message is full (100 characters)', (1.0, 0.8, 0.4))
        self._show()

    def _show(self) -> None:
        _te(self._preview, text=self.buffer or
            ('tap an icon...' if not self.instant
             else 'TAP = SEND: every icon you tap goes to the chat'))

    def send(self) -> None:
        if not self.buffer.strip():
            say('tap some icons first', (1.0, 0.8, 0.4))
            return
        send_chat(self.buffer)
        self.buffer = ''
        self._show()

    def add_to_box(self) -> None:
        if self.buffer:
            self.win.insert_text(self.buffer)
            self.buffer = ''
            self._show()
        self.close()

    def undo(self) -> None:
        self.buffer = self.buffer[:-1]
        self._show()

    def clear(self) -> None:
        self.buffer = ''
        self._show()

    def copy(self) -> None:
        if self.buffer:
            copy_text(self.buffer, 'icons')

    def toggle_instant(self) -> None:
        self.instant = not self.instant
        try:
            bui.buttonwidget(edit=self._btns[5],
                             label='tap=SEND' if self.instant else 'tap=ask',
                             color=self.th['on'] if self.instant
                             else self.th['btn'])
        except Exception:
            pass
        self._show()

    def close(self) -> None:
        try:
            if self._root:
                bui.containerwidget(edit=self._root, transition='out_scale')
        except Exception:
            pass


# ---------------------------------------------------------------------
#  side window: server info + players
# ---------------------------------------------------------------------
BAN_CHOICES = [('kick only', 0), ('ban 5 minutes', 300),
               ('ban 1 hour', 3600), ('ban 1 day', 86400)]


def kick_or_ban(client_id: Any, seconds: int) -> bool:
    """Ask the game to remove a client (works for the host / admins)."""
    try:
        cid = int(client_id)
    except Exception:
        return False
    try:
        if seconds > 0:
            try:
                bs.disconnect_client(cid, ban_time=int(seconds))
            except TypeError:
                bs.disconnect_client(cid)
        else:
            bs.disconnect_client(cid)
        return True
    except Exception:
        return False


class InfoPanel:
    """A second window beside the chat: everything about the server you
    are in ('server' tab) and the people in it ('players' tab)."""

    PW, PH = 320, 640                      # tall and narrow, on the LEFT
    BARS = 24

    def __init__(self, win: Any):
        self.win = win
        self.fx = win.fx
        self.th = win._theme()
        self.tab = 'server'
        self.selected: set = set()
        self._sig: Any = None
        self._body: Any = None
        self._border: Any = None
        self._texts: list = []
        self._closed = False
        self._hue = 0.0
        self._n = 0
        self._auto_t = 0.0
        scale = self._scale()
        self._root = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(self.PW, self.PH), scale=scale, background=False,
            stack_offset=self._offset(), transition='in_scale')
        self._border = RR(self._root, 0, 0, self.PW, self.PH, 22,
                          rainbow(0.0))
        RR(self._root, 4, 4, self.PW - 8, self.PH - 8, 19, self.th['bg'])
        bui.textwidget(parent=self._root, position=(16, self.PH - 26),
                       size=(0, 0), h_align='left', v_align='center',
                       text='SERVER INFO', scale=0.95,
                       color=(1.0, 0.95, 0.8), maxwidth=self.PW - 90)
        self._btn(self._root, self.PW - 56, self.PH - 46, 44, 36, 'x',
                  self.close, self.th['off'], 1.0)
        self._tab_btns: dict = {}
        for i, (key, label) in enumerate((('server', 'server'),
                                          ('players', 'players'))):
            self._tab_btns[key] = self._btn(
                self._root, 14 + i * 152, self.PH - 92, 146, 38, label,
                bui.Call(self.show, key), self.th['btn'], 0.8)
        self._timer = bui.AppTimer(0.5, self._tick, repeat=True)
        self.show('server')

    # ---- geometry
    def _scale(self) -> float:
        idx = int(self.fx.get('size', 1)) % len(WIN_SCALES)
        return self.win._base_scale * WIN_SCALES[idx] / 0.78 * 0.92

    def _offset(self) -> tuple:
        w = self.win
        main_half = w.W * w._win_scale() / 2.0
        side_half = self.PW * self._scale() / 2.0
        d = 1.0 if self.fx.get('mirror') else -1.0     # default: LEFT
        ox, oy = w._offset()
        return (ox + d * (main_half + side_half + 6.0), oy)

    def reposition(self) -> None:
        try:
            bui.containerwidget(edit=self._root, scale=self._scale(),
                                stack_offset=self._offset())
        except Exception:
            pass

    # ---- small helpers
    def _btn(self, parent: Any, x: float, y: float, w: float, h: float,
             label: str, call: Callable, color: Sequence[float] | None,
             scale: float = 0.7) -> Any:
        name = auto_icon_name(label)
        glyph = (ic(name) if name else '') or fallback_glyph(label)
        return bui.buttonwidget(
            parent=parent, position=(x, y), size=(w, h),
            label=glyph + label, autoselect=True,
            color=tuple(color) if color else self.th['btn'],
            textcolor=(1, 1, 1), text_scale=scale * 1.15,
            button_type='square', on_activate_call=self._wrap(call))

    def _wrap(self, call: Callable) -> Callable:
        def run() -> None:
            if self.fx.get('sounds'):
                play('click01')
            try:
                call()
            except Exception:
                say('something went wrong', (1.0, 0.4, 0.4))
        return run

    def _text(self, x: float, y: float, text: str, scale: float = 0.75,
              color: Sequence[float] = (1, 1, 1), align: str = 'left',
              maxw: float = 400) -> Any:
        return bui.textwidget(
            parent=self._body, position=(x, y), size=(0, 0),
            h_align=align, v_align='center', text=text, scale=scale,
            color=tuple(color), maxwidth=maxw)

    def _alive(self) -> bool:
        try:
            return not self._closed and bool(self._root) and \
                self._root.exists()
        except Exception:
            return False

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        self._timer = None
        try:
            if self.win._info is self:
                self.win._info = None
            self.win.fx['info_open'] = False
            save_fx(self.win.fx)
        except Exception:
            pass
        try:
            bui.containerwidget(edit=self._root, transition='out_scale')
        except Exception:
            pass

    # ---- tabs
    def show(self, tab: str) -> None:
        self.tab = tab
        for key, b in self._tab_btns.items():
            try:
                bui.buttonwidget(edit=b, color=self.th['on']
                                 if key == tab else self.th['btn'])
            except Exception:
                pass
        self._sig = None
        self._rebuild()

    def _signature(self) -> tuple:
        roster = tuple(roster_ingame_name(e) for e in get_roster())
        info = host_info() or {}
        return (self.tab, roster, len(SRV_PING), len(load_friends()),
                tuple(sorted(self.selected)), info.get('name'),
                int(time.time() // 20), len(MODUSERS),
                tuple(sorted(PING_RESULTS.items())))

    def _rebuild(self) -> None:
        sig = self._signature()
        if sig == self._sig:
            return
        self._sig = sig
        try:
            if self._body is not None:
                self._body.delete()
        except Exception:
            pass
        self._body = bui.containerwidget(
            parent=self._root, position=(0, 0), size=(self.PW, self.PH - 96),
            background=False)
        try:
            if self.tab == 'server':
                self._build_server()
            else:
                self._build_players()
        except Exception:
            say('info panel error', (1.0, 0.4, 0.4))

    def _tick(self) -> None:
        if not self._alive() or not self.win._alive():
            self.close()
            return
        self._n += 1
        self._hue = (self._hue + 0.01) % 1.0
        if self._border is not None:
            self._border.set(rainbow(self._hue))
        if self._n % 2 == 0:
            self._rebuild()
        if self.fx.get('auto_ping') and time.time() - self._auto_t > 30.0:
            self._auto_t = time.time()
            measure_server_ping(True)

    # ---- server tab
    def _build_server(self) -> None:
        th = self.th
        info = host_info()
        rec = find_server(info) if info else None
        B = self.PH - 96                      # body height
        PW = self.PW
        if not info:
            self._text(PW / 2, B / 2 + 20, 'not connected', 1.0,
                       (1, 0.8, 0.5), 'center', PW - 20)
            self._text(PW / 2, B / 2 - 14, 'join a server and this fills '
                       'with its info', 0.62, (0.85, 0.85, 1), 'center',
                       PW - 30)
            return
        name = str((rec or {}).get('alias') or info.get('name') or '?')
        real = str(info.get('name') or '?')
        addr = str(info.get('address') or '')
        port = info.get('port')
        self._text(PW / 2, B - 22, short(name, 26), 1.05,
                   (1.0, 0.95, 0.7), 'center', PW - 20)
        if rec and rec.get('alias'):
            self._text(PW / 2, B - 44, '(' + short(real, 30) + ')', 0.55,
                       (0.75, 0.85, 1), 'center', PW - 20)
        self._text(PW / 2, B - 62,
                   (addr + (':' + str(port) if port else '')
                    if addr else 'no address'),
                   0.58, (0.75, 0.85, 1), 'center', PW - 20)
        y = B - 108
        for i, (lab, call, col) in enumerate((
                ('copy name', bui.Call(copy_text, name, 'server name'), None),
                ('copy addr', bui.Call(copy_text, addr + (
                    ':' + str(port) if port else ''), 'address'), None),
                ('rename', self._rename, th['on']))):
            self._btn(self._body, 12 + i * 100, y, 96, 38, lab, call, col,
                      0.55)
        roster = get_roster()
        mine = [e for e in roster
                if not is_me(roster_ingame_name(e))
                and not is_me(roster_account_name(e))]
        friends_here = sum(1 for e in mine
                           if any(is_friend(n) for n in
                                  roster_all_names(e)))
        count = int((rec or {}).get('count', 1))
        secs = int((rec or {}).get('secs', 0))
        here = time.time() - STATS.get('joined', time.time())
        lines = [
            ('first joined', fmt_date(float((rec or {}).get('first', 0)))),
            ('last joined', fmt_date(float((rec or {}).get('last', 0)))),
            ('times joined', str(count)),
            ('time here', fmt_secs(here)),
            ('all visits', fmt_secs(secs + here)),
            ('players now', str(len(roster))),
            ('friends here', str(friends_here)),
            ('with plugin', str(len(MODUSERS))),
        ]
        for i, (k, v) in enumerate(lines):
            c, r = divmod(i, 4)
            x = 14 + c * (PW // 2)
            yy = B - 142 - r * 30
            self._text(x, yy, k, 0.48, (0.8, 0.8, 1), 'left', PW // 2 - 14)
            self._text(x, yy - 14, v, 0.6, (1, 1, 1), 'left',
                       PW // 2 - 14)
        # ping bars
        y0 = 94
        self._text(14, y0 + 124, 'PING', 0.8, (1, 0.9, 1), 'left', 60)
        if SRV_PING:
            last = SRV_PING[-1][1]
            avg = sum(m for _, m in SRV_PING) / len(SRV_PING)
            self._text(PW - 12, y0 + 124, str(int(last)) + ' ms  (avg ' +
                       str(int(avg)) + ')', 0.7, ping_color(last), 'right',
                       220)
        else:
            self._text(PW - 12, y0 + 124, 'press measure', 0.6,
                       (0.8, 0.8, 0.9), 'right', 200)
        area_w, area_h = PW - 24, 90
        RR(self._body, 12, y0 + 20, area_w, area_h, 8,
           tuple(c * 0.45 for c in th['bg']))
        samples = SRV_PING[-self.BARS:]
        bw = area_w / float(self.BARS)
        for i, (_, ms) in enumerate(samples):
            h = max(6.0, min(area_h - 6, ms / 600.0 * (area_h - 6)))
            try:
                bui.imagewidget(
                    parent=self._body,
                    position=(12 + (self.BARS - len(samples) + i) * bw + 1,
                              y0 + 23),
                    size=(bw - 2, h), texture=tex('white'),
                    color=ping_color(ms))
            except Exception:
                pass
        for i, (col, lab) in enumerate(((ping_color(1), 'fast'),
                                        (ping_color(200), 'medium'),
                                        (ping_color(999), 'high'))):
            bui.imagewidget(parent=self._body,
                            position=(16 + i * 100, y0 + 2), size=(12, 12),
                            texture=tex('white'), color=col)
            self._text(34 + i * 100, y0 + 8, lab, 0.55, (0.9, 0.9, 1),
                       'left', 70)
        self._btn(self._body, 12, 54, 170, 36, 'measure', self._measure,
                  th['on'], 0.55)
        self._btn(self._body, 186, 54, 160, 36,
                  'auto: ' + ('ON' if self.fx.get('auto_ping') else 'off'),
                  self._toggle_auto, None, 0.55)
        for i, (lab, call) in enumerate((
                ('pin: ' + ('yes' if (rec or {}).get('pin') else 'no'),
                 self._toggle_pin), ('share', self._share),
                ('copy all', self._copy_all))):
            self._btn(self._body, 12 + i * 114, 10, 108, 36, lab, call, None,
                      0.55)

    def _measure(self) -> None:
        if measure_server_ping():
            notify('measuring... (needs your chat line to come back)',
                   (0.7, 0.9, 1.0))

    def _toggle_auto(self) -> None:
        self.fx['auto_ping'] = not self.fx.get('auto_ping', False)
        save_fx(self.fx)
        if self.fx['auto_ping']:
            notify('auto ping: one short [bd7:sp] chat line every 30 s',
                   (1.0, 0.9, 0.5))
        self._sig = None
        self._rebuild()

    def _toggle_pin(self) -> None:
        info = host_info()
        rec = find_server(info)
        update_server(info, pin=not bool((rec or {}).get('pin')))
        self._sig = None
        self._rebuild()

    def _rename(self) -> None:
        info = host_info()
        rec = find_server(info) or {}
        self.win._ask('server nickname (empty = original name)',
                      str(rec.get('alias') or info.get('name') or '')
                      if info else '', self._rename_ok, 40)

    def _rename_ok(self, text: str) -> None:
        info = host_info()
        orig = str((info or {}).get('name') or '')
        text = text.strip()
        update_server(info, alias='' if text == orig else text)
        self._sig = None
        self._rebuild()

    def _info_text(self) -> str:
        info = host_info() or {}
        rec = find_server(info) or {}
        return (str(rec.get('alias') or info.get('name') or '?') + ' - ' +
                str(info.get('address') or '') + ':' +
                str(info.get('port') or '') + ' - players: ' +
                str(len(get_roster())))

    def _share(self) -> None:
        send_chat(short(self._info_text(), 100))

    def _copy_all(self) -> None:
        info = host_info() or {}
        rec = find_server(info) or {}
        lines = [
            'server: ' + str(info.get('name') or '?'),
            'nickname: ' + str(rec.get('alias') or '-'),
            'address: ' + str(info.get('address') or '') + ':' +
            str(info.get('port') or ''),
            'first joined: ' + fmt_date(float(rec.get('first', 0))),
            'times joined: ' + str(rec.get('count', 1)),
            'players: ' + str(len(get_roster())),
        ]
        if SRV_PING:
            lines.append('ping: ' + str(int(SRV_PING[-1][1])) + ' ms')
        copy_text('\n'.join(lines), 'server info')

    # ---- players tab
    def _others(self) -> list[dict]:
        out = []
        for e in get_roster():
            if is_me(roster_ingame_name(e)) or \
                    is_me(roster_account_name(e)):
                continue
            out.append(e)
        return out

    def _build_players(self) -> None:
        th = self.th
        B = self.PH - 96
        PW = self.PW
        others = self._others()
        keys = {norm(roster_ingame_name(e)) for e in others}
        self.selected &= keys
        for lab, x, w, call, col in (
                ('all', 12, 62, self._select_all, None),
                ('none', 78, 62, self._select_none, None),
                ('+ friends', 144, 98, self._friend_selected, th['on']),
                ('+ ALL', 246, 62, self._friend_all, th['on'])):
            self._btn(self._body, x, B - 44, w, 34, lab, call, col, 0.5)
        for lab, x, w, call, col in (
                ('kick / ban', 12, 112, self._ban_menu, th['off']),
                ('scan', 128, 76, scan_for_plugin_users, None),
                ('ping all', 208, 100, send_ping_all, (0.2, 0.55, 0.85))):
            self._btn(self._body, x, B - 84, w, 34, lab, call, col, 0.5)
        self._text(14, B - 106, str(len(others)) + ' players  -  selected: ' +
                   str(len(self.selected)), 0.55, (0.85, 0.85, 1), 'left',
                   PW - 24)
        scroll = bui.scrollwidget(parent=self._body, position=(8, 8),
                                  size=(PW - 16, B - 122),
                                  border_opacity=0.3)
        col = bui.columnwidget(parent=scroll, border=2, margin=0)
        rw = PW - 40
        if not others:
            bui.textwidget(parent=col, size=(rw, 50),
                           text='nobody else here', h_align='left',
                           v_align='center', scale=0.8,
                           color=(0.8, 0.8, 0.9))
            return
        for e in others:
            name = roster_ingame_name(e)
            key = norm(name)
            row = bui.containerwidget(parent=col, size=(rw, 54),
                                      background=False)
            sel = key in self.selected
            mod = is_modder(name)
            fr = is_friend(name)
            tag = ('[P] ' if mod else '') + ('* ' if fr else '')
            ms = PING_RESULTS.get(key)
            label = ('[x] ' if sel else '[ ] ') + tag + short(name, 10)
            if ms is not None:
                label += '\n' + str(ms) + ' ms'
            bui.buttonwidget(
                parent=row, position=(0, 4), size=(128, 46),
                label=label, autoselect=True, button_type='square',
                color=th['on'] if sel else th['btn'], textcolor=(1, 1, 1),
                text_scale=0.66,
                on_activate_call=bui.Call(self._toggle_sel, key))
            for k, (txt, call, colr) in enumerate((
                    ('+', bui.Call(self._friend_one, name),
                     (0.3, 0.7, 0.3) if not fr else (0.4, 0.4, 0.4)),
                    (ic('dms').strip() or 'PM', bui.Call(self._pm, name),
                     th['btn']),
                    ('...', bui.Call(self._more, e), th['off']))):
                bui.buttonwidget(
                    parent=row, position=(132 + k * 46, 4), size=(42, 46),
                    label=txt, autoselect=True, button_type='square',
                    color=colr, textcolor=(1, 1, 1), text_scale=1.0,
                    on_activate_call=call)

    # ---- player actions
    def _toggle_sel(self, key: str) -> None:
        if key in self.selected:
            self.selected.discard(key)
        else:
            self.selected.add(key)
        self._sig = None
        self._rebuild()

    def _select_all(self) -> None:
        self.selected = {norm(roster_ingame_name(e)) for e in self._others()}
        self._sig = None
        self._rebuild()

    def _select_none(self) -> None:
        self.selected.clear()
        self._sig = None
        self._rebuild()

    def _friend_one(self, name: str) -> None:
        if is_friend(name):
            notify(short(name, 18) + ' is already a friend',
                   (1.0, 0.9, 0.5))
            return
        request_friend(name)         # real request (checks the mod first)
        add_friend(name)             # and keep him in my own list
        notify('added ' + short(name, 18) + ' to your list', (0.5, 1.0, 0.5))
        self._sig = None
        self._rebuild()

    def _friends_bulk(self, entries: list) -> None:
        added = 0
        for e in entries:
            name = roster_ingame_name(e)
            if not is_friend(name) and add_friend(name):
                added += 1
                if is_modder(name):
                    request_friend_quiet(name)
        notify(str(added) + ' added to friends', (0.5, 1.0, 0.5))
        self._sig = None
        self._rebuild()

    def _friend_selected(self) -> None:
        self._friends_bulk([e for e in self._others()
                            if norm(roster_ingame_name(e)) in
                            self.selected])

    def _friend_all(self) -> None:
        self._friends_bulk(self._others())

    def _pm(self, name: str) -> None:
        self.win.open_dm(name)

    def _more(self, entry: dict) -> None:
        self.win._player_menu(entry)

    def _ban_menu(self) -> None:
        targets = [e for e in self._others()
                   if norm(roster_ingame_name(e)) in self.selected]
        if not targets:
            notify('select players first (tap their names)', (1.0, 0.8, 0.4))
            return
        rows = []
        for label, secs in BAN_CHOICES:
            rows.append((ic('kick') + label + '  (' + str(len(targets)) +
                         ')', bui.Call(self._do_ban, targets, secs),
                         self.th['off']))
        self.win._open_popup('kick / ban ' + str(len(targets)) + ' players',
                             rows, 'works if you are the host / admin')

    def _do_ban(self, targets: list, secs: int) -> None:
        ok = 0
        for i, e in enumerate(targets):
            cid = e.get('client_id')
            if cid is None:
                continue
            bui.apptimer(0.25 * i, bui.Call(kick_or_ban, cid, secs))
            ok += 1
        notify('removal requested for ' + str(ok) + ' player(s)',
               (1.0, 0.7, 0.4))
        self.selected.clear()
        self._sig = None


def request_friend_quiet(name: str) -> None:
    """Send the friend request without extra notices."""
    try:
        if is_modder(name):
            send_proto('fr', name, 'friend request')
    except Exception:
        pass


# ---------------------------------------------------------------------
#  extras: notes, timers, ignore / keywords / away reply, profiles
# ---------------------------------------------------------------------
MAX_NOTES = 40
CODE_PREFIX = 'BD7PRO1:'
PROFILE_KEYS = (['theme', 'shape', 'size', 'skin', 'corners', 'halo', 'speed',
                 'level', 'wash', 'bubble_count', 'mirror', 'tray',
                 'icon_style', 'scale', 'rainbow', 'sounds', 'notify',
                 'fx_master', 'style', 'wrap'] +
                ['e_' + k for k in EFFECT_KEYS])
EXTRA_CODE_KEYS = ['ignored', 'keywords', 'afk_text']
AFK_LAST: dict[str, float] = {}
AFK_GLOBAL = [0.0]
STOPWATCH: dict = {'run': False, 't0': 0.0, 'acc': 0.0, 'laps': []}
COUNTDOWN: dict = {'end': 0.0, 'set': 0, 'left': 0.0, 'done': True}


def split_csv(text: str) -> list[str]:
    seen: list = []
    for part in str(text or '').split(','):
        part = part.strip()
        if part and part.lower() not in [x.lower() for x in seen]:
            seen.append(part)
    return seen


def ignored_names() -> list[str]:
    return split_csv(get_fx().get('ignored', ''))


def keyword_list() -> list[str]:
    return split_csv(get_fx().get('keywords', ''))


def is_ignored(sender: str) -> bool:
    key = norm(sender)
    return bool(key) and any(norm(n) == key for n in ignored_names())


def has_keyword(body: str) -> bool:
    low = body.lower()
    return any(k.lower() in low for k in keyword_list())


def maybe_afk_reply(sender: str) -> None:
    """Away mode: answer a mention once per person per minute."""
    fx = get_fx()
    if not fx.get('afk_on') or not sender or is_me(sender):
        return
    now = time.time()
    key = norm(sender)
    if now - AFK_LAST.get(key, 0) < 60.0 or now - AFK_GLOBAL[0] < 5.0:
        return
    AFK_LAST[key] = now
    AFK_GLOBAL[0] = now
    text = short('@' + sender + ' ' + str(fx.get('afk_text') or 'away'), 100)
    bui.apptimer(1.2, lambda: send_chat(text))


def fmt_clock(sec: float) -> str:
    sec = max(0.0, float(sec))
    m, rest = divmod(sec, 60.0)
    h, m = divmod(int(m), 60)
    return ((str(h) + ':') if h else '') + str(m).zfill(2) + ':' + \
        ('%04.1f' % rest)


def sw_elapsed() -> float:
    if STOPWATCH['run']:
        return STOPWATCH['acc'] + time.time() - STOPWATCH['t0']
    return STOPWATCH['acc']


def sw_toggle() -> None:
    if STOPWATCH['run']:
        STOPWATCH['acc'] = sw_elapsed()
        STOPWATCH['run'] = False
    else:
        STOPWATCH['t0'] = time.time()
        STOPWATCH['run'] = True


def sw_lap() -> None:
    if STOPWATCH['run'] or STOPWATCH['acc'] > 0:
        STOPWATCH['laps'].append(sw_elapsed())
        del STOPWATCH['laps'][:-8]


def sw_reset() -> None:
    STOPWATCH.update(run=False, t0=0.0, acc=0.0, laps=[])


def cd_left() -> float:
    if COUNTDOWN['end'] > 0:
        return max(0.0, COUNTDOWN['end'] - time.time())
    return float(COUNTDOWN['left'])


def cd_add(seconds: int) -> None:
    if COUNTDOWN['end'] > 0:
        COUNTDOWN['end'] += seconds
    else:
        COUNTDOWN['left'] = float(COUNTDOWN['left']) + seconds
    COUNTDOWN['set'] += seconds
    COUNTDOWN['done'] = False


def cd_toggle() -> None:
    if COUNTDOWN['end'] > 0:                       # pause
        COUNTDOWN['left'] = cd_left()
        COUNTDOWN['end'] = 0.0
    elif COUNTDOWN['left'] > 0:                    # start
        COUNTDOWN['end'] = time.time() + COUNTDOWN['left']
        COUNTDOWN['done'] = False


def cd_reset() -> None:
    COUNTDOWN.update(end=0.0, set=0, left=0.0, done=True)


_AUTO_PING_T = [0.0]


def global_tick() -> None:
    """Runs even when the window is closed: countdown alarm."""
    activity_tick()
    try:
        if get_fx().get('auto_ping') and \
                time.time() - _AUTO_PING_T[0] > 30.0:
            _AUTO_PING_T[0] = time.time()
            measure_server_ping(True)
    except Exception:
        pass
    if COUNTDOWN['end'] > 0 and time.time() >= COUNTDOWN['end'] and \
            not COUNTDOWN['done']:
        COUNTDOWN.update(end=0.0, left=0.0, done=True)
        notify('TIMER FINISHED!', (1.0, 0.9, 0.3))
        say('TIMER FINISHED!', (1.0, 0.9, 0.3))
        try:
            play('ding')
        except Exception:
            pass


def load_notes() -> list[dict]:
    return [x for x in cfg_list(CFG_NOTES)
            if isinstance(x, dict) and x.get('m')]


def add_note(text: str) -> bool:
    text = text.strip()
    if not text:
        return False
    notes = load_notes()
    notes.append({'t': time.time(), 'm': text[:300]})
    cfg_save(CFG_NOTES, notes[-MAX_NOTES:])
    return True


def delete_note(note: dict) -> None:
    cfg_save(CFG_NOTES, [x for x in load_notes() if not (
        x.get('t') == note.get('t') and x.get('m') == note.get('m'))])


def export_code(fx: dict) -> str:
    data = {k: fx[k] for k in PROFILE_KEYS + EXTRA_CODE_KEYS if k in fx}
    raw = json.dumps(data, separators=(',', ':')).encode('utf-8')
    return CODE_PREFIX + base64.urlsafe_b64encode(
        zlib.compress(raw, 9)).decode('ascii')


def import_code(text: str, fx: dict) -> int:
    """Apply a settings code; returns how many settings were loaded."""
    text = text.strip()
    if not text.startswith(CODE_PREFIX):
        return -1
    try:
        raw = zlib.decompress(base64.urlsafe_b64decode(
            text[len(CODE_PREFIX):].encode('ascii')))
        data = json.loads(raw.decode('utf-8'))
    except Exception:
        return -1
    if not isinstance(data, dict):
        return -1
    n = 0
    for k, v in data.items():
        if k not in PROFILE_KEYS and k not in EXTRA_CODE_KEYS:
            continue
        default = DEFAULT_FX.get(k)
        if default is not None and not isinstance(v, type(default)):
            if not (isinstance(default, (int, float)) and
                    isinstance(v, (int, float)) and
                    not isinstance(v, bool)):
                continue
        if k == 'theme' and v not in THEMES:
            continue
        fx[k] = v
        n += 1
    return n


def load_profiles() -> dict:
    try:
        d = babase.app.config.get(CFG_PROFILES, {})
        return dict(d) if isinstance(d, dict) else {}
    except Exception:
        return {}


def profile_summary(slot: str) -> str:
    prof = load_profiles().get(slot)
    if not isinstance(prof, dict):
        return 'empty'
    n_fx = sum(1 for k in EFFECT_KEYS if prof.get('e_' + k))
    try:
        shape = SHAPE_NAMES[int(prof.get('shape', 1)) % len(SHAPE_NAMES)]
    except Exception:
        shape = '?'
    return (str(prof.get('theme', '?')) + ' / ' + shape + ' / ' +
            str(n_fx) + ' effects')


# ---------------------------------------------------------------------
#  main window
# ---------------------------------------------------------------------
# ---------------------------------------------------------------------
#  MAX: people tracker, auto-reply, greeter, party tools, activity graph
# ---------------------------------------------------------------------
CFG_PEOPLE = 'bd7_um_people'
CFG_RULES = 'bd7_um_rules'
PEOPLE_TAGS = ['', 'cool', 'pro', 'noob', 'toxic', 'helper', 'afk?', 'vip']
EVENTS: list = []                 # (ts, 'join'|'leave', name)
EVENT_VER = [0]
_LAST_ROSTER: dict = {'set': None, 'srv': None}
_AUTO_SENT: list = []             # timestamps of automatic chat lines
_RULE_LAST: dict = {}
ACT: list = [0] * 30              # chat lines per minute, newest last
_ACT_T = [time.time()]
POLL: dict = {'on': False, 'q': '', 'opts': [], 'votes': {}, 'end': 0.0}
PARTY_BUSY = [False]


def cfg_dict(key: str) -> dict:
    try:
        v = babase.app.config.get(key, {})
        return v if isinstance(v, dict) else {}
    except Exception:
        return {}


def cfg_put(key: str, value: Any) -> None:
    try:
        cfg = babase.app.config
        cfg[key] = value
        cfg.commit()
    except Exception:
        pass


def load_people() -> dict:
    return cfg_dict(CFG_PEOPLE)


def person_tag(name: str) -> str:
    return str(load_people().get(norm(name), {}).get('tag', ''))


def set_person_tag(name: str, tag: str) -> None:
    db = load_people()
    rec = db.get(norm(name)) or {'name': name, 'first': time.time(),
                                 'last': time.time(), 'seen': 1}
    rec['tag'] = tag
    db[norm(name)] = rec
    cfg_put(CFG_PEOPLE, db)
    EVENT_VER[0] += 1


def expand_vars(text: str, name: str = '') -> str:
    info = host_info() or {}
    ping = ''
    if SRV_PING:
        ping = str(int(SRV_PING[-1][1]))
    out = text
    for k, v in (('{name}', name), ('{time}', time.strftime('%H:%M')),
                 ('{server}', str(info.get('name') or '')),
                 ('{players}', str(len(get_roster()))),
                 ('{ping}', ping), ('{me}', (my_names() or [''])[0])):
        out = out.replace(k, v)
    return out


def auto_send(text: str, name: str = '') -> bool:
    """Automatic chat line with hard anti-spam limits:
    >= 3 s apart and at most 20 per 10 minutes."""
    now = time.time()
    _AUTO_SENT[:] = [t for t in _AUTO_SENT if now - t < 600.0]
    if len(_AUTO_SENT) >= 20 or (_AUTO_SENT and now - _AUTO_SENT[-1] < 3.0):
        return False
    text = expand_vars(text, name).strip()
    if not text:
        return False
    _AUTO_SENT.append(now)
    send_chat(short(text, 100))
    return True


def track_roster() -> None:
    """Called every 2 s: who joined / left, remember people."""
    info = host_info()
    if info is None:
        _LAST_ROSTER['set'] = None
        return
    key = (info.get('name'), info.get('address'), info.get('port'))
    cur: dict = {}
    for e in get_roster():
        n = roster_ingame_name(e)
        if n and not is_me(n) and not is_me(roster_account_name(e)):
            cur[norm(n)] = n
    prev = _LAST_ROSTER['set']
    if prev is None or _LAST_ROSTER['srv'] != key:
        _LAST_ROSTER['set'] = cur            # first look: no alerts
        _LAST_ROSTER['srv'] = key
        _remember(cur.values())
        return
    joined = [cur[k] for k in cur if k not in prev]
    left = [prev[k] for k in prev if k not in cur]
    _LAST_ROSTER['set'] = cur
    if not joined and not left:
        return
    fx = get_fx()
    now = time.time()
    for n in joined[:4]:
        EVENTS.append((now, 'join', n))
        if fx.get('join_alert', True):
            notify('+ ' + short(n, 18) + ' joined', (0.5, 1.0, 0.6))
            if fx.get('sounds'):
                play('ding')
        if fx.get('greeter') and not is_ignored(n):
            auto_send(str(fx.get('greet_text') or 'welcome {name}!'), n)
    for n in left[:4]:
        EVENTS.append((now, 'leave', n))
        if fx.get('join_alert', True):
            notify('- ' + short(n, 18) + ' left', (1.0, 0.6, 0.5))
    del EVENTS[:-120]
    _remember(joined)
    EVENT_VER[0] += 1


def _remember(names: Any) -> None:
    db = load_people()
    now = time.time()
    changed = False
    for n in names:
        k = norm(n)
        if not k:
            continue
        rec = db.get(k)
        if rec is None:
            db[k] = {'name': n, 'first': now, 'last': now, 'seen': 1,
                     'tag': ''}
        else:
            rec['name'] = n
            rec['last'] = now
            rec['seen'] = int(rec.get('seen', 1)) + 1
        changed = True
    if changed:
        if len(db) > 400:                    # keep the freshest 400
            keep = sorted(db.items(), key=lambda kv: -float(
                kv[1].get('last', 0)))[:400]
            db = dict(keep)
        cfg_put(CFG_PEOPLE, db)


def load_rules() -> list:
    return [r for r in cfg_list(CFG_RULES)
            if isinstance(r, dict) and r.get('k') and r.get('r')]


def auto_respond(sender: str, body: str) -> None:
    """Keyword auto-reply.  Only for other players' normal lines, once per
    rule per 20 s, always through the anti-spam limiter."""
    fx = get_fx()
    if not fx.get('autoresp') or not sender or is_me(sender) or \
            is_ignored(sender):
        return
    low = body.lower()
    now = time.time()
    for rule in load_rules():
        k = str(rule['k']).lower()
        if k and k in low and now - _RULE_LAST.get(k, 0.0) > 20.0:
            if auto_send(str(rule['r']), sender):
                _RULE_LAST[k] = now
            return


def poll_vote(sender: str, body: str) -> None:
    if not POLL['on'] or not sender:
        return
    if time.time() > POLL['end']:
        return
    b = body.strip()
    if b.isdigit() and 1 <= int(b) <= len(POLL['opts']):
        POLL['votes'][norm(sender)] = int(b)


def activity_tick() -> None:
    now = time.time()
    if now - _ACT_T[0] >= 60.0:
        steps = min(30, int((now - _ACT_T[0]) // 60.0))
        for _ in range(steps):
            ACT.append(0)
        del ACT[:-30]
        _ACT_T[0] = now


def party_names() -> list:
    out = []
    for e in get_roster():
        n = roster_ingame_name(e)
        if n:
            out.append(n)
    return out


def party_random() -> None:
    names = party_names()
    if not names:
        notify('nobody here', (1.0, 0.7, 0.5))
        return
    auto_send('random pick: ' + random.choice(names) + '!')


def party_split(k: int) -> None:
    names = party_names()
    if len(names) < 2:
        notify('need 2+ players', (1.0, 0.7, 0.5))
        return
    random.shuffle(names)
    teams = [names[i::k] for i in range(k)]
    for i, t in enumerate(teams):
        bui.apptimer(i * 3.2, bui.Call(
            auto_send, 'team ' + str(i + 1) + ': ' +
            ', '.join(t)))


def party_countdown() -> None:
    if PARTY_BUSY[0]:
        return
    PARTY_BUSY[0] = True
    for i, w in enumerate(('3', '2', '1', 'GO!')):
        bui.apptimer(i * 3.2, bui.Call(auto_send, w))
    bui.apptimer(4 * 3.2, bui.Call(PARTY_BUSY.__setitem__, 0, False))


def party_dice() -> None:
    auto_send('dice: ' + str(random.randint(1, 6)) + '  /  coin: ' +
              random.choice(('heads', 'tails')))


def poll_start(question: str, opts: list) -> None:
    opts = [o.strip() for o in opts if o.strip()][:5]
    if len(opts) < 2:
        notify('write 2+ options separated by commas', (1.0, 0.7, 0.5))
        return
    POLL.update(on=True, q=question.strip() or 'poll', opts=opts, votes={},
                end=time.time() + 90.0)
    auto_send('POLL: ' + short(POLL['q'], 40) + ' - type the number')
    bui.apptimer(3.2, bui.Call(auto_send, '  '.join(
        str(i + 1) + '=' + short(o, 14) for i, o in enumerate(opts))))


def poll_counts() -> list:
    cnt = [0] * len(POLL['opts'])
    for v in POLL['votes'].values():
        cnt[v - 1] += 1
    return cnt


def poll_finish() -> None:
    if not POLL['on']:
        return
    cnt = poll_counts()
    POLL['on'] = False
    auto_send('RESULT: ' + '  '.join(
        short(o, 12) + '=' + str(c) for o, c in zip(POLL['opts'], cnt)))


class ServerHub(InfoPanel):
    """Server info + players, built INSIDE the main window as a tab
    (two columns).  No overlay window -> nothing can steal your taps."""

    PW, PH = 360, 586

    def __init__(self, win: Any, parent: Any):
        self.win = win
        self.fx = win.fx
        self.th = win._theme()
        self.tab = 'hub'
        self.selected: set = set()
        self._sig = None
        self._body = None
        self._closed = False
        self._auto_t = 0.0
        self._root = parent
        self._cols: list = []
        self.refresh()

    def _alive(self) -> bool:
        return not self._closed and self.win._alive()

    def close(self) -> None:
        self._closed = True

    def refresh(self) -> None:
        self._rebuild()

    def _rebuild(self) -> None:
        sig = self._signature()
        if sig == self._sig:
            return
        self._sig = sig
        for c in self._cols:
            try:
                c.delete()
            except Exception:
                pass
        self._cols = []
        for k, fn in enumerate((self._build_server, self._build_players)):
            self._body = bui.containerwidget(
                parent=self._root, position=(k * 380, 0),
                size=(self.PW, self.PH - 96), background=False)
            self._cols.append(self._body)
            try:
                fn()
            except Exception:
                say('info panel error', (1.0, 0.4, 0.4))


TABS = [('chat', 'chat'), ('dms', 'messages'), ('friends', 'friends'),
        ('players', 'players'), ('servers', 'servers'),
        ('macros', 'macros'), ('stats', 'stats'), ('effects', 'effects'),
        ('design', 'design'), ('tools', 'tools'), ('history', 'my log'),
        ('notes', 'notes'), ('filters', 'filters'),
        ('profiles', 'profiles'), ('info', 'server'), ('people', 'people'),
        ('party', 'party'), ('auto', 'auto'), ('about', 'about')]

_open_window: Any = None


def UNREAD_COUNT(tab: str) -> int:
    """Badge number for a sidebar tab."""
    if tab == 'dms':
        return sum(UNREAD.values())
    if tab == 'friends':
        return len(PENDING)
    return 0


class ChatPlusWindow(bui.Window):
    """The modern chat centre - square, rectangle or circle."""

    W = 940
    H = 620
    shape = 1
    sidx = 1
    trap = False
    radius = 24.0
    SIDE_W = 176
    PANEL_W = 740
    PANEL_H = 490

    def __init__(self, origin_widget: bui.Widget | None = None,
                 tab: str = 'chat'):
        global _open_window
        if _open_window is not None:
            try:
                _open_window.close()
            except Exception:
                pass
        _open_window = self

        self.fx = get_fx()
        self.tab = tab
        self._hue = 0.0
        self._time = 0.0
        self._tick_count = 0
        self._rb_texts: list = []
        self._layers: list = []
        self._chat_widgets: list = []
        self._chat_kinds: list = []
        self._chat_col: Any = None
        self._chat_sig: tuple = ()
        self._roster_sig: tuple = ()
        self._players_col: Any = None
        self._input: Any = None
        self._filter_input: Any = None
        self._filter = ''
        self._name_input: Any = None
        self._search_input: Any = None
        self._pending_input = ''
        self._toggle_buttons: dict = {}
        self._tab_buttons: dict = {}
        self._popup: Any = None
        self._dm_peer = ''
        self._dm_col: Any = None
        self._dm_ver = -1
        self._status_text: Any = None
        self._style_btn: Any = None
        self._mod_text: Any = None
        self._icon_cat = 'game'
        self._icon_box: Any = None
        self._toasts: list = []
        self._panel: Any = None
        self._closing = False
        self._search = ''
        self._halo: Any = None
        self._glow: Any = None
        self._ind: Any = None
        self._body: Any = None
        self._tab_index: dict = {}
        self._pad: Any = None
        self._sw_text: Any = None
        self._cd_text: Any = None
        self._info: Any = None
        self._hub: Any = None
        self._design_step: Any = None
        self._hist_q = ''
        self._pad_step: Any = None
        self._apply_geo()

        uiscale = bui.app.ui_v1.uiscale
        self._base_scale = (1.25 if uiscale is bui.UIScale.SMALL else
                            1.0 if uiscale is bui.UIScale.MEDIUM else 0.9)
        origin = (0, 0)
        if origin_widget is not None:
            try:
                origin = origin_widget.get_screen_space_center()
            except Exception:
                pass
        self._root_widget = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(self.W, self.H), scale=self._win_scale(),
            stack_offset=self._offset(),
            transition='in_scale', scale_origin_stack_offset=origin,
            background=False, on_cancel_call=self.close,
            on_outside_click_call=self._outside_click)
        super().__init__(self._root_widget, cleanupcheck=False)

        self._build_frame()
        self.show_tab(tab)
        self._timer = bui.AppTimer(0.05, self._tick, repeat=True)

    # ------------------------------------------------------- basics
    def _offset(self) -> tuple:
        uiscale = bui.app.ui_v1.uiscale
        base = -5 if uiscale is bui.UIScale.SMALL else 0
        return (float(self.fx.get('ox', 0)),
                float(self.fx.get('oy', 0)) + base)

    def nudge(self, dx: float, dy: float) -> None:
        """Move the whole window (arrow buttons)."""
        if dx == 0 and dy == 0:
            self.fx['ox'] = 0
            self.fx['oy'] = 0
        else:
            step = max(5, int(self.fx.get('step', 40)))
            self.fx['ox'] = max(-1400, min(1400, int(
                self.fx.get('ox', 0)) + dx * step))
            self.fx['oy'] = max(-900, min(900, int(
                self.fx.get('oy', 0)) + dy * step))
        save_fx(self.fx)
        if self.fx.get('sounds'):
            play('click01')
        try:
            bui.containerwidget(edit=self._root_widget,
                                stack_offset=self._offset())
        except Exception:
            pass
        if self._info is not None:
            self._info.reposition()

    def toggle_pad(self) -> None:
        if self._pad is not None:
            try:
                self._pad.delete()
            except Exception:
                pass
            self._pad = None
            self._pad_step = None
            return
        self._build_pad()

    def _build_pad(self) -> None:
        th = self._theme()
        W, H = self.W, self.H
        pw, ph = 250, 196
        px, py = W / 2.0 - pw / 2.0, H / 2.0 - ph / 2.0
        pad = bui.containerwidget(parent=self._root_widget,
                                  position=(px, py), size=(pw, ph),
                                  background=False)
        RR(pad, 0, 0, pw, ph, 20, rainbow(self._hue + 0.3))
        RR(pad, 4, 4, pw - 8, ph - 8, 17, th['bg'])
        self._text(pad, pw / 2.0, ph - 22, 'move the window', 0.8,
                   (1, 0.9, 1), 'center', pw - 20)
        a_up, a_dn, a_lf, a_rt = arrow_glyphs()
        for lbl, x, y, dx, dy in ((a_up, 92, 108, 0, 1),
                                  (a_dn, 92, 36, 0, -1),
                                  (a_lf, 28, 72, -1, 0),
                                  (a_rt, 156, 72, 1, 0)):
            self._btn(pad, x, y, 66, 34, lbl, bui.Call(self.nudge, dx, dy),
                      '', th['on'], 1.0)
        self._btn(pad, 92, 72, 66, 34, 'home', bui.Call(self.nudge, 0, 0),
                  '', (0.3, 0.3, 0.6), 0.75)
        self._pad_step = self._btn(pad, 20, 8, 100, 26,
                                   'step ' + str(self.fx.get('step', 40)),
                                   self.cycle_step, '', None, 0.65)
        self._btn(pad, 130, 8, 100, 26, 'close', self.toggle_pad, '',
                  th['off'], 0.65)
        self._pad = pad

    def _design_cycle_step(self) -> None:
        self.cycle_step()
        try:
            bui.buttonwidget(edit=self._design_step,
                             label='step ' + str(self.fx.get('step', 40)))
        except Exception:
            pass

    def cycle_step(self) -> None:
        steps = MOVE_STEPS
        cur = int(self.fx.get('step', 40))
        nxt = steps[(steps.index(cur) + 1) % len(steps)] \
            if cur in steps else steps[0]
        self.fx['step'] = nxt
        save_fx(self.fx)
        if self._pad_step is not None:
            try:
                bui.buttonwidget(edit=self._pad_step, label='step ' + str(nxt))
            except Exception:
                pass
        notify('move step: ' + str(nxt), (0.8, 0.9, 1.0))

    @property
    def root(self) -> Any:
        return self._root_widget

    @property
    def tab_buttons(self) -> dict:
        return self._tab_buttons

    @property
    def level(self) -> int:
        return int(self.fx.get('level', 1)) % 3

    def _win_scale(self) -> float:
        idx = int(self.fx.get('size', 1)) % len(WIN_SCALES)
        return (self._base_scale * WIN_SCALES[idx] / 0.78 *
                SHAPE_SCALE[self.sidx])

    def _theme(self) -> dict:
        return THEMES.get(self.fx.get('theme', 'violet'), THEMES['violet'])

    def _outside_click(self) -> None:
        """A tap outside the window closes it (can be switched off)."""
        if self._info is not None:           # the side window is "outside"
            return                           # too: don't close by mistake
        if self.fx.get('outside_close', True):
            self.close()

    def toggle_info(self) -> None:
        # no separate window any more: it lives in the 'server' tab
        self.show_tab('info')

    def _build_info(self) -> None:
        self._hub = ServerHub(self, self._panel)

    def close(self) -> None:
        global _open_window
        if self._closing:
            return
        self._closing = True
        self._timer = None
        if self._info is not None:
            try:
                self._info.close()
            except Exception:
                pass
            self._info = None
        if _open_window is self:
            _open_window = None
        for pop in (self._popup,):
            try:
                if pop is not None:
                    pop.close()
            except Exception:
                pass
        try:
            bui.containerwidget(edit=self._root_widget,
                                transition='out_scale')
        except Exception:
            pass

    def _alive(self) -> bool:
        try:
            return (not self._closing and bool(self._root_widget)
                    and self._root_widget.exists())
        except Exception:
            return False

    def layer_on(self, key: str) -> bool:
        return bool(self.fx.get('e_' + key))

    def _wrap(self, call: Callable) -> Callable:
        def run() -> None:
            if self.fx.get('sounds'):
                play('click01')
            call()
        return run

    def _btn(self, parent: Any, x: float, y: float, w: float, h: float,
             label: str, call: Callable, icon: str = '',
             color: Sequence[float] | None = None,
             scale: float = 0.8) -> Any:
        col = tuple(color) if color else self._theme()['btn']
        name = icon or auto_icon_name(label)
        picture = None
        if name in ICON_TEX and w >= 90 and h >= 26:
            picture = tex(ICON_TEX[name])
        if picture is not None:
            glyph = '   '                     # room for the picture
        else:
            glyph = ic(name) if name else ''
            if not glyph:
                glyph = fallback_glyph(label)
        if w >= 60:
            x, w = x - BTN_GROW_W / 2.0, w + BTN_GROW_W
        if h >= 28:
            y, h = y - BTN_GROW_H / 2.0, h + BTN_GROW_H
        btn = bui.buttonwidget(
            parent=parent, position=(x, y), size=(w, h),
            label=glyph + label, autoselect=True,
            color=col, textcolor=(1, 1, 1), text_scale=scale * BTN_TEXT_BOOST,
            button_type='square', on_activate_call=self._wrap(call))
        if picture is not None:
            side = min(h - 8, 34)
            try:
                bui.imagewidget(parent=parent, position=(x + 8, y + (h - side) / 2),
                                size=(side, side), texture=picture)
            except Exception:
                pass
        return btn

    def _text(self, parent: Any, x: float, y: float, text: str,
              scale: float = 0.8, color: Sequence[float] = (1, 1, 1),
              h_align: str = 'left', maxwidth: float = 400) -> Any:
        return bui.textwidget(
            parent=parent, position=(x, y), size=(0, 0), h_align=h_align,
            v_align='center', text=text, scale=scale, color=tuple(color),
            maxwidth=maxwidth)

    def _input_box(self, parent: Any, x: float, y: float, w: float,
                   h: float, text: str = '', desc: str = 'text',
                   max_chars: int = 100) -> Any:
        return bui.textwidget(
            parent=parent, position=(x, y), size=(w, h), editable=True,
            text=text, description=desc, max_chars=max_chars,
            h_align='left', v_align='center', color=(1, 1, 1),
            maxwidth=w - 20, padding=4)

    # ------------------------------------------------------- geometry
    def _apply_geo(self) -> None:
        """Work out the size and the place of everything for the shape."""
        fx = self.fx
        raw = int(fx.get('shape', 1)) % len(SHAPE_NAMES)
        trap = raw == 3
        shape = 1 if trap else raw          # trapezoid lays out as a rectangle
        W, H = SHAPE_SIZE[raw]
        o = float(TRAP_WING) if trap else 0.0
        mir = bool(fx.get('mirror'))
        r = 0.0 if (shape == 2 or trap) else float(
            CORNER_RADII[int(fx.get('corners', 1)) % len(CORNER_RADII)])
        n = len(TABS)
        PW, PH = self.PANEL_W, self.PANEL_H
        al = 'right' if mir else 'left'
        tx = W - 24 if mir else 24
        g: dict = {'shape': shape, 'cm': 14.0 + o}
        if shape == 1:                       # rectangle / trapezoid: sidebar
            sw = self.SIDE_W
            tx = (W - o - 24) if mir else (o + 24)
            side_x = W - o - 14 - sw if mir else o + 14
            px = o + 14 if mir else o + 14 + sw + 12
            if n > 12:                       # two columns of tabs
                rows = (n + 1) // 2
                pitch = min(42.0, (H - 160.0) / max(1, rows - 1))
                th_ = max(26.0, pitch - 4.0)
                cw = (sw - 6) / 2.0
                tabs_ = [(side_x + (i // rows) * (cw + 6),
                          H - 150 - (i % rows) * pitch, cw, th_)
                         for i in range(n)]
            else:
                pitch = min(42.0, (H - 160.0) / max(1, n - 1))
                th_ = max(26.0, pitch - 4.0)
                tabs_ = [(side_x, H - 150 - i * pitch, sw, th_)
                         for i in range(n)]
            g.update(
                panel=(px, 50),
                tabs=tabs_,
                title=(tx, H - 34, al), credit=(tx, H - 58, al),
                status=(tx, H - 92, al), ctrl=('edge', H - 64, 44),
                bars=(H - 72, 44), mark=(W / 2.0, 26),
                toast=(W / 2.0, H - 118, -36),
                cards=[(side_x - 6, 42, sw + 12, 470),
                       (px - 8, 42, PW + 16, 500)])
        elif shape == 0:                     # square: two rows of tabs
            per = (n + 1) // 2
            gap = 5
            tw = (W - 40 - gap * (per - 1)) / float(per)
            tabs = []
            for i in range(n):
                row, col = (0, i) if i < per else (1, i - per)
                x = (W - 20 - tw - col * (tw + gap)) if mir \
                    else 20 + col * (tw + gap)
                tabs.append((x, 628 - row * 44, tw, 38))
            g.update(
                panel=(20, 84), tabs=tabs,
                title=(tx, H - 34, al), credit=(tx, H - 56, al),
                status=(W / 2.0, 62, 'center'), ctrl=('center', H - 106, 36),
                bars=(676, 44), mark=(W / 2.0, 26),
                toast=(W / 2.0, 640, -34),
                cards=[(14, 578, W - 28, 94), (12, 78, PW + 16, 496)])
        else:                                # circle: tabs on a ring
            cx = cy = W / 2.0
            rt = 462.0
            tabs = []
            for i in range(n):
                ang = math.pi / 2.0 - 2.0 * math.pi * i / float(n)
                x = cx + rt * math.cos(ang)
                if mir:
                    x = W - x
                y = cy + rt * math.sin(ang)
                tabs.append((x - 54, y - 17, 108, 34))
            g.update(
                panel=(cx - PW / 2.0, cy - PH / 2.0), tabs=tabs,
                title=(cx, cy + 335, 'center'),
                credit=(cx, cy + 303, 'center'),
                status=(cx, cy + 272, 'center'),
                ctrl=('center', cy - 320, 40), bars=None,
                mark=(cx, cy - 348), toast=(cx, cy + 258, -34),
                cards=[(cx - PW / 2.0 - 10, cy - PH / 2.0 - 10, PW + 20,
                        PH + 20)])
        self.geo = g
        self.shape = shape
        self.sidx = raw
        self.trap = trap
        self.W, self.H = W, H
        self.radius = r

    def _ctrl_positions(self, widths: list) -> list:
        """Positions of the header buttons (outermost first)."""
        mode, y, _h = self.geo['ctrl']
        gap = 8.0
        mir = bool(self.fx.get('mirror'))
        total = sum(widths) + gap * (len(widths) - 1)
        if mode == 'center':
            x = self.W / 2.0 - total / 2.0
            order = list(range(len(widths)))
            if mir:
                order.reverse()
            pos = {}
            for i in order:
                pos[i] = x
                x += widths[i] + gap
            return [(pos[i], y) for i in range(len(widths))]
        out = []
        cm = float(self.geo.get('cm', 14.0))
        if mir:
            x = cm
            for w in widths:
                out.append((x, y))
                x += w + gap
        else:
            x = self.W - cm
            for w in widths:
                out.append((x - w, y))
                x -= w + gap
        return out

    # ------------------------------------------------------- frame
    def _build_frame(self) -> None:
        """Body, effects, cards, header, tabs, panel."""
        g = self.geo
        W, H, shape = self.W, self.H, self.shape
        root = self._root_widget
        self._rb_texts = []
        self._tab_buttons = {}
        self._tab_index = {}
        self._ind = None
        self._halo = None
        self._glow = None
        th = self._theme()
        skin = int(self.fx.get('skin', 1)) % 3

        # halo (a pulsing rainbow glow behind the window)
        if self.fx.get('halo', True):
            pad = 15 if shape == 2 else 28
            hw = float(TRAP_WING) if self.trap else 0.0
            self._halo = bui.imagewidget(
                parent=root, position=(hw / 2.0 - pad, -pad),
                size=(W - hw + 2 * pad, H + 2 * pad),
                texture=tex('circle' if shape == 2 else 'softRect'),
                color=rainbow(0.0), opacity=0.3)

        # body: rounded rectangle or disc
        if self.trap:                        # stepped slanted body
            self._body = RR(root, 0, 0, 1, 1, 0, th['bg'])
            steps = 44
            sh = H / float(steps)
            for k in range(steps):
                inset = TRAP_WING * (k * sh + sh / 2.0) / float(H)
                try:
                    self._body.parts.append(bui.imagewidget(
                        parent=root, position=(inset, k * sh),
                        size=(W - 2 * inset, sh + 1.5),
                        texture=tex('white'), color=th['bg']))
                except Exception:
                    pass
        else:
            self._body = RR(root, 0, 0, W, H, self.radius, th['bg'],
                            circle=(shape == 2))
        if shape == 2:                       # lighter plate in the middle
            RR(root, W / 2.0 - 398, H / 2.0 - 398, 796, 796, 0,
               lift(th['bg'], 0.035), circle=True)
        if skin == 2:                        # glow under the header
            gy = H - 150 if shape != 2 else H * 0.78
            gx = W * 0.1 if shape != 2 else W * 0.25
            self._glow = bui.imagewidget(
                parent=root, position=(gx, gy),
                size=(W * 0.8 if shape != 2 else W * 0.5, 150),
                texture=tex('softRect'), color=rainbow(0.1), opacity=0.22)

        self._make_effects()

        # glass cards behind the tabs and the content panel
        if skin >= 1:
            dark = tuple(c * 0.35 for c in th['bg'])
            for x, y, w, h in g['cards']:
                bui.imagewidget(parent=root, position=(x - 6, y - 6),
                                size=(w + 12, h + 12),
                                texture=tex('softRect'), color=dark,
                                opacity=0.62 if skin == 1 else 0.5)

        # header
        tx, ty, align = g['title']
        if not self.layer_on('title'):
            t = bui.textwidget(
                parent=root, position=(tx, ty), size=(0, 0),
                h_align=align, v_align='center', text=TITLE_TEXT,
                scale=1.8, color=(1, 0.5, 1))
            self._rb_texts.append(t)
        cx_, cy_, _a = g['credit']
        self._text(root, cx_, cy_,
                   'v' + VERSION + '  ' + EDITION + '   by ' + CREDIT, 0.7,
                   (0.85, 0.85, 1.0), align, 300)
        sx, sy, sal = g['status']
        self._status_text = self._text(root, sx, sy, '', 0.75,
                                       (0.8, 1.0, 0.9), sal, 300)

        # close / flip / size / shape
        # the TOP group of buttons (the tabs are the LEFT group)
        specs = [('close', 62, self.close, 'close', th['off']),
                 ('flip', 62, self._flip, 'flip', None),
                 ('size ' + WIN_NAMES[int(self.fx.get('size', 1)) %
                                      len(WIN_NAMES)], 70,
                  self._cycle_size, 'size', None),
                 ('shape', 70, self._shape_menu, 'shape', th['on']),
                 ('move', 66, self.toggle_pad, 'move', (0.2, 0.55, 0.85)),
                 ('server', 66, self.toggle_info, 'plugin', (0.85, 0.55, 0.15)),
                 ('color', 66, self._next_theme, 'theme', None),
                 ('fx', 48, self._toggle_fx, 'glow',
                  th['on'] if self.fx.get('fx_master', True) else th['off'])]
        positions = self._ctrl_positions([s[1] for s in specs])
        for k, ((label, w, call, icon, color), (bx, by)) in enumerate(
                zip(specs, positions)):
            cbtn = self._btn(root, bx, by, w, g['ctrl'][2], label, call,
                             icon, color, 0.8)
            if k == 0:                       # BACK / ESC presses "close",
                try:                         # even when a text box has focus
                    bui.containerwidget(edit=self._root_widget,
                                        cancel_button=cbtn)
                except Exception:
                    pass

        # tabs
        small = shape != 1
        for i, (key, label) in enumerate(TABS):
            x, y, w, h = g['tabs'][i]
            self._tab_index[key] = i
            self._tab_buttons[key] = bui.buttonwidget(
                parent=root, position=(x, y), size=(w, h),
                label=ic(key) + label, autoselect=True,
                text_scale=0.7 if small else 0.9, textcolor=(1, 1, 1),
                color=th['btn'], button_type='square',
                on_activate_call=self._wrap(bui.Call(self.show_tab, key)))
        self._ind = bui.imagewidget(
            parent=root, position=(0, 0), size=(4, 30),
            texture=tex('white'), color=rainbow(0.0))

        # content panel
        px, py = g['panel']
        self._panel = bui.containerwidget(
            parent=root, position=(px, py),
            size=(self.PANEL_W, self.PANEL_H), background=False)

        # watermark
        mx, my = g['mark']
        wm = bui.textwidget(
            parent=root, position=(mx, my), size=(0, 0),
            h_align='center', v_align='center',
            text=ic('trophy') + 'by ' + CREDIT, scale=1.1,
            color=(1, 0.4, 1))
        self._rb_texts.append(wm)

    def _next_theme(self) -> None:
        cur = self.fx.get('theme', 'emerald')
        idx = THEME_ORDER.index(cur) if cur in THEME_ORDER else -1
        self._set_theme(THEME_ORDER[(idx + 1) % len(THEME_ORDER)])
        notify('color: ' + self.fx['theme'], (0.8, 1.0, 0.9))

    def _toggle_fx(self) -> None:
        self.fx['fx_master'] = not self.fx.get('fx_master', True)
        save_fx(self.fx)
        notify('effects ' + ('ON' if self.fx['fx_master'] else 'OFF'),
               (0.8, 1.0, 0.9))
        self._rebuild()

    def _make_effects(self) -> None:
        self._layers = []
        if not self.fx.get('fx_master', True):
            return
        for cls in LAYER_CLASSES:
            if not self.layer_on(cls.key) or self.shape not in cls.shapes:
                continue
            if self.trap and not cls.trap_ok:
                continue
            try:
                layer = cls(self)
                layer.build()
                self._layers.append(layer)
            except Exception:
                pass

    def _rebuild(self) -> None:
        """Rebuild the whole window (shape / theme / effects change)."""
        self._pad = None
        self._pad_step = None
        self._apply_geo()
        try:
            for child in self._root_widget.get_children():
                child.delete()
        except Exception:
            pass
        try:
            bui.containerwidget(edit=self._root_widget,
                                size=(self.W, self.H),
                                scale=self._win_scale())
        except Exception:
            pass
        self._chat_widgets = []
        self._toasts = []
        self._build_frame()
        self.show_tab(self.tab)

    def _flip(self) -> None:
        """Turn the window around 180 degrees and mirror the layout."""
        if self.fx.get('sounds'):
            play('swish')
        try:
            s = self._win_scale()
            bui.animate(self._root_widget, 'scale',
                        {0.0: s, 0.2: s * 0.03, 0.4: s})
        except Exception:
            pass
        self.fx['mirror'] = not self.fx.get('mirror', False)
        save_fx(self.fx)
        bui.apptimer(0.2, self._flip_rebuild)

    def _flip_rebuild(self) -> None:
        if self._alive():
            self._rebuild()

    def _cycle_size(self) -> None:
        self.fx['size'] = (int(self.fx.get('size', 1)) + 1) % len(WIN_NAMES)
        save_fx(self.fx)
        self._rebuild()

    # ------------------------------------------------------- shapes
    def _shape_menu(self) -> None:
        th = self._theme()
        cur = int(self.fx.get('shape', 1)) % len(SHAPE_NAMES)
        rows = []
        for i, name in enumerate(SHAPE_NAMES):
            rows.append((ic('shape') + name + ('   ✔' if i == cur else ''),
                         bui.Call(self._set_shape, i),
                         th['on'] if i == cur else None))
        self._open_popup('window shape', rows,
                         'square / rectangle / circle / trapezoid')

    def _set_shape(self, idx: int) -> None:
        if self.fx.get('sounds'):
            play('swish')
        try:
            s = self._win_scale()
            bui.animate(self._root_widget, 'scale', {0.0: s, 0.16: s * 0.05})
        except Exception:
            pass
        self.fx['shape'] = int(idx) % len(SHAPE_NAMES)
        save_fx(self.fx)
        bui.apptimer(0.17, self._shape_rebuild)

    def _shape_rebuild(self) -> None:
        if not self._alive():
            return
        self._rebuild()
        try:
            s = self._win_scale()
            bui.animate(self._root_widget, 'scale', {0.0: s * 0.05, 0.2: s})
        except Exception:
            pass
        notify('shape: ' + SHAPE_NAMES[self.sidx], (0.8, 0.9, 1.0))

    def _cycle_corners(self) -> None:
        self.fx['corners'] = (int(self.fx.get('corners', 1)) + 1) % \
            len(CORNER_RADII)
        save_fx(self.fx)
        self._rebuild()

    def _cycle_skin(self) -> None:
        self.fx['skin'] = (int(self.fx.get('skin', 1)) + 1) % len(SKIN_NAMES)
        save_fx(self.fx)
        self._rebuild()

    def _toggle_halo(self) -> None:
        self.fx['halo'] = not self.fx.get('halo', True)
        save_fx(self.fx)
        self._rebuild()

    def _apply_look(self, name: str) -> None:
        look = LOOKS.get(name)
        if not look:
            return
        for key in ('shape', 'theme', 'skin', 'corners'):
            if key in look:
                self.fx[key] = look[key]
        keys = PRESETS.get(look.get('preset', ''), [])
        for k in EFFECT_KEYS:
            self.fx['e_' + k] = k in keys
        save_fx(self.fx)
        if self.fx.get('sounds'):
            play('swish')
        notify('look: ' + name, (0.8, 0.9, 1.0))
        self._rebuild()

    def _cycle_speed_design(self) -> None:
        self.fx['speed'] = (int(self.fx['speed']) + 1) % 3
        save_fx(self.fx)
        self.show_tab('design')

    def _clear_panel(self) -> None:
        try:
            for child in self._panel.get_children():
                child.delete()
        except Exception:
            pass
        self._chat_widgets = []
        self._chat_kinds = []
        self._chat_col = None
        self._players_col = None
        self._input = None
        self._filter_input = None
        self._name_input = None
        self._search_input = None
        self._dm_col = None
        self._icon_box = None
        self._style_btn = None
        self._mod_text = None
        self._toggle_buttons = {}
        self._chat_sig = ()
        self._roster_sig = ()
        self._dm_ver = -1

    def show_tab(self, key: str) -> None:
        if self._input is not None:
            try:
                self._pending_input = bui.textwidget(query=self._input)
            except Exception:
                pass
        self.tab = key
        self._paint_tabs()
        self._clear_panel()
        builder = {
            'chat': self._build_chat, 'dms': self._build_dms,
            'friends': self._build_friends, 'players': self._build_players,
            'servers': self._build_servers, 'macros': self._build_macros,
            'stats': self._build_stats, 'effects': self._build_effects_tab,
            'design': self._build_design,
            'tools': self._build_tools, 'about': self._build_about,
            'history': self._build_history,
            'notes': self._build_notes, 'filters': self._build_filters,
            'profiles': self._build_profiles,
            'info': self._build_info, 'people': self._build_people,
            'party': self._build_party, 'auto': self._build_auto,
        }.get(key, self._build_chat)
        builder()

    def _paint_tabs(self) -> None:
        th = self._theme()
        rainbow_tabs = self.layer_on('tabs')
        for k, btn in self._tab_buttons.items():
            label = dict(TABS)[k]
            badge = UNREAD_COUNT(k)
            if badge:
                label += ' (' + str(badge) + ')'
            try:
                if rainbow_tabs:
                    bui.buttonwidget(edit=btn, label=ic(k) + label)
                else:
                    bui.buttonwidget(
                        edit=btn, label=ic(k) + label,
                        color=(0.70, 0.30, 0.90) if k == self.tab
                        else th['btn'])
            except Exception:
                pass
        self._move_indicator()

    def _move_indicator(self) -> None:
        idx = self._tab_index.get(self.tab)
        if self._ind is None or idx is None:
            return
        x, y, w, h = self.geo['tabs'][idx]
        if self.shape == 1:
            mir = bool(self.fx.get('mirror'))
            _ie(self._ind, position=(x + w + 2 if mir else x - 6, y),
                size=(4, h))
        else:
            _ie(self._ind, position=(x, y - 6), size=(w, 4))

    def insert_text(self, text: str) -> None:
        if self.tab != 'chat':
            self._pending_input = self._pending_input + text
            self.show_tab('chat')
            return
        try:
            cur = bui.textwidget(query=self._input)
            bui.textwidget(edit=self._input, text=(cur + text)[:100])
        except Exception:
            pass

    def _set_input(self, text: str) -> None:
        try:
            bui.textwidget(edit=self._input, text=text[:100])
        except Exception:
            pass

    def _get_input(self) -> str:
        try:
            return bui.textwidget(query=self._input)
        except Exception:
            return ''

    def _open_popup(self, title: str, rows: list[tuple],
                    subtitle: str = '') -> None:
        try:
            self._popup = Popup(title, rows, subtitle,
                                self.fx.get('theme', 'violet'))
        except Exception:
            say('could not open menu', (1.0, 0.4, 0.4))

    def _ask(self, title: str, initial: str,
             on_ok: Callable[[str], None], max_chars: int = 100) -> None:
        try:
            self._popup = InputPopup(title, initial, on_ok,
                                     self.fx.get('theme', 'violet'),
                                     max_chars)
        except Exception:
            say('could not open dialog', (1.0, 0.4, 0.4))

    def on_friend_request(self, name: str) -> None:
        th = self._theme()
        self._open_popup(
            'friend request', [
                (ic('accept') + 'accept ' + short(name, 18),
                 bui.Call(accept_friend, name), th['on']),
                (ic('decline') + 'decline',
                 bui.Call(decline_friend, name), th['off']),
                (ic('chat') + 'decide later', None, None)],
            short(name, 40) + ' wants to be your friend')
        if self.tab in ('friends', 'dms'):
            self.show_tab(self.tab)

    # ------------------------------------------------------- toasts
    def toast(self, text: str, color: Sequence[float] = (1, 1, 1)) -> None:
        if not self.fx.get('toasts', True):
            say(text, color)
            return
        try:
            while len(self._toasts) >= 3:
                old = self._toasts.pop(0)
                for w in old:
                    w.delete()
            slot = len(self._toasts)
            tcx, ty0, tstep = self.geo['toast']
            y = ty0 + slot * tstep
            th = self._theme()
            w = min(520, 40 + len(text) * 8)
            x = tcx - w / 2
            bg = bui.imagewidget(parent=self._root_widget, position=(x, y),
                                 size=(w, 30), texture=tex('white'),
                                 color=th['btn'], opacity=0.95)
            tx = bui.textwidget(parent=self._root_widget,
                                position=(tcx, y + 15), size=(0, 0),
                                h_align='center', v_align='center',
                                text=short(text, 70), scale=0.8,
                                color=tuple(color), maxwidth=w - 16)
            pair = [bg, tx]
            self._toasts.append(pair)
            try:
                bui.animate(bg, 'opacity', {0.0: 0.0, 0.2: 0.95, 3.0: 0.95,
                                            3.5: 0.0})
            except Exception:
                pass
            bui.apptimer(3.6, lambda p=pair: self._drop_toast(p))
        except Exception:
            say(text, color)

    def _drop_toast(self, pair: list) -> None:
        for w in pair:
            try:
                w.delete()
            except Exception:
                pass
        if pair in self._toasts:
            self._toasts.remove(pair)

    # ------------------------------------------------------- timers
    def _tick(self) -> None:
        if not self._alive():
            self._timer = None
            return
        self._tick_count += 1
        self._time += 0.05
        self._hue = (self._hue + SPEED_STEP[int(self.fx.get('speed', 1))
                                            % 3] * 0.5) % 1.0
        t = self._time

        for layer in self._layers:
            if self._tick_count % layer.every == 0:
                try:
                    layer.tick(t, self._hue)
                except Exception:
                    pass

        if self.tab == 'notes' and self._tick_count % 4 == 0:
            self._update_clocks()
        if self._tick_count % 2 == 0:
            if self._halo is not None:
                _ie(self._halo, color=rainbow(self._hue * 2, 0.8, 1.0),
                    opacity=0.28 + 0.14 * math.sin(t * 1.6))
            if self._glow is not None:
                _ie(self._glow, color=rainbow(self._hue * 2 + 0.5, 0.7, 1.0),
                    opacity=0.2 + 0.07 * math.sin(t * 1.1))
            if self._ind is not None:
                _ie(self._ind, color=rainbow(self._hue * 3 + 0.3))
            for i, w in enumerate(self._rb_texts):
                _te(w, color=rainbow(self._hue * 3 + i * 0.3))
            if self.tab == 'chat' and self.fx.get('rainbow', True):
                for i, w in enumerate(self._chat_widgets):
                    if i < len(self._chat_kinds) and \
                            self._chat_kinds[i] == 'normal':
                        _te(w, color=rainbow(self._hue * 3 + i * 0.07,
                                             0.75, 1.0))

        if self._tick_count % 10 == 0:          # every 0.5 s
            if self.tab == 'chat':
                self._refresh_chat()
            elif self.tab == 'players':
                self._refresh_players()
            elif self.tab == 'info' and self._hub is not None:
                self._hub.refresh()
            elif self.tab == 'people':
                self._refresh_people()
            elif self.tab == 'party' and getattr(self, '_poll_text', None):
                _te(self._poll_text, text=self._poll_summary())
            elif self.tab in ('dms', 'friends'):
                if self._dm_ver != DM_VERSION[0]:
                    self.show_tab(self.tab)
        if self._tick_count % 20 == 0:          # every 1 s
            self._update_status()
            self._paint_tabs()
            if self.tab == 'stats':
                self._refresh_stats_clock()

    def _update_status(self) -> None:
        info = host_info()
        roster = get_roster()
        mods = len(MODUSERS)
        txt = ('● ' + short(info['name'], 22) + ' · ' + str(len(roster)) +
               ' players · ' + str(mods) + ' plugin') if info \
            else '○ not connected'
        _te(self._status_text, text=txt)
        if self._mod_text is not None:
            _te(self._mod_text, text='users: ' + str(mods))

    # ======================================================= CHAT TAB
    def _build_chat(self) -> None:
        p = self._panel
        th = self._theme()
        PW = self.PANEL_W
        tray = bool(self.fx.get('tray', True))
        # bottom -> top:  big message box, style row, [tray], chat list
        # tray = fun commands + quick messages + icon palette (can be hidden)
        tray_h = 168 if tray else 0
        list_y = 104 + tray_h
        scroll = bui.scrollwidget(parent=p, position=(0, list_y),
                                  size=(PW, 452 - list_y),
                                  border_opacity=0.3)
        self._chat_col = bui.columnwidget(parent=scroll, border=2, margin=0)

        # filter row (top)
        self._filter_input = self._input_box(p, 0, 456, 150, 30,
                                             self._filter, 'filter', 30)
        b = self._btn(p, 154, 456, 92, 30, 'mentions',
                      lambda: self._toggle('filter_mentions'), 'mention',
                      None, 0.6)
        self._toggle_buttons['filter_mentions'] = (b, 'mentions', 'mention')
        self._paint_toggle('filter_mentions')
        self._btn(p, 250, 456, 60, 30, 'clear', self._clear_filter,
                  'clear', th['off'], 0.6)
        self._btn(p, 314, 456, 52, 30, 'log', self._export_log, 'log',
                  None, 0.6)
        self._btn(p, 370, 456, 66, 30, 'scan', scan_for_plugin_users,
                  'scan', th['on'], 0.6)
        self._mod_text = self._text(p, 440, 471, 'users: ' +
                                    str(len(MODUSERS)), 0.58,
                                    (0.8, 1, 0.9), 'left', 70)
        self._btn(p, 514, 456, 92, 30, 'discord', self._discord_menu,
                  'discord', (0.35, 0.40, 0.95), 0.6)
        self._btn(p, 610, 456, 130, 30,
                  'tray: ' + ('ON' if tray else 'hidden'),
                  self._toggle_tray, 'icons',
                  th['on'] if tray else None, 0.6)

        # message box: the very bottom, wide and tall
        self._input = self._input_box(p, 0, 2, 436, 56,
                                      self._pending_input, 'message', 100)
        self._pending_input = ''
        self._btn(p, 440, 4, 100, 52, 'ICONS', self._open_icons, 'icons',
                  (0.85, 0.55, 0.15), 0.85)
        self._btn(p, 544, 4, 104, 52, 'SEND', self._on_send, 'send',
                  th['on'], 1.0)
        self._btn(p, 652, 4, 88, 52, 'CLEAR', self._on_clear, 'clear',
                  th['off'], 0.8)

        # style / tools row
        y = 62
        self._btn(p, 0, y, 84, 34, 'copy', self._on_copy_input, 'copy',
                  None, 0.7)
        self._btn(p, 88, y, 84, 34, 'paste', self._on_paste, 'paste',
                  None, 0.7)
        self._style_btn = self._btn(
            p, 176, y, 150, 34,
            'style: ' + TEXT_STYLES[int(self.fx['style']) % len(
                TEXT_STYLES)], self._cycle_style, 'style', None, 0.7)
        b = self._btn(p, 330, y, 76, 34, 'wrap',
                      lambda: self._toggle('wrap'), 'wrap', None, 0.7)
        self._toggle_buttons['wrap'] = (b, 'wrap', 'wrap')
        self._paint_toggle('wrap')
        self._btn(p, 410, y, 92, 34, 'repeat', self._on_repeat, 'repeat',
                  None, 0.7)
        b = self._btn(p, 506, y, 98, 34, 'rainbow',
                      lambda: self._toggle('rainbow'), 'rainbow', None,
                      0.7)
        self._toggle_buttons['rainbow'] = (b, 'rainbow', 'rainbow')
        self._paint_toggle('rainbow')
        self._btn(p, 608, y, 132, 34, 'save macro', self._save_macro,
                  'save', None, 0.7)

        if tray:
            base = 100
            isc = bui.hscrollwidget(parent=p, position=(0, base),
                                    size=(PW, 64), border_opacity=0.2,
                                    highlight=False)
            self._icon_box = bui.containerwidget(parent=isc, size=(100, 60),
                                                 background=False)
            cs = bui.hscrollwidget(parent=p, position=(0, base + 66),
                                   size=(PW, 30), border_opacity=0.2,
                                   highlight=False)
            cw = 6 + len(ICON_CATEGORIES) * 82
            cc = bui.containerwidget(parent=cs, size=(cw, 26),
                                     background=False)
            for i, cat in enumerate(ICON_CATEGORIES):
                self._btn(cc, 4 + i * 82, 0, 78, 26, cat,
                          bui.Call(self._set_icon_cat, cat), '',
                          (0.70, 0.30, 0.90) if cat == self._icon_cat
                          else (0.30, 0.20, 0.50), 0.62)
            qs = bui.hscrollwidget(parent=p, position=(0, base + 98),
                                   size=(PW, 34), border_opacity=0.2,
                                   highlight=False)
            qw = 8 + len(QUICK_MESSAGES) * 78
            qc = bui.containerwidget(parent=qs, size=(qw, 28),
                                     background=False)
            for i, q in enumerate(QUICK_MESSAGES):
                self._btn(qc, 4 + i * 78, 1, 74, 26, q,
                          bui.Call(self._on_quick, q), '', (0.25, 0.32, 0.58),
                          0.62)
            fs = bui.hscrollwidget(parent=p, position=(0, base + 134),
                                   size=(PW, 34), border_opacity=0.2,
                                   highlight=False)
            fw = 8 + len(FUN_ITEMS) * 90
            fc = bui.containerwidget(parent=fs, size=(fw, 30),
                                     background=False)
            for i, (label, icon, func) in enumerate(FUN_ITEMS):
                self._btn(fc, 4 + i * 90, 1, 86, 28, label,
                          bui.Call(self._fun, func), icon,
                          (0.45, 0.25, 0.55), 0.65)
            self._fill_icons()
        else:
            self._icon_box = None
        self._refresh_chat(force=True)

    def _toggle_tray(self) -> None:
        self.fx['tray'] = not self.fx.get('tray', True)
        save_fx(self.fx)
        self.show_tab('chat')

    def _set_icon_cat(self, cat: str) -> None:
        self._icon_cat = cat
        self.show_tab('chat')

    def _fill_icons(self) -> None:
        if self._icon_box is None:
            return
        icons = build_palette(self._icon_cat)
        cw = {'art': 150, 'faces': 56}.get(self._icon_cat, 46)
        sc = {'art': 0.6, 'faces': 0.75}.get(self._icon_cat, 0.95)
        per_row = (len(icons) + 1) // 2
        total = 8 + max(1, per_row) * (cw + 4)
        try:
            bui.containerwidget(edit=self._icon_box, size=(total, 60))
        except Exception:
            pass
        if not icons:
            self._text(self._icon_box, 10, 30, 'nothing here yet - use '
                       'some icons first', 0.7, (0.8, 0.8, 0.9), 'left',
                       400)
            return
        for i, icon in enumerate(icons):
            row, col = i % 2, i // 2
            bui.buttonwidget(
                parent=self._icon_box,
                position=(4 + col * (cw + 4), 31 - row * 30),
                size=(cw, 27), label=icon, autoselect=True,
                color=(0.30, 0.20, 0.50), textcolor=(1, 1, 1),
                text_scale=sc, button_type='square',
                on_activate_call=bui.Call(self._insert_icon, icon))

    def _insert_icon(self, icon: str) -> None:
        if self.fx.get('sounds'):
            play('click01')
        push_recent(icon)
        self.insert_text(icon)

    def _fun(self, func: Callable) -> None:
        try:
            text = func()
        except Exception:
            return
        self._set_input(text)

    def _cycle_style(self) -> None:
        self.fx['style'] = (int(self.fx.get('style', 0)) + 1) % len(
            TEXT_STYLES)
        save_fx(self.fx)
        try:
            bui.buttonwidget(edit=self._style_btn, label=ic('style') +
                             'style: ' + TEXT_STYLES[int(self.fx['style'])])
        except Exception:
            pass

    def _tool_icon_style(self) -> None:
        order = ['symbols', 'game', 'none']
        cur = ICON_STYLE[0]
        nxt = order[(order.index(cur) + 1) % 3] if cur in order \
            else 'symbols'
        ICON_STYLE[0] = nxt
        self.fx['icon_style'] = nxt
        save_fx(self.fx)
        notify('button icons: ' + nxt, (0.8, 0.9, 1.0))
        self._rebuild()

    def _paint_toggle(self, key: str) -> None:
        pair = self._toggle_buttons.get(key)
        if pair is None:
            return
        th = self._theme()
        try:
            bui.buttonwidget(edit=pair[0],
                             color=th['on'] if self.fx.get(key)
                             else th['btn'])
        except Exception:
            pass

    def _toggle(self, key: str) -> None:
        self.fx[key] = not self.fx.get(key, False)
        save_fx(self.fx)
        self._paint_toggle(key)
        if key == 'filter_mentions':
            self._refresh_chat(force=True)

    def _on_send(self) -> None:
        text = self._get_input()
        if not text.strip():
            return
        send_chat(apply_text_fx(text, self.fx))
        self._set_input('')

    def _on_clear(self) -> None:
        self._set_input('')

    def _on_copy_input(self) -> None:
        text = self._get_input()
        if text:
            copy_text(text, 'message')

    def _on_paste(self) -> None:
        t = paste_text()
        if t:
            self.insert_text(t)
        else:
            notify('clipboard is empty', (1.0, 0.8, 0.4))

    def _on_quick(self, text: str) -> None:
        send_chat(apply_text_fx(text, self.fx))

    def _on_repeat(self) -> None:
        if REPEATER.active:
            REPEATER.stop()
            notify('repeat stopped', (1.0, 0.8, 0.4))
            return
        text = apply_text_fx(self._get_input(), self.fx)
        REPEATER.start(text, self.fx.get('rep_count', 3),
                       self.fx.get('rep_delay', 2.0))

    def _save_macro(self) -> None:
        text = self._get_input()
        if add_macro(text):
            notify('saved as macro', (0.6, 1.0, 0.6))
        else:
            notify('type something first (or macro list is full)',
                   (1.0, 0.7, 0.4))

    def _clear_filter(self) -> None:
        self._filter = ''
        try:
            bui.textwidget(edit=self._filter_input, text='')
        except Exception:
            pass
        self._refresh_chat(force=True)

    def _export_log(self) -> None:
        path = export_log()
        if path:
            notify('log saved: ' + short(path, 50), (0.6, 1.0, 0.6))
        else:
            notify('could not write the log file', (1.0, 0.5, 0.5))

    def _classify(self, msg: str) -> str:
        sender, sep, body = msg.partition(':')
        if not sep:
            return 'system'
        key = norm(body)
        for n in my_names():
            nk = norm(n)
            if nk and nk in key and not is_me(sender):
                return 'mention'
        if not is_me(sender) and has_keyword(body):
            return 'mention'
        if is_friend(sender.strip()):
            return 'friend'
        return 'normal'

    def _visible_chat(self) -> list[str]:
        try:
            msgs = list(bs.get_chat_messages())
        except Exception:
            return []
        out = []
        for m in msgs:
            who, _sep, body = m.partition(':')
            body = body.strip()
            if self.fx.get('hide_tags') and PROTO_RE.match(body):
                continue
            if _sep and is_ignored(who.strip()):
                continue
            out.append(m)
        return out

    def _refresh_chat(self, force: bool = False) -> None:
        if self._chat_col is None:
            return
        try:
            cur = bui.textwidget(query=self._filter_input).strip()
        except Exception:
            cur = self._filter
        if cur != self._filter:
            self._filter = cur
            force = True
        msgs = self._visible_chat()
        sig = (len(msgs), msgs[-1] if msgs else '')
        if not force and sig == self._chat_sig:
            return
        self._chat_sig = sig
        flt = self._filter.lower()
        shown = []
        for m in msgs[-80:]:
            kind = self._classify(m)
            if flt and flt not in m.lower():
                continue
            if self.fx.get('filter_mentions') and kind != 'mention':
                continue
            shown.append((m, kind))
        for w in self._chat_widgets:
            try:
                w.delete()
            except Exception:
                pass
        self._chat_widgets = []
        self._chat_kinds = []
        last = None
        scale = float(self.fx.get('scale', 0.8))
        colors = {'mention': (1.0, 0.85, 0.3), 'friend': (0.6, 1.0, 0.75),
                  'system': (0.7, 0.7, 0.85), 'normal': (0.95, 0.95, 0.95)}
        for m, kind in shown[-60:]:
            try:
                t = bui.textwidget(
                    parent=self._chat_col, size=(self.PANEL_W - 30, 26),
                    text=m, h_align='left', v_align='center',
                    maxwidth=self.PANEL_W - 40, scale=scale,
                    selectable=True, click_activate=True,
                    color=colors[kind],
                    on_activate_call=bui.Call(self._on_message, m))
                self._chat_widgets.append(t)
                self._chat_kinds.append(kind)
                last = t
            except Exception:
                break
        if last is not None:
            try:
                bui.containerwidget(edit=self._chat_col, visible_child=last)
            except Exception:
                pass

    def _on_message(self, msg: str) -> None:
        sender, sep, body = msg.partition(':')
        sender = sender.strip()
        body = body.strip() if sep else msg
        th = self._theme()
        rows: list[tuple] = [
            (ic('copy') + 'copy message',
             bui.Call(copy_text, msg, 'message'), None),
            (ic('copy') + 'copy text only',
             bui.Call(copy_text, body, 'text'), None),
            (ic('paste') + 'put in chat box',
             bui.Call(self.insert_text, body), None),
        ]
        if sep:
            rows.append((ic('name') + 'copy sender name',
                         bui.Call(copy_text, sender, 'name'), None))
            rows.insert(0, (ic('reply') + 'REPLY to ' + short(sender, 14),
                            bui.Call(self.open_reply, sender, body),
                            th['on']))
            rows.append((ic('send') + 'quick @' + short(sender, 14),
                         bui.Call(self.insert_text, '@' + sender + ' '),
                         None))
            if can_reach(sender):
                rows.append((ic('dms') + 'private message',
                             bui.Call(self.open_dm, sender), th['on']))
            rows.append((ic('add') + 'add friend (local)',
                         bui.Call(self._add_friend_msg, sender), None))
            entry = find_roster_entry(sender)
            if entry is not None:
                rows.append((ic('players') + 'player menu...',
                             bui.Call(self._player_menu, entry),
                             (0.55, 0.3, 0.75)))
        self._open_popup(short(sender or 'message', 28), rows,
                         short(body, 56) + ('  ✔ plugin' if sep and
                                            is_modder(sender) else ''))

    # ------------------------------------------------ reply / icons / discord
    def open_reply(self, sender: str, body: str) -> None:
        ReplyWindow(sender, body, self.fx, self.fx.get('theme', 'violet'))

    def _open_icons(self) -> None:
        IconPicker(self, self.fx.get('theme', 'violet'))

    def _discord_menu(self) -> None:
        th = self._theme()
        url = discord_url(self.fx)
        rows = []
        if url:
            rows.append((ic('discord') + 'JOIN ' + DISCORD_NAME + ' discord',
                         bui.Call(open_discord, self.fx), (0.35, 0.4, 0.95)))
            rows.append((ic('copy') + 'copy link',
                         bui.Call(copy_text, url, 'discord link'), None))
            rows.append((ic('send') + 'share link in chat',
                         bui.Call(send_chat, DISCORD_NAME + ' discord: ' + url), th['on']))
        else:
            rows.append((ic('discord') + 'no link yet - tap "set link"',
                         None, th['off']))
        rows.append((ic('edit') + 'set / change link',
                     self._discord_set, None))
        self._open_popup('discord', rows,
                         DISCORD_NAME + '  ' + short(url, 40) if url else 'by ' + CREDIT)

    def _discord_set(self) -> None:
        self._ask('discord invite link', self.fx.get('discord', '') or
                  DISCORD_URL, self._discord_save, 120)

    def _discord_save(self, text: str) -> None:
        self.fx['discord'] = text.strip()
        save_fx(self.fx)
        notify('discord link saved' if text.strip() else 'link cleared',
               (0.6, 0.7, 1.0))

    def _add_friend_msg(self, name: str) -> None:
        if add_friend(name):
            notify(short(name, 20) + ' added to friends', (0.6, 1.0, 0.6))
        else:
            notify('already in your friends', (1.0, 0.9, 0.5))

    # ===================================================== MESSAGES TAB
    def open_dm(self, peer: str) -> None:
        self._dm_peer = peer
        UNREAD.pop(peer, None)
        self.show_tab('dms')

    def _build_dms(self) -> None:
        p = self._panel
        th = self._theme()
        PW = self.PANEL_W
        self._dm_ver = DM_VERSION[0]
        convs = load_dm()
        peers = sorted(convs.keys(), key=lambda k: -float(
            convs[k][-1]['ts']) if convs[k] else 0)
        for f in load_friends():
            if f['name'] not in peers:
                peers.append(f['name'])
        if self._dm_peer and self._dm_peer not in peers:
            peers.insert(0, self._dm_peer)

        self._text(p, 4, 478, ic('dms') + 'conversations', 0.8,
                   (0.9, 0.85, 1.0))
        ls = bui.scrollwidget(parent=p, position=(0, 0), size=(206, 466),
                              border_opacity=0.3)
        lcol = bui.columnwidget(parent=ls, border=2, margin=0)
        if not peers:
            bui.textwidget(parent=lcol, size=(190, 60), text='no chats yet',
                           h_align='left', v_align='center', scale=0.8,
                           color=(0.8, 0.8, 0.9))
        for name in peers:
            n_unread = UNREAD.get(name, 0)
            label = short(name, 15) + (' (' + str(n_unread) + ')'
                                       if n_unread else '')
            sel = (name == self._dm_peer)
            mark = '✔' if is_modder(name) else (
                ic('add') if is_friend(name) else '')
            bui.buttonwidget(
                parent=lcol, size=(190, 38),
                label=(mark + ' ' if mark else '') + label,
                autoselect=True, text_scale=0.78, button_type='square',
                color=(0.70, 0.30, 0.90) if sel else (
                    th['on'] if n_unread else th['btn']),
                textcolor=(1, 1, 1),
                on_activate_call=self._wrap(bui.Call(self.open_dm, name)))

        tx = 216
        tw = PW - tx
        if not self._dm_peer:
            self._text(p, tx + tw / 2, 260,
                       'pick a conversation, or tap a plugin user\n'
                       'and choose "message"', 0.8, (0.8, 0.8, 0.95),
                       'center', tw - 20)
            return
        reach = can_reach(self._dm_peer)
        self._text(p, tx + 4, 478, ic('dms') + short(self._dm_peer, 22),
                   0.95, (1, 0.9, 1), 'left', 260)
        self._text(p, tx + tw - 4, 478,
                   ('✔ plugin user' if is_modder(self._dm_peer) else
                    ('friend' if reach else 'not detected - scan')),
                   0.7, (0.6, 1.0, 0.7) if reach else (1, 0.7, 0.4),
                   'right', 200)
        if not my_names():
            self._text(p, tx + 4, 458, 'set your name in tools first', 0.65,
                       (1, 0.7, 0.4), 'left', 300)
        sc = bui.scrollwidget(parent=p, position=(tx, 142),
                              size=(tw, 310), border_opacity=0.3)
        self._dm_col = bui.columnwidget(parent=sc, border=2, margin=0)
        last = None
        for item in load_dm().get(self._dm_peer, [])[-70:]:
            for ln in self._wrap_text(str(item.get('t', '')), 44):
                last = self._dm_row(ln, bool(item.get('me')))
        if last is None:
            bui.textwidget(parent=self._dm_col, size=(tw - 30, 40),
                           text='say hi!', h_align='center',
                           v_align='center', scale=0.9,
                           color=(0.8, 0.8, 0.9))
        else:
            try:
                bui.containerwidget(edit=self._dm_col, visible_child=last)
            except Exception:
                pass

        # quick replies
        qs = bui.hscrollwidget(parent=p, position=(tx, 104),
                               size=(tw, 34), border_opacity=0.2,
                               highlight=False)
        qc = bui.containerwidget(parent=qs, size=(8 + len(DM_QUICK) * 74,
                                                  28), background=False)
        for i, q in enumerate(DM_QUICK):
            self._btn(qc, 4 + i * 74, 1, 70, 26, q,
                      bui.Call(self._dm_quick, q), '', (0.25, 0.32, 0.58),
                      0.62)

        self._input = self._input_box(p, tx, 58, tw - 204, 40,
                                      self._pending_input, 'message', 100)
        self._pending_input = ''
        self._btn(p, tx + tw - 198, 58, 96, 40, 'SEND', self._dm_send,
                  'send', th['on'], 0.85)
        self._btn(p, tx + tw - 98, 58, 98, 40, 'friend', self._dm_friend,
                  'add', None, 0.8)
        self._btn(p, tx, 8, 110, 40, 'clear chat', self._dm_clear, 'clear',
                  th['off'], 0.7)
        self._btn(p, tx + 114, 8, 110, 40, 'copy chat', self._dm_copy,
                  'copy', None, 0.7)
        self._btn(p, tx + 228, 8, 110, 40, 'whisper ' +
                  ('on' if self.fx.get('whisper') else 'off'),
                  self._dm_whisper, 'whisper',
                  th['on'] if self.fx.get('whisper') else None, 0.68)
        self._btn(p, tx + 342, 8, 90, 40, 'join', self._dm_join, 'join',
                  None, 0.7)
        self._btn(p, tx + 436, 8, 88, 40, 'scan', scan_for_plugin_users,
                  'scan', None, 0.7)

    @staticmethod
    def _wrap_text(text: str, width: int) -> list[str]:
        words = text.split(' ')
        lines, cur = [], ''
        for w in words:
            while len(w) > width:
                if cur:
                    lines.append(cur)
                    cur = ''
                lines.append(w[:width])
                w = w[width:]
            if len(cur) + len(w) + (1 if cur else 0) > width:
                lines.append(cur)
                cur = w
            else:
                cur = (cur + ' ' + w) if cur else w
        if cur:
            lines.append(cur)
        return lines or ['']

    def _dm_row(self, text: str, mine: bool) -> Any:
        th = self._theme()
        tw = self.PANEL_W - 216 - 30
        w = min(tw - 20, max(60, int(len(text) * 8.6) + 26))
        row = bui.containerwidget(parent=self._dm_col, size=(tw, 34),
                                  background=False)
        x = tw - w - 6 if mine else 6
        try:
            bui.imagewidget(parent=row, position=(x, 2), size=(w, 30),
                            texture=tex('white'),
                            color=th['mine'] if mine else th['theirs'],
                            opacity=0.95)
        except Exception:
            pass
        bui.textwidget(parent=row, position=(x + 12, 17), size=(0, 0),
                       h_align='left', v_align='center', text=text,
                       scale=0.75, maxwidth=w - 18, color=(1, 1, 1))
        return row

    def _dm_quick(self, text: str) -> None:
        if self._dm_peer and send_dm(self._dm_peer, text):
            self._dm_ver = -1

    def _dm_send(self) -> None:
        text = self._get_input()
        if not text.strip() or not self._dm_peer:
            return
        if send_dm(self._dm_peer, text):
            self._set_input('')
            self._dm_ver = -1

    def _dm_friend(self) -> None:
        if self._dm_peer:
            request_friend(self._dm_peer)

    def _dm_clear(self) -> None:
        if self._dm_peer:
            clear_dm(self._dm_peer)

    def _dm_copy(self) -> None:
        lines = [('me: ' if i.get('me') else self._dm_peer + ': ') +
                 str(i.get('t', '')) for i in load_dm().get(self._dm_peer,
                                                            [])]
        copy_text('\n'.join(lines), 'chat')

    def _dm_whisper(self) -> None:
        self.fx['whisper'] = not self.fx.get('whisper', True)
        save_fx(self.fx)
        self.show_tab('dms')

    def _dm_join(self) -> None:
        f = get_friend(self._dm_peer)
        srv = (f or {}).get('server')
        if srv and srv.get('address'):
            join_server(srv)
        else:
            notify('no server known for this person yet', (1.0, 0.7, 0.4))

    # ====================================================== FRIENDS TAB
    def _build_friends(self) -> None:
        p = self._panel
        th = self._theme()
        self._dm_ver = DM_VERSION[0]
        self._name_input = self._input_box(p, 0, 450, 230, 38, '',
                                           'friend name', 30)
        self._btn(p, 234, 450, 80, 38, 'add', self._fr_add, 'add',
                  th['on'], 0.78)
        self._btn(p, 318, 450, 104, 38, 'request', self._fr_request, 'req',
                  None, 0.78)
        self._btn(p, 426, 450, 96, 38, 'scan', scan_for_plugin_users,
                  'scan', None, 0.78)
        self._btn(p, 526, 450, 104, 38, 'refresh',
                  bui.Call(self.show_tab, 'friends'), 'refresh', None, 0.78)
        self._btn(p, 634, 450, 106, 38, 'plugin users', self._fr_from_mods,
                  'plugin', None, 0.7)

        scroll = bui.scrollwidget(parent=p, position=(0, 0),
                                  size=(self.PANEL_W, 440),
                                  border_opacity=0.3)
        col = bui.columnwidget(parent=scroll, border=2, margin=0)
        rw = self.PANEL_W - 30

        for name in list(PENDING):
            row = bui.containerwidget(parent=col, size=(rw, 52),
                                      background=False)
            self._text(row, 6, 26, ic('req') + 'request: ' +
                       short(name, 24), 0.85, (1, 0.8, 0.95), 'left', 330)
            self._btn(row, 360, 6, 150, 40, 'accept',
                      bui.Call(accept_friend, name), 'accept', th['on'],
                      0.8)
            self._btn(row, 516, 6, 150, 40, 'decline',
                      bui.Call(decline_friend, name), 'decline',
                      th['off'], 0.8)

        friends = load_friends()
        if not friends and not PENDING:
            bui.textwidget(
                parent=col, size=(rw, 70),
                text='no friends yet - press "scan", then tap a plugin\n'
                     'user in the players tab and choose "friend request"',
                h_align='left', v_align='center', scale=0.8,
                color=(0.8, 0.8, 0.9))
        for f in friends:
            name = f.get('name', '?')
            key = norm(name)
            online = key in ONLINE
            srv = f.get('server') or {}
            row = bui.containerwidget(parent=col, size=(rw, 58),
                                      background=False)
            star = '★ ' if f.get('fav') else ''
            plug = ' ✔' if is_modder(name) else ''
            self._text(row, 6, 38, ('● ' if online else '○ ') + star +
                       short(name, 20) + plug, 0.88,
                       (0.6, 1.0, 0.7) if online else (0.85, 0.85, 0.95),
                       'left', 290)
            if f.get('note'):
                sub = 'note: ' + short(str(f['note']), 34)
            elif online:
                sub = 'online in ' + short(str(srv.get('name', '?')), 22)
            elif f.get('last_seen'):
                sub = ('last seen ' + ago(float(f['last_seen'])) +
                       (' in ' + short(str(srv.get('name', '?')), 18)
                        if srv.get('name') else ''))
            else:
                sub = 'never seen'
            self._text(row, 6, 14, sub, 0.6, (0.75, 0.75, 0.9), 'left',
                       290)
            unread = UNREAD.get(name, 0)
            self._btn(row, 302, 8, 70, 40, 'dm' + (
                ' ' + str(unread) if unread else ''),
                bui.Call(self.open_dm, name), 'dms',
                th['on'] if unread else None, 0.72)
            self._btn(row, 376, 8, 62, 40, 'join',
                      bui.Call(self._fr_join, f), 'join', None, 0.72)
            self._btn(row, 442, 8, 44, 40, '',
                      bui.Call(self._fr_fav, name, not f.get('fav')), 'fav',
                      (0.62, 0.52, 0.20) if f.get('fav') else None, 0.7)
            self._btn(row, 490, 8, 58, 40, 'note',
                      bui.Call(self._fr_note, f), 'note', None, 0.72)
            self._btn(row, 552, 8, 66, 40, 'invite',
                      bui.Call(self._fr_invite, name), 'invite', None,
                      0.68)
            self._btn(row, 622, 8, 56, 40, '', bui.Call(self._fr_remove,
                                                        name), 'del',
                      th['off'], 0.7)

    def _fr_name(self) -> str:
        try:
            return bui.textwidget(query=self._name_input).strip()
        except Exception:
            return ''

    def _fr_add(self) -> None:
        name = self._fr_name()
        if not name:
            notify('type a name first', (1.0, 0.7, 0.4))
            return
        if add_friend(name):
            notify(short(name, 20) + ' added (local)', (0.6, 1.0, 0.6))
        else:
            notify('already in your friends', (1.0, 0.9, 0.5))
        self.show_tab('friends')

    def _fr_request(self) -> None:
        name = self._fr_name()
        if not name:
            notify('type a name first', (1.0, 0.7, 0.4))
            return
        request_friend(name)

    def _fr_from_mods(self) -> None:
        rows = []
        for v in list(MODUSERS.values())[:14]:
            n = v.get('name', '?')
            if is_me(n):
                continue
            rows.append((ic('req') + short(n, 28),
                         bui.Call(request_friend, n), None))
        if not rows:
            notify('no plugin users detected yet - press scan',
                   (1.0, 0.8, 0.4))
            return
        self._open_popup('plugin users here', rows,
                         'tap one to send a friend request')

    def _fr_join(self, f: dict) -> None:
        srv = f.get('server')
        if srv and srv.get('address'):
            join_server(srv)
        else:
            notify('no server known for this friend yet', (1.0, 0.7, 0.4))

    def _fr_fav(self, name: str, value: bool) -> None:
        update_friend(name, fav=bool(value))
        self.show_tab('friends')

    def _fr_note(self, f: dict) -> None:
        name = f.get('name', '')
        self._ask('note for ' + short(name, 20), str(f.get('note', '')),
                  lambda t, n=name: self._fr_set_note(n, t), 40)

    def _fr_set_note(self, name: str, text: str) -> None:
        update_friend(name, note=text.strip())
        self.show_tab('friends')

    def _fr_invite(self, name: str) -> None:
        info = host_info()
        if not info or not info.get('address'):
            notify('connect to a server first', (1.0, 0.7, 0.4))
            return
        addr = info['address'] + (':' + str(info['port'])
                                  if info.get('port') else '')
        if can_reach(name):
            send_dm(name, 'join me: ' + info['name'] + ' ' + addr)
        else:
            notify(short(name, 18) + ' has no chat plus', (1.0, 0.6, 0.4))

    def _fr_remove(self, name: str) -> None:
        remove_friend(name)
        self.show_tab('friends')

    # ===================================================== PLAYERS TAB
    def _build_players(self) -> None:
        p = self._panel
        th = self._theme()
        self._search_input = self._input_box(p, 0, 452, 150, 34,
                                             self._search, 'search', 24)
        self._btn(p, 154, 452, 120, 34, 'sort: ' + PLAYER_SORTS[
            int(self.fx.get('sort_players', 0)) % 3], self._sort_players,
            'sort', None, 0.6)
        b = self._btn(p, 278, 452, 104, 34, 'friends',
                      lambda: self._toggle_players('friends_only'), 'add',
                      None, 0.6)
        self._toggle_buttons['friends_only'] = (b, 'friends', 'add')
        self._paint_toggle('friends_only')
        self._btn(p, 386, 452, 84, 34, 'refresh',
                  bui.Call(self._refresh_players, True), 'refresh', None,
                  0.6)
        self._btn(p, 474, 452, 78, 34, 'names', self._copy_all_names,
                  'copy', None, 0.6)
        self._btn(p, 556, 452, 90, 34, 'ping all', send_ping_all, 'ping',
                  (0.2, 0.55, 0.85), 0.6)
        self._btn(p, 650, 452, 90, 34, 'scan', scan_for_plugin_users,
                  'scan', th['on'], 0.6)
        scroll = bui.scrollwidget(parent=p, position=(0, 0),
                                  size=(self.PANEL_W, 444),
                                  border_opacity=0.3)
        self._players_col = bui.columnwidget(parent=scroll, border=2,
                                             margin=0)
        self._refresh_players(True)

    def _toggle_players(self, key: str) -> None:
        self.fx[key] = not self.fx.get(key, False)
        save_fx(self.fx)
        self._paint_toggle(key)
        self._refresh_players(True)

    def _sort_players(self) -> None:
        self.fx['sort_players'] = (int(self.fx.get('sort_players', 0)) + 1) % 3
        save_fx(self.fx)
        self.show_tab('players')

    def _filtered_roster(self) -> list[dict]:
        roster = get_roster()
        try:
            self._search = bui.textwidget(query=self._search_input).strip()
        except Exception:
            pass
        s = self._search.lower()
        if s:
            roster = [r for r in roster if any(
                s in n.lower() for n in roster_all_names(r))]
        if self.fx.get('friends_only'):
            roster = [r for r in roster if is_friend(
                roster_ingame_name(r))]
        mode = int(self.fx.get('sort_players', 0)) % 3
        if mode == 1:
            roster.sort(key=lambda r: roster_ingame_name(r).lower())
        elif mode == 2:
            roster.sort(key=lambda r: int(r.get('client_id') or 0))
        return roster

    def _refresh_players(self, force: bool = False) -> None:
        if self._players_col is None:
            return
        roster = self._filtered_roster()
        sig = (tuple((r.get('client_id'), r.get('display_string'))
                     for r in roster), len(MODUSERS), self._search)
        if not force and sig == self._roster_sig:
            return
        self._roster_sig = sig
        try:
            for child in self._players_col.get_children():
                child.delete()
        except Exception:
            pass
        if not roster:
            bui.textwidget(parent=self._players_col,
                           size=(self.PANEL_W - 30, 40),
                           text='no players (join a server first)',
                           h_align='left', v_align='center', scale=0.9,
                           color=(0.8, 0.8, 0.9))
            return
        th = self._theme()
        for i, entry in enumerate(roster):
            cid = entry.get('client_id')
            n = roster_ingame_name(entry)
            mark = ('✔ ' if is_modder(n) else '') + (
                ic('add') if is_friend(n) else '')
            label = (mark + short(n, 22) + '   [' +
                     short(roster_account_name(entry), 18) + ']   id ' +
                     str(cid))
            bui.buttonwidget(
                parent=self._players_col, size=(self.PANEL_W - 40, 40),
                label=label, autoselect=True, button_type='square',
                color=tuple(c + (0.05 if i % 2 else 0.0)
                            for c in th['btn']),
                textcolor=(1, 1, 1), text_scale=0.85,
                on_activate_call=self._wrap(bui.Call(self._player_menu,
                                                     entry)))

    def _copy_all_names(self) -> None:
        copy_text(', '.join(roster_ingame_name(r) for r in get_roster()),
                  'names')

    def _player_menu(self, entry: dict) -> None:
        name = roster_ingame_name(entry)
        acct = roster_account_name(entry)
        cid = entry.get('client_id')
        aid = entry.get('account_id')
        th = self._theme()
        mod = is_modder(name)
        rows: list[tuple] = []
        if can_reach(name):
            rows.append((ic('dms') + 'private message',
                         bui.Call(self.open_dm, name), th['on']))
        else:
            rows.append((ic('scan') + 'no plugin detected - scan',
                         scan_for_plugin_users, th['off']))
        rows.insert(0, (ic('ping') + 'PING ' + short(name, 14) +
                        ('  (' + str(PING_RESULTS[norm(name)]) + ' ms)'
                         if norm(name) in PING_RESULTS else ''),
                        bui.Call(send_ping, name), (0.2, 0.55, 0.85)))
        rows.append((ic('req') + 'friend request' +
                     ('' if mod else ' (needs plugin)'),
                     bui.Call(request_friend, name),
                     th['on'] if mod else None))
        rows += [
            (ic('add') + 'add to friends (local)',
             bui.Call(self._add_friend_msg, name), None),
            (ic('copy') + 'copy name', bui.Call(copy_text, name, 'name'),
             None),
            (ic('copy') + 'copy account name',
             bui.Call(copy_text, acct, 'account'), None),
            (ic('copy') + 'copy client id',
             bui.Call(copy_text, str(cid), 'id'), None),
        ]
        if aid:
            rows.append((ic('copy') + 'copy account id',
                         bui.Call(copy_text, str(aid), 'account id'), None))
        rows += [
            (ic('paste') + 'put name in chat box',
             bui.Call(self.insert_text, name), None),
            (ic('send') + 'say name in chat', bui.Call(send_chat, name),
             None),
            (ic('cmd') + 'server commands...',
             bui.Call(self._commands_menu, entry), (0.55, 0.3, 0.75)),
            (ic('kick') + 'vote kick (game)',
             bui.Call(self._native_kick, cid, name), th['off']),
        ]
        self._open_popup(name, rows, 'account: ' + acct + '   id ' +
                         str(cid) + ('   ✔ plugin' if mod else ''))

    def _commands_menu(self, entry: dict) -> None:
        cid = entry.get('client_id')
        name = roster_ingame_name(entry)
        rows: list[tuple] = []
        for label, template in SERVER_COMMANDS:
            cmd = template.format(id=cid)
            rows.append((ic('cmd') + cmd,
                         bui.Call(self._insert_command, cmd), None))
        self._open_popup('commands for ' + short(name, 20), rows,
                         'inserted in the chat box - press SEND')

    def _insert_command(self, cmd: str) -> None:
        if self.tab != 'chat':
            self._pending_input = cmd
            self.show_tab('chat')
        else:
            self._set_input(cmd)

    def _native_kick(self, client_id: Any, name: str) -> None:
        try:
            bs.disconnect_client(int(client_id))
            notify('kick requested for ' + short(name, 20), (1.0, 0.7, 0.4))
        except Exception:
            notify('kick not possible here', (1.0, 0.4, 0.4))

    # ===================================================== SERVERS TAB
    def _build_servers(self) -> None:
        p = self._panel
        th = self._theme()
        cur = host_info()
        self._search_input = self._input_box(p, 0, 452, 190, 34,
                                             self._search, 'search', 24)
        self._btn(p, 194, 452, 150, 34, 'sort: ' + SERVER_SORTS[
            int(self.fx.get('sort_servers', 0)) % 3], self._sort_servers,
            'sort', None, 0.68)
        self._btn(p, 348, 452, 120, 34, 'add current', self._add_current,
                  'add', th['on'], 0.68)
        self._btn(p, 472, 452, 120, 34, 'stop re-join', self._stop_rejoin,
                  'stop', th['off'], 0.68)
        self._btn(p, 596, 452, 144, 34, 'clear unpinned',
                  self._clear_unpinned, 'del', th['off'], 0.68)
        self._text(p, 4, 430, ic('servers') + (
            'now: ' + short(cur['name'], 34) if cur else 'not connected'),
            0.75, (0.9, 0.85, 1), 'left', 330)
        self._btn(p, 340, 416, 100, 28, 'copy all', self._copy_all_servers,
                  'export', None, 0.62)
        self._btn(p, 444, 416, 130, 28, 'import (paste)',
                  self._import_servers, 'import', None, 0.62)
        self._btn(p, 578, 416, 162, 28, 'search / refresh',
                  bui.Call(self.show_tab, 'servers'), 'refresh', None, 0.62)

        servers = load_servers()
        s_q = ''
        try:
            s_q = bui.textwidget(query=self._search_input).strip().lower()
        except Exception:
            pass
        if s_q:
            servers = [s for s in servers if s_q in str(
                s.get('name', '')).lower() or s_q in str(
                s.get('address', '')).lower()]
        mode = int(self.fx.get('sort_servers', 0)) % 3
        if mode == 1:
            servers.sort(key=lambda s: (not s.get('pin', False),
                                        -int(s.get('count', 0))))
        elif mode == 2:
            servers.sort(key=lambda s: (not s.get('pin', False),
                                        str(s.get('name', '')).lower()))
        scroll = bui.scrollwidget(parent=p, position=(0, 0),
                                  size=(self.PANEL_W, 410),
                                  border_opacity=0.3)
        col = bui.columnwidget(parent=scroll, border=2, margin=0)
        rw = self.PANEL_W - 30
        if not servers:
            bui.textwidget(parent=col, size=(rw, 50),
                           text='no servers yet - join one and it shows '
                                'up here', h_align='left', v_align='center',
                           scale=0.85, color=(0.8, 0.8, 0.9))
            return
        for s in servers:
            row = bui.containerwidget(parent=col, size=(rw, 56),
                                      background=False)
            pin = '★ ' if s.get('pin') else ''
            self._text(row, 6, 38, pin + short(str(s.get('name', '?')), 28),
                       0.9, (1, 0.9, 1), 'left', 330)
            addr = str(s.get('address') or 'address unknown')
            if s.get('port'):
                addr += ':' + str(s.get('port'))
            self._text(row, 6, 15, addr + '   x' + str(s.get('count', 1)) +
                       '   ' + ago(float(s.get('last', 0))), 0.6,
                       (0.75, 0.75, 0.9), 'left', 330)
            self._btn(row, 340, 8, 58, 40, 'join', bui.Call(self._join, s),
                      'join', th['on'], 0.7)
            self._btn(row, 402, 8, 74, 40, 're-join',
                      bui.Call(self._rejoin, s), 'rejoin', None, 0.65)
            self._btn(row, 480, 8, 58, 40, 'copy',
                      bui.Call(self._copy_server, s), 'copy', None, 0.7)
            self._btn(row, 542, 8, 62, 40, 'share',
                      bui.Call(self._share_server, s), 'share', None, 0.7)
            self._btn(row, 608, 8, 46, 40, '', bui.Call(self._pin, s),
                      'pin', (0.62, 0.52, 0.20) if s.get('pin') else None,
                      0.7)
            self._btn(row, 658, 8, 46, 40, '', bui.Call(self._delete, s),
                      'del', th['off'], 0.7)

    @staticmethod
    def _server_key(s: dict) -> tuple:
        return (s.get('name'), s.get('address'), s.get('port'))

    def _sort_servers(self) -> None:
        self.fx['sort_servers'] = (int(self.fx.get('sort_servers', 0)) +
                                   1) % 3
        save_fx(self.fx)
        self.show_tab('servers')

    def _join(self, s: dict) -> None:
        REJOINER.stop(quiet=True)
        join_server(s)

    def _rejoin(self, s: dict) -> None:
        REJOINER.start(s, self.fx.get('try_count', 5),
                       self.fx.get('try_delay', 5.0))

    def _stop_rejoin(self) -> None:
        REJOINER.stop()

    def _copy_server(self, s: dict) -> None:
        text = str(s.get('address') or s.get('name') or '')
        if s.get('port'):
            text += ':' + str(s.get('port'))
        copy_text(text, 'address')

    def _share_server(self, s: dict) -> None:
        text = str(s.get('name', '?')) + ' ' + str(s.get('address', ''))
        if s.get('port'):
            text += ':' + str(s.get('port'))
        self.insert_text(text)

    def _pin(self, s: dict) -> None:
        servers = load_servers()
        for x in servers:
            if self._server_key(x) == self._server_key(s):
                x['pin'] = not x.get('pin', False)
        save_servers(servers)
        self.show_tab('servers')

    def _delete(self, s: dict) -> None:
        save_servers([x for x in load_servers()
                      if self._server_key(x) != self._server_key(s)])
        self.show_tab('servers')

    def _add_current(self) -> None:
        info = host_info()
        if info is None:
            notify('not connected to a server', (1.0, 0.6, 0.4))
            return
        record_server(info)
        self.show_tab('servers')

    def _clear_unpinned(self) -> None:
        self._confirm('delete all unpinned servers?',
                      lambda: (save_servers([x for x in load_servers()
                                             if x.get('pin')]),
                               self.show_tab('servers')))

    def _copy_all_servers(self) -> None:
        copy_text('\n'.join(server_line(s) for s in load_servers()),
                  'servers')

    def _import_servers(self) -> None:
        n = import_servers(paste_text())
        notify('imported ' + str(n) + ' servers', (0.6, 1.0, 0.6) if n
               else (1.0, 0.8, 0.4))
        self.show_tab('servers')

    def _confirm(self, title: str, on_yes: Callable) -> None:
        th = self._theme()
        self._open_popup(title, [
            (ic('accept') + 'yes, do it', on_yes, th['off']),
            (ic('close') + 'cancel', None, None)])

    # ====================================================== MACROS TAB
    def _build_macros(self) -> None:
        p = self._panel
        th = self._theme()
        self._text(p, 0, 478, ic('macros') + 'macros - saved messages '
                   '(use  ||  to send several in a row)', 0.78,
                   (0.9, 0.85, 1), 'left', 600)
        self._input = self._input_box(p, 0, 436, 520, 38,
                                      self._pending_input, 'new macro', 100)
        self._pending_input = ''
        self._btn(p, 526, 436, 100, 38, 'add', self._macro_add, 'add',
                  th['on'], 0.8)
        self._btn(p, 630, 436, 110, 38, 'examples', self._macro_examples,
                  'fun', None, 0.75)
        scroll = bui.scrollwidget(parent=p, position=(0, 0),
                                  size=(self.PANEL_W, 426),
                                  border_opacity=0.3)
        col = bui.columnwidget(parent=scroll, border=2, margin=0)
        rw = self.PANEL_W - 30
        items = load_macros()
        if not items:
            bui.textwidget(parent=col, size=(rw, 60),
                           text='no macros yet - type one above, or press\n'
                                '"save macro" in the chat tab',
                           h_align='left', v_align='center', scale=0.8,
                           color=(0.8, 0.8, 0.9))
        for i, m in enumerate(items):
            row = bui.containerwidget(parent=col, size=(rw, 54),
                                      background=False)
            self._text(row, 6, 36, short(str(m.get('name', '?')), 26), 0.88,
                       (1, 0.9, 1), 'left', 320)
            self._text(row, 6, 14, short(str(m.get('text', '')), 54), 0.6,
                       (0.75, 0.75, 0.9), 'left', 330)
            self._btn(row, 340, 6, 80, 40, 'send',
                      bui.Call(self._macro_send, str(m.get('text', ''))),
                      'send', th['on'], 0.75)
            self._btn(row, 424, 6, 80, 40, 'insert',
                      bui.Call(self._macro_insert, str(m.get('text', ''))),
                      'paste', None, 0.72)
            self._btn(row, 508, 6, 80, 40, 'edit',
                      bui.Call(self._macro_edit, i), 'edit', None, 0.75)
            self._btn(row, 592, 6, 80, 40, 'del',
                      bui.Call(self._macro_del, i), 'del', th['off'], 0.75)

    def _macro_add(self) -> None:
        text = self._get_input()
        if add_macro(text):
            self.show_tab('macros')
        else:
            notify('type a macro first (max ' + str(MAX_MACROS) + ')',
                   (1.0, 0.7, 0.4))

    def _macro_examples(self) -> None:
        added = 0
        for name, text in [
                ('greeting', 'hi everyone || how are you all?'),
                ('gg sequence', 'gg || wp || good game everyone'),
                ('rules', 'be nice || no spam || have fun'),
                ('afk', 'afk for a minute, brb')]:
            if add_macro(text, name):
                added += 1
        notify('added ' + str(added) + ' examples', (0.6, 1.0, 0.6))
        self.show_tab('macros')

    def _macro_send(self, text: str) -> None:
        run_macro(text, self.fx)

    def _macro_insert(self, text: str) -> None:
        self.insert_text(text.split('||')[0].strip())

    def _macro_edit(self, idx: int) -> None:
        items = load_macros()
        if 0 <= idx < len(items):
            self._ask('edit macro', str(items[idx].get('text', '')),
                      lambda t, i=idx: self._macro_set(i, t))

    def _macro_set(self, idx: int, text: str) -> None:
        items = load_macros()
        if 0 <= idx < len(items) and text.strip():
            items[idx]['text'] = text.strip()
            items[idx]['name'] = short(text.strip(), 14)
            save_macros(items)
        self.show_tab('macros')

    def _macro_del(self, idx: int) -> None:
        items = load_macros()
        if 0 <= idx < len(items):
            del items[idx]
            save_macros(items)
        self.show_tab('macros')

    # ======================================================= STATS TAB
    def _build_stats(self) -> None:
        p = self._panel
        th = self._theme()
        self._stat_widgets: dict = {}
        self._text(p, 0, 478, ic('stats') + 'session statistics', 1.0,
                   (1, 0.9, 1))
        self._btn(p, 520, 452, 100, 34, 'copy', self._stats_copy, 'copy',
                  None, 0.75)
        self._btn(p, 624, 452, 116, 34, 'reset', self._stats_reset,
                  'reset', th['off'], 0.75)

        friends = load_friends()
        cards = [
            ('session', hms(time.time() - STATS['start'])),
            ('in this server', hms(time.time() - STATS['joined'])),
            ('messages seen', str(STATS['seen'])),
            ('messages sent', str(STATS['sent'])),
            ('mentions', str(STATS['mentions'])),
            ('dms in / out', str(STATS['dm_in']) + ' / ' +
             str(STATS['dm_out'])),
            ('friends online', str(len(ONLINE)) + ' / ' +
             str(len(friends))),
            ('plugin users here', str(len(MODUSERS))),
            ('servers saved', str(len(load_servers()))),
        ]
        bw, bh = 238, 56
        for i, (label, value) in enumerate(cards):
            r, c = divmod(i, 3)
            x, y = c * (bw + 8), 392 - r * (bh + 8)
            bui.imagewidget(parent=p, position=(x, y), size=(bw, bh),
                            texture=tex('white'), color=th['btn'],
                            opacity=0.55)
            self._text(p, x + 10, y + 40, label, 0.68, (0.85, 0.85, 1.0),
                       'left', bw - 20)
            w = self._text(p, x + 10, y + 18, value, 1.1, (1, 1, 1),
                           'left', bw - 20)
            self._stat_widgets[label] = w

        # top talkers with bars
        self._text(p, 0, 190, ic('chat') + 'top talkers', 0.9,
                   (1, 0.9, 1))
        top = STATS['talkers'].most_common(6)
        biggest = max([n for _, n in top] or [1])
        for i, (name, n) in enumerate(top):
            y = 158 - i * 26
            self._text(p, 4, y + 8, short(str(name), 14), 0.7,
                       (0.9, 0.9, 1), 'left', 120)
            wbar = max(6, int(190 * n / float(biggest)))
            bui.imagewidget(parent=p, position=(130, y), size=(wbar, 16),
                            texture=tex('white'),
                            color=rainbow(i * 0.13), opacity=0.9)
            self._text(p, 134 + wbar, y + 8, str(n), 0.65, (1, 1, 1),
                       'left', 60)
        if not top:
            self._text(p, 4, 150, 'nobody has talked yet', 0.7,
                       (0.7, 0.7, 0.85))

        # top words
        self._text(p, 400, 190, ic('quick') + 'top words', 0.9,
                   (1, 0.9, 1))
        words = STATS['words'].most_common(10)
        for i, (w, n) in enumerate(words):
            r, c = divmod(i, 2)
            self._text(p, 404 + c * 170, 160 - r * 30,
                       short(w, 12) + '  ' + str(n), 0.75,
                       rainbow(i * 0.1, 0.5, 1.0), 'left', 160)
        if not words:
            self._text(p, 404, 150, 'no words yet', 0.7, (0.7, 0.7, 0.85))

    def _refresh_stats_clock(self) -> None:
        sw = getattr(self, '_stat_widgets', {})
        if 'session' in sw:
            _te(sw['session'], text=hms(time.time() - STATS['start']))
        if 'in this server' in sw:
            _te(sw['in this server'],
                text=hms(time.time() - STATS['joined']))

    def _stats_copy(self) -> None:
        lines = ['chat plus stats',
                 'session: ' + hms(time.time() - STATS['start']),
                 'messages seen: ' + str(STATS['seen']),
                 'messages sent: ' + str(STATS['sent']),
                 'top talkers: ' + ', '.join(
                     n + ' ' + str(c) for n, c in
                     STATS['talkers'].most_common(5))]
        copy_text(' | '.join(lines), 'stats')

    def _stats_reset(self) -> None:
        reset_stats()
        self.show_tab('stats')

    # ===================================================== EFFECTS TAB
    def _build_effects_tab(self) -> None:
        p = self._panel
        fx = self.fx
        th = self._theme()
        self._text(p, 0, 478, ic('effects') + 'effects - ' +
                   str(sum(1 for k in EFFECT_KEYS if fx.get('e_' + k))) +
                   ' / ' + str(len(EFFECT_KEYS)) + ' on', 0.95,
                   (1, 0.9, 1))
        cols = 5
        bw, bh = 142, 29
        self._text(p, 740, 478, '* = not used in this window shape', 0.6,
                   (0.8, 0.8, 0.9), 'right', 260)
        per = (len(PRESETS) + 1) // 2
        pw = (self.PANEL_W + 4) / float(per) - 4
        for i, name in enumerate(PRESETS):
            r, c = divmod(i, per)
            self._btn(p, c * (pw + 4), 446 - r * 32, pw, 28, name,
                      bui.Call(self._preset, name), '', None, 0.55)
        rows = (len(LAYER_CLASSES) + cols - 1) // cols
        sc = bui.scrollwidget(parent=p, position=(0, 204),
                              size=(self.PANEL_W, 198), border_opacity=0.2)
        grid = bui.containerwidget(parent=sc, size=(cols * (bw + 7) + 4,
                                                    rows * (bh + 4) + 6),
                                   background=False)
        for i, cls in enumerate(LAYER_CLASSES):
            r, c = divmod(i, cols)
            on = bool(fx.get('e_' + cls.key))
            note = '' if (self.shape in cls.shapes and
                          (cls.trap_ok or not self.trap)) else ' *'
            self._btn(grid, 2 + c * (bw + 7),
                      rows * (bh + 4) - (r + 1) * (bh + 4) + 4, bw, bh,
                      cls.label + (': ON' if on else ': off') + note,
                      bui.Call(self._effect_toggle, cls.key), cls.icon,
                      th['on'] if on else None, 0.58)

        items = [
            ('load: ' + LEVEL_NAMES[int(fx.get('level', 1)) % 3],
             self._cycle_level, 'speed'),
            ('wash: ' + ['off', 'soft', 'strong'][int(fx.get('wash', 1))
                                                  % 3],
             self._cycle_wash, 'rainbow'),
            ('bubbles: ' + str(fx.get('bubble_count')),
             self._cycle_bubbles, 'bubble'),
            ('speed: ' + SPEED_NAMES[int(fx['speed']) % 3],
             self._cycle_speed, 'speed'),
            ('FLIP 180', self._flip, 'flip'),
            ('mirror: ' + ('ON' if fx.get('mirror') else 'off'),
             self._toggle_mirror, 'mirror'),
            ('size: ' + WIN_NAMES[int(fx.get('size', 1)) % len(WIN_NAMES)],
             self._cycle_size, 'size'),
            ('next theme', self._next_theme, 'theme'),
        ]
        for i, (label, call, icon) in enumerate(items):
            r, c = divmod(i, 4)
            self._btn(p, c * (bw + 7), 160 - r * 44, bw, 38, label, call,
                      icon, None, 0.7)

        self._text(p, 0, 66, ic('theme') + 'themes', 0.8, (1, 0.9, 1))
        tw = 62
        for i, name in enumerate(THEME_ORDER):
            t = THEMES[name]
            r, c = divmod(i, 11)
            self._btn(p, c * (tw + 4), 36 - r * 26, tw, 22,
                      ('✔ ' if name == fx.get('theme') else '') + name[:8],
                      bui.Call(self._set_theme, name), '', t['btn'], 0.48)

    def _effect_toggle(self, key: str) -> None:
        self.fx['e_' + key] = not self.fx.get('e_' + key, False)
        save_fx(self.fx)
        self._rebuild()

    def _preset(self, name: str) -> None:
        keys = PRESETS.get(name, [])
        for k in EFFECT_KEYS:
            self.fx['e_' + k] = k in keys
        save_fx(self.fx)
        notify('preset: ' + name, (0.8, 0.9, 1.0))
        self._rebuild()

    def _cycle_level(self) -> None:
        self.fx['level'] = (int(self.fx.get('level', 1)) + 1) % 3
        save_fx(self.fx)
        self._rebuild()

    def _cycle_wash(self) -> None:
        self.fx['wash'] = (int(self.fx.get('wash', 1)) + 1) % 3
        save_fx(self.fx)
        self.show_tab('effects')

    def _cycle_bubbles(self) -> None:
        cur = int(self.fx.get('bubble_count', 16))
        idx = (BUBBLE_COUNTS.index(cur) + 1) % len(BUBBLE_COUNTS) \
            if cur in BUBBLE_COUNTS else 0
        self.fx['bubble_count'] = BUBBLE_COUNTS[idx]
        save_fx(self.fx)
        self._rebuild()

    def _cycle_speed(self) -> None:
        self.fx['speed'] = (int(self.fx['speed']) + 1) % 3
        save_fx(self.fx)
        self.show_tab('effects')

    def _toggle_mirror(self) -> None:
        self.fx['mirror'] = not self.fx.get('mirror', False)
        save_fx(self.fx)
        self._rebuild()

    def _next_theme(self) -> None:
        cur = self.fx.get('theme', 'violet')
        idx = (THEME_ORDER.index(cur) + 1) % len(THEME_ORDER) \
            if cur in THEME_ORDER else 0
        self._set_theme(THEME_ORDER[idx])

    def _set_theme(self, name: str) -> None:
        self.fx['theme'] = name
        save_fx(self.fx)
        self._rebuild()

    # ===================================================== NOTES TAB
    def _update_clocks(self) -> None:
        if self._sw_text is not None:
            _te(self._sw_text, text=fmt_clock(sw_elapsed()))
        if self._cd_text is not None:
            left = cd_left()
            _te(self._cd_text, text=fmt_clock(left), color=(
                (1.0, 0.4, 0.3) if 0 < left < 10 else (1, 1, 1)))

    def _build_notes(self) -> None:
        p = self._panel
        th = self._theme()
        PW = self.PANEL_W
        self._text(p, 0, 476, ic('timer') + 'timers', 0.85, (1, 0.9, 1))
        # stopwatch
        self._text(p, 0, 446, 'stopwatch', 0.7, (0.85, 0.9, 1), 'left', 110)
        self._sw_text = self._text(p, 120, 446, fmt_clock(sw_elapsed()),
                                   1.5, (1, 1, 1), 'left', 190)
        self._btn(p, 330, 426, 130, 40,
                  'stop' if STOPWATCH['run'] else 'start',
                  self._sw_press, 'play', th['on'], 0.8)
        self._btn(p, 464, 426, 90, 40, 'lap', self._sw_lap_press, 'time',
                  None, 0.8)
        self._btn(p, 558, 426, 90, 40, 'reset', self._sw_reset_press,
                  'reset', th['off'], 0.8)
        laps = STOPWATCH['laps'][-4:]
        self._text(p, 120, 410, ('laps: ' + '   '.join(fmt_clock(x)
                                                       for x in laps))
                   if laps else '', 0.55, (0.8, 0.8, 0.95), 'left', 600)
        # countdown
        self._text(p, 0, 376, 'countdown', 0.7, (0.85, 0.9, 1), 'left', 110)
        self._cd_text = self._text(p, 120, 376, fmt_clock(cd_left()), 1.5,
                                   (1, 1, 1), 'left', 190)
        for i, (lab, secs) in enumerate((('+1m', 60), ('+5m', 300),
                                          ('+10s', 10))):
            self._btn(p, 330 + i * 70, 356, 66, 40, lab,
                      bui.Call(self._cd_add_press, secs), 'add', None, 0.7)
        self._btn(p, 542, 356, 100, 40,
                  'pause' if COUNTDOWN['end'] > 0 else 'start',
                  self._cd_press, 'play', th['on'], 0.75)
        self._btn(p, 646, 356, 94, 40, 'reset', self._cd_reset_press,
                  'reset', th['off'], 0.75)
        # notes
        self._text(p, 0, 322, ic('notes') + 'notes  (' +
                   str(len(load_notes())) + ')', 0.85, (1, 0.9, 1))
        self._note_input = self._input_box(p, 0, 278, 520, 38, '',
                                           'new note', 300)
        self._btn(p, 524, 278, 100, 38, 'add', self._note_add, 'add',
                  th['on'], 0.8)
        self._btn(p, 628, 278, 112, 38, 'paste', self._note_paste, 'paste',
                  None, 0.8)
        scroll = bui.scrollwidget(parent=p, position=(0, 0),
                                  size=(PW, 268), border_opacity=0.3)
        col = bui.columnwidget(parent=scroll, border=2, margin=0)
        rw = PW - 30
        notes = list(reversed(load_notes()))
        if not notes:
            bui.textwidget(parent=col, size=(rw, 46),
                           text='no notes yet - write one above',
                           h_align='left', v_align='center', scale=0.8,
                           color=(0.8, 0.8, 0.9))
        for nt in notes[:40]:
            row = bui.containerwidget(parent=col, size=(rw, 48),
                                      background=False)
            self._text(row, 6, 24, short(str(nt.get('m', '')), 58), 0.75,
                       (1, 0.97, 0.9), 'left', 420)
            for k, (lab, call) in enumerate((
                    ('send', bui.Call(send_chat, short(
                        str(nt.get('m', '')), 100))),
                    ('use', bui.Call(self._insert_command, str(
                        nt.get('m', ''))[:100])),
                    ('copy', bui.Call(copy_text, str(nt.get('m', '')),
                                      'note')))):
                self._btn(row, 436 + k * 64, 4, 60, 40, lab, call, '', None,
                          0.6)
            self._btn(row, 630, 4, 44, 40, '', bui.Call(
                self._note_delete, nt), 'del', th['off'], 0.6)

    def _sw_press(self) -> None:
        sw_toggle()
        self.show_tab('notes')

    def _sw_lap_press(self) -> None:
        sw_lap()
        self.show_tab('notes')

    def _sw_reset_press(self) -> None:
        sw_reset()
        self.show_tab('notes')

    def _cd_add_press(self, secs: int) -> None:
        cd_add(secs)
        self._update_clocks()

    def _cd_press(self) -> None:
        cd_toggle()
        self.show_tab('notes')

    def _cd_reset_press(self) -> None:
        cd_reset()
        self.show_tab('notes')

    def _note_add(self) -> None:
        try:
            text = bui.textwidget(query=self._note_input)
        except Exception:
            text = ''
        if add_note(text):
            self.show_tab('notes')
        else:
            notify('write something first', (1.0, 0.8, 0.4))

    def _note_paste(self) -> None:
        t = paste_text()
        if t and add_note(t):
            self.show_tab('notes')
        else:
            notify('clipboard is empty', (1.0, 0.8, 0.4))

    def _note_delete(self, note: dict) -> None:
        delete_note(note)
        self.show_tab('notes')

    # ===================================================== FILTERS TAB
    def _build_filters(self) -> None:
        p = self._panel
        th = self._theme()
        fx = self.fx
        self._text(p, 0, 476, ic('ignore') + 'ignore list', 0.85,
                   (1, 0.9, 1), 'left', 340)
        self._text(p, 380, 476, ic('key') + 'keyword alerts', 0.85,
                   (1, 0.9, 1), 'left', 340)
        self._ign_input = self._input_box(p, 0, 432, 250, 36, '',
                                          'player name', 30)
        self._btn(p, 254, 432, 100, 36, 'ignore', self._ign_add, 'add',
                  th['off'], 0.75)
        self._kw_input = self._input_box(p, 380, 432, 250, 36, '',
                                         'word', 30)
        self._btn(p, 634, 432, 106, 36, 'add', self._kw_add, 'add',
                  th['on'], 0.75)
        for x, items, call, hint in (
                (0, ignored_names(), self._ign_remove,
                 'nobody ignored - their messages are hidden in this '
                 'window'),
                (380, keyword_list(), self._kw_remove,
                 'no keywords - a message with a keyword lights up and '
                 'makes a sound')):
            sc = bui.scrollwidget(parent=p, position=(x, 190),
                                  size=(360, 232), border_opacity=0.3)
            col = bui.columnwidget(parent=sc, border=2, margin=0)
            if not items:
                bui.textwidget(parent=col, size=(330, 60), text=hint,
                               h_align='left', v_align='center', scale=0.6,
                               color=(0.8, 0.8, 0.9), maxwidth=320)
            for name in items:
                row = bui.containerwidget(parent=col, size=(330, 40),
                                          background=False)
                self._text(row, 8, 20, short(name, 26), 0.8, (1, 1, 1),
                           'left', 250)
                self._btn(row, 262, 2, 60, 36, '', bui.Call(call, name),
                          'del', th['off'], 0.6)
        # away reply
        self._text(p, 0, 166, ic('afk') + 'away mode', 0.85, (1, 0.9, 1))
        on = bool(fx.get('afk_on'))
        self._btn(p, 0, 112, 250, 44,
                  'auto-reply: ' + ('ON' if on else 'off'),
                  self._afk_toggle, 'afk', th['on'] if on else None, 0.8)
        self._btn(p, 256, 112, 200, 44, 'edit reply text', self._afk_edit,
                  'edit', None, 0.8)
        self._btn(p, 462, 112, 278, 44, 'test (send it now)',
                  self._afk_test, 'send', None, 0.8)
        self._text(p, 0, 84, 'reply: ' + short(str(fx.get('afk_text')), 70),
                   0.75, (0.9, 1, 0.9), 'left', 730)
        self._text(p, 0, 54, 'when somebody says your name or a keyword '
                   'you answer once per person per minute.', 0.58,
                   (0.8, 0.8, 0.95), 'left', 730)
        self._text(p, 0, 32, 'ignored people stay hidden in this window and '
                   'never trigger alerts or the away reply.', 0.58,
                   (0.8, 0.8, 0.95), 'left', 730)

    def _csv_edit(self, key: str, add: str = '', remove: str = '') -> None:
        items = split_csv(self.fx.get(key, ''))
        if add and add.lower() not in [x.lower() for x in items]:
            items.append(add)
        if remove:
            items = [x for x in items if x.lower() != remove.lower()]
        self.fx[key] = ', '.join(items)
        save_fx(self.fx)
        self._chat_sig = None
        self.show_tab('filters')

    def _ign_add(self) -> None:
        try:
            name = bui.textwidget(query=self._ign_input).strip()
        except Exception:
            name = ''
        if name:
            self._csv_edit('ignored', add=name)

    def _ign_remove(self, name: str) -> None:
        self._csv_edit('ignored', remove=name)

    def _kw_add(self) -> None:
        try:
            word = bui.textwidget(query=self._kw_input).strip()
        except Exception:
            word = ''
        if word:
            self._csv_edit('keywords', add=word)

    def _kw_remove(self, word: str) -> None:
        self._csv_edit('keywords', remove=word)

    def _afk_toggle(self) -> None:
        self.fx['afk_on'] = not self.fx.get('afk_on', False)
        save_fx(self.fx)
        notify('away reply ' + ('ON' if self.fx['afk_on'] else 'off'),
               (0.8, 1.0, 0.9))
        self.show_tab('filters')

    def _afk_edit(self) -> None:
        self._ask('away reply text', str(self.fx.get('afk_text', '')),
                  self._afk_save, 80)

    def _afk_save(self, text: str) -> None:
        if text.strip():
            self.fx['afk_text'] = text.strip()
            save_fx(self.fx)
        self.show_tab('filters')

    def _afk_test(self) -> None:
        send_chat(short(str(self.fx.get('afk_text', 'away')), 100))

    # ===================================================== PROFILES TAB
    def _build_profiles(self) -> None:
        p = self._panel
        th = self._theme()
        self._text(p, 0, 476, ic('profile') + 'design profiles  -  save your '
                   'look, load it later', 0.85, (1, 0.9, 1), 'left', 730)
        profiles = load_profiles()
        for i in range(4):
            slot = str(i + 1)
            y = 410 - i * 62
            filled = isinstance(profiles.get(slot), dict)
            RR(p, 0, y - 6, 740, 56, 10, tuple(c * 0.55 for c in th['bg']))
            self._text(p, 14, y + 22, 'slot ' + slot, 0.85,
                       (1, 0.95, 0.7), 'left', 90)
            self._text(p, 100, y + 22, profile_summary(slot), 0.75,
                       (1, 1, 1) if filled else (0.7, 0.7, 0.8), 'left',
                       320)
            self._btn(p, 430, y, 120, 44, 'save here',
                      bui.Call(self._prof_save, slot), 'save', th['on'],
                      0.7)
            self._btn(p, 554, y, 94, 44, 'load',
                      bui.Call(self._prof_load, slot), 'import',
                      th['btn'] if filled else (0.35, 0.35, 0.4), 0.7)
            self._btn(p, 652, y, 80, 44, 'clear',
                      bui.Call(self._prof_clear, slot), 'clear', th['off'],
                      0.7)
        self._text(p, 0, 148, ic('code') + 'settings code  -  share your '
                   'whole look with a friend', 0.85, (1, 0.9, 1), 'left',
                   730)
        self._btn(p, 0, 90, 240, 46, 'copy my code', self._code_copy,
                  'export', None, 0.8)
        self._btn(p, 246, 90, 280, 46, 'paste code & apply',
                  self._code_paste, 'import', th['on'], 0.8)
        self._btn(p, 532, 90, 208, 46, 'reset design', self._design_reset,
                  'reset', th['off'], 0.8)
        self._text(p, 0, 58, 'the code holds colors, shape, size, effects, '
                   'ignore / keyword lists and the away text.', 0.58,
                   (0.8, 0.8, 0.95), 'left', 730)

    def _prof_save(self, slot: str) -> None:
        profiles = load_profiles()
        profiles[slot] = {k: self.fx[k] for k in PROFILE_KEYS
                          if k in self.fx}
        cfg_save(CFG_PROFILES, profiles)
        notify('saved to slot ' + slot, (0.5, 1.0, 0.6))
        self.show_tab('profiles')

    def _prof_load(self, slot: str) -> None:
        prof = load_profiles().get(slot)
        if not isinstance(prof, dict):
            notify('slot ' + slot + ' is empty', (1.0, 0.8, 0.4))
            return
        for k in PROFILE_KEYS:
            if k in prof:
                self.fx[k] = prof[k]
        ICON_STYLE[0] = str(self.fx.get('icon_style', 'symbols'))
        save_fx(self.fx)
        notify('loaded slot ' + slot, (0.5, 1.0, 0.6))
        self._rebuild()

    def _prof_clear(self, slot: str) -> None:
        profiles = load_profiles()
        profiles.pop(slot, None)
        cfg_save(CFG_PROFILES, profiles)
        self.show_tab('profiles')

    def _code_copy(self) -> None:
        copy_text(export_code(self.fx), 'settings code')

    def _code_paste(self) -> None:
        n = import_code(paste_text() or '', self.fx)
        if n < 0:
            error_notice('the clipboard has no valid ' + CODE_PREFIX +
                         ' code')
            return
        ICON_STYLE[0] = str(self.fx.get('icon_style', 'symbols'))
        save_fx(self.fx)
        notify(str(n) + ' settings loaded', (0.5, 1.0, 0.6))
        self._rebuild()

    def _design_reset(self) -> None:
        for k in PROFILE_KEYS:
            if k in DEFAULT_FX:
                self.fx[k] = DEFAULT_FX[k]
        self.fx['theme'] = 'emerald'
        ICON_STYLE[0] = str(self.fx.get('icon_style', 'symbols'))
        save_fx(self.fx)
        notify('design reset', (1.0, 0.9, 0.5))
        self._rebuild()

    # ===================================================== MY LOG TAB
    def _build_history(self) -> None:
        p = self._panel
        th = self._theme()
        allmsgs = load_sent()
        self._search_input = self._input_box(p, 0, 452, 210, 34,
                                             getattr(self, '_hist_q', ''),
                                             'search', 30)
        q = getattr(self, '_hist_q', '')
        self._btn(p, 214, 452, 110, 34, 'search', self._hist_search,
                  'search', th['on'], 0.68)
        self._btn(p, 328, 452, 130, 34, 'copy all', self._hist_copy_all,
                  'export', None, 0.68)
        self._btn(p, 462, 452, 130, 34, 'send again...',
                  self._hist_resend_menu, 'send', None, 0.68)
        self._btn(p, 596, 452, 144, 34, 'delete ALL', self._hist_clear,
                  'del', th['off'], 0.68)
        today = time.strftime('%Y-%m-%d')
        n_today = sum(1 for e in allmsgs if time.strftime(
            '%Y-%m-%d', time.localtime(float(e.get('t', 0)))) == today)
        first = float(allmsgs[0].get('t', 0)) if allmsgs else 0.0
        self._text(p, 4, 428, ic('history') + 'my sent messages: ' +
                   str(len(allmsgs)) + '   today: ' + str(n_today) +
                   ('   since ' + time.strftime(
                       '%Y-%m-%d', time.localtime(first)) if first else ''),
                   0.72, (0.9, 0.85, 1), 'left', 730)
        msgs = [e for e in reversed(allmsgs)
                if not q or q in str(e.get('m', '')).lower()]
        scroll = bui.scrollwidget(parent=p, position=(0, 0),
                                  size=(self.PANEL_W, 414),
                                  border_opacity=0.3)
        col = bui.columnwidget(parent=scroll, border=2, margin=0)
        rw = self.PANEL_W - 30
        if not msgs:
            bui.textwidget(parent=col, size=(rw, 50),
                           text='nothing here yet - every public message '
                                'you send is saved here' if not q else
                                'no match', h_align='left',
                           v_align='center', scale=0.85,
                           color=(0.8, 0.8, 0.9))
            return
        for e in msgs[:200]:
            row = bui.containerwidget(parent=col, size=(rw, 50),
                                      background=False)
            ts = float(e.get('t', 0))
            n = int(e.get('n', 1))
            self._text(row, 6, 34, short(str(e.get('m', '')), 60) +
                       ('   x' + str(n) if n > 1 else ''), 0.78,
                       (1, 0.95, 1), 'left', 430)
            self._text(row, 6, 12, time.strftime(
                '%m-%d %H:%M', time.localtime(ts)) + '  (' + ago(ts) + ')' +
                (('   @ ' + short(str(e.get('s')), 20)) if e.get('s')
                 else ''), 0.58, (0.75, 0.75, 0.9), 'left', 430)
            self._btn(row, 442, 6, 62, 38, 'send', bui.Call(
                self._hist_send, e), 'send', th['on'], 0.68)
            self._btn(row, 508, 6, 62, 38, 'edit', bui.Call(
                self._hist_edit, e), 'paste', None, 0.68)
            self._btn(row, 574, 6, 62, 38, 'copy', bui.Call(
                copy_text, str(e.get('m', '')), 'message'), 'copy', None,
                0.68)
            self._btn(row, 640, 6, 40, 38, '', bui.Call(
                self._hist_delete, e), 'del', th['off'], 0.68)

    def _hist_search(self) -> None:
        try:
            self._hist_q = bui.textwidget(
                query=self._search_input).strip().lower()
        except Exception:
            self._hist_q = ''
        self.show_tab('history')

    def _hist_send(self, e: dict) -> None:
        send_chat(str(e.get('m', '')))

    def _hist_edit(self, e: dict) -> None:
        self._pending_input = str(e.get('m', ''))
        self.show_tab('chat')

    def _hist_delete(self, e: dict) -> None:
        lst = [x for x in load_sent() if not (
            x.get('t') == e.get('t') and x.get('m') == e.get('m'))]
        cfg_save(CFG_SENT, lst)
        self.show_tab('history')

    def _hist_copy_all(self) -> None:
        lines = [time.strftime('%Y-%m-%d %H:%M', time.localtime(
            float(e.get('t', 0)))) + '  ' + str(e.get('m', ''))
            for e in load_sent()]
        copy_text('\n'.join(lines), 'my messages log')

    def _hist_clear(self) -> None:
        self._open_popup('delete the whole log?', [
            (ic('del') + 'YES, delete all my saved messages',
             self._hist_clear_yes, self._theme()['off']),
            (ic('close') + 'no, keep it', None, None)],
            str(len(load_sent())) + ' messages')

    def _hist_clear_yes(self) -> None:
        cfg_save(CFG_SENT, [])
        self.show_tab('history')

    def _hist_resend_menu(self) -> None:
        rows = []
        for e in reversed(load_sent()[-8:]):
            rows.append((ic('send') + short(str(e.get('m', '')), 40),
                         bui.Call(self._hist_send, e), None))
        if not rows:
            rows.append(('nothing saved yet', None, None))
        self._open_popup('send again', rows, 'your last messages')

    # ===================================================== DESIGN TAB
    def _build_design(self) -> None:
        p = self._panel
        fx = self.fx
        th = self._theme()
        cur = int(fx.get('shape', 1)) % len(SHAPE_NAMES)
        self._text(p, 0, 478, ic('design') + 'design  -  pick the window '
                   'shape, style and place', 0.95, (1, 0.9, 1), 'left', 600)

        # four big shape buttons with a little preview
        bw = 176
        for i, name in enumerate(SHAPE_NAMES):
            x = i * (bw + 12)
            on = i == cur
            self._btn(p, x, 340, bw, 122, '',
                      bui.Call(self._set_shape, i), '',
                      th['on'] if on else None, 0.8)
            col = rainbow(i / 4.0 + 0.05, 0.55, 1.0)
            mx = x + bw / 2.0
            if i == 0:
                bui.imagewidget(parent=p, position=(mx - 30, 378),
                                size=(60, 60), texture=tex('white'),
                                color=col)
            elif i == 1:
                RR(p, mx - 46, 384, 92, 50, 12, col)
            elif i == 2:
                bui.imagewidget(parent=p, position=(mx - 32, 376),
                                size=(64, 64), texture=tex('circle'),
                                color=col)
            else:                            # slanted preview
                for k in range(14):
                    inset = 14.0 * (k + 0.5) / 14.0
                    bui.imagewidget(parent=p,
                                    position=(mx - 46 + inset, 384 + k * 3.6),
                                    size=(92 - 2 * inset, 4.2),
                                    texture=tex('white'), color=col)
            self._text(p, mx, 358, ic('shape') + name +
                       ('   ✔' if on else ''), 0.85, (1, 1, 1), 'center',
                       bw - 16)

        items = [
            ('corners: ' + str(int(fx.get('corners', 1)) %
                               len(CORNER_RADII)), self._cycle_corners,
             'shape'),
            ('skin: ' + SKIN_NAMES[int(fx.get('skin', 1)) % 3],
             self._cycle_skin, 'theme'),
            ('halo: ' + ('ON' if fx.get('halo', True) else 'off'),
             self._toggle_halo, 'glow'),
            ('size: ' + WIN_NAMES[int(fx.get('size', 1)) % len(WIN_NAMES)],
             self._cycle_size, 'size'),
            ('FLIP 180', self._flip, 'flip'),
            ('mirror: ' + ('ON' if fx.get('mirror') else 'off'),
             self._toggle_mirror, 'mirror'),
            ('next theme', self._next_theme, 'theme'),
            ('rainbow: ' + SPEED_NAMES[int(fx['speed']) % 3],
             self._cycle_speed_design, 'speed'),
        ]
        for i, (label, call, icon) in enumerate(items):
            r, c = divmod(i, 4)
            self._btn(p, c * 185, 290 - r * 46, 178, 38, label, call, icon,
                      None, 0.7)

        # window position: full freedom with arrow buttons
        a_up, a_dn, a_lf, a_rt = arrow_glyphs()
        self._text(p, 0, 34, ic('move') + 'move window', 0.75,
                   (1, 0.9, 1), 'left', 110)
        for i, (lbl, dx, dy) in enumerate(((a_up, 0, 1), (a_dn, 0, -1),
                                           (a_lf, -1, 0), (a_rt, 1, 0))):
            self._btn(p, 112 + i * 70, 16, 64, 36, lbl,
                      bui.Call(self.nudge, dx, dy), '', th['on'], 1.0)
        self._btn(p, 396, 16, 84, 36, 'center', bui.Call(self.nudge, 0, 0),
                  '', None, 0.7)
        self._design_step = self._btn(
            p, 484, 16, 100, 36, 'step ' + str(fx.get('step', 40)),
            self._design_cycle_step, '', None, 0.7)
        self._btn(p, 588, 16, 152, 36, 'move pad (on window)',
                  self.toggle_pad, 'move', (0.2, 0.55, 0.85), 0.6)

        self._text(p, 0, 228, ic('theme') + 'colors  (' +
                   str(len(THEME_ORDER)) + ' themes)', 0.8, (1, 0.9, 1))
        per = 11
        tw = 62
        for i, name in enumerate(THEME_ORDER):
            t = THEMES[name]
            r, c = divmod(i, per)
            self._btn(p, c * (tw + 4), 190 - r * 30, tw, 26,
                      ('✔ ' if name == fx.get('theme') else '') + name[:8],
                      bui.Call(self._set_theme, name), '', t['btn'], 0.5)

        self._text(p, 0, 140, ic('bolt') + 'looks  (shape + theme + skin + '
                   'effects in one tap)', 0.75, (1, 0.9, 1), 'left', 700)
        for i, name in enumerate(LOOKS):
            self._btn(p, i * 92, 100, 88, 32, name,
                      bui.Call(self._apply_look, name), '', None, 0.5)

        self._text(p, 0, 74, 'tip: "shape" and "move" in the header work '
                   'from any tab.', 0.65, (0.8, 0.8, 0.95), 'left', 720)

    # ======================================================= TOOLS TAB
    def _build_tools(self) -> None:
        p = self._panel
        fx = self.fx
        th = self._theme()

        self._text(p, 0, 478, ic('name') + 'my name (for messages):', 0.78,
                   (0.9, 0.85, 1), 'left', 250)
        self._name_input = self._input_box(
            p, 258, 452, 240, 34,
            str(fx.get('my_name') or (my_names() or [''])[0]), 'my name',
            30)
        self._btn(p, 502, 452, 100, 34, 'save', self._tool_save_name,
                  'save', th['on'], 0.78)

        def onoff(key: str, name: str) -> str:
            return name + ': ' + ('ON' if fx.get(key) else 'off')

        T = self._tool_toggle
        items: list[tuple] = [
            (onoff('replace_party', 'replace chat'),
             lambda: T('replace_party'), 'chat', fx.get('replace_party')),
            (onoff('hide_tags', 'hide tags'), lambda: T('hide_tags'),
             'wrap', fx.get('hide_tags')),
            (onoff('notify', 'notify'), lambda: T('notify'), 'notify',
             fx.get('notify')),
            (onoff('whisper', 'host whisper'), lambda: T('whisper'),
             'whisper', fx.get('whisper')),
            (onoff('sounds', 'sounds'), lambda: T('sounds'), 'notify',
             fx.get('sounds')),
            (onoff('toasts', 'toasts'), lambda: T('toasts'), 'notify',
             fx.get('toasts')),
            (onoff('announce', 'announce plugin'), lambda: T('announce'),
             'plugin', fx.get('announce')),
            (onoff('outside_close', 'tap outside = close'),
             lambda: T('outside_close'), 'close', fx.get('outside_close')),
            ('icons: ' + ICON_STYLE[0], self._tool_icon_style, 'icons',
             False),
            ('scan plugin users', scan_for_plugin_users, 'scan', False),
            ('ping everybody', send_ping_all, 'ping', False),
            ('text size -', lambda: self._tool_scale(-0.1), 'size', False),
            ('text size +', lambda: self._tool_scale(0.1), 'size', False),
            ('wrap: ' + WRAP_SYMBOLS[int(fx['wrap_idx']) %
                                      len(WRAP_SYMBOLS)],
             self._tool_wrap_sym, 'wrap', False),
            ('style: ' + TEXT_STYLES[int(fx['style']) % len(TEXT_STYLES)],
             self._tool_style, 'style', False),
            ('repeat x' + str(fx['rep_count']), self._tool_rep_count,
             'repeat', False),
            ('repeat gap ' + str(fx['rep_delay']) + 's',
             self._tool_rep_delay, 'repeat', False),
            ('stop repeat', self._tool_stop_repeat, 'stop', False),
            ('re-join x' + str(fx['try_count']), self._tool_tries,
             'rejoin', False),
            ('re-join gap ' + str(fx['try_delay']) + 's',
             self._tool_try_delay, 'rejoin', False),
            ('stop re-join', self._stop_rejoin, 'stop', False),
            ('copy all chat', self._tool_copy_chat, 'copy', False),
            ('copy last msg', self._tool_copy_last, 'copy', False),
            ('export log', self._export_log, 'log', False),
            ('clear unread', self._tool_clear_unread, 'clear', False),
            ('test notify', self._tool_test, 'notify', False),
            ('leave server', self._tool_leave, 'leave', False),
            ('reset stats', self._stats_reset, 'reset', False),
            ('wipe messages', lambda: self._confirm(
                'delete ALL private messages?', self._tool_wipe_dm),
             'del', False),
            ('wipe friends', lambda: self._confirm(
                'delete ALL friends?', self._tool_wipe_friends),
             'del', False),
            ('wipe servers', lambda: self._confirm(
                'delete ALL saved servers?', self._tool_wipe_servers),
             'del', False),
            ('reset settings', lambda: self._confirm(
                'reset ALL settings?', self._tool_reset), 'reset', False),
        ]
        cols = 4
        bw, bh = 177, 40
        for i, (label, call, icon, on) in enumerate(items):
            r, c = divmod(i, cols)
            self._btn(p, c * (bw + 6), 410 - r * (bh + 6), bw, bh, label,
                      call, icon, th['on'] if on else None, 0.68)

    def _tool_save_name(self) -> None:
        try:
            name = bui.textwidget(query=self._name_input).strip()
        except Exception:
            name = ''
        self.fx['my_name'] = name
        save_fx(self.fx)
        notify('my name: ' + (name or 'auto'), (0.6, 1.0, 0.6))

    def _tool_toggle(self, key: str) -> None:
        self.fx[key] = not self.fx.get(key, False)
        save_fx(self.fx)
        self.show_tab('tools')

    def _tool_scale(self, delta: float) -> None:
        self.fx['scale'] = round(min(1.4, max(0.5,
                                 float(self.fx['scale']) + delta)), 2)
        save_fx(self.fx)
        notify('text size ' + str(self.fx['scale']))

    def _tool_wrap_sym(self) -> None:
        self.fx['wrap_idx'] = (int(self.fx['wrap_idx']) + 1) % len(
            WRAP_SYMBOLS)
        save_fx(self.fx)
        self.show_tab('tools')

    def _tool_style(self) -> None:
        self.fx['style'] = (int(self.fx['style']) + 1) % len(TEXT_STYLES)
        save_fx(self.fx)
        self.show_tab('tools')

    def _tool_rep_count(self) -> None:
        n = int(self.fx['rep_count']) + 1
        self.fx['rep_count'] = 1 if n > MAX_REPEAT else n
        save_fx(self.fx)
        self.show_tab('tools')

    def _tool_rep_delay(self) -> None:
        d = float(self.fx['rep_delay']) + 0.5
        self.fx['rep_delay'] = MIN_REPEAT_DELAY if d > 6 else d
        save_fx(self.fx)
        self.show_tab('tools')

    def _tool_stop_repeat(self) -> None:
        REPEATER.stop()
        notify('repeat stopped', (1.0, 0.8, 0.4))

    def _tool_tries(self) -> None:
        n = int(self.fx['try_count']) + 5
        self.fx['try_count'] = 5 if n > MAX_TRIES else n
        save_fx(self.fx)
        self.show_tab('tools')

    def _tool_try_delay(self) -> None:
        d = float(self.fx['try_delay']) + 2.0
        self.fx['try_delay'] = MIN_TRY_DELAY if d > 15 else d
        save_fx(self.fx)
        self.show_tab('tools')

    def _tool_copy_chat(self) -> None:
        copy_text('\n'.join(self._visible_chat()), 'chat')

    def _tool_copy_last(self) -> None:
        msgs = self._visible_chat()
        if msgs:
            copy_text(msgs[-1], 'last message')
        else:
            notify('no messages yet', (1.0, 0.8, 0.4))

    def _tool_clear_unread(self) -> None:
        UNREAD.clear()
        PENDING.clear()
        DM_VERSION[0] += 1
        notify('cleared', (0.6, 1.0, 0.6))

    def _tool_test(self) -> None:
        if self.fx.get('sounds'):
            play('ding')
        notify('✉ test: notifications work!', (0.8, 0.9, 1.0))

    def _tool_leave(self) -> None:
        try:
            bs.disconnect_from_host()
            notify('left the server', (1.0, 0.8, 0.4))
        except Exception:
            notify('not connected', (1.0, 0.6, 0.4))

    def _tool_wipe_dm(self) -> None:
        save_dm({})
        UNREAD.clear()
        DM_VERSION[0] += 1
        notify('messages deleted', (1.0, 0.8, 0.4))

    def _tool_wipe_friends(self) -> None:
        save_friends([])
        PENDING.clear()
        DM_VERSION[0] += 1
        notify('friends deleted', (1.0, 0.8, 0.4))

    def _tool_wipe_servers(self) -> None:
        save_servers([])
        notify('servers deleted', (1.0, 0.8, 0.4))

    def _tool_reset(self) -> None:
        self.fx = dict(DEFAULT_FX)
        save_fx(self.fx)
        self._rebuild()

    # ======================================================= ABOUT TAB
    # ================================================ MAX: PEOPLE TAB
    def _fxflip(self, key: str, default: bool = False) -> None:
        self.fx[key] = not self.fx.get(key, default)
        save_fx(self.fx)
        self.show_tab(self.tab)

    def _tog_label(self, text: str, key: str, default: bool = False) -> str:
        return text + (': ON' if self.fx.get(key, default) else ': off')

    def _q(self, widget: Any) -> str:
        try:
            return str(bui.textwidget(query=widget)).strip()
        except Exception:
            return ''

    def _build_people(self) -> None:
        p = self._panel
        th = self._theme()
        self._people_ver = EVENT_VER[0]
        PW = self.PANEL_W
        self._text(p, 0, 476, ic('players') + 'people  -  who comes and goes',
                   0.85, (1, 0.9, 1), 'left', 380)
        self._btn(p, 0, 430, 176, 34, self._tog_label(
            'join alerts', 'join_alert', True),
            bui.Call(self._fxflip, 'join_alert', True), 'bell',
            th['on'] if self.fx.get('join_alert', True) else None, 0.6)
        self._btn(p, 182, 430, 176, 34, self._tog_label(
            'auto greet', 'greeter'), bui.Call(self._fxflip, 'greeter'),
            'dms', th['on'] if self.fx.get('greeter') else None, 0.6)
        # chat activity graph (lines per minute, last 30 min)
        gx, gw, gy, gh = 380, 360, 428, 56
        self._text(p, gx, 492 - 6, 'chat activity / min (30 min)', 0.5,
                   (0.8, 0.85, 1), 'left', 260)
        RR(p, gx, gy - 4, gw, gh, 8, tuple(c * 0.45 for c in th['bg']))
        top = max(5, max(ACT))
        bw = gw / 30.0
        for i, v in enumerate(ACT):
            h = max(2.0, (gh - 8) * v / float(top))
            try:
                bui.imagewidget(parent=p, position=(gx + i * bw + 1, gy),
                                size=(bw - 2, h), texture=tex('white'),
                                color=rainbow(0.45 + i * 0.012, 0.6, 1.0))
            except Exception:
                pass
        self._text(p, 0, 404, 'recent joins / leaves', 0.65, (0.85, 0.9, 1))
        self._text(p, 380, 404, 'players I have seen  (tag them)', 0.65,
                   (0.85, 0.9, 1))
        # events
        sc = bui.scrollwidget(parent=p, position=(0, 0), size=(360, 394),
                              border_opacity=0.3)
        col = bui.columnwidget(parent=sc, border=2, margin=0)
        ev = list(reversed(EVENTS))[:60]
        if not ev:
            bui.textwidget(parent=col, size=(330, 44), h_align='left',
                           v_align='center', scale=0.7,
                           text='nothing yet - stay in a server',
                           color=(0.8, 0.8, 0.9))
        for ts, kind, name in ev:
            join = kind == 'join'
            row = bui.containerwidget(parent=col, size=(330, 34),
                                      background=False)
            self._text(row, 4, 17, ('+ ' if join else '- ') +
                       short(name, 16), 0.68,
                       (0.5, 1.0, 0.6) if join else (1.0, 0.6, 0.5),
                       'left', 190)
            self._text(row, 196, 17, time.strftime('%H:%M:%S',
                                                   time.localtime(ts)),
                       0.55, (0.8, 0.8, 0.95), 'left', 70)
            self._btn(row, 268, 2, 58, 30, '+fr', bui.Call(
                self._people_friend, name), '', None, 0.5)
        # people db
        sc2 = bui.scrollwidget(parent=p, position=(380, 0), size=(360, 394),
                               border_opacity=0.3)
        col2 = bui.columnwidget(parent=sc2, border=2, margin=0)
        db = sorted(load_people().values(),
                    key=lambda r: -float(r.get('last', 0)))[:60]
        if not db:
            bui.textwidget(parent=col2, size=(330, 44), h_align='left',
                           v_align='center', scale=0.7,
                           text='nobody remembered yet',
                           color=(0.8, 0.8, 0.9))
        for rec in db:
            name = str(rec.get('name', '?'))
            tag = str(rec.get('tag', ''))
            row = bui.containerwidget(parent=col2, size=(330, 44),
                                      background=False)
            self._text(row, 4, 30, short(name, 15), 0.68, (1, 1, 1),
                       'left', 150)
            self._text(row, 4, 11, str(rec.get('seen', 1)) + 'x  last ' +
                       fmt_date(float(rec.get('last', 0))), 0.45,
                       (0.75, 0.8, 0.95), 'left', 150)
            self._btn(row, 158, 4, 100, 36, tag or 'tag...', bui.Call(
                self._cycle_tag, name, tag), '',
                th['on'] if tag else None, 0.55)
            self._btn(row, 262, 4, 62, 36, '+fr', bui.Call(
                self._people_friend, name), '', None, 0.55)

    def _cycle_tag(self, name: str, tag: str) -> None:
        i = PEOPLE_TAGS.index(tag) if tag in PEOPLE_TAGS else 0
        set_person_tag(name, PEOPLE_TAGS[(i + 1) % len(PEOPLE_TAGS)])
        self.show_tab('people')

    def _people_friend(self, name: str) -> None:
        if is_friend(name):
            notify(short(name, 18) + ' is already a friend', (1, 0.9, 0.5))
            return
        add_friend(name)
        request_friend_quiet(name) if is_modder(name) else None
        notify('added ' + short(name, 18), (0.5, 1.0, 0.5))

    def _refresh_people(self) -> None:
        if getattr(self, '_people_ver', -1) != EVENT_VER[0]:
            self.show_tab('people')

    # ================================================= MAX: PARTY TAB
    def _build_party(self) -> None:
        p = self._panel
        th = self._theme()
        self._text(p, 0, 476, ic('fun') + 'party tools  -  sent to the chat '
                   '(anti-spam limited)', 0.85, (1, 0.9, 1), 'left', 740)
        bw = 116
        for i, (lab, call, ico) in enumerate((
                ('random player', party_random, 'dice'),
                ('2 teams', bui.Call(party_split, 2), 'players'),
                ('3 teams', bui.Call(party_split, 3), 'players'),
                ('4 teams', bui.Call(party_split, 4), 'players'),
                ('3-2-1 GO', party_countdown, 'timer'),
                ('dice + coin', party_dice, 'dice'))):
            self._btn(p, i * (bw + 8), 424, bw, 40, lab, call, ico, None,
                      0.6)
        self._text(p, 0, 392, ic('chat') + 'chat poll', 0.8, (1, 0.9, 1))
        self._poll_q = self._input_box(p, 0, 340, 740, 38, POLL['q']
                                       if POLL['on'] else '', 'question', 60)
        self._poll_o = self._input_box(p, 0, 294, 520, 38, ','.join(
            POLL['opts']) if POLL['on'] else '', 'options a,b,c', 80)
        self._btn(p, 526, 294, 100, 38, 'start', self._poll_go, 'play',
                  th['on'], 0.7)
        self._btn(p, 632, 294, 108, 38, 'finish', poll_finish, 'time',
                  th['off'], 0.7)
        self._text(p, 0, 268, 'options separated by commas - players vote '
                   'by typing 1, 2, 3 ...', 0.5, (0.8, 0.85, 1), 'left', 740)
        self._poll_text = self._text(p, 0, 230, self._poll_summary(), 0.7,
                                     (1, 1, 0.8), 'left', 740)
        self._text(p, 0, 190, ic('chat') + 'quick lines', 0.8, (1, 0.9, 1))
        for i, line in enumerate(('gg', 'wp', 'brb', 'back', 'lol',
                                  'thanks', 'hi all', 'bye all')):
            r, c = divmod(i, 4)
            self._btn(p, c * 186, 130 - r * 48 + 10, 180, 40, line,
                      bui.Call(send_chat, line), '', None, 0.65)
        self._text(p, 0, 36, 'tip: Auto tab = replies, greeter, variables',
                   0.55, (0.75, 0.85, 1), 'left', 740)

    def _poll_summary(self) -> str:
        if not POLL['opts']:
            return 'no poll yet'
        left = max(0, int(POLL['end'] - time.time()))
        cnt = poll_counts()
        return (('LIVE ' + str(left) + 's  ' if POLL['on'] and left
                 else 'closed  ') + short(POLL['q'], 30) + ':  ' +
                '   '.join(short(o, 12) + '=' + str(c)
                            for o, c in zip(POLL['opts'], cnt)))

    def _poll_go(self) -> None:
        poll_start(self._q(self._poll_q),
                   self._q(self._poll_o).split(','))
        self.show_tab('party')

    # ================================================== MAX: AUTO TAB
    def _build_auto(self) -> None:
        p = self._panel
        th = self._theme()
        self._text(p, 0, 476, ic('bot') + 'auto replies & greeter', 0.85,
                   (1, 0.9, 1), 'left', 740)
        for i, (lab, key, dflt) in enumerate((
                ('auto reply', 'autoresp', False),
                ('auto greet', 'greeter', False),
                ('join alerts', 'join_alert', True))):
            on = self.fx.get(key, dflt)
            self._btn(p, i * 250, 428, 240, 38, self._tog_label(
                lab, key, dflt), bui.Call(self._fxflip, key, dflt), '',
                th['on'] if on else None, 0.7)
        self._greet_in = self._input_box(
            p, 0, 380, 580, 38, str(self.fx.get('greet_text') or
                                    'welcome {name}!'), 'greeting', 60)
        self._btn(p, 586, 380, 154, 38, 'save greeting', self._greet_save,
                  '', th['on'], 0.62)
        self._text(p, 0, 360, 'variables: {name} {time} {server} {players}'
                   ' {ping} {me}   -   max 20 auto lines per 10 min, 3 s '
                   'apart, 20 s per rule', 0.5, (0.8, 0.85, 1), 'left', 740)
        self._rule_k = self._input_box(p, 0, 314, 200, 38, '', 'keyword', 20)
        self._rule_r = self._input_box(p, 204, 314, 382, 38, '',
                                       'reply (can use variables)', 90)
        self._btn(p, 592, 314, 148, 38, 'add rule', self._rule_add, 'add',
                  th['on'], 0.7)
        sc = bui.scrollwidget(parent=p, position=(0, 0), size=(740, 304),
                              border_opacity=0.3)
        col = bui.columnwidget(parent=sc, border=2, margin=0)
        rules = load_rules()
        if not rules:
            bui.textwidget(parent=col, size=(700, 44), h_align='left',
                           v_align='center', scale=0.75,
                           text='no rules yet.  e.g.  keyword: server  ->  '
                           'reply: join our discord!', color=(0.8, 0.8, 0.9))
        for i, rule in enumerate(rules):
            row = bui.containerwidget(parent=col, size=(704, 44),
                                      background=False)
            self._text(row, 6, 22, '"' + short(str(rule['k']), 14) + '"  ->  '
                       + short(str(rule['r']), 56), 0.7, (1, 0.97, 0.9),
                       'left', 560)
            self._btn(row, 580, 4, 56, 36, '', bui.Call(
                self._rule_test, str(rule['r'])), 'play', None, 0.5)
            self._btn(row, 640, 4, 56, 36, '', bui.Call(
                self._rule_del, i), 'del', th['off'], 0.5)

    def _greet_save(self) -> None:
        self.fx['greet_text'] = self._q(self._greet_in)[:60] or \
            'welcome {name}!'
        save_fx(self.fx)
        notify('greeting saved', (0.5, 1.0, 0.5))

    def _rule_add(self) -> None:
        k, r = self._q(self._rule_k), self._q(self._rule_r)
        if not k or not r:
            notify('write a keyword and a reply', (1, 0.7, 0.5))
            return
        rules = load_rules()
        rules.append({'k': k[:20], 'r': r[:90]})
        cfg_save(CFG_RULES, rules[-30:])
        self.show_tab('auto')

    def _rule_del(self, i: int) -> None:
        rules = load_rules()
        if 0 <= i < len(rules):
            rules.pop(i)
            cfg_save(CFG_RULES, rules)
        self.show_tab('auto')

    def _rule_test(self, reply: str) -> None:
        notify('preview: ' + short(expand_vars(reply, 'Someone'), 60),
               (0.8, 0.9, 1.0))

    def _build_about(self) -> None:
        p = self._panel
        PW = self.PANEL_W
        big = bui.textwidget(
            parent=p, position=(PW / 2, 430), size=(0, 0),
            h_align='center', v_align='center', text=CREDIT, scale=3.0,
            color=(1, 0.4, 1))
        self._rb_texts.append(big)
        self._text(p, PW / 2, 385,
                   'chat ultra v' + VERSION + ' ' + EDITION +
                   '  -  made for BombSquad', 0.85, (0.9, 0.9, 1),
                   'center', PW - 20)
        lines = [
            ic('chat') + 'chat: filter, mentions, styles, fun, 300+ icons',
            ic('dms') + 'messages: private chats with plugin users',
            ic('friends') + 'friends: requests, status, notes, join them',
            ic('players') + 'players: search, sort, menu, commands',
            ic('servers') + 'servers: history, re-join, import / export',
            ic('macros') + 'macros: saved messages and sequences',
            ic('stats') + 'stats: talkers, words, counters',
            ic('effects') + 'effects: 20 layers, themes, size, flip 180',
            ic('design') + 'design: square / rectangle / circle / '
            'trapezoid window, skins, looks, move arrows',
            ic('icons') + 'ICONS button: every game icon, tap to send',
            ic('reply') + 'reply: tap a message -> REPLY (quote + answer)',
            'messages and friend requests only go to people the plugin '
            'detected as plugin users.',
            'repeat is capped at ' + str(MAX_REPEAT) + ' msgs / ' +
            str(MIN_REPEAT_DELAY) + 's apart; re-join at ' +
            str(MAX_TRIES) + ' tries / ' + str(MIN_TRY_DELAY) + 's apart.',
        ]
        y = 345
        for line in lines:
            self._text(p, PW / 2, y, line, 0.7, (0.9, 0.9, 1), 'center',
                       PW - 20)
            y -= 25
        self._btn(p, PW / 2 - 215, 6, 200, 38, 'DISCORD', self._discord_menu,
                  'discord', (0.35, 0.40, 0.95), 0.85)
        self._btn(p, PW / 2 + 15, 6, 200, 38, 'icons', self._open_icons,
                  'icons', (0.85, 0.55, 0.15), 0.85)


# ---------------------------------------------------------------------
#  party-window hook
# ---------------------------------------------------------------------
_PATCHED = False


def _patch_party_window() -> None:
    """Chat button -> our window (or a BD7+ button if replacing is off)."""
    global _PATCHED
    if _PATCHED:
        return
    try:
        import bauiv1lib.party as party
    except Exception:
        return
    cls = getattr(party, 'PartyWindow', None)
    if cls is None:
        return
    original = cls.__init__

    def patched(win: Any, *args: Any, **kwargs: Any) -> None:
        original(win, *args, **kwargs)
        try:
            if get_fx().get('replace_party', True):
                ChatPlusWindow(None)
                try:
                    bui.containerwidget(edit=win._root_widget,
                                        transition='out_scale')
                except Exception:
                    pass
                return
        except Exception:
            pass   # if ours fails, the normal window stays open
        try:
            width = getattr(win, '_width', 400)
            height = getattr(win, '_height', 500)
            btn = bui.buttonwidget(
                parent=win._root_widget,
                position=(width - 175, height - 48), size=(80, 34),
                label='BD7+', autoselect=True, color=(0.65, 0.25, 0.85),
                textcolor=(1, 1, 1), text_scale=0.9)
            bui.buttonwidget(edit=btn,
                             on_activate_call=bui.Call(ChatPlusWindow, btn))
        except Exception:
            pass

    cls.__init__ = patched
    _PATCHED = True


# ba_meta export babase.Plugin
class ChatUltraMax(babase.Plugin):
    """ULTRA PRO MAX - by ByDafuqBoom7."""

    def on_app_running(self) -> None:
        try:
            ICON_STYLE[0] = str(get_fx().get('icon_style', 'symbols'))
        except Exception:
            pass
        _patch_chatmessage()
        self._gtick = bui.AppTimer(1.0, global_tick, repeat=True)
        _patch_party_window()
        SERVER_LOGGER.start()
        INBOX.start()
        TRACKER.start()

    def has_settings_ui(self) -> bool:
        return True

    def show_settings_ui(self, source_widget: Any | None) -> None:
        ChatPlusWindow(source_widget)
