"""
game-manita COOKING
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


def show_recipe_book(player_name, save_file, game_dictionary):
    """Shows recipe book"""

    from src.gameplay_manager import type_print

    recipe_book = game_dictionary.get("recipe_book", [])

    print("\n" + "=" * 100)
    type_print(player_name + "'s Recipe Book (Known Recipes)")
    print("=" * 100)
    for i, recipe_name in enumerate(game_dictionary["recipe_book"], 1):
        print(f"{i:<4} {recipe_name}")
    print("=" * 100 + "\n")
    time.sleep(1)

    flip_recipe_book = True
    while flip_recipe_book:
        type_print("Do you want to look up a specific recipe [yes/no]\n")
        choice = input("> ").lower()
        if choice == "yes" or choice == "y":
            type_print("Type the recipe you would like to access")
            choice_recipe = input("> ").capitalize().strip()
            print_recipe(choice_recipe)
        elif choice == "no" or choice == "n":
            flip_recipe_book = False
            back_to_main_menu(player_name, save_file, game_dictionary)
        else:
            type_print("Invalid option >.<")


def print_recipe(recipe_name):
    """Print recipe with ASCII art"""

    gamemanita_data = load_gamemanita_data()

    recipe_list = gamemanita_data["foraging_table"].get("recipes", [])
    recipe_info = next(
        (
            r
            for r in recipe_list
            if r["name"].capitalize().strip() == recipe_name.capitalize().strip()
        ),
        None,
    )
    ingredients = recipe_info.get("ingredients", [])

    CREAM = "\033[38;2;255;253;208m"
    RESET = "\033[0m"

    print(
        f"{CREAM}    ____________________________________   ____________________________________{RESET}"
    )
    print(
        f"{CREAM}.-/|                                    \ /                                    |\-.{RESET}"
    )
    print(
        f"{CREAM}||||                                     |                                     ||||{RESET}"
    )
    print(
        f"{CREAM}||||  {recipe_name.upper():^33}  |                                     ||||{RESET}"
    )  # Title centered
    print(
        f"{CREAM}||||                                     |                                     ||||{RESET}"
    )
    print(
        f"{CREAM}||||                                     |                                     ||||{RESET}"
    )
    for ingr in ingredients:
        # Left page: 1 [Ingredient] padded to 34 chars
        # The space between |||| and | is exactly 37 characters total
        print(
            f"{CREAM}|||| 1 {ingr:<33} |                                     ||||{RESET}"
        )
    for _ in range(max(0, 7 - len(ingredients))):
        print(
            f"{CREAM}||||                                     |                                     ||||{RESET}"
        )
    print(
        f"{CREAM}||||____________________________________ | ____________________________________||||{RESET}"
    )
    print(
        f"{CREAM}||/=====================================\|/=====================================\||{RESET}"
    )
    print(
        f"{CREAM}`--------------------------------------~___~-------------------------------------''{RESET}"
    )


def cooking(player_name, save_file, game_dictionary):
    """Action: cooking"""

    from src.gameplay_manager import type_print

    gamemanita_data = load_gamemanita_data()

    recipe_book = game_dictionary.get("recipe_book", [])
    inventory = game_dictionary.get("inventory", {})
    rarity_table = gamemanita_data.get("rarity_time_xp", [])
    all_recipes = gamemanita_data["foraging_table"]["recipes"]

    if not recipe_book:
        type_print("Your recipe book is empty. Visit a merchant at the market!\n")
        back_to_main_menu(player_name, save_file, game_dictionary)

    # Get the master list of recipe details from gamedata
    master_recipe_list = gamemanita_data["foraging_table"].get("recipes", [])

    can_cook_anything = False

    for recipe_name in recipe_book:
        # Find the details (ingredients) for this recipe
        details = next(
            (r for r in master_recipe_list if r["name"] == recipe_name), None
        )

        if details:
            ingredients = details.get("ingredients", [])

            # Logic: Do we have at least 1 of everything?
            # Change '>' to '>=' if your recipes require specific amounts!
            has_all = all(inventory.get(ing, 0) > 0 for ing in ingredients)

            status = "[READY]" if has_all else "[MISSING INGREDIENTS]"
            print(f"- {recipe_name:<20} {status}")

            if has_all:
                can_cook_anything = True

    if can_cook_anything:

        print("\n\n")
        type_print(
            "What would you like to cook? Type the name of the recipe, or 0 to go back to main menu"
        )
        choice_recipe = input("> ").capitalize().strip()

        if choice_recipe == 0:
            back_to_main_menu(player_name, save_file, game_dictionary)
        else:
            details = next(
                (
                    r
                    for r in master_recipe_list
                    if r["name"].capitalize().strip()
                    == choice_recipe.capitalize().strip()
                ),
                None,
            )
            ingredients = details.get("ingredients", [])
            has_all = all(inventory.get(ing, 0) > 0 for ing in ingredients)

            print_recipe(choice_recipe)

            if has_all:
                type_print(f"\n\nCooking {choice_recipe}!")
                for ing in ingredients:
                    inventory[ing] = inventory.get(ing, 0) - 1
                    if inventory[ing] <= 0:
                        del inventory[ing]
                for recipe in all_recipes:
                    if (
                        recipe["name"].capitalize().strip()
                        == choice_recipe.capitalize().strip()
                    ):
                        recipe_rarity = recipe["rarity"]
                for rarity in rarity_table:
                    if rarity["type"] == recipe_rarity:
                        recipe_time = 3 * rarity["time"]
                        recipe_xp = 3 * rarity["time"]

                ## show timer based on rarity
                print_cauldron()
                print("\n")
                for i in range(recipe_time, 0, -1):
                    print(
                        f"Waiting... {i}s", end="\r"
                    )  # \r overwrites the current line
                    time.sleep(1)

                ## announce cooking result
                type_print(f"\n\nSuccess! You cooked a {choice_recipe}! (+{recipe_xp} XP)\n")
                type_print(
                    f"\nGive me an address (directory) so you can receive your PRIZE (a REAL recipe)!\n"
                )
                save_prize_dir = input("> ").strip()
                print_real_recipe(choice_recipe, save_prize_dir)
                ## update XP
                game_dictionary["player_information"]["XP"] += recipe_xp
                check_level_up(game_dictionary)

                type_print("\nGoing back to the kitchen!")
                cooking(player_name, save_file, game_dictionary)

            else:
                type_print(
                    "\nNot enough ingredients to cook this recipe! Go foraging or visit a merchant at the market!\n"
                )
                cooking(player_name, save_file, game_dictionary)

    else:

        type_print(
            "Not enough ingredients to cook! Go foraging or visit a merchant at the market!\n"
        )
        back_to_main_menu(player_name, save_file, game_dictionary)



def print_real_recipe(recipe_name, save_prize_dir):
    """Downloads a public file (recipe) using the raw.githubusercontent URL."""

    from src.gameplay_manager import type_print
    
    recipe_name2 = recipe_name.replace(" ", "_").lower().strip()
    url = f"https://raw.githubusercontent.com/LedaKatopodi/recipe-book/refs/heads/main/{recipe_name2}.md"
    response = requests.get(url)

    if response.status_code == 200:
        content = response.text

    with open(f"{save_prize_dir}/{recipe_name2}.md", "w") as f:
        f.write(content)

    type_print(f"\nRecipe saved to {save_prize_dir}/{recipe_name2}.md. ENJOY!")


def print_cauldron():
    # ANSI RGB Colors
    ORANGE = "\033[38;2;221;123;6m"
    RED = "\033[38;2;252;53;3m"
    AQUA = "\033[38;2;166;224;212m"
    RESET = "\033[0m"

    lines = [
        f"                              {AQUA}(({RESET}     ",
        f"                      {AQUA}((  o    ))     )   {RESET}     ",
        f"                       {AQUA})   o  ((    (({RESET} ",
        f"                      {AQUA}(   O o  ))    ){RESET}         ",
        f"                       {AQUA})   o  (     ({RESET}",
        f"                    /^^^^^^^^^^^^^^^^^^\\",
        f"                    |                  |",
        f"                    |                  | ",
        f"                     \\                /",
        f"                      \\              / ",
        f"                       \\____________/",
        f"                      {RED}ooo{RESET}{ORANGE}OO-(_)-OO{RESET}{RED}ooo{RESET}",
        f"-------------{RED}ooooooooo{RESET}{ORANGE}OOOO-(___)-OOOOO{RESET}{RED}ooooooooo{RESET}-------------",
    ]

    print("\n")
    for line in lines:
        print(line)

        