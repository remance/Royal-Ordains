from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.autobattle.autobattle import AutoBattle
    from engine.game.game import Game

import gc

from pygame.event import clear as clear_event


def start_battle(self: Game, auto_battle: AutoBattle, campaign: str, stage: str, team_state: dict, player_team: None | int,
                 battle_name: str, custom_stage_data: None | dict = None, setup_battle: bool = False):
    # self.error_log.write("\n Map: " + str(self.map_selected) + "\n")
    self.loading_screen("start")
    if setup_battle:
        self.battle.setup_battle_start(campaign, stage, team_state)
    self.battle.prepare_new_stage(auto_battle, campaign, stage, team_state, player_team, battle_name, custom_stage_data)
    self.battle.run_battle()  # run battle
    self.battle.exit_battle()  # run exit battle for previous one

    gc.collect()  # collect no longer used object in previous battle from memory

    # Finish battle, check for next one
    self.battle.change_game_mode("battle")  # reset battle game state when end
    clear_event()
    # save_profile = self.save_data.save_profile
    # print(save_profile)

    # self.save_data.make_save_file(path_join(self.main_dir, "save", "game.dat"),
    #                               save_profile)

    # for memory leak checking
    # logging.warning(mem_top())
    # print(len(vars(self)))
    # print(len(gc.get_objects()))
    # self.error_log.write(str(new_gc_collect).encode('unicode_escape').decode('unicode_escape'))

    # print(vars(self))
    # from engine.character.character import Character
    # type_count = {}
    # for item in gc.get_objects():
    #     if type(item) not in type_count:
    #         type_count[type(item)] = 1
    #     else:
    #         type_count[type(item)] += 1
    # type_count = sorted({key: value for key, value in type_count.items()}.items(), key=lambda item: item[1],
    #                     reverse=True)
    # print(type_count)
    # print(item.current_animation)
    #     print(vars(item))
    # asdasd
    # except NameError:
    #     asdasdasd
    # except:
    #     pass
    # print(gc.get_referrers(self.unit_animation_pool))
