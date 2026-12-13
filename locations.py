from __future__ import annotations
from typing import TYPE_CHECKING
from BaseClasses import Location

from .mission_table import UNDERGROUND_MISSIONS, MISSION_TABLE

if TYPE_CHECKING:
    from .world import EDF5World

# This is the master lookup table for the missions    
LOCATION_NAME_TO_ID = {}

# Enemy names and thresholds for Kill Count checks
enemy_kill_thresholds = {
    "Ant": [100, 500, 1500],
    "Spider": [100, 500, 1500],
    "Bee": [100, 500, 1500],
    "Roller": [100, 500, 1500],
    "Mother Monster": [3, 15, 50],
    "King": [3, 15, 50],
    "Queen": [3, 15, 50],
    "Aranea": [5, 20, 75],
    "Hive": [1, 2, 3],
    "Tadpole": [50, 150, 500],
    "Giant Tadpole": [3, 15, 50],
    "Colonist": [10, 100, 300],
    "Cosmonaut": [10, 100, 300],
    "Drone": [50, 250, 500],
    "Red Drone": [3, 15, 50],
    "Type 2 Drone": [25, 75, 300],
    "Imperial Drone": [3, 15, 50],
    "Shield Bearer": [5, 20, 100],
    "Deroy": [5, 20, 100],
    "Outpost Base": [1, 2, 3],
    "Teleportation Device": [3, 15, 50],
    "Teleportation Ship": [5, 25, 100],
    "Teleportation Anchor": [10, 100, 300],
    "Erginus": [1, 10, 25],
    "Archelus": [1, 10, 25],
    "Mothership": [1, 2, 3],
    "Silver Man": [1, 2, 3],
}

# The next unused AP location ID. Counter is incremented each time a new location is assigned an ID
idCounter = 1

# Define all classes, and difficulties.
classes = ["Ranger", "Wing Diver", "Air Raider", "Fencer"]
difficulties = ["Easy", "Normal", "Hard", "Hardest", "Inferno"]

# Generate the ids for all missions and difficulties. These won't all necessarily exist in the seed.
for mission in range(1, 111):
    # Location for clearing the mission on any difficulty and any class
    LOCATION_NAME_TO_ID[f"Mission {mission} - Cleared"] = idCounter
    idCounter += 1
    for playerClass in classes:
        
        # Location for clearing the mission on a specific difficulty and specific class
        for difficulty in difficulties:            
            name = (f"Mission {mission} - {difficulty} ({playerClass})") 
            LOCATION_NAME_TO_ID[name] = idCounter
            idCounter += 1
            
# Generate the ids for all enemy kill counts. These also won't necessarily exist
for enemy, thresholds, in enemy_kill_thresholds.items():
    for threshold in thresholds:
        name = (f"Kill Count - {enemy} ({threshold:,})")
        LOCATION_NAME_TO_ID[name] = idCounter
        idCounter += 1

class EDF5Location(Location):
    game = "Earth Defense Force 5"
    
def get_location_names_with_ids(location_names: list[str]) -> dict[str, int | None]:
    return {location_name: LOCATION_NAME_TO_ID[location_name] for location_name in location_names}

def create_all_locations(world: EDF5World) -> None:
    create_regular_locations(world)

def create_regular_locations(world: EDF5World) -> None:
    edf5 = world.get_region("EDF5")
    
    # Get classes the player selected to play as
    selected_classes = world.options.player_classes.value
    
    # Get the difficulties the player selected to play on (0 = Hard, 1 = Hardest, 2 = Inferno)
    selected_difficulties = world.options.difficulties.value
    if selected_difficulties == 0:
        allowed_difficulties = ["Easy", "Normal", "Hard"]
    elif selected_difficulties == 1:
        allowed_difficulties = ["Easy", "Normal", "Hard", "Hardest"]
    elif selected_difficulties == 2:
        allowed_difficulties = ["Easy", "Normal", "Hard", "Hardest", "Inferno"]
    else:
        raise ValueError(f"Unknown difficulty option: {selected_difficulties!r}")    
    
    # Create the location list. It will start empty, and have locations added to it
    enabled_locations = {}
    
    # Work out which enemies will appear in this seed, mostly for underground missions (but also as a failsafe for future iterations I suppose)
    available_enemies = set()
    for mission_number, mission_data in MISSION_TABLE.items():
        if world.options.remove_underground_missions and mission_number in UNDERGROUND_MISSIONS:
            continue
        for enemy_list in mission_data["enemies"].values():
            available_enemies.update(enemy_list)
    
    # Check all locations
    for location_name, location_id in LOCATION_NAME_TO_ID.items():
        
        # -------------------- #
        # UNDERGROUND MISSIONS #
        # -------------------- #
        if world.options.remove_underground_missions and location_name.startswith("Mission "):
            mission_number = int(location_name.split(" - ")[0].split(" ")[1])
            if mission_number in UNDERGROUND_MISSIONS:
                continue

        # If cleared is in the name, add it to the location list. "Mission X - Cleared" must always be in the location list (for now)
        if "Cleared" in location_name:
            enabled_locations[location_name] = location_id
            continue
        
        # Each class the player has selected to play as has their locations added to the location list.
        for playerClass in classes:
            if (playerClass in selected_classes and f"({playerClass})" in location_name):
                for difficulty in allowed_difficulties:
                    if (f" - {difficulty} (" in location_name):
                        enabled_locations[location_name] = location_id
                        break
                    
        # ----------------- #
        # ENEMY KILL COUNTS #
        # ----------------- #
        
        if world.options.kill_count_checks:
            if "Kill Count" in location_name:
                enemy = location_name.removeprefix("Kill Count - ").rsplit(" (", 1)[0]
                if enemy in available_enemies:
                    enabled_locations[location_name] = location_id
                continue
    
    # Finally, add the locations to Archipelago            
    edf5.add_locations(enabled_locations, EDF5Location)    
    
def create_events(world: EDF5World) -> None:
    edf5 = world.get_region("EDF5")    
    