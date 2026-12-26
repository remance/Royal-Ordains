from engine.utils.common import clean_object


def group_die(self):
    if self.die_moveset:
        self.perform_moveset(self.die_moveset)
    self.remove_from_battle()
    self.kill()
    clean_object(self)
    self.alive = False


def air_group_die(self):
    self.own_team_state["air_group"].remove(self)
    group_die(self)
