from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.grand.grand import Grand
    from engine.autobattle.autobattle import AutoBattle

from types import MethodType

from engine.uiouterbattle.uiouterbattle import UIOuterBattle
from engine.uioutergrand.uioutergrand import UIOuterGrand


def enter_manual_battle(self: Grand, auto_battle: AutoBattle):
    self.grand_notification_ui.cursor = self.battle.cursor
    self.grand_notification_ui.ui_update_func = MethodType(UIOuterBattle.update, self.grand_notification_ui)
    self.grand_event_detail.cursor = self.battle.cursor
    self.grand_event_detail.ui_update_func = MethodType(UIOuterBattle.update, self.grand_event_detail)

    battle_state = auto_battle.battle_state
    base_pos = battle_state["base_pos"]

    campaign_battle_state = self.current_campaign_state["battle"]

    player_team = campaign_battle_state["battles"][base_pos].player_team
    campaign_battle_state["battles"].pop(base_pos)

    self.game.start_battle(auto_battle, self.campaign, "test", battle_state["team"], player_team,
                           battle_state["name"], custom_stage_data={"mode": "grand"}, setup_battle=False)

    # battle finish, revert back shared grand ui stuffs
    self.grand_notification_ui.cursor = self.grand.cursor
    self.grand_notification_ui.ui_update_func = MethodType(UIOuterGrand.update, self.grand_notification_ui)
    self.grand_event_detail.cursor = self.grand.cursor
    self.grand_event_detail.ui_update_func = MethodType(UIOuterGrand.update, self.grand_event_detail)
    
    campaign_battle_state["battles"][base_pos] = auto_battle
                    