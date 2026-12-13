from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Item, ItemClassification
import math

from .item_tables.items_general import GENERAL_ITEMS
from .item_tables.items_ranger import RANGER_ITEMS
from .item_tables.items_wingdiver import WINGDIVER_ITEMS
from .item_tables.items_fencer import FENCER_ITEMS
from .item_tables.items_airraider import AIRRAIDER_ITEMS
from .mission_table import UNDERGROUND_MISSIONS

if TYPE_CHECKING:
    from .world import EDF5World
    
ITEM_DATA = {     
    **GENERAL_ITEMS,
    **RANGER_ITEMS,
    **WINGDIVER_ITEMS,
    **FENCER_ITEMS,
    **AIRRAIDER_ITEMS,
}

QUICK_START_EXCLUDED_TYPES = {
    "Ranger":     ["Special", "Support Equipment", "Bike", "Tank", "Helicopter"],
    "Wing Diver": ["Special", "Plasma Core"],
    "Fencer":     ["Shield", "Enhanced Booster", "Enhanced Shield", "Enhanced Cannon", "Enhanced Exoskeleton"],
    "Air Raider": ["Stationary Weapon", "Support Equipment", "Special", "Tank", "Powered Exoskeleton", "Special Weapon", "Helicopter", "Ground Vehicle"],
}
QUICK_START_MAX_LEVEL = 10

# Find each items name, and their ID.
ITEM_NAME_TO_ID = {    
    name: data.id
    for name, data in ITEM_DATA.items()
}

# Find each items name, and their classification.
DEFAULT_ITEM_CLASSIFICATIONS = {    
    name: data.classification
    for name, data in ITEM_DATA.items()
}

class EDF5Item(Item):
    game = "Earth Defense Force 5"

def get_random_filler_item_name(world: EDF5World) -> str:
    return "Armor Boost"

def create_item_with_correct_classification(world: EDF5World, name: str) -> EDF5Item:
    item = ITEM_DATA[name]    
    classification = item.classification
    
    weapon_anchors = getattr(world, "weapon_anchors", {})
    utility_anchors = getattr(world, "utility_anchors", {})
    
    if any(name in anchors for anchors in weapon_anchors.values()):
        classification = ItemClassification.progression
        
    if any(name in anchors for anchors in utility_anchors.values()):
        classification = ItemClassification.progression
    
    return EDF5Item(name, classification, item.id, world.player)    

