from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.autobattle.autobattle import AutoBattle
    from engine.army.army import Army


def add_new_reinforcement_army_arrive(self: AutoBattle, army: Army, team_state: dict):
    strategy_change = self.add_active_leader(army, team_state)
    self.add_new_reinforcement_army_to_team_state(team_state, army)
    team_state["reinforcement_army"].append(army)

    # change strategy list for ai commander in case new army add new strategies
    if strategy_change:
        self.battle_ai_commander1.change_strategy()
        self.battle_ai_commander2.change_strategy()
