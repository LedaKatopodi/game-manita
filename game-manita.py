"""
This is a simple python-based game that was developped to accompany the AMaNITA pipeline
Dev: Leda
Date: 2026/04/06
"""

### === modules === ###
import sys
import os
import json
import random
import time
import datetime
import requests


### ==== import game-manita libraries ==== ###
from src.gameplay_manager import new_game, load_gamemanita_data, import_quest, menu_options, back_to_main_menu 
from src.gameplay_manager import exit_game, show_player_info, show_inventory, check_level_up, select_menu_option
from src.gameplay_manager import print_banner, type_print
from src.foraging import roll_for_foraging_category, roll_for_item_within_category, handle_foraging_result, forage_specific_resource
from src.foraging import go_foraging
from src.market import market, market_sell, get_active_merchants, merchant_interaction, market_buy
from src.cooking import show_recipe_book, print_recipe, cooking, print_real_recipe, print_cauldron
from src.adventuring_forest import load_forest_data, assess_input, forage_room_target_resource, prompt_next_choice
from src.adventuring_forest import assess_room_choices, middle_room_event_trigger, final_room_event_trigger
from src.adventuring_forest import go_forest_adventuring


def main():

    type_print("Welcome to the AMaNITA game!\n")
    print_banner()
    time.sleep(1)

    type_print("\n\nWhat's your name?\n")
    player_name = input("> ")
    player_name_lwr = player_name.lower()
    time.sleep(1)

    type_print("Hi " + player_name + "!\n")
    time.sleep(1)

    current_directory = os.getcwd()
    save_file = current_directory + "/." + player_name_lwr + ".json"

    if os.path.exists(save_file):
        type_print(
            "We already have your history available, would you like to continue with the existing save file? [yes/no]\n"
        )
        use_save_file = input("> ")
        time.sleep(1)
        if use_save_file == "yes" or use_save_file == "y":
            type_print("Alrighty! Loading up your history ^.^")
            time.sleep(1)
            option_load_file = True
        elif use_save_file == "no" or use_save_file == "n":
            type_print("Overwriting existing file :O")
            time.sleep(1)
            os.remove(save_file)
            option_load_file = False
        else:
            type_print("Unknown option, shutting down >.<")
            time.sleep(1)
            sys.exit()
    else:
        type_print("Welcome new player! You look like a fungi to be around!")
        time.sleep(1)
        type_print("We will be creating a new save file for you :D")
        time.sleep(1)
        option_load_file = False

    if option_load_file:
        with open(save_file, "r") as f:
            game_dictionary = json.load(f)
    else:
        game_dictionary = new_game(player_name)

    print("\n")

    current_directory = os.getcwd()
    quest_file = current_directory + "/." + player_name_lwr + ".quest.txt"
    if os.path.exists(quest_file):
        type_print("We detected you went on a quest!")
        type_print("Awarding you your XP and Gold!\n")

        import_quest(quest_file, save_file, game_dictionary)
        time.sleep(1)

    type_print("What are you feeling up to?\n")
    menu_options()
    time.sleep(1)

    do_next = int(input("> "))
    select_menu_option(do_next, player_name, save_file, game_dictionary)


if __name__ == "__main__":
    main()
