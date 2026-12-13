from dataclasses import dataclass

from Options import Choice, PerGameCommonOptions, Range, Toggle, OptionSet, OptionError
from Options import OptionGroup
    
class PlayerClasses(OptionSet):
    """
    Which classes the player will be playing as.
    (Ranger | Wing Diver | Air Raider | Fencer.)
    """
    
    display_name = "Player Classes"
    
    valid_keys = {"Ranger", "Wing Diver", "Air Raider", "Fencer"}
    
    default = {"Ranger"}
    
    def verify(self, world, player_name, plando_options):
        if not self.value:
            raise OptionError("You must select at least one player class.")
    
class ArmorBoostValue(Range):
    """
    How much armor an Armor Boost item will give your classes.
    The actual armor you receive is multiplied based on the class you are playing.
    (e.g. 1 armor = 0.8 Fencer, 0.64 Ranger/Air Raider, 0.4 Wing Diver)
    """
    
    display_name = "Armor Boost Value"
    
    range_start = 50
    range_end = 500    
    default = 100
    
# class GoalCondition(Choice):
#     """
#     Which condition should the goal for your
#     game be?
    
#     'Mission 109 Then Mission 110'
#     Clear Mission 109 to unlock Mission 110,
#     then clear Mission 110 to win.
#     Mission 109 will be shuffled somewhere, but it
#     will always give Mission 110 on clearing it.
    
#     'Mission 110 Only'
#     Clear Mission 110 to win.
#     Mission 110 will be shuffled somewhere.
#     """
    
#     display_name = "Goal Condition"
    
#     option_mission_109_then_mission_110 = 0
#     option_mission_110_only = 1
    
#     default = option_mission_109_then_mission_110
    
class Difficulties(Choice):
    """
    Set the difficulties for checks to be in.
    This also controls which weapons will be able to spawn.
    (e.g. Weapons up to lv. 52 will be avaiable on Easy Normal Hard)
    
    !!! WARNING !!!
    Only select anything other than Easy, Medium and Hard if you already have unlocked
    Hardest and Inferno (e.g. you have cleared Mission 110 on another save).
    """

    display_name = "Difficulties"
    
    option_easy_medium_hard = 0
    option_easy_medium_hard_hardest = 1
    option_easy_medium_hard_hardest_inferno = 2
    
    default = option_easy_medium_hard
    
class QuickStart(Toggle):
    """
    When enabled, you will start with random weapons between level 0 and 10.
    If you're playing as Wing Diver, she will also get a random core between level 0 and 10.
    """
    
    display_name = "Quick Start"
    
    default = True
    
class QuickStartAmount(Range):
    """
    Set the amount of random Quick Start weapons you receive here.
    """
    
    display_name = "Quick Start Amount"
    
    range_start = 1
    range_end = 5
    default = 2
    
class KillCountChecks(Toggle):
    """
    Enables 3 additional locations for each of the 27 enemy types.
    (Teleportation Devices are not included if underground missions are disabled)
    """
    
    display_name = "Kill Count Checks"
    
    default = False
    
class StartingMissions(Range):
    """
    Set how many missions you have available from the start of the game.
    """
    
    display_name = "Number of Starting Missions"
    
    range_start = 1
    range_end = 10
    default = 5
    
class HigherDifficultyClearsLower(Toggle):
    """
    Higher difficulties also count as checks for lower difficulty locations.
    This only applies to clearing checks on Inferno and Hardest.
    (e.g. Clearing a check on Hardest also checks it on Hard, Normal and Easy)
    """
    
    display_name = "Higher Difficulty Clears Lower Difficulties"
    
    default = True
    
class RemoveUndergroundMissions(Toggle):
    """
    Removes the 10 underground missions from locations and the item pool.
    (Mission 1 is not removed)
    """
    
    display_name = "Remove Underground Missions"
    
    default = False

class RemoveAirRaiderLockOnWeapons(Toggle):
    """
    Removes the Laser Guide Kit and Guide Beacon Gun weapons from the item pool.
    """
    
    display_name = "Remove Air Raider Lock-on Tools"
    
    default = True
    
class RemoveFencerGuidanceWeapons(Toggle):
    """
    Removes the weapons from the item pool that require Air Raider's
    Laser Guide Kit or Guide Beacon Guns to be able to lock-on to targets.
    """
    
    display_name = "Remove Fencer Guidance Required Weapons"
    
    default = True

class LogicWeaponLevel(Toggle):
    """
    For a Hardest or Inferno mission to be in logic, a randomly selected level appropriate weapon is required.
    These levels are based on the multiplayer weapon limits.
    Playing without this setting can potentially place items in almost impossible locations.
    """
    
    display_name = "Weapon Levels in Logic"
    
    default = True

class LogicArmorAmount(Toggle):
    """
    For a Hardest or Inferno mission to be in logic, appropriate armor amounts are required.
    These amounts are based on the multiplayer armor limits.
    Playing without this setting can potentially place items in almost impossible locations.
    """
    
    display_name = "Armor Amount in Logic"
    
    default = True

# We must now define a dataclass inheriting from PerGameCommonOptions that we put all our options in.
# This is in the format "option_name_in_snake_case: OptionClassName".
@dataclass
class EDF5Options(PerGameCommonOptions):
    player_classes: PlayerClasses
    armor_boost_value: ArmorBoostValue
    quick_start: QuickStart
    quick_start_amount: QuickStartAmount
    kill_count_checks: KillCountChecks
    difficulties: Difficulties
    starting_missions: StartingMissions
    higher_difficulty_clears_lower: HigherDifficultyClearsLower
    remove_underground_missions: RemoveUndergroundMissions
    remove_air_raider_lockon_weapons: RemoveAirRaiderLockOnWeapons
    remove_fencer_guidance_weapons: RemoveFencerGuidanceWeapons
    weapon_levels_in_logic: LogicWeaponLevel
    armor_amount_in_logic: LogicArmorAmount


# If we want to group our options by similar type, we can do so as well. This looks nice on the website.
option_groups = [
    OptionGroup(
        "Gameplay Options",
        [PlayerClasses, KillCountChecks],
    ),
    OptionGroup(
        "Mission Options",
        [Difficulties, StartingMissions, HigherDifficultyClearsLower, RemoveUndergroundMissions],
    ),
    OptionGroup(
        "Weapon & Armor Settings",
        [QuickStart, QuickStartAmount, RemoveAirRaiderLockOnWeapons, RemoveFencerGuidanceWeapons, LogicWeaponLevel, ArmorBoostValue, LogicArmorAmount]
    )
]
