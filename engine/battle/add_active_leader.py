from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.autobattle.autobattle import AutoBattle
    from engine.battle.battle import Battle
    from engine.army.army import Army

from engine.constants import Leadership_Add_Modifier


def add_active_leader(self: (AutoBattle, Battle), army: Army, team_state: dict):
    strategy_change = False
    character_list = self.character_list
    if team_state["active_leader"] < 4:
        # add new army leader until reach 4
        strategy_change = True
        for leader in [army.commander_id] + [item[0] for item in army.army_followers["leader"] if item and item[1]]:
            if team_state["active_leader"]:
                team_state["leadership"] += (character_list[leader]["Leadership"] *
                                             Leadership_Add_Modifier)
            else:  # first leader (commander) has no leadership penalty modifier
                team_state["leadership"] = character_list[leader]["Leadership"]

            add_strategy_to_team_state(team_state, character_list[leader]["Strategy"])
            team_state["active_leader"] += 1
            if team_state["active_leader"] == 4:
                break

    team_state["strategy_regen"] = team_state["leadership"] / 100

    if army.garrison_strategy:
        strategy_change = True
        for strategy in army.garrison_strategy:
            add_strategy_to_team_state(team_state, strategy)

    return strategy_change


def add_strategy_to_team_state(team_state, strategy_id):
    if strategy_id not in team_state["strategy_cooldown"]:
        team_state["strategy_cooldown"][strategy_id] = [0]
    else:
        team_state["strategy_cooldown"][strategy_id].append(0)