"""
game-manita GAMEPLAY MANAGER
includes functions that handle saving, loading, and altering save files
"""

### === modules === ###
import sys
import os
import json
import random
import time
import datetime
import requests


def new_game(player_name):
    """Creates a new game data dictionary"""

    game_dictionary = {
        "player_information": {"Name": player_name, "Level": 1, "XP": 0, "Gold": 0},
        "inventory": {},
        "recipe_book": [],
    }

    return game_dictionary


def load_gamemanita_data():
    """Loads the JSON only if gamemanita_data is still None."""

    filename = os.path.join("aux",".game-manita.data.json")

    if os.path.exists(filename):
        with open(filename, "r") as f:
            gamemanita_data = json.load(f)

    return gamemanita_data


def import_quest(quest_file, save_file, game_dictionary):
    """Checks if any new quests (AMaNITA runs have ben completed an updates the player's information"""

    runtime = 0
    with open(quest_file, "r") as f:
        for line in f:
            clean_line = line.strip()
            if clean_line:
                runtime += float(clean_line)

    new_xp = round(runtime / 9.84, 0)
    game_dictionary["player_information"]["XP"] += new_xp
    new_gold = round(runtime * 2.73 / 96, 0)
    game_dictionary["player_information"]["Gold"] += new_gold

    with open(save_file, "w") as f:
        json.dump(game_dictionary, f, indent=4)
    type_print("Game data saved successfully!")
    time.sleep(1)

    check_level_up(game_dictionary)
    os.remove(quest_file)


def menu_options():
    """Prints available actions"""

    type_print("Here are your available actions. Choose one to play, or press 0 to exit\n")
    time.sleep(1)
    print("0. Exit")
    print("1. Player information")
    print("2. Inventory")
    print("3. Foraging")
    print("4. Market")
    print("5. Cooking")
    print("6. Forest Adventuring")
    print("9. Save and continue")
    # print("3. Garden")
    print("\n")


def select_menu_option(do_next, player_name, save_file, game_dictionary):
    """Depending on player's menu option performs appropriate action"""
    
    if do_next == 0:
        exit_game(game_dictionary, save_file)
    elif do_next == 1:
        show_player_info(player_name, save_file, game_dictionary)
    elif do_next == 2:
        show_inventory(player_name, save_file, game_dictionary)
    elif do_next == 3:
        from src.foraging import go_foraging
        go_foraging(player_name, save_file, game_dictionary)
    elif do_next == 4:
        from src.market import market
        market(player_name, save_file, game_dictionary)
    elif do_next == 5:
        from src.cooking import cooking
        cooking(player_name, save_file, game_dictionary)
    elif do_next == 6:
        from src.adventuring_forest import go_forest_adventuring
        go_forest_adventuring(player_name, save_file, game_dictionary)
    elif do_next == 9:
        type_print("Saving game data...")
        time.sleep(1)
        with open(save_file, "w") as f:
            json.dump(game_dictionary, f, indent=4)
        type_print("Game data saved successfully!")
        time.sleep(1)

        back_to_main_menu(player_name, save_file, game_dictionary)
    else:
        type_print("Incorrect option")
        type_print("Want to try again?")
        back_to_main_menu(player_name, save_file, game_dictionary)


def back_to_main_menu(player_name, save_file, game_dictionary):
    type_print("\nTaking you back to main menu")
    time.sleep(1)

    menu_options()
    time.sleep(1)

    do_next = int(input("> "))
    select_menu_option(do_next, player_name, save_file, game_dictionary)


def exit_game(game_dictionary, save_file):
    """Exiting game and saving game data to file"""

    type_print("Preparing to exit :(")
    type_print("Saving game data...")
    time.sleep(1)

    with open(save_file, "w") as f:
        json.dump(game_dictionary, f, indent=4)
    type_print("Game data saved successfully!")
    time.sleep(1)

    type_print("\n\nThank you for playing, and hope to see you soon!")
    time.sleep(0.5)
    print_banner()
    print("\n\n")
    time.sleep(1)

    sys.exit()


def save_game(game_dictionary, save_file):
    """Saving game data to file"""

    with open(save_file, "w") as f:
        json.dump(game_dictionary, f, indent=4)


