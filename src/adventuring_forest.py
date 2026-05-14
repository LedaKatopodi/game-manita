"""
game-manita FOREST ADVENTURING
includes functions related to the forest adventuring gameplay mechanic
"""

# ### === modules === ###
import sys
import os
import json
import random
import time
import datetime
import requests


def load_forest_data():
    """Loads the JSON only if forest_data is still None."""

    forest_data = None 

    filename = os.path.join("aux", ".forest.data.json")
    
    if os.path.exists(filename):
        with open(filename, "r") as f:
            forest_data = json.load(f)
    # else:
    #     # This will help you see why the load is failing
    #     print(f"Warning: File not found at {os.path.abspath(filename)}")

    return forest_data


def assess_input(user_input, forest_data):
    user_input = user_input.lower()

    # set intent keywords
    mushroom_kw = [item["name"].lower() for item in forest_data["foraging_table"]["mushrooms"]] + ["mushroom", "fungus", "mushrooms", "fungi"]
    herbs_kw = [item["name"].lower() for item in forest_data["foraging_table"]["herbs"]] + ["herb", "herbs"]
    berries_kw = [item["name"].lower() for item in forest_data["foraging_table"]["berries"]] + ["berries", "berry"]
    flowers_kw = [item["name"].lower() for item in forest_data["foraging_table"]["flowers"]] + ["flowers", "flower"]
    intents = {
        "try_mushroom": mushroom_kw,
        "try_herbs": herbs_kw,
        "try_berries": berries_kw,
        "try_flowers": flowers_kw,
        "forage": ["forage", "foraging", "ingredient", "collect"],
        "rest": ["sit", "wait", "rest", "sleep", "camp"],
        "climb_tree": ["climb", "climb tree", "climb a tree", "vantage point"],
        "exit_forest": ["exit", "go back", "go away", "exit forest", "leave"],
        "move_forward": ["left", "go left", "up", "uphill", "mountain", "climb", 
            "right", "go right", "path to the right", "path to the left", "move onwards", 
            "move forward", ""]
    }

    for intent, keywords in intents.items():
        if any(word in user_input for word in keywords):
            return intent
    return "move_forward"


def forage_room_target_resource(forest_data, room_forage_category_chance, target_resource, game_dictionary):
    """Forage room for target resource and update foraging chances if not found"""

    from src.foraging import roll_for_item_within_category, forage_specific_resource
    from src.gameplay_manager import type_print, load_gamemanita_data

    gamemanita_data = load_gamemanita_data()
    
    matching_resource = forage_specific_resource(room_forage_category_chance, target_resource)
    if matching_resource:
        # --- Step 2: Roll for Item within that Category --- #
        roll_for_item_within_category(forest_data, target_resource, game_dictionary)
    else:
        tgr = target_resource.capitalize()
        type_print(f"\n{tgr} don't seem to be available around here. Perhaps deeper into the forest?\n")
        room_forage_category_chance = [item for item in room_forage_category_chance if item["type"] != target_resource]

    return room_forage_category_chance


def prompt_next_choice(forest_data):
    """Prompt user to decide what to do next"""

    from src.gameplay_manager import type_print

    type_print("What are you feeling up to?\n")
    time.sleep(1)
    choice = input("> ").lower()
    map_choice = assess_input(choice, forest_data)
    return map_choice


