def group_die(self):
    if self.die_moveset:
        self.perform_moveset(self.die_moveset)
    self.remove_from_battle()


def air_group_die(self):
    self.own_team_state["air_group"].remove(self)
    group_die(self)
