from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.grand.grand import Grand

from types import MethodType

from engine.uiouterbattle.uiouterbattle import UIOuterBattle


def enter_manual_battle(self: Grand):
    self.grand_notification_ui.cursor = self.battle.cursor
    self.grand_notification_ui.ui_update_func = MethodType(UIOuterBattle.update, self.grand_notification_ui)
    self.grand_event_detail.cursor = self.battle.cursor
    self.grand_event_detail.ui_update_func = MethodType(UIOuterBattle.update, self.grand_event_detail)
