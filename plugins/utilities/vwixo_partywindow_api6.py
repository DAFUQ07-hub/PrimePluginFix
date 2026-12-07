# ba_meta require api 6
"""
VwixoPartyWindow - Custom Party Window
by YT!Drap

Ported to BombSquad 1.6.x (API 6) for personal use. Not tested in the real game.
In 1.6 the server address is not given by the game, so it is remembered
from the last connect_to_party call (join a server after the mod loads).
"""

import weakref

import ba
import _ba
from bastd.ui import party as _party_lib
from ba import SpecialChar as sc, charstr as cs, Plugin, Call

bui = ba      # the 1.6 UI functions all live in the "ba" module
babase = ba


class bs:  # the few scene/host calls this mod needs
    chatmessage = staticmethod(_ba.chatmessage)
    get_game_roster = staticmethod(_ba.get_game_roster)
    get_chat_messages = staticmethod(_ba.get_chat_messages)
    WeakCallStrict = ba.WeakCall


def _uiscale():
    try:
        return ba.app.ui.uiscale
    except Exception:
        return ba.app.uiscale


def _host_info():
    try:
        return _ba.get_connection_to_host_info() or {}
    except Exception:
        return {}


_orig_connect = _ba.connect_to_party


def _connect(address, port=None, print_progress=True):
    global _ip_g, _port_g
    if address and isinstance(address, str):
        _ip_g = address
        _port_g = int(port) if port else 43210
    _orig_connect(address, port, print_progress)


_ba.connect_to_party = _connect

_ip_g      = '127.0.0.1'
_port_g    = 43210
_mentioned = set()


class PlayerPopup(ba.Window):
    def __init__(self, entry: dict, origin_widget: ba.Widget):
        self._cid = entry.get('client_id')
        players   = entry.get('players', [])
        p_name    = players[0].get('name_full', '???') if players else '???'
        acc_name  = entry.get('display_string', '???')
        cid_str   = str(self._cid) if self._cid is not None else '???'

        W, H  = 240, 108
        uisc  = _uiscale()
        scale = (2.1 if uisc is ba.UIScale.SMALL else
                 1.5 if uisc is ba.UIScale.MEDIUM else 1.1)

        super().__init__(root_widget=bui.containerwidget(
            size=(W, H), scale=scale, transition='in_scale',
            scale_origin_stack_offset=origin_widget.get_screen_space_center(),
            parent=_ba.get_special_widget('overlay_stack'),
            on_outside_click_call=self._close))

        r = self._root_widget

        bui.textwidget(parent=r, position=(W*.5, H-22), size=(0,0),
                       scale=0.60, h_align='center', v_align='center',
                       color=(1,.95,.4), maxwidth=W*.92,
                       text=f'{p_name}  |  {acc_name}')

        bui.textwidget(parent=r, position=(W*.5, H-44), size=(0,0),
                       scale=0.52, h_align='center', v_align='center',
                       color=(.65,.85,1), maxwidth=W*.92,
                       text=f'ID: {cid_str}')

        bui.imagewidget(parent=r, position=(8, H-56), size=(W-16, 1.5),
                        texture=bui.gettexture('uiAtlas'), opacity=0.25)

        on  = self._cid in _mentioned
        col = (.2,.65,.2) if on else (.27,.27,.27)
        self._mb = bui.buttonwidget(
            parent=r, size=(W-24, 34), position=(12, 8),
            label='@ Mention', color=col,
            textcolor=(1,1,1) if on else (.6,.6,.6),
            on_activate_call=self._toggle, autoselect=True)

    def _toggle(self):
        if self._cid in _mentioned:
            _mentioned.discard(self._cid)
            bui.buttonwidget(edit=self._mb,
                             color=(.27,.27,.27), textcolor=(.6,.6,.6))
        else:
            _mentioned.add(self._cid)
            bui.buttonwidget(edit=self._mb,
                             color=(.2,.65,.2), textcolor=(1,1,1))

    def _close(self):
        bui.containerwidget(edit=self._root_widget, transition='out_scale')


