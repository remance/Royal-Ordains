from __future__ import annotations
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.grand.grand import Grand
    from engine.autobattle.autobattle import AutoBattle


def enter_manual_battle(self: Grand, auto_battle: AutoBattle):
    battle_cursor = self.battle.battle_cursor
    self.grand_notification_ui.cursor = battle_cursor
    self.grand_event_detail.cursor = battle_cursor
    self.event_notification_toggle_button.cursor = battle_cursor
    self.decision_notification_toggle_button.cursor = battle_cursor

    battle_state = auto_battle.battle_state
    base_pos = battle_state["base_pos"]

    campaign_battle_state = self.current_campaign_state["battle"]

    player_team = campaign_battle_state["battles"][base_pos].player_team
    auto_battle.in_manual = True

    self.game.start_battle(auto_battle, self.campaign, battle_state, player_team,
                           custom_stage_data={"mode": "grand"}, setup_battle=False)

    # battle finish, revert back shared grand ui stuffs
    self.grand_notification_ui.cursor = self.grand.cursor
    self.grand_event_detail.cursor = self.grand.cursor
    self.event_notification_toggle_button.cursor = self.grand.cursor
    self.decision_notification_toggle_button.cursor = self.grand.cursor
    