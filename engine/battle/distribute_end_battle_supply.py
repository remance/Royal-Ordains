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

    destroyed_armies = []  # losing armies with less than 10% of supply after battle is finished is considered destroyed
    # redistribute remaining supply to all army
    for team in all_team_state:
        armies = [all_team_state[team]["main_army"]] + all_team_state[team]["reinforcement_army"]
        armies = [this_army for this_army in armies if this_army and this_army.commander_id and
                  not this_army.is_garrison]
        if armies:
            # distribute remaining supply using weighted average, max_supply is the weight
            distribute_supply = all_team_state[team]["supply_resource"] + all_team_state[team]["supply_reserve"]
            for this_army in tuple(armies):
                total_weight = sum([army.max_supply for army in armies])

                equal_distribute_supply = 0
                if total_weight:
                    equal_distribute_supply = distribute_supply * (this_army.max_supply / total_weight)
                    if equal_distribute_supply > this_army.max_supply:
                        equal_distribute_supply = this_army.max_supply

                this_army.supply = equal_distribute_supply
                distribute_supply -= equal_distribute_supply
                if team == loser_team and (not this_army.max_supply or this_army.supply / this_army.max_supply < 0.1):
                    destroyed_armies.append(this_army)
                armies.remove(this_army)

    return destroyed_armies
