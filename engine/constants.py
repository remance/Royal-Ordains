Base_Animation_Frame_Play_Time = 0.1
Base_Region_Army_Travel_Time = 20
Battle_Speech_Font_Size = 50
Default_Battle_Air_Pos = 800
Default_Battle_Float_Pos = 1300
Default_Battle_Ground_Pos = 2000
Character_Gravity = 500
Team_Colour = {0: (50, 190, 50), 1: (100, 110, 200), 2: (190, 50, 50)}
Battle_Supply_Transfer_Rate = 0.004  # govern how fast supply reserve become active in battle
Team_Start_x_Distance = 600

"""number of collision grids per scene in battle, more grids can improve collision detection performance when 
battle involve huge number of characters"""
Collision_Grid_X_Per_Battle_Scene = 4
Collision_Grid_Y_Per_Battle_Scene = 2

"""change to these value that not exist in data can break the game"""
Custom_Default_Culture = "castle"
Default_Showcase_Character = "leader_tulia"
Default_Selected_Stage_Custom_Battle = "stage_custom1"

Default_Supply_limit_Custom_Battle = 5000
Default_Gold_limit_Custom_Battle = 5000
Default_Weather_Custom_Battle = 1
Default_Weather_Strength_Custom_Battle = 0
Leadership_Add_Modifier = 0.3

Phase_In_Turn = 12  # how many phase per 1 turn
Grand_Second_In_Round = 0.2  # how many real time second during grand campaign per 1 round
Battle_Second_In_Round = 6  # how many real time second during manual battle in 1 round
Round_In_Phase = 5  # how many battle round in 1 phase

# number of turn a diplomacy event will have effect
Diplomacy_Turn_Event_Gift = 30
Diplomacy_Turn_Event_Battle = 15
Diplomacy_Turn_Event_Occupy = 50

"""culture policy for grand campaign
ANY CHANGE IN DICT KEYS WILL CAUSE ERRORS FROM THE INCONSISTENCY IN GAME CODE, UIOUTERGRAND AND UI CULTURE ASSET
the value indicate maximum integration value that the culture can reach"""
Culture_Policy_Key = ("reject", "tolerate", "restrict", "partial", "accept")
Culture_Default_New = "tolerate"
Culture_Policy_Integration = {"reject": 0, "tolerate": 0.1, "restrict": 0.35, "partial": 0.7, "accept": 1}
Culture_Policy_Difference_Relation = {0: 0, 1: -5, 2: -15, 3: -20, 4: -30}

"""Route type travel modifier for army in grand campaign"""
Route_Travel_Modifier = {"land": 1, "forest": 2, "hill": 2, "snow": 2, "sea": 3, "mountain": 3, "ocean": 4}

"""Speech priority for diplomacy head in grand campaign"""

Diplomacy_Speech_Priority = {"lose": 2, "war": 2, "offer_ally": 2, "offer_gift": 2, "accept_ally": 2, "war_you": 1, "accept_gift": 0,
                             "accept_ally_you": 0, "lose_region": 0, "gain_region": 0, 
                             "test1": 1, "test2": 1, "test3": 1, "test4": 1, "test5": 1, "test6": 1, "test7": 1}

# DO NOT CHANGE BELOW AS THEY MAY BREAK THE GAME
Default_Screen_Width = 3840
Default_Screen_Height = 2160
Default_Showcase_Character_POS = (Default_Screen_Width * 0.55, Default_Screen_Height * 0.6)
Default_Showcase_Character_air_POS = (Default_Screen_Width * 0.5, Default_Screen_Height * 0.45)
Weak_To_Element = {"fire": "water", "water": "air", "earth": "fire", "air": "earth", "magic": None,
                   "stab": None, "slash": None, "crush": None}
Opposite_Team = {1: 2, 2: 1}
Phase_To_Game_Time = Grand_Second_In_Round * Round_In_Phase
