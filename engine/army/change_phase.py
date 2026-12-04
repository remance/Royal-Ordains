def change_phase(self):
    grand = self.grand
    current_campaign_state = grand.current_campaign_state
    campaign_battle_dot = current_campaign_state["battle"]["dot"]
    campaign_battle_faction = current_campaign_state["battle"]["faction"]
    campaign_battle_army = current_campaign_state["battle"]["army"]
    dots_army_occupation = self.dots_army_occupation
    activity = self.activity

    if self.game_id in campaign_battle_army:  # in battle
        if self.belong_to_player_faction:
            grand.army_list_ui.reset_card(self)
        return

    elif "travel" in activity:
        activity["progress"] += 1
        if activity["progress"] == activity["difficulties"][0]:
            # move to next dot in route
            next_dot = activity["dot_routes"][0][1]
            if (self.activity["travel"] == "retreat" or next_dot not in campaign_battle_dot or
                    self.faction in campaign_battle_faction[next_dot]):
                # can only move to that dots if no battle is taking place between other unrelated factions

                activity["progress"] = 0  # reset progress
                dots_army_occupation[self.base_pos].remove(self)  # remove army from old occupation
                self.sort_dot_army_occupation(self.base_pos)
                self.base_pos = activity["dot_routes"][0][1]

                activity["dot_routes"][0].pop(0)  # remove passed dot

                if len(activity["dot_routes"][0]) == 1:  # finish this route
                    activity["id_routes"].pop(0)
                    activity["dot_routes"].pop(0)
                    activity["difficulties"].pop(0)
                    activity["remain_phase_require"].pop(0)
                else:
                    activity["remain_phase_require"][0].pop(0)

                region_colour = tuple(self.base_world_map.get_at((int(self.base_pos[0]),
                                                                  int(self.base_pos[1]))).rgb)
                self.current_region = grand.region_by_colour_index[region_colour]
                if not activity["dot_routes"]:  # no more route left, finish travel
                    self.activity = {}

                # add to new dot
                if self.game_id not in dots_army_occupation[self.base_pos]:
                    dots_army_occupation[self.base_pos].append(self)
                    # sort army dot position by power
                    self.sort_dot_army_occupation(self.base_pos)
                    # check for enemy army for battle
                    if not self.check_enemy_army():
                        # no enemy
                        region_owner = current_campaign_state["region"][self.current_region]["control"]
                        if self.base_pos in self.region_settlement_pos_index and \
                                (region_owner != self.faction and
                                 region_owner not in current_campaign_state["faction"][self.faction]["alliance"]):
                            # arrive at enemy settlement with no contest, change region control
                            grand.change_region_control(self.region_settlement_pos_index[self.base_pos], self.faction)

    else:  # idle
        if self.base_pos in self.region_settlement_pos_index and current_campaign_state["region"][self.region_settlement_pos_index[self.base_pos]]["control"] == self.faction:
            # idle at faction owned settlement
            if self.supply < self.max_supply and self.enable_resupply:
                # replenish supply
                faction_state = current_campaign_state["faction"][self.faction]
                reserve_supply = faction_state["supply"]
                if reserve_supply > 0:  # can only replenish if faction supply reserve is more than 0
                    replenish_supply = self.max_supply - self.supply
                    if replenish_supply > 100:  # can only resupply max 100 per phase
                        replenish_supply = 100
                    elif replenish_supply > reserve_supply:
                        replenish_supply = reserve_supply
                    self.supply += replenish_supply
                    faction_state["supply"] = reserve_supply - replenish_supply
                    if self.belong_to_player_faction:
                        grand.army_list_ui.reset_card(self)

            if self.enable_assemble:
                if self.assemble_percent[0] and not self.can_assemble:
                    # has follower that not yet assemble and not already assembling
                    self.check_assemble()

                can_assemble = self.can_assemble
                if can_assemble:
                    if "assemble" not in self.activity:
                        self.activity = {"assemble": True}

                    army_change = False
                    for follower, value in tuple(can_assemble.items()):
                        can_assemble[follower] -= 1
                        if not can_assemble[follower]:  # finish assembling for this follower, enable it
                            self.army_followers[follower[0]][follower[1]][1] = True
                            can_assemble.pop(follower)
                            if not can_assemble:  # finish all assemble
                                self.activity = {}
                            army_change = True

                    if army_change:
                        self.reset_stat(reset_player_army_card=True)
                    else:
                        if self.belong_to_player_faction:
                            grand.army_list_ui.reset_card(self)


def garrison_change_phase(self):
    if self.disable_timer:
        self.disable_timer -= 1