class MsgActionPopup(ba.Window):
    def __init__(self, msg: str, origin_widget: ba.Widget):
        self._msg = msg
        W, H  = 200, 52
        uisc  = _uiscale()
        scale = (2.2 if uisc is ba.UIScale.SMALL else
                 1.6 if uisc is ba.UIScale.MEDIUM else 1.15)

        super().__init__(root_widget=bui.containerwidget(
            size=(W, H), scale=scale, transition='in_scale',
            scale_origin_stack_offset=origin_widget.get_screen_space_center(),
            parent=_ba.get_special_widget('overlay_stack'),
            on_outside_click_call=self._close))

        r = self._root_widget
        bui.buttonwidget(parent=r, size=(85,36), position=(8,8),
                         label='Copy', color=(.28,.28,.48),
                         autoselect=True, on_activate_call=self._copy)
        bui.buttonwidget(parent=r, size=(85,36), position=(107,8),
                         label='Reply', color=(.18,.48,.28),
                         autoselect=True, on_activate_call=self._reply)

    def _copy(self):
        if bui.clipboard_is_supported():
            bui.clipboard_set_text(self._msg)
        bui.screenmessage('Copied!', color=(0,1,0))
        self._close()

    def _reply(self):
        msg = self._msg
        self._close()
        ReplyWindow(msg)

    def _close(self):
        bui.containerwidget(edit=self._root_widget, transition='out_scale')


class ReplyWindow(ba.Window):
    def __init__(self, original_msg: str):
        self._orig = original_msg
        sender = original_msg.split(':',1)[0] if ':' in original_msg else '???'

        W, H  = 480, 195
        uisc  = _uiscale()
        scale = (1.9 if uisc is ba.UIScale.SMALL else
                 1.4 if uisc is ba.UIScale.MEDIUM else 1.0)

        super().__init__(root_widget=bui.containerwidget(
            size=(W,H), scale=scale, transition='in_scale',
            parent=_ba.get_special_widget('overlay_stack'),
            on_outside_click_call=self._close))

        r = self._root_widget

        bui.textwidget(parent=r, position=(W*.5, H-20), size=(0,0),
                       scale=0.60, h_align='center', v_align='center',
                       color=(.5,.8,1),
                       text=f'replying to  {sender}')

        prev = original_msg[:58]+'...' if len(original_msg)>58 else original_msg
        bui.textwidget(parent=r, position=(W*.5, H-42), size=(0,0),
                       scale=0.48, h_align='center', v_align='center',
                       color=(.65,.65,.65), maxwidth=W*.9,
                       text=f'>> {prev}')

        self._field = bui.textwidget(
            parent=r, editable=True,
            size=(415, 60), position=(14,75),
            text='',
            description='Type your reply...',
            autoselect=True, v_align='center',
            shadow=0.3, flatness=1.0)

        cbtn = bui.buttonwidget(
            parent=r, size=(105,40), position=(18,20),
            label=ba.Lstr(resource='cancelText'),
            color=(.55,.2,.2), autoselect=True,
            on_activate_call=self._close)

        sbtn = bui.buttonwidget(
            parent=r, size=(105,40), position=(W-128,20),
            label=ba.Lstr(resource='partyWindow.sendText'),
            color=(.2,.55,.2), autoselect=True,
            on_activate_call=self._send)

        bui.textwidget(edit=self._field, on_return_press_call=sbtn.activate)
        bui.containerwidget(edit=r, cancel_button=cbtn,
                            start_button=sbtn, selected_child=self._field)

    def _send(self):
        reply = bui.textwidget(query=self._field).strip()
        if not reply:
            bui.getsound('error').play()
            return
        bs.chatmessage(f'>> {self._orig}')
        bs.chatmessage(reply)
        self._close()

    def _close(self):
        bui.containerwidget(edit=self._root_widget, transition='out_scale')


