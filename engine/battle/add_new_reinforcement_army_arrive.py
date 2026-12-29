from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.battle.battle import Battle

from engine.constants import Leadership_Add_Modifier


def add_new_reinforcement_army_arrive(self: Battle):
    """Check for sprite loading and add reinforcement after finish loading"""
    for thread in tuple(self.load_sprite_background_threads):
        if not thread.is_alive():
            thread.join()
            self.load_sprite_background_threads.remove(thread)
            
    if not self.load_sprite_background_threads:
        # finish loading all sprites, now add new army to team state
        grab_text = self.grab_text
        player_team = self.player_team
        strategy_change = False
        for team, army_list in self.awaiting_armies.items():
            team_state = self.all_team_state[team]
            for army in army_list:
                commander_id = army.commander_id
                if self.add_active_leader(team_state, army) and not strategy_change:
                    strategy_change = True
                
                self.add_new_reinforcement_army_to_team_state(team_state, army)

                if team == player_team:
                    self.strategy_select_ui.setup()
                    self.grand_notification_ui.modify_notification_list(("event_good", grab_text(("ui", "info_text_your")) +
                                                                         grab_text(("character", commander_id, "Name")) +
                                                                         grab_text(("ui", "info_text_army_arrive")), "", ()),
                                                                 "add", "eventlog")
                else:
                    self.grand_notification_ui.modify_notification_list(("event_bad", grab_text(("ui", "info_text_enemy’s")) +
                                                                         grab_text(("character", commander_id, "Name")) +
                                                                         grab_text(("ui", "info_text_army_arrive")), "", ()),
                                                                 "add", "eventlog")
        self.awaiting_armies = {}
        
        # change strategy list for ai commander in case new army add new strategies
        if strategy_change:
            if player_team != 1:
                self.battle_ai_commander1.change_strategy()
            if player_team != 2:
                self.battle_ai_commander2.change_strategy()
