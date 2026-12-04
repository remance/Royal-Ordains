from engine.army.change_commander import change_commander
from engine.army.change_follower import change_follower
from engine.army.change_phase import change_phase, garrison_change_phase
from engine.army.check_assemble import check_assemble
from engine.army.check_enemy_army import check_enemy_army
from engine.army.deploy_army_from_reserve import deploy_army_from_reserve
from engine.army.issue_move_command import issue_move_command
from engine.army.remove_army_from_active import remove_army_from_active
from engine.army.remove_army_from_reserve import remove_army_from_reserve
from engine.army.reset_stat import reset_stat


class Army:
    character_recruit_building_list = None
    character_list = None
    grand = None

    change_commander = change_commander
    change_follower = change_follower
    check_enemy_army = check_enemy_army
    change_phase = change_phase
    check_assemble = check_assemble
    deploy_from_reserve = deploy_army_from_reserve
    issue_move_command = issue_move_command
    remove_army_from_active = remove_army_from_active
    remove_army_from_reserve = remove_army_from_reserve
    reset_stat = reset_stat

    def __init__(self, army_id: str, faction: str, culture: str, commander_char_id: str, army_followers: dict,
                 supply: int = 0, max_supply: int = 0, is_garrison=False, garrison_strategy: tuple | list = (),
                 custom_preset_id=None, grand_state=None, no_enemy_check=True):
        self.game_id = army_id
        self.faction = faction
        self.belong_to_player_faction = False
        self.culture = culture
        self.army_followers = army_followers
        self.commander_id = commander_char_id
        self.custom_preset_id = custom_preset_id
        self.commander_actor = None
        self.disable_timer = 0
        self.leadership = 0
        self.strategy_regen = 0
        self.total_number = 0
        self.cost = 0
        self.upkeep = 0
        self.power = 0
        self.total_supply_usage = 0
        self.travel_time_modifier = 1
        self.is_garrison = is_garrison
        self.garrison_strategy = garrison_strategy
        self.can_assemble = {}
        self.supply = supply
        self.max_supply = max_supply

        self.current_region = None  # current region the army is at
        self.assemble_percent = [0, 0]
        self.enable_resupply = 2
        self.enable_assemble = 2
        self.activity = {}

        self.base_pos = None
        include_culture_influence = False
        self.pathfinding_array = {}
        self.direct_routing_array = {}

        if grand_state:  # active army in grand campaign exist in region, so can be used as purpose indication
            if self.faction == self.grand.player_faction:
                self.belong_to_player_faction = True
            self.enable_resupply = grand_state["enable_resupply"]
            self.enable_assemble = grand_state["enable_assemble"]
            self.activity = grand_state["activity"]
            self.current_region = grand_state["current_region"]  # current region the army is at
            if "disable_timer" in grand_state:
                self.disable_timer = grand_state["disable_timer"]

            self.base_world_map = self.grand.map_data.base_world_map
            self.sort_dot_army_occupation = self.grand.sort_dot_army_occupation
            include_culture_influence = True
            if "base_pos" in grand_state:
                self.base_pos = grand_state["base_pos"]
            else:
                self.base_pos = self.grand.region_list[self.current_region]["Settlement POS"]
            self.pathfinding_array = self.grand.current_campaign_state["pathfinding"]
            self.direct_routing_array = self.grand.current_campaign_state["direct_routing"]
            self.dots_army_occupation = self.grand.dots_army_occupation
            self.dots_army_occupation[self.base_pos].append(self)
            self.sort_dot_army_occupation(self.base_pos)
            self.region_settlement_pos_index = self.grand.region_settlement_pos_index
            self.check_assemble()

        self.reset_stat(include_culture_influence=include_culture_influence)
        if not no_enemy_check:
            self.check_enemy_army()  # check for enemy/battle when it is created right away in grand

    @property
    def to_dict(self) -> dict:
        """Convert army data to dict for deployment or saving"""
        return {"ID": self.game_id, "Faction": self.faction, "culture": self.culture,
                "Commander": self.commander_id, "army_followers": self.army_followers,
                "Supply": self.supply, "Max Supply": self.max_supply, "custom_preset_id": self.custom_preset_id,
                "grand_state": {"activity": self.activity, "enable_resupply": self.enable_resupply,
                                "enable_assemble": self.enable_assemble, "base_pos": self.base_pos,
                                "current_region": self.current_region, "disable_timer": self.disable_timer},
                }


class GarrisonArmy(Army):
    change_phase = garrison_change_phase

    def __init__(self, army_id: str, faction: str, culture: str, commander_char_id: str, army_followers: dict,
                 garrison_strategy: tuple | list = ()):
        Army.__init__(self, army_id, faction, culture, commander_char_id, army_followers,
                      0, 0, is_garrison=True, garrison_strategy=garrison_strategy)
        self.total_supply_usage = 0  # garrison army does not use supply to call unit
        if self.faction == self.grand.player_faction:
            self.belong_to_player_faction = True