def create_all_items(world: EDF5World) -> None:
    # Create itempool      
    itempool:list[Item] = []
    
    selected_classes = world.options.player_classes.value 
    selected_difficulties = world.options.difficulties.value + 1 # Add 1 to bring it inline with the difficulty values on the item tables
    
    # ----------------- #
    # STARTING MISSIONS #
    # ----------------- #
      
    # This is also 109 because we don't want 110 to randomly appear in the itempool (for now)
    total_missions_no = 109 # Change this if for whatever reason the total missions changes (e.g. adding dlc missions)
    
    # Import in the missions the player has selected to start with, from the options file
    starter_missions_no = world.options.starting_missions.value
    # If the player has selected to not play underground missions, we need to increase this value if they are starting with more than 1 mission (because we will remove mission 2, so they need another mission to compensate)
    if world.options.remove_underground_missions and starter_missions_no >= 2:
        starter_missions_no += 1
    
    for mission in range (1, starter_missions_no + 1):
        if world.options.remove_underground_missions and mission in UNDERGROUND_MISSIONS: # Literally just to remove mission 2, we keep mission 1 because that's free real estate
            continue
        world.multiworld.push_precollected(world.create_item(f"Mission {mission}"))
        
    for x in range (starter_missions_no + 1, total_missions_no + 1):
        itempool.append(world.create_item(f"Mission {x}"))
        
    # --------------------------- #
    # REMOVE UNDERGROUND MISSIONS #
    # --------------------------- #
    
    if world.options.remove_underground_missions:
        missions_to_remove = {f"Mission {mission}" for mission in UNDERGROUND_MISSIONS}
        itempool[:] = [item for item in itempool if item.name not in missions_to_remove]
        
    # ---------------- #
    # BIG ARMOR BOOSTS #
    # ---------------- #
    
    # Create 20 Big Armor Boosts, which should be enough to clear all missions on inferno
    # These should only be created if hardest and inferno are in the logic
    if selected_difficulties >= 2:
        for x in range(20):
            itempool.append(world.create_item("Big Armor Boost"))
    
    # ----------- #
    # CLASS ITEMS #
    # ----------- #
    
    # Then check for the classes the player has selected to play as, starting with Ranger        
    if "Ranger" in selected_classes:
        for item_name, item_data in ITEM_DATA.items():
            if item_data.player_class == "Ranger": 
                if item_data.dlc_type not in ["bonus"]: # Check if the items under Ranger have "bonus" as dlc_type. Bonus refers to DLC weapons (not mission pack DLC)
                    if item_data.unobtainable != 1: # Check if the item is unobtainable. Unobtainable items are usually items you can't get normally (such as 'Empty', for the bike slot)
                        if item_data.difficulty <= selected_difficulties: # Check if the item should be obtainable on the selected difficulties. E.g. difficulty 2 items are obtainable on Easy, Normal, Hard, and Hardest (Not Inferno)
                            itempool.append(world.create_item(item_name))
    
    if "Wing Diver" in selected_classes:
        for item_name, item_data in ITEM_DATA.items():
            if item_data.player_class == "Wing Diver":
                if item_data.dlc_type not in ["bonus"]:
                    if item_data.unobtainable != 1:
                        if item_data.difficulty <= selected_difficulties:
                            itempool.append(world.create_item(item_name))
                        
    if "Fencer" in selected_classes:
        for item_name, item_data in ITEM_DATA.items():
            if item_data.player_class == "Fencer":                
                if item_data.dlc_type not in ["bonus"]:                    
                    if item_data.unobtainable != 1: # Unobtainable for Fencer includes items he starts with, but don't actually have a star rating to them (his cells/boosters), so receiving them as an item would be pointless
                        if world.options.remove_fencer_guidance_weapons and item_data.other_type in ["lock-on"]: # This removes Fencer's guidance required weapons from the item pool
                            continue
                        if item_data.difficulty <= selected_difficulties:
                            itempool.append(world.create_item(item_name))
                            
    if "Air Raider" in selected_classes:
        for item_name, item_data in ITEM_DATA.items():
            if item_data.player_class == "Air Raider":
                if item_data.dlc_type not in ["bonus"]:
                    if item_data.unobtainable != 1:
                        if world.options.remove_air_raider_lockon_weapons and item_data.other_type in ["Targeting Tool"]: # This removes the Air Raiders targeting tools from the item pool
                            continue
                        if item_data.difficulty <= selected_difficulties:
                            itempool.append(world.create_item(item_name))      
                            
    # ------------------- #                                
    # QUICK START WEAPONS #
    # ------------------- #
    
    if world.options.quick_start:
        amount = world.options.quick_start_amount.value
        
        # Each class gets X free weapons, between levels 0 and 10
        for player_class in sorted(selected_classes):
            excluded_types = QUICK_START_EXCLUDED_TYPES[player_class]
            
            candidates = []
            for item in itempool:
                data = ITEM_DATA.get(item.name)
                if data is None or data.player_class != player_class:
                    continue
                if data.weapon_type in excluded_types:
                    continue
                if data.level is None or data.level > QUICK_START_MAX_LEVEL:
                    continue
                candidates.append(item)         
                        
            chosen = world.random.sample(candidates, min(amount, len(candidates)))
            for item in chosen:
                itempool.remove(item)
                world.multiworld.push_precollected(item)
        
        # Wing Diver also gets a free core (still between 0 and 10)
        if "Wing Diver" in selected_classes:
            cores = []
            for item in itempool:
                data = ITEM_DATA.get(item.name)
                if data is None or data.player_class != "Wing Diver" or data.weapon_type != "Plasma Core":
                    continue
                if data.level is None or data.level > QUICK_START_MAX_LEVEL:
                    continue
                cores.append(item)
            core = world.random.choice(cores)
            itempool.remove(core)
            world.multiworld.push_precollected(core)

    # ------------- #
    # VICTORY ITEMS #
    # ------------- #

    # Set "Mission 110" and "Victory" to be given upon clearing Mission 109 and Mission 110
    # This will become conditional at some point, based on what victory condition the player picks
    world.get_location("Mission 109 - Cleared").place_locked_item(world.create_item("Mission 110"))
    world.get_location("Mission 110 - Cleared").place_locked_item(world.create_item("Victory"))
    # Then stop progression items from being placed in Mission 109 & 110 (This seems to stop very short games where Mission 109 is placed in sphere 1 or 2)
    for player_class in selected_classes:
        world.get_location(f"Mission 109 - Easy ({player_class})").item_rule = lambda item: not item.advancement
        world.get_location(f"Mission 110 - Easy ({player_class})").item_rule = lambda item: not item.advancement
        world.get_location(f"Mission 109 - Normal ({player_class})").item_rule = lambda item: not item.advancement
        world.get_location(f"Mission 110 - Normal ({player_class})").item_rule = lambda item: not item.advancement
        world.get_location(f"Mission 109 - Hard ({player_class})").item_rule = lambda item: not item.advancement
        world.get_location(f"Mission 110 - Hard ({player_class})").item_rule = lambda item: not item.advancement
        if world.options.difficulties.value >= 1:
            world.get_location(f"Mission 109 - Hardest ({player_class})").item_rule = lambda item: not item.advancement
            world.get_location(f"Mission 110 - Hardest ({player_class})").item_rule = lambda item: not item.advancement
        if world.options.difficulties.value >= 2:
            world.get_location(f"Mission 109 - Inferno ({player_class})").item_rule = lambda item: not item.advancement
            world.get_location(f"Mission 110 - Inferno ({player_class})").item_rule = lambda item: not item.advancement

    # The length of our itempool is easy to determine, since we have it as a list.
    number_of_items = len(itempool)
    
    number_of_unfilled_locations = len(world.multiworld.get_unfilled_locations(world.player))

    # Now, we just subtract the number of items from the number of locations to get the number of empty item slots.
    needed_number_of_filler_items = number_of_unfilled_locations - number_of_items

    # Finally, we create that many filler items and add them to the itempool.
    itempool += [world.create_filler() for _ in range(needed_number_of_filler_items)]
    world.multiworld.itempool += itempool