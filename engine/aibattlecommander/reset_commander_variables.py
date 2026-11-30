infinity = float("inf")


def reset_commander_variables(self):
    """Update variable related to leader AI"""
    # total_range_power_score = 0
    # total_offence_power_score = 0
    # total_defence_power_score = 0
    # if self.ai_behaviour == "range":
    #     total_range_power_score += self.power_score
    # elif self.ai_behaviour == "melee":
    #     if self.melee_type == "offence":
    #         total_offence_power_score += self.power_score
    #     else:
    #         total_defence_power_score += self.power_score
    total_power_score = 0
    for follower in self.commander_character.ally_list:  # also include self
        total_power_score += follower.power_score

    self.total_power_score = total_power_score
