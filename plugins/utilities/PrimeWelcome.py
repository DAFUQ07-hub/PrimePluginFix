# ba_meta require api 9
"""PrimeWelcome - tiny example plugin (copy it to start your own).

By ByDafuqBoom7  |  Discord: https://discord.gg/TQg2jf2H3
"""
import babase
import bauiv1 as bui


# ba_meta export babase.Plugin
class PrimeWelcome(babase.Plugin):
    def on_app_running(self) -> None:
        bui.apptimer(3.0, self._hello)

    @staticmethod
    def _hello() -> None:
        bui.screenmessage('Welcome!  - ByDafuqBoom7 | CRX SQUAD',
                          color=(0.4, 0.7, 1.0))
