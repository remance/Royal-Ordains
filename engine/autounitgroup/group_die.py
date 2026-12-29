def group_die(self):
    """entire group has no character left, remove from battle"""
    if self.die_moveset:
        self.perform_moveset(self.die_moveset)
    
    if self.is_commander:  # commander die, trigger retreat for all team units
        for unit in self.own_team_state["unit"]:
            unit.broken = True

    self.remove_from_battle()


def air_group_die(self):
    self.own_team_state["air_group"].remove(self)
    group_die(self)
