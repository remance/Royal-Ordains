from engine.utils.common import clean_object


def group_die(self):
    self.remove_from_battle()
    self.kill()
    clean_object(self)
    self.alive = False