class VwixoPartyWindow(_party_lib.PartyWindow):

    def __init__(self, origin=(0,0)):

        try:
            _ba.set_party_window_open(True)
        except Exception:
            pass

        self._r = 'partyWindow'
        uiscale = _uiscale()

        ba.Window.__init__(
            self,
            root_widget=bui.containerwidget(
                size=(750.0, 650.0),
                transition='in_scale',
                scale_origin_stack_offset=origin,
                stack_offset=(270.0, -1.0),
                color=(0.40, 0.55, 0.20),
                parent=_ba.get_special_widget('overlay_stack'),
                on_outside_click_call=self.close_with_sound,
                scale=(1.0 if uiscale is ba.UIScale.SMALL else
                       1.0 if uiscale is ba.UIScale.MEDIUM else 1.0)))

        r = self._root_widget
        try:  # let the game route chat messages to this window
            ba.app.ui.party_window = weakref.ref(self)
        except Exception:
            pass

        bui.containerwidget(
            parent=r,
            position=(-536.6, 20.0),
            size=(525.0, 575.0),
            color=(0.30, 0.42, 0.18))

        self._ip_tw = bui.textwidget(
            parent=r,
            position=(-401.7, 563.6),
            size=(100, 30),
            text=f'IP:{_ip_g} Port:{_port_g}',
            scale=1.25,
            h_align='center', v_align='center',
            color=(0.7, 1.0, 0.7),
            maxwidth=280)

        bui.buttonwidget(
            parent=r,
            position=(-424.4, 524.9),
            size=(90.0, 30),
            label='Insert',
            button_type='square',
            color=(0.25, 0.60, 0.25),
            autoselect=True,
            on_activate_call=self._insert_ip)

        bui.buttonwidget(
            parent=r,
            position=(-228.4, 524.9),
            size=(80.0, 30),
            label='Copy',
            button_type='square',
            text_scale=1.75,
            color=(0.25, 0.45, 0.65),
            autoselect=True,
            on_activate_call=self._copy_ip)

        self._roster_scroll = bui.scrollwidget(
            parent=r,
            position=(-491.6, 66.6),
            size=(440.0, 440.0),
            color=(0.28, 0.40, 0.22))

        self._roster_col = bui.columnwidget(
            parent=self._roster_scroll,
            border=2, margin=0)

        self._cancel_button = bui.buttonwidget(
            parent=r,
            position=(17.4, 596.5),
            size=(75.0, 85.0),
            label='',
            color=(0.89, 0.0, 0.0),
            textcolor=(1.2, 1, 1),
            icon=bui.gettexture('crossOut'),
            iconscale=1.2,
            on_activate_call=self.close,
            autoselect=True)

        bui.containerwidget(edit=r, cancel_button=self._cancel_button)

        try:
            info  = _host_info()
            title = info.get('name') if info else \
                ba.Lstr(resource=self._r + '.titleText')
        except Exception:
            title = ba.Lstr(resource=self._r + '.titleText')

        bui.textwidget(
            parent=r,
            position=(295.0, 622.5),
            size=(100, 30),
            text=title,
            scale=1.25,
            h_align='center', v_align='center',
            color=(0.9, 0.9, 0.5),
            maxwidth=350)

        self._chat_scroll = bui.scrollwidget(
            parent=r,
            position=(78.9, 87.0),
            size=(620.0, 500.0),
            color=(0.25, 0.25, 0.35))

        self._columnwidget = bui.columnwidget(
            parent=self._chat_scroll,
            border=2,
            left_border=-200,
            margin=0)

        self._scroll_width = 610.0

        bui.buttonwidget(
            parent=r,
            position=(22.9, 197.6),
            size=(40.0, 100.0),
            label=cs(sc.UP_ARROW),
            button_type='square',
            enable_sound=False,
            color=(0.25, 0.60, 0.25),
            on_activate_call=self._ud_up)

        bui.buttonwidget(
            parent=r,
            position=(22.9, 97.6),
            size=(40.0, 100.0),
            label=cs(sc.DOWN_ARROW),
            button_type='square',
            enable_sound=False,
            color=(0.25, 0.60, 0.25),
            on_activate_call=self._ud_down)

        self._text_field = bui.textwidget(
            parent=r,
            editable=True,
            position=(80.9, 27.0),
            size=(710.0, 60.0),
            text='',
            maxwidth=680,
            shadow=0.3, flatness=1.0,
            description=ba.Lstr(resource=self._r + '.chatMessageText'),
            autoselect=True,
            v_align='center',
            corner_scale=0.7)

        send_btn = bui.buttonwidget(
            parent=r,
            position=(611.1, 24.0),
            size=(90.0, 60.0),
            label=ba.Lstr(resource=self._r + '.sendText'),
            color=(0.2, 0.55, 0.2),
            on_activate_call=self._send_chat,
            autoselect=True)

        bui.textwidget(edit=self._text_field,
                       on_return_press_call=send_btn.activate)

        bui.buttonwidget(
            parent=r,
            position=(434.9, 111.8),
            size=(80.0, 70.0),
            label=cs(sc.UP_ARROW),
            button_type='square',
            enable_sound=False,
            color=(0.475, 0.475, 0.55),
            textcolor=(0.85, 1.35, 1.35),
            on_activate_call=self._chat_top)

        bui.buttonwidget(
            parent=r,
            position=(314.9, 111.8),
            size=(80.0, 70.0),
            label=cs(sc.DOWN_ARROW),
            button_type='square',
            enable_sound=False,
            color=(0.475, 0.475, 0.55),
            textcolor=(0.85, 1.35, 1.35),
            on_activate_call=self._chat_bottom)

        self._ud_n       = 0
        self._ud_orig    = ''
        self._ud_fresh   = True
        self._roster_data    = None
        self._roster_widgets = []

        try:
            for msg in bs.get_chat_messages():
                self._add_msg(msg)
        except Exception:
            pass

        self._dr_timer = ba.Timer(
            1.5, ba.WeakCall(self._dr_update), repeat=True,
            timetype=ba.TimeType.REAL)
        self._dr_update()

    def _copy_ip(self):
        if bui.clipboard_is_supported():
            bui.clipboard_set_text(f'{_ip_g}:{_port_g}')
        bui.screenmessage(f'Copied  {_ip_g}:{_port_g}', color=(0,1,0))

    def _insert_ip(self):
        bs.chatmessage(f'Ip {_ip_g} PORT {_port_g}')

    def _dr_update(self):
        global _ip_g, _port_g
        try:
            bui.textwidget(edit=self._ip_tw,
                           text=f'IP:{_ip_g} Port:{_port_g}')
        except Exception:
            pass

        try:
            roster = bs.get_game_roster()
        except Exception:
            roster = []

        if roster == self._roster_data:
            return
        self._roster_data = roster
        self._rebuild_roster(roster)

    def _rebuild_roster(self, roster: list):
        for w in self._roster_widgets:
            try: w.delete()
            except Exception: pass
        self._roster_widgets = []
        try: self._roster_col.delete()
        except Exception: pass

        self._roster_col = bui.columnwidget(
            parent=self._roster_scroll, border=2, margin=0)

        if not roster:
            t = bui.textwidget(
                parent=self._roster_col,
                text=ba.Lstr(resource='partyWindow.emptyText'),
                size=(0,20), scale=0.65,
                h_align='left', v_align='center',
                color=(.5,.5,.5))
            self._roster_widgets.append(t)
            return

        for entry in roster:
            players = entry.get('players', [])
            disp    = (players[0].get('name_full', '???')
                       if players else entry.get('display_string', '???'))
            is_host = entry.get('client_id') == -1
            color   = (1, .85, .25) if is_host else (1, 1, 1)
            try:
                pfx = cs(sc.CROWN) + ' ' if is_host else ''
            except Exception:
                pfx = '[H] ' if is_host else ''

            btn = bui.textwidget(
                parent=self._roster_col,
                text=pfx + disp,
                size=(415, 30), scale=0.70,
                h_align='left', v_align='center',
                color=color,
                selectable=True, autoselect=True,
                click_activate=True, maxwidth=410)

            def _cb(e=entry, w=btn):
                PlayerPopup(entry=e, origin_widget=w)

            bui.textwidget(edit=btn, on_activate_call=_cb)
            self._roster_widgets.append(btn)

    def _chat_top(self):
        kids = self._columnwidget.get_children()
        if kids:
            bui.containerwidget(edit=self._columnwidget,
                                visible_child=kids[0])

    def _chat_bottom(self):
        kids = self._columnwidget.get_children()
        if kids:
            bui.containerwidget(edit=self._columnwidget,
                                visible_child=kids[-1])

    def _ud_up(self):
        msgs = bs.get_chat_messages()
        if not msgs:
            bui.screenmessage('Empty chat', color=(1,.5,0))
            bui.getsound('block').play()
            return
        if self._ud_fresh:
            self._ud_orig  = bui.textwidget(query=self._text_field)
            self._ud_fresh = False
            self._ud_n     = len(msgs)
        self._ud_n = (self._ud_n - 1) % (len(msgs) + 1)
        self._ud_do(msgs)

    def _ud_down(self):
        msgs = bs.get_chat_messages()
        if not msgs:
            return
        if self._ud_fresh:
            self._ud_orig  = bui.textwidget(query=self._text_field)
            self._ud_fresh = False
            self._ud_n     = -1
        self._ud_n = (self._ud_n + 1) % (len(msgs) + 1)
        self._ud_do(msgs)

    def _ud_do(self, msgs: list):
        all_i = msgs + [self._ud_orig]
        item  = all_i[self._ud_n % len(all_i)]
        if ': ' in item:
            item = item.split(': ', 1)[1]
        elif ':' in item:
            item = item.split(':', 1)[1]
        bui.textwidget(edit=self._text_field, text=item)
        bui.getsound('deek').play()

        try:
            for w in self._columnwidget.get_children():
                w.delete()
        except Exception:
            pass

        real_idx = self._ud_n % (len(msgs) + 1)
        for z, msg in enumerate(msgs):
            selected = (z == real_idx)
            txt = bui.textwidget(
                parent=self._columnwidget,
                text=msg,
                h_align='left',
                v_align='center',
                size=(900, 14),
                scale=0.55,
                color=(0, .85, .25) if selected else (1, 1, 1),
                selectable=True,
                autoselect=True,
                click_activate=True,
                maxwidth=self._scroll_width * 0.94,
                shadow=0.3,
                flatness=1.0)
            bui.textwidget(edit=txt,
                           on_activate_call=Call(self._msg_press, msg, txt))
            if selected:
                bui.containerwidget(edit=self._columnwidget,
                                    visible_child=txt)

    def on_chat_message(self, msg: str) -> None:
        self._ud_fresh = True
        self._add_msg(msg)

    def _add_msg(self, msg: str):
        try:
            txt = bui.textwidget(
                parent=self._columnwidget,
                text=msg,
                h_align='left',
                v_align='center',
                size=(900, 14),
                scale=0.55,
                color=(1, 1, 1),
                selectable=True,
                autoselect=True,
                click_activate=True,
                maxwidth=self._scroll_width * 0.94,
                shadow=0.3,
                flatness=1.0)
            bui.textwidget(edit=txt,
                           on_activate_call=Call(self._msg_press, msg, txt))
            bui.containerwidget(edit=self._columnwidget, visible_child=txt)
        except Exception:
            pass

    def _msg_press(self, msg: str, widget: ba.Widget):
        MsgActionPopup(msg=msg, origin_widget=widget)

    def _send_chat(self):
        self._ud_fresh = True
        text = bui.textwidget(query=self._text_field).strip()
        if not text:
            return
        words = text.split()
        if len(words) > 11:
            h = len(words) // 2
            bs.chatmessage(' '.join(words[:h]))
            bs.chatmessage(' '.join(words[h:]))
        else:
            bs.chatmessage(text)
        bui.textwidget(edit=self._text_field, text='')

    def close(self):
        try:
            bui.containerwidget(edit=self._root_widget,
                                transition='out_scale')
        except Exception:
            pass
        try:
            _ba.set_party_window_open(False)
        except Exception:
            pass

    def close_with_sound(self):
        bui.getsound('swish').play()
        self.close()


# ba_meta export plugin
class VwixoPlugin(Plugin):
    def __init__(self):
        super().__init__()
        _party_lib.PartyWindow = VwixoPartyWindow
