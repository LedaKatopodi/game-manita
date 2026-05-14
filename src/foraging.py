"""
game-manita FORAGING
includes functions related to the foraging gameplay mechanic
"""

### === modules === ###
import sys
import os
import json
import random
import time
import datetime
import requests


def roll_for_foraging_category(data_table):
    """Roll for foraging category"""

    from src.gameplay_manager import type_print

    if len(data_table) == 0:
        type_print(
            f"\nNo resources left in this area. Perhaps come back later or explore elsewhere?\n"
        )
        return None
    else:
        category_roll = random.randint(1, 100)
        selected_category = None

        for cat in data_table["foraging_categories"]:
            if cat["chance"][0] <= category_roll <= cat["chance"][1]:
                selected_category = cat["type"]
                return selected_category
                break

        if not selected_category:
            return None


def roll_for_item_within_category(data_table, selected_category, game_dictionary):
    """Roll for item within pre-rolled category"""

    item_roll = random.randint(1, 100)
    items_list = data_table["foraging_table"][selected_category]

    for foraged_item in items_list:
        if foraged_item["chance"][0] <= item_roll <= foraged_item["chance"][1]:
            foraged_item_name = foraged_item["name"]
            foraged_item_rarity = foraged_item["rarity"]

            rarity_table = data_table.get("rarity_time_xp", [])
            for rarity in rarity_table:
                if rarity["type"] == foraged_item_rarity:
                    foraged_item_time = rarity["time"]
                    foraged_item_xp = rarity["xp"]
                    break

            ## show timer based on rarity
            for i in range(foraged_item_time, 0, -1):
                # print(f"Waiting... {i}s", end="\r")  # \r overwrites the current line
                print(f"\rWaiting {i}s ", end="", flush=True)
                time.sleep(1)

            ## announce foraging result
            handle_foraging_result(selected_category, foraged_item_name, foraged_item_xp, game_dictionary)

            break
        

def handle_foraging_result(selected_category, foraged_item_name, foraged_item_xp, game_dictionary):
    """Announce foraging result and assign XP and Gold"""

    from src.gameplay_manager import check_level_up, type_print
    
    ## announce foraging result
    if selected_category != "berries":
        sel_cat = "a " + selected_category[:-1].capitalize()
        a=0
    else:
        sel_cat = "Berries"
        a=2
    type_print(
        f"\n\nSuccess! You found {sel_cat}: {foraged_item_name}! (+{foraged_item_xp} XP)\n"
    )
    ## update XP
    game_dictionary["player_information"]["XP"] += foraged_item_xp
    check_level_up(game_dictionary)
    ## update inventory
    if foraged_item_name in game_dictionary["inventory"]:
        game_dictionary["inventory"][foraged_item_name] += 1 + a
    else:
        game_dictionary["inventory"][foraged_item_name] = 1 + a
    type_print(f"Inventory updated!")
    time.sleep(1)


def forage_specific_resource(room_forage_category_chance, target_resource):
    """Foraging for specific foraging resources, e.g. mushrooms specifically"""

    category_roll = random.randint(1, 100)
    for cat in room_forage_category_chance:
        if cat["chance"][0] <= category_roll <= cat["chance"][1]:
            selected_category = cat["type"]
            return selected_category == target_resource


def go_foraging(player_name, save_file, game_dictionary, room_forage_category_chance, location = "basic"):
    """Action: go foraging"""

    from src.gameplay_manager import type_print, load_gamemanita_data, save_game
    from src.adventuring_forest import load_forest_data

    gamemanita_data = load_gamemanita_data()

    if location == "basic":
        # --- Step 1: Roll for Category --- #
        selected_category = roll_for_foraging_category(gamemanita_data["foraging_categories"])

        # --- Step 2: Roll for Item within that Category --- #
        foraged_item = roll_for_item_within_category(gamemanita_data, selected_category, game_dictionary)

        # Keep foraging?
        type_print("Keep foraging? [yes/no]\n")
        choice = input("> ").lower()
        if choice == "yes" or choice == "y":
            go_foraging(player_name, save_file, game_dictionary)
            save_game(game_dictionary, save_file)
        else:
            save_game(game_dictionary, save_file)
            print("\n")
            type_print("What's next?\n")
            back_to_main_menu(player_name, save_file, game_dictionary)

    elif location == "forest":
        forest_data = load_forest_data()

        # --- Step 1: Roll for Category --- #
        selected_category = roll_for_foraging_category(room_forage_category_chance)

        # --- Step 2: Roll for Item within that Category --- #
        if selected_category is not None:
            roll_for_item_within_category(forest_data, selected_category, game_dictionary)
            save_game(game_dictionary, save_file)