def assess_room_choices(k, map_choice, forest_data, player_name, save_file, game_dictionary):
    """Assess small room choices the user might make"""
     
    from src.foraging import go_foraging
    from src.gameplay_manager import type_print, select_menu_option, menu_options, save_game

    room_forage_category_chance = forest_data["foraging_categories"]

    while map_choice != "move_forward":
        if map_choice == "forage":
            go_foraging(player_name, save_file, game_dictionary, room_forage_category_chance, "forest")
            save_game(game_dictionary, save_file)
            map_choice = prompt_next_choice(forest_data)
        elif map_choice == "try_mushroom":
            room_forage_category_chance = forage_room_target_resource(
                forest_data, room_forage_category_chance, "mushrooms", game_dictionary)
            save_game(game_dictionary, save_file)
            map_choice = prompt_next_choice(forest_data)
        elif map_choice == "try_herbs":
            room_forage_category_chance = forage_room_target_resource(
            forest_data, room_forage_category_chance, "herbs", game_dictionary)
            save_game(game_dictionary, save_file)
            map_choice = prompt_next_choice(forest_data)
        elif map_choice == "try_berries":
            room_forage_category_chance = forage_room_target_resource(
                forest_data, room_forage_category_chance, "berries", game_dictionary)
            save_game(game_dictionary, save_file)
            map_choice = prompt_next_choice(forest_data)
        elif map_choice == "try_flowers":
            room_forage_category_chance = forage_room_target_resource(
                forest_data, room_forage_category_chance, "flowers", game_dictionary)
            save_game(game_dictionary, save_file)
            map_choice = prompt_next_choice(forest_data)
        elif map_choice == "rest":
            room_narration = [item["narration"] for item in forest_data["small_actions_narration"] if item["type"] == "rest"]
            type_print(room_narration)
            map_choice = prompt_next_choice(forest_data)
        elif map_choice == "climb_tree":
            room_narration = [item["narration"] for item in forest_data["small_actions_narration"] if item["type"] == "climb"]
            type_print(room_narration)
            k += 2
            map_choice = prompt_next_choice(forest_data)
        elif map_choice == "exit_forest":
            room_narration = [item["narration"] for item in forest_data["small_actions_narration"] if item["type"] == "exit_forest"]
            type_print(room_narration)
            menu_options()
            time.sleep(1)
            do_next = int(input("> "))
            select_menu_option(do_next, player_name, save_file, game_dictionary)
            break
    else:
        room_narration = [item["narration"] for item in forest_data["small_actions_narration"] if item["type"] == "next_room"]
        type_print(room_narration)
        k += 1

    return k


def middle_room_event_trigger(k):
    """Assess the probability of triggerring the middle room"""
    chance_map = {
        2: 25,
        3: 55,
        4: 85,
        5: 100
    }
    if k >= 5:
        threshold = 100
    else:
        threshold = chance_map.get(k, 0)
    
    # Generate a random number between 1 and 100
    roll = random.randint(1, 100)
    return roll <= threshold


def final_room_event_trigger(k):
    """Assess the probability of triggerring the final room"""
    chance_map = {
        1: 8,
        2: 15,
        3: 35,
        4: 60,
        5: 85,
        6: 100
    }
    if k >= 5:
        threshold = 100
    else:
        threshold = chance_map.get(k, 0)
    
    # Generate a random number between 1 and 100
    roll = random.randint(1, 100)
    return roll <= threshold


def go_forest_adventuring(player_name, save_file, game_dictionary):
    """Action: go forest adventuring"""

    from src.gameplay_manager import type_print
    
    forest_data = load_forest_data()

    # ENTRANCE ROOM
    k=1 # room number
    # --- Step 1: Roll for Room --- #
    room_roll = random.randint(1, 20)

    for cat in forest_data["entrance_rooms"]:
        if cat["chance"][0] <= room_roll <= cat["chance"][1]:
            room_naration = cat["narration"]
            break

    type_print(room_naration)
    print("\n")
    time.sleep(1)
    choice = input("> ").lower()

    # --- Step 2: Assess user's input --- #
    map_choice = assess_input(choice, forest_data)
    k = assess_room_choices(k, map_choice, forest_data, player_name, save_file, game_dictionary)
    go_to_middle_room = middle_room_event_trigger(k)

    # --- Step 3: Asseess if middle room is triggered, or go to intermediate room --- #
    while not go_to_middle_room:
        # in-between room
        # --- Step 1: Roll for Room --- #
        room_roll = random.randint(1, 20)

        for cat in forest_data["in_between_rooms"]:
            if cat["chance"][0] <= room_roll <= cat["chance"][1]:
                room_naration = cat["narration"]
                break

        type_print(room_naration)
        print("\n")
        time.sleep(1)
        choice = input("> ").lower()

        # --- Step 2: Assess user's input --- #
        map_choice = assess_input(choice, forest_data)
        k = assess_room_choices(k, map_choice, forest_data, player_name, save_file, game_dictionary)
        go_to_middle_room = middle_room_event_trigger(k)

    else:
        # MIDDLE ROOM
        m=0 # room number after middle
        # --- Step 1: Roll for Room --- #
        room_roll = random.randint(1, 20)

        for cat in forest_data["middle_rooms"]:
            if cat["chance"][0] <= room_roll <= cat["chance"][1]:
                room_naration = cat["narration"]
                break

        type_print(room_naration)
        print("\n")
        time.sleep(1)
        choice = input("> ").lower()

        # --- Step 2: Assess user's input --- #
        map_choice = assess_input(choice, forest_data)
        m = assess_room_choices(m, map_choice, forest_data, player_name, save_file, game_dictionary)
        go_to_final_room = final_room_event_trigger(m)

        if go_to_final_room:
            menu_options()
            time.sleep(1)
            do_next = int(input("> "))
            select_menu_option(do_next, player_name, save_file, game_dictionary)

