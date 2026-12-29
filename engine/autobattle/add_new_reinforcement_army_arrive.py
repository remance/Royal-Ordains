from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.autobattle.autobattle import AutoBattle
    from engine.army.army import Army


def add_new_reinforcement_army_arrive(self: AutoBattle, team: int, team_state: dict, army: Army):
    if self.in_manual:
        self.grand.battle.setup_new_army_arrive(team, army)  # for manual battle need to setup for sprite loading first
        
    else:
        self.add_new_reinforcement_army_to_team_state(team_state, army)
        if self.add_active_leader(team_state, army):
            # change strategy list for ai commander in case new army add new strategies
            self.battle_ai_commander1.change_strategy()
            self.battle_ai_commander2.change_strategy()
        