from engine.utils.common import clean_object


def remove_from_battle(self):
    battle = self.battle
    if self.is_commander:
        self.own_team_state["commander_unit"] = None
        battle.team_commander[self.team] = None
        for unit in self.own_team_state["unit"]:
            unit.broken = True
    else:
        self.own_team_state["unit"].remove(self)
    battle.all_team_ally[self.team].remove(self)
    for team in battle.all_team_enemy:
        if team != self.team:
            if self in battle.all_team_ground_enemy_collision_grids[team][0][0]:
                battle.all_team_ground_enemy_collision_grids[team][0][0].remove(self)
            elif self in battle.all_team_air_enemy_collision_grids[team][0][0]:
                battle.all_team_air_enemy_collision_grids[team][0][0].remove(self)
        if self in battle.all_team_enemy[team]:
            battle.all_team_enemy[team].remove(self)
            
    self.kill()
    clean_object(self)
    self.alive = False
