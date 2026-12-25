from random import choice


def character_die(self, character, retreat=False):
    # add corpse
    team_state = self.battle.all_team_state
    if not retreat and not self.no_corpse:
        if self.direction == "right":
            corpse_pos = self.base_pos[0] - (self.group_character.index(character) * 20)
        else:
            corpse_pos = self.base_pos[0] + (self.group_character.index(character) * 20)
        if corpse_pos < 0:
            corpse_pos = 0
        elif corpse_pos > self.base_stage_end:
            corpse_pos = self.base_stage_end
        self.battle.battle_state["corpse"].append((self.char_id, choice(("left", "right")), corpse_pos))

    self.group_character.remove(character)

    if self.die_moveset:
    
    # return supply when die or retreat, summon does not give supply
    if not self.is_summon:
        if retreat:
            # manage to retreat mean return some supply but not give any to enemy
            team_state[self.team]["supply_reserve"] += self.supply * 0.75
        else:
            team_state[self.team]["loss"] += 1
            team_state[self.team]["supply_reserve"] += self.supply * 0.5
            team_state[self.enemy_team]["supply_reserve"] += self.supply * 0.25

