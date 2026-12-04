from math import ceil

from engine.constants import Opposite_Team


def distribute_end_battle_supply(self, winner_team):
    # give upto 15% of loser's max supply to winning team
    loser_team = Opposite_Team[winner_team]
    all_team_state = self.all_team_state
    loser_team_state = all_team_state[loser_team]
    gain_supply = 0
    transfer_supply = ceil(loser_team_state["total_supply"] * 0.2)
    remain_supply = loser_team_state["supply_resource"] + loser_team_state[
        "supply_reserve"] * 0.2
    if transfer_supply < remain_supply:  # max supply is less than remain supply, use remain instead
        transfer_supply = remain_supply
    if transfer_supply > loser_team_state["supply_resource"]:
        # transfer from remaining active supply
        gain_supply += loser_team_state["supply_resource"]
        transfer_supply -= loser_team_state["supply_resource"]
        loser_team_state["supply_resource"] = 0
        # transfer the rest from reserve
        if loser_team_state["supply_reserve"] < transfer_supply:
            # not enough in reserve give whatever remain left
            gain_supply += loser_team_state["supply_reserve"]
            loser_team_state["supply_reserve"] = 0
        else:
            gain_supply += transfer_supply
            loser_team_state["supply_reserve"] -= transfer_supply
    else:
        gain_supply += transfer_supply
        loser_team_state["supply_resource"] -= transfer_supply

    all_team_state[winner_team]["supply_resource"] += gain_supply

    # redistribute remaining supply to all army
    for team in all_team_state:
        army = [all_team_state[team]["main_army"]] + all_team_state[team]["reinforcement_army"]
        army = [this_army for this_army in army if this_army and this_army.commander_id]
        if army:
            equal_distribute_supply = all_team_state[team]["supply_resource"] + all_team_state[team][
                "supply_reserve"] / len(army)
            for this_army in army:
                this_army.supply = equal_distribute_supply