def show_player_info(player_name, save_file, game_dictionary):
    """Showing player information"""

    player_info = game_dictionary["player_information"]

    print("\n" + "=" * 100)
    type_print(player_name + ": Player Info")
    print("=" * 100)
    for key, value in player_info.items():
        print(f"{key:<15}: {value}")
    print("=" * 100 + "\n")
    time.sleep(1)

    type_print("That was your player info")
    type_print("What's next?\n")
    back_to_main_menu(player_name, save_file, game_dictionary)


def show_inventory(player_name, save_file, game_dictionary):
    """Shows game inventory"""

    inventory = game_dictionary["inventory"]

    print("\n" + "=" * 100)
    type_print(player_name + "'s Inventory")
    print("=" * 100)
    for key, value in inventory.items():
        print(f"{key.capitalize():<30}: {value}")
    print("=" * 100)
    if game_dictionary["recipe_book"]:
        print("Recipe Book")
        print("=" * 100 + "\n")
    else:
        print("\n")
    time.sleep(1)

    type_print("That was your inventory")
    type_print("What's next?\n")

    recipe_book = game_dictionary.get("recipe_book", [])
    if recipe_book:
        print("0. Go back to main menu")
        print("1. Show recipe book\n")
        choice = int(input("> "))

        if choice == 0:
            back_to_main_menu(player_name, save_file, game_dictionary)
        elif choice == 1:
            show_recipe_book(player_name, save_file, game_dictionary)
        else:
            type_print("Unknown option >.<")
            back_to_main_menu(player_name, save_file, game_dictionary)
    else:
        back_to_main_menu(player_name, save_file, game_dictionary)


def check_level_up(game_dictionary):
    """
    Level up function based on accumulated XP

    Formula: Base (100) * (Level ^ 1.5)
    Level 1 -> 2: 100 XP
    Level 2 -> 3: 282 XP
    Level 3 -> 4: 519 XP
    """

    base_xp = 100
    exponent = 1.5

    current_lv = game_dictionary["player_information"]["Level"]
    current_xp = game_dictionary["player_information"]["XP"]

    # Calculate target for the NEXT level
    xp_needed = int(base_xp * (current_lv**exponent))

    if current_xp >= xp_needed:
        game_dictionary["player_information"]["Level"] += 1
        game_dictionary["player_information"][
            "XP"
        ] -= xp_needed  # Carry over remaining XP

        current_lv = game_dictionary["player_information"]["Level"]
        xp_next_lv = int(base_xp * (current_lv**exponent))
        type_print(f"\nLEVEL UP! You are now Level {current_lv}!")
        time.sleep(1)
        type_print(f"Next level requires: {xp_next_lv} XP")
        time.sleep(1)

        current_xp = -xp_needed
        if current_xp >= xp_next_lv:
            check_level_up(game_dictionary)

        return True

    return False


def print_banner():
    # ANSI RGB Colors
    ORANGE = "\033[38;2;221;123;6m"
    BLUE = "\033[38;2;54;97;123m"
    RESET = "\033[0m"

    # We use a list of lines to keep track of spacing easily
    lines = [
        f"                            {ORANGE} .- . ~~~ -.{RESET}       ",
        f"                            {ORANGE}. '{RESET}o  oOOOo {ORANGE}'.{RESET}      ",
        f"                            {ORANGE}:~~~-.{RESET}oOo   o{ORANGE}'.{RESET}   ",
        f"                             {ORANGE}.'~. ~-._{RESET} oOOo{ORANGE}.{RESET}  ",
        f"                  ______       {ORANGE}'.{RESET}; / {ORANGE}~.{RESET}   OO{ORANGE}:{RESET}  ",
        f"    /\\ |\\/| _.|\\ | |  | /\\      .'  ;-- {ORANGE}'.{RESET}o{ORANGE}.'{RESET}  ",
        f"   /--\\|  |(_|| \\|_|_ |/--\\    ,'  ; {ORANGE}'~.~.-'{RESET}   ",
        f"            v1.0.0             ;   ;           ",
        f"                              ;    ;         ",
        f"{BLUE}_\\//_________\\|/___________\\//_\\|//___\\|/____{RESET}",
    ]

    print("\n")
    for line in lines:
        print(line)


def type_print(text, delay=0.01):
    """
    Prints text character by character.
    delay: seconds between characters
    """
    for char in text:
        sys.stdout.write(char)
        sys.stdout.flush() # Forces the character to appear immediately
        time.sleep(delay)
    print()


