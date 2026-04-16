<<<<<<< HEAD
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

### ==== global variables === ###
gamemanita_data = None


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

    global gamemanita_data

    # This is the "If needed, once" logic
    if gamemanita_data is None:
        filename = ".game-manita.data.json"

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
                
    new_xp = round(runtime/9.84, 0)
    game_dictionary["player_information"]["XP"] += new_xp
    new_gold = round(runtime*2.73/96, 0)
    game_dictionary["player_information"]["Gold"] += new_gold
    
    with open(save_file, "w") as f:
        json.dump(game_dictionary, f, indent=4)
    print("Game data saved successfully!")
    time.sleep(1)
        
    check_level_up(game_dictionary)
    os.remove(quest_file)
    

def menu_options():
    """Prints available actions"""

    print("Here are your available actions. Choose one to play, or press 0 to exit\n")
    print("0. Exit")
    print("1. Player information")
    print("2. Inventory")
    print("3. Foraging")
    print("4. Market")
    print("5. Cooking")
    print("9. Save and continue")
    # print("3. Garden")
    print("\n")


def back_to_main_menu(player_name, save_file, game_dictionary):
    print("\nTaking you back to main menu")
    time.sleep(1)

    menu_options()
    time.sleep(1)

    do_next = int(input("> "))
    select_menu_option(do_next, player_name, save_file, game_dictionary)


def select_menu_option(do_next, player_name, save_file, game_dictionary):
    """Depending on player's menu option performs appropriate action"""

    if do_next == 0:
        exit_game(game_dictionary, save_file)
    elif do_next == 1:
        show_player_info(player_name, save_file, game_dictionary)
    elif do_next == 2:
        show_inventory(player_name, save_file, game_dictionary)
    elif do_next == 3:
        go_foraging(player_name, save_file, game_dictionary)
    elif do_next == 4:
        market(player_name, save_file, game_dictionary)
    elif do_next == 5:
        cooking(player_name, save_file, game_dictionary)
    elif do_next == 9:
        print("Saving game data...")
        time.sleep(1)
        with open(save_file, "w") as f:
            json.dump(game_dictionary, f, indent=4)
        print("Game data saved successfully!")
        time.sleep(1)

        back_to_main_menu(player_name, save_file, game_dictionary)
    else:
        print("Incorrect option")
        print("Want to try again?")
        back_to_main_menu(player_name, save_file, game_dictionary)


def exit_game(game_dictionary, save_file):
    """Exiting game and saving game data to file"""

    print("Preparing to exit :()")
    print("Saving game data...")
    time.sleep(1)

    with open(save_file, "w") as f:
        json.dump(game_dictionary, f, indent=4)
    print("Game data saved successfully!")
    time.sleep(1)

    print("\n\nThank you for playing, and hope to see you soon!")
    print_banner()
    print("\n\n")
    time.sleep(1)

    sys.exit()


def show_player_info(player_name, save_file, game_dictionary):
    """Showing player information"""

    player_info = game_dictionary["player_information"]

    print("\n" + "=" * 100)
    print(player_name + ": Player Info")
    print("=" * 100)
    for key, value in player_info.items():
        print(f"{key:<15}: {value}")
    print("=" * 100 + "\n")
    time.sleep(1)

    print("That was your player info")
    print("What's next?\n")
    back_to_main_menu(player_name, save_file, game_dictionary)


def show_inventory(player_name, save_file, game_dictionary):
    """Shows game inventory"""

    inventory = game_dictionary["inventory"]

    print("\n" + "=" * 100)
    print(player_name + "'s Inventory")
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

    print("That was your inventory")
    print("What's next?\n")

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
            print("Unknown option >.<")
            back_to_main_menu(player_name, save_file, game_dictionary)
    else:
        back_to_main_menu(player_name, save_file, game_dictionary)


def show_recipe_book(player_name, save_file, game_dictionary):
    """Shows recipe book"""

    recipe_book = game_dictionary.get("recipe_book", [])

    print("\n" + "=" * 100)
    print(player_name + "'s Recipe Book (Known Recipes)")
    print("=" * 100)
    for i, recipe_name in enumerate(game_dictionary["recipe_book"], 1):
        print(f"{i:<4} {recipe_name}")
    print("=" * 100 + "\n")
    time.sleep(1)

    flip_recipe_book = True
    while flip_recipe_book:
        print("Do you want to look up a specific recipe [yes/no]\n")
        choice = input("> ").lower()
        if choice == "yes" or choice == "y":
            print("Type the recipe you would like to access")
            choice_recipe = input("> ").capitalize().strip()
            print_recipe(choice_recipe)
        elif choice == "no" or choice == "n":
            flip_recipe_book = False
            back_to_main_menu(player_name, save_file, game_dictionary)
        else:
            print("Invalid option >.<")


def go_foraging(player_name, save_file, game_dictionary):
    """Action: go foraging"""

    gamemanita_data = load_gamemanita_data()

    # --- Step 1: Roll for Category --- #
    category_roll = random.randint(1, 100)
    selected_category = None

    for cat in gamemanita_data["foraging_categories"]:
        if cat["chance"][0] <= category_roll <= cat["chance"][1]:
            selected_category = cat["type"]
            break

    if not selected_category:
        return None

    # --- Step 2: Roll for Item within that Category --- #
    item_roll = random.randint(1, 100)
    items_list = gamemanita_data["foraging_table"][selected_category]
    rarity_table = gamemanita_data.get("rarity_time_xp", [])

    for foraged_item in items_list:
        if foraged_item["chance"][0] <= item_roll <= foraged_item["chance"][1]:
            foraged_item_name = foraged_item["name"]
            foraged_item_rarity = foraged_item["rarity"]

            for rarity in rarity_table:
                if rarity["type"] == foraged_item_rarity:
                    foraged_item_time = rarity["time"]
                    foraged_item_xp = rarity["xp"]

    ## show timer based on rarity
    for i in range(foraged_item_time, 0, -1):
        print(f"Waiting... {i}s", end="\r")  # \r overwrites the current line
        time.sleep(1)

    ## announce foraging result
    sel_cat = selected_category[:-1].capitalize()
    print(
        f"\n\nSuccess! You found a {sel_cat}: {foraged_item_name}! (+{foraged_item_xp} XP)\n"
    )
    ## update XP
    game_dictionary["player_information"]["XP"] += foraged_item_xp
    check_level_up(game_dictionary)
    ## update inventory
    if foraged_item_name in game_dictionary["inventory"]:
        game_dictionary["inventory"][foraged_item_name] += 1
    else:
        game_dictionary["inventory"][foraged_item_name] = 1
    print(f"Inventory updated!")
    time.sleep(1)

    print("Keep foraging? [yes/no]\n")
    choice = input("> ").lower()
    if choice == "yes" or choice == "y":
        go_foraging(player_name, save_file, game_dictionary)
    else:
        print("\n")
        print("What's next?\n")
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
        print(f"\nLEVEL UP! You are now Level {current_lv}!")
        time.sleep(1)
        print(f"Next level requires: {xp_next_lv} XP")
        time.sleep(1)
        return True
    return False


def market(player_name, save_file, game_dictionary):
    """Going to the market to either sell or buy merchandise"""

    print(f"\nWelcome to the Market!")
    print("Would you like to [B]uy or [S]ell? ")
    choice = input("> ").lower()

    if choice == "s":
        market_sell(player_name, save_file, game_dictionary)
    elif choice == "b":
        market_buy(player_name, save_file, game_dictionary)
    else:
        print("Invalid option.\n")
        back_to_main_menu(player_name, save_file, game_dictionary)


def market_sell(player_name, save_file, game_dictionary):
    """Selling items at the market"""

    gamemanita_data = load_gamemanita_data()

    # flattened lookup for all item prices from game data
    price_lookup = {}
    foraging_table = gamemanita_data.get("foraging_table", {})
    for category_list in foraging_table.values():
        for item in category_list:
            price_lookup[item["name"]] = item.get("price", 0)

    selling = True
    while selling:

        inventory = game_dictionary["inventory"]
        player_info = game_dictionary["player_information"]

        if not inventory:
            print("\nYour backpack is empty. Go foraging first!")
            back_to_main_menu(player_name, save_file, game_dictionary)

        print("\n" + "=" * 100)
        print(f"{player_name}'s Stall at the Market")
        print("=" * 100)
        print("0. Exit Market")
        # items with their individual prices
        items_list = list(inventory.keys())
        for i, name in enumerate(items_list, 1):
            price = price_lookup.get(name, 0)
            quantity = inventory[name]
            print(f"{i}.    {name:<30} | Price: {price:>10} Gold | Owned: {quantity}")
        print("=" * 100)

        try:
            # 3. Get User Input
            choice = int(input("\nWhich item to sell? (Number, or 0 to cancel): "))
            if choice == 0:
                print("Leaving the market stalls...")
                selling = False
                back_to_main_menu(player_name, save_file, game_dictionary)

            item_to_sell = items_list[choice - 1]
            max_qty = inventory[item_to_sell]
            item_price = price_lookup.get(item_to_sell, 0)

            qty_to_sell = int(
                input(f"How many {item_to_sell} to sell? (Max {max_qty}): ")
            )

            # 4. Validation & Transaction
            if 0 < qty_to_sell <= max_qty:
                total_gold = qty_to_sell * item_price

                # Update Game State
                player_info["Gold"] += total_gold
                inventory[item_to_sell] -= qty_to_sell

                # Clean up inventory if count hits zero
                if inventory[item_to_sell] == 0:
                    del inventory[item_to_sell]

                print(
                    f"\n[Success] Sold {qty_to_sell}x {item_to_sell} for {total_gold} Gold!"
                )
                print(f"Current Balance: {player_info['Gold']} Gold")
            else:
                print("\n[Error] Invalid quantity. Transaction cancelled.")
                back_to_main_menu(player_name, save_file, game_dictionary)

        except (ValueError, IndexError):
            print("\n[Error] Invalid selection. Please enter a number from the list.")


def get_active_merchants(data):
    current_hour = datetime.datetime.now().hour
    # This creates a list of all merchants currently awake
    active = [m for m in data.get("merchants", []) if current_hour in m["active_hours"]]
    return active


def merchant_interaction(
    player_name, save_file, game_dictionary, gamemanita_data, merchant
):
    """The individual shop menu for a specific merchant."""

    print(f"\n--- You are at {merchant['name']}'s stall ---")
    print(f"Greetings, traveler!\n")

    if "market_data" not in game_dictionary:
        game_dictionary["market_data"] = {}

    # Set price mark-up and stock refresh, depending on elapsed time
    merchant_name = merchant["name"]
    specialty = merchant["specialty"]
    m_data = game_dictionary["market_data"].get(merchant_name, {})

    current_time = time.time()
    four_hours_in_seconds = 4 * 60 * 60
    one_hour_in_seconds = 60 * 60

    # price mark-up update (every 4h)
    last_markup = m_data.get("last_update", 0)
    if current_time - last_markup > four_hours_in_seconds:
        low, high = merchant.get("mark_up", [1.0, 1.0])
        m_data["rate"] = round(random.uniform(low, high), 2)
        m_data["last_update"] = current_time
        print(f"\n[PRICE UPDATE] {merchant_name} has adjusted their price rates.")

    # merchandise update (every 1h)
    last_refresh = m_data.get("last_stock_refresh", 0)
    stock_names = m_data.get("current_stock", [])
    all_possible = gamemanita_data["foraging_table"].get(specialty, [])

    if (current_time - last_refresh > one_hour_in_seconds) or not stock_names:
        num_to_show = random.randint(2, min(6, len(all_possible)))
        chosen_items = random.sample(all_possible, num_to_show)

        stock_names = [item["name"] for item in chosen_items]
        m_data["current_stock"] = stock_names
        m_data["last_stock_refresh"] = current_time
        print(
            f"\n[STOCK UPDATE] {merchant_name} has received a new shipment of {specialty}!"
        )

    game_dictionary["market_data"][merchant_name] = m_data
    merchant_rate = m_data["rate"]

    buying = True
    while buying:
        print(
            f"\n--- {merchant['name']}'s {specialty.capitalize()} Shop (Rate: {merchant_rate}x) ---"
        )
        print(f"Your Gold: {game_dictionary['player_information']['Gold']}")
        print("=" * 100)
        print("0. Back to Market Square")
        display_list = [item for item in all_possible if item["name"] in stock_names]
        for i, item in enumerate(display_list, 1):
            price = int(item["price"] * merchant_rate)
            print(f"{i}. {item['name']:<30} | Cost: {price:>10} Gold")
        print("=" * 100)

        print("\nWhat would you like to buy?")
        choice = input("> ").strip()
        if choice == "0":
            print("Leaving the market stalls...")
            buying = False
            market_buy(player_name, save_file, game_dictionary)

        try:
            idx = int(choice) - 1
            selected = display_list[idx]
            final_price = int(selected["price"] * merchant_rate)

            if game_dictionary["player_information"]["Gold"] >= final_price:

                if merchant_name == "Master of Pores":

                    if "recipe_book" not in game_dictionary:
                        game_dictionary["recipe_book"] = []

                    # Add to Recipe Book if they don't already know it
                    if selected["name"] not in game_dictionary["recipe_book"]:
                        # Process Transaction
                        game_dictionary["player_information"]["Gold"] -= final_price

                        game_dictionary["recipe_book"].append(selected["name"])
                        print_recipe(selected["name"])
                        time.sleep(1)
                        
                    else:
                        print(f"\nYou already know how to make {selected['name']}!")
                        print(f"Maybe choose something else?\n")
                        time.sleep(1)

                else:
                    # Process Transaction
                    game_dictionary["player_information"]["Gold"] -= final_price

                    # Add item to inventory
                    inventory = game_dictionary["inventory"]
                    inventory[selected["name"]] = inventory.get(selected["name"], 0) + 1

                    print(f"\nPurchased {selected['name']} for {final_price} Gold!")

            else:
                print("\nYou don't have enough gold! Transaction cancelled")
                buying = False
                back_to_main_menu(player_name, save_file, game_dictionary)

        except (ValueError, IndexError):
            print("\nInvalid selection.")


def market_buy(player_name, save_file, game_dictionary):
    """Buying items at the market"""

    gamemanita_data = load_gamemanita_data()
    active_merchants = get_active_merchants(gamemanita_data)

    if not active_merchants:
        print("\nThe stalls are empty. Check back later (or earlier!)")
        back_to_main_menu(player_name, save_file, game_dictionary)

    while True:
        print("\n" + "=" * 100)
        print("MARKET SQUARE")
        print("=" * 100)
        print("0. Leave Market")
        for i, m in enumerate(active_merchants, 1):
            print(f"{i}. {m['name']} ({m.get('specialty', 'General Goods')})")
        print("-" * 100)

        print("Whose stall would you like to visit?\n")
        choice = input("> ").strip()

        if choice == "0":
            print("Leaving the market square for now")
            back_to_main_menu(player_name, save_file, game_dictionary)

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(active_merchants):
                merchant_interaction(
                    player_name,
                    save_file,
                    game_dictionary,
                    gamemanita_data,
                    active_merchants[idx],
                )
            else:
                print("That stall doesn't exist.")
                back_to_main_menu(player_name, save_file, game_dictionary)
        except ValueError:
            print("Please enter a number.")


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

    gamemanita_data = load_gamemanita_data()

    recipe_book = game_dictionary.get("recipe_book", [])
    inventory = game_dictionary.get("inventory", {})
    rarity_table = gamemanita_data.get("rarity_time_xp", [])
    all_recipes = gamemanita_data["foraging_table"]["recipes"]

    if not recipe_book:
        print("Your recipe book is empty. Visit a merchant at the market!\n")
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
        print(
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

            if has_all:
                print(f"\n\nCooking {choice_recipe}!")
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
                for i in range(recipe_time, 0, -1):
                    print(
                        f"Waiting... {i}s", end="\r"
                    )  # \r overwrites the current line
                    time.sleep(1)

                ## announce cooking result
                print(f"\n\nSuccess! You cooked a {choice_recipe}! (+{recipe_xp} XP)\n")
                print(
                    f"\nGive me an address (directory) so you can receive your PRIZE (a REAL recipe)!\n"
                )
                save_prize_dir = input("> ").strip()
                print_real_recipe(choice_recipe, save_prize_dir)
                ## update XP
                game_dictionary["player_information"]["XP"] += recipe_xp
                check_level_up(game_dictionary)

                print("\nGoing back to the kitchen!")
                cooking(player_name, save_file, game_dictionary)

            else:
                print(
                    "\nNot enough ingredients to cook this recipe! Go foraging or visit a merchant at the market!\n"
                )
                cooking(player_name, save_file, game_dictionary)

    else:

        print(
            "Not enough ingredients to cook! Go foraging or visit a merchant at the market!\n"
        )
        back_to_main_menu(player_name, save_file, game_dictionary)


def print_real_recipe(recipe_name, save_prize_dir):
    """Downloads a public file (recipe) using the raw.githubusercontent URL."""

    recipe_name2 = recipe_name.replace(" ", "_").lower().strip()
    url = f"https://raw.githubusercontent.com/LedaKatopodi/mushroom-recipes/refs/heads/main/{recipe_name2}.md"
    response = requests.get(url)

    if response.status_code == 200:
        content = response.text

    with open(f"{save_prize_dir}/{recipe_name2}.md", "w") as f:
        f.write(content)

    print(f"\nRecipe saved to {save_prize_dir}/{recipe_name2}.md. ENJOY!")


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
        f"            v0.2.5             ;   ;           ",
        f"                              ;    ;         ",
        f"{BLUE}_\\//_________\\|/___________\\//_\\|//___\\|/____{RESET}",
    ]

    print("\n")
    for line in lines:
        print(line)


def main():

    print("Welcome to the AMaNITA game!\n")
    print_banner()
    time.sleep(1)

    print("\n\nWhat's your name?\n")
    player_name = input("> ")
    player_name_lwr = player_name.lower()
    time.sleep(1)

    print("Hi " + player_name + "!\n")
    time.sleep(1)

    current_directory = os.getcwd()
    save_file = current_directory + "/." + player_name_lwr + ".json"

    if os.path.exists(save_file):
        print(
            "We already have your history available, would you like to continue with the existing save file? [yes/no]\n"
        )
        use_save_file = input("> ")
        time.sleep(1)
        if use_save_file == "yes" or use_save_file == "y":
            print("Alrighty! Loading up your history ^.^")
            time.sleep(1)
            option_load_file = True
        elif use_save_file == "no" or use_save_file == "n":
            print("Overwriting existing file :O")
            time.sleep(1)
            os.remove(save_file)
            option_load_file = False
        else:
            print("Unknown option, shutting down >.<")
            time.sleep(1)
            sys.exit()
    else:
        print("Welcome new player! You look like a fungi to be around!")
        time.sleep(1)
        print("We will be creating a new save file for you :D")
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
        print("We detected you went on a quest!")
        print("Awarding you your XP and Gold!\n")
        
        import_quest(quest_file, save_file, game_dictionary)
        time.sleep(1)
        
        
    print("What are you feeling up to?\n")
    menu_options()
    time.sleep(1)

    do_next = int(input("> "))
    select_menu_option(do_next, player_name, save_file, game_dictionary)


if __name__ == "__main__":
    main()




=======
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

### ==== global variables === ###
gamemanita_data = None


def new_game(player_name):
    """Creates a new game data dictionary"""

    game_dictionary = {
        "player_information": {"Name": player_name, "Level": 1, "XP": 0, "Gold": 0},
        "inventory": {},
        "recipe_book": [],
    }

    return game_dictionary


def menu_options():
    """Prints available actions"""

    print("Here are your available actions. Choose one to play, or press 0 to exit\n")
    print("0. Exit")
    print("1. Player information")
    print("2. Inventory")
    print("3. Foraging")
    print("4. Market")
    print("5. Cooking")
    print("9. Save and continue")
    # print("3. Garden")
    print("\n")


def back_to_main_menu(player_name, save_file, game_dictionary):
    print("\nTaking you back to main menu")
    time.sleep(1)

    menu_options()
    time.sleep(1)

    do_next = int(input("> "))
    select_menu_option(do_next, player_name, save_file, game_dictionary)


def select_menu_option(do_next, player_name, save_file, game_dictionary):
    """Depending on player's menu option performs appropriate action"""

    if do_next == 0:
        exit_game(game_dictionary, save_file)
    elif do_next == 1:
        show_player_info(player_name, save_file, game_dictionary)
    elif do_next == 2:
        show_inventory(player_name, save_file, game_dictionary)
    elif do_next == 3:
        go_foraging(player_name, save_file, game_dictionary)
    elif do_next == 4:
        market(player_name, save_file, game_dictionary)
    elif do_next == 5:
        cooking(player_name, save_file, game_dictionary)
    elif do_next == 9:
        print("Saving game data...")
        time.sleep(1)
        with open(save_file, "w") as f:
            json.dump(game_dictionary, f, indent=4)
        print("Game data saved successfully!")
        time.sleep(1)

        back_to_main_menu(player_name, save_file, game_dictionary)
    else:
        print("Incorrect option")
        print("Want to try again?")
        back_to_main_menu(player_name, save_file, game_dictionary)


def exit_game(game_dictionary, save_file):
    """Exiting game and saving game data to file"""

    print("Preparing to exit :()")
    print("Saving game data...")
    time.sleep(1)

    with open(save_file, "w") as f:
        json.dump(game_dictionary, f, indent=4)
    print("Game data saved successfully!")
    time.sleep(1)

    print("\n\nThank you for playing, and hope to see you soon!")
    print_banner()
    print("\n\n")
    time.sleep(1)

    sys.exit()


def show_player_info(player_name, save_file, game_dictionary):
    """Showing player information"""

    player_info = game_dictionary["player_information"]

    print("\n" + "=" * 100)
    print(player_name + ": Player Info")
    print("=" * 100)
    for key, value in player_info.items():
        print(f"{key:<15}: {value}")
    print("=" * 100 + "\n")
    time.sleep(1)

    print("That was your player info")
    print("What's next?\n")
    back_to_main_menu(player_name, save_file, game_dictionary)


def show_inventory(player_name, save_file, game_dictionary):
    """Shows game inventory"""

    inventory = game_dictionary["inventory"]

    print("\n" + "=" * 100)
    print(player_name + "'s Inventory")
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

    print("That was your inventory")
    print("What's next?\n")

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
            print("Unknown option >.<")
            back_to_main_menu(player_name, save_file, game_dictionary)
    else:
        back_to_main_menu(player_name, save_file, game_dictionary)


def show_recipe_book(player_name, save_file, game_dictionary):
    """Shows recipe book"""

    recipe_book = game_dictionary.get("recipe_book", [])

    print("\n" + "=" * 100)
    print(player_name + "'s Recipe Book (Known Recipes)")
    print("=" * 100)
    for i, recipe_name in enumerate(game_dictionary["recipe_book"], 1):
        print(f"{i:<4} {recipe_name}")
    print("=" * 100 + "\n")
    time.sleep(1)

    flip_recipe_book = True
    while flip_recipe_book:
        print("Do you want to look up a specific recipe [yes/no]\n")
        choice = input("> ").lower()
        if choice == "yes" or choice == "y":
            print("Type the recipe you would like to access")
            choice_recipe = input("> ").capitalize().strip()
            print_recipe(choice_recipe)
        elif choice == "no" or choice == "n":
            flip_recipe_book = False
            back_to_main_menu(player_name, save_file, game_dictionary)
        else:
            print("Invalid option >.<")


def load_gamemanita_data():
    """Loads the JSON only if gamemanita_data is still None."""

    global gamemanita_data

    # This is the "If needed, once" logic
    if gamemanita_data is None:
        filename = ".game-manita.data.json"

        if os.path.exists(filename):
            with open(filename, "r") as f:
                gamemanita_data = json.load(f)

    return gamemanita_data


def go_foraging(player_name, save_file, game_dictionary):
    """Action: go foraging"""

    gamemanita_data = load_gamemanita_data()

    # --- Step 1: Roll for Category --- #
    category_roll = random.randint(1, 100)
    selected_category = None

    for cat in gamemanita_data["foraging_categories"]:
        if cat["chance"][0] <= category_roll <= cat["chance"][1]:
            selected_category = cat["type"]
            break

    if not selected_category:
        return None

    # --- Step 2: Roll for Item within that Category --- #
    item_roll = random.randint(1, 100)
    items_list = gamemanita_data["foraging_table"][selected_category]
    rarity_table = gamemanita_data.get("rarity_time_xp", [])

    for foraged_item in items_list:
        if foraged_item["chance"][0] <= item_roll <= foraged_item["chance"][1]:
            foraged_item_name = foraged_item["name"]
            foraged_item_rarity = foraged_item["rarity"]

            for rarity in rarity_table:
                if rarity["type"] == foraged_item_rarity:
                    foraged_item_time = rarity["time"]
                    foraged_item_xp = rarity["xp"]

    ## show timer based on rarity
    for i in range(foraged_item_time, 0, -1):
        print(f"Waiting... {i}s", end="\r")  # \r overwrites the current line
        time.sleep(1)

    ## announce foraging result
    sel_cat = selected_category[:-1].capitalize()
    print(
        f"\n\nSuccess! You found a {sel_cat}: {foraged_item_name}! (+{foraged_item_xp} XP)\n"
    )
    ## update XP
    game_dictionary["player_information"]["XP"] += foraged_item_xp
    check_level_up(game_dictionary)
    ## update inventory
    if foraged_item_name in game_dictionary["inventory"]:
        game_dictionary["inventory"][foraged_item_name] += 1
    else:
        game_dictionary["inventory"][foraged_item_name] = 1
    print(f"Inventory updated!")
    time.sleep(1)

    print("Keep foraging? [yes/no]\n")
    choice = input("> ").lower()
    if choice == "yes" or choice == "y":
        go_foraging(player_name, save_file, game_dictionary)
    else:
        print("\n")
        print("What's next?\n")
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
        print(f"\nLEVEL UP! You are now Level {current_lv}!")
        time.sleep(1)
        print(f"Next level requires: {xp_next_lv} XP")
        time.sleep(1)
        return True
    return False


def market(player_name, save_file, game_dictionary):
    """Going to the market to either sell or buy merchandise"""

    print(f"\nWelcome to the Market!")
    print("Would you like to [B]uy or [S]ell? ")
    choice = input("> ").lower()

    if choice == "s":
        market_sell(player_name, save_file, game_dictionary)
    elif choice == "b":
        market_buy(player_name, save_file, game_dictionary)
    else:
        print("Invalid option.\n")
        back_to_main_menu(player_name, save_file, game_dictionary)


def market_sell(player_name, save_file, game_dictionary):
    """Selling items at the market"""

    gamemanita_data = load_gamemanita_data()

    # flattened lookup for all item prices from game data
    price_lookup = {}
    foraging_table = gamemanita_data.get("foraging_table", {})
    for category_list in foraging_table.values():
        for item in category_list:
            price_lookup[item["name"]] = item.get("price", 0)

    selling = True
    while selling:

        inventory = game_dictionary["inventory"]
        player_info = game_dictionary["player_information"]

        if not inventory:
            print("\nYour backpack is empty. Go foraging first!")
            back_to_main_menu(player_name, save_file, game_dictionary)

        print("\n" + "=" * 100)
        print(f"{player_name}'s Stall at the Market")
        print("=" * 100)
        print("0. Exit Market")
        # items with their individual prices
        items_list = list(inventory.keys())
        for i, name in enumerate(items_list, 1):
            price = price_lookup.get(name, 0)
            quantity = inventory[name]
            print(f"{i}.    {name:<30} | Price: {price:>10} Gold | Owned: {quantity}")
        print("=" * 100)

        try:
            # 3. Get User Input
            choice = int(input("\nWhich item to sell? (Number, or 0 to cancel): "))
            if choice == 0:
                print("Leaving the market stalls...")
                selling = False
                back_to_main_menu(player_name, save_file, game_dictionary)

            item_to_sell = items_list[choice - 1]
            max_qty = inventory[item_to_sell]
            item_price = price_lookup.get(item_to_sell, 0)

            qty_to_sell = int(
                input(f"How many {item_to_sell} to sell? (Max {max_qty}): ")
            )

            # 4. Validation & Transaction
            if 0 < qty_to_sell <= max_qty:
                total_gold = qty_to_sell * item_price

                # Update Game State
                player_info["Gold"] += total_gold
                inventory[item_to_sell] -= qty_to_sell

                # Clean up inventory if count hits zero
                if inventory[item_to_sell] == 0:
                    del inventory[item_to_sell]

                print(
                    f"\n[Success] Sold {qty_to_sell}x {item_to_sell} for {total_gold} Gold!"
                )
                print(f"Current Balance: {player_info['Gold']} Gold")
            else:
                print("\n[Error] Invalid quantity. Transaction cancelled.")
                back_to_main_menu(player_name, save_file, game_dictionary)

        except (ValueError, IndexError):
            print("\n[Error] Invalid selection. Please enter a number from the list.")


def get_active_merchants(data):
    current_hour = datetime.datetime.now().hour
    # This creates a list of all merchants currently awake
    active = [m for m in data.get("merchants", []) if current_hour in m["active_hours"]]
    return active


def merchant_interaction(
    player_name, save_file, game_dictionary, gamemanita_data, merchant
):
    """The individual shop menu for a specific merchant."""

    print(f"\n--- You are at {merchant['name']}'s stall ---")
    print(f"Greetings, traveler!\n")

    if "market_data" not in game_dictionary:
        game_dictionary["market_data"] = {}

    # Set price mark-up and stock refresh, depending on elapsed time
    merchant_name = merchant["name"]
    specialty = merchant["specialty"]
    m_data = game_dictionary["market_data"].get(merchant_name, {})

    current_time = time.time()
    four_hours_in_seconds = 4 * 60 * 60
    one_hour_in_seconds = 60 * 60

    # price mark-up update (every 4h)
    last_markup = m_data.get("last_update", 0)
    if current_time - last_markup > four_hours_in_seconds:
        low, high = merchant.get("mark_up", [1.0, 1.0])
        m_data["rate"] = round(random.uniform(low, high), 2)
        m_data["last_update"] = current_time
        print(f"\n[PRICE UPDATE] {merchant_name} has adjusted their price rates.")

    # merchandise update (every 1h)
    last_refresh = m_data.get("last_stock_refresh", 0)
    stock_names = m_data.get("current_stock", [])
    all_possible = gamemanita_data["foraging_table"].get(specialty, [])

    if (current_time - last_refresh > one_hour_in_seconds) or not stock_names:
        num_to_show = random.randint(2, min(6, len(all_possible)))
        chosen_items = random.sample(all_possible, num_to_show)

        stock_names = [item["name"] for item in chosen_items]
        m_data["current_stock"] = stock_names
        m_data["last_stock_refresh"] = current_time
        print(
            f"\n[STOCK UPDATE] {merchant_name} has received a new shipment of {specialty}!"
        )

    game_dictionary["market_data"][merchant_name] = m_data
    merchant_rate = m_data["rate"]

    buying = True
    while buying:
        print(
            f"\n--- {merchant['name']}'s {specialty.capitalize()} Shop (Rate: {merchant_rate}x) ---"
        )
        print(f"Your Gold: {game_dictionary['player_information']['Gold']}")
        print("=" * 100)
        print("0. Back to Market Square")
        display_list = [item for item in all_possible if item["name"] in stock_names]
        for i, item in enumerate(display_list, 1):
            price = int(item["price"] * merchant_rate)
            print(f"{i}. {item['name']:<30} | Cost: {price:>10} Gold")
        print("=" * 100)

        print("\nWhat would you like to buy?")
        choice = input("> ").strip()
        if choice == "0":
            print("Leaving the market stalls...")
            buying = False
            market_buy(player_name, save_file, game_dictionary)

        try:
            idx = int(choice) - 1
            selected = display_list[idx]
            final_price = int(selected["price"] * merchant_rate)

            if game_dictionary["player_information"]["Gold"] >= final_price:

                if merchant_name == "Master of Pores":

                    if "recipe_book" not in game_dictionary:
                        game_dictionary["recipe_book"] = []

                    # Add to Recipe Book if they don't already know it
                    if selected["name"] not in game_dictionary["recipe_book"]:
                        # Process Transaction
                        game_dictionary["player_information"]["Gold"] -= final_price

                        game_dictionary["recipe_book"].append(selected["name"])
                        print_recipe(selected["name"])
                    else:
                        print(f"\nYou already know how to make {selected['name']}!")
                        print(f"Maybe choose something else?\n")

                else:
                    # Process Transaction
                    game_dictionary["player_information"]["Gold"] -= final_price

                    # Add item to inventory
                    inventory = game_dictionary["inventory"]
                    inventory[selected["name"]] = inventory.get(selected["name"], 0) + 1

                    print(f"\nPurchased {selected['name']} for {final_price} Gold!")

            else:
                print("\nYou don't have enough gold! Transaction cancelled")
                buying = False
                back_to_main_menu(player_name, save_file, game_dictionary)

        except (ValueError, IndexError):
            print("\nInvalid selection.")


def market_buy(player_name, save_file, game_dictionary):
    """Buying items at the market"""

    gamemanita_data = load_gamemanita_data()
    active_merchants = get_active_merchants(gamemanita_data)

    if not active_merchants:
        print("\nThe stalls are empty. Check back later (or earlier!)")
        back_to_main_menu(player_name, save_file, game_dictionary)

    while True:
        print("\n" + "=" * 100)
        print("MARKET SQUARE")
        print("=" * 100)
        print("0. Leave Market")
        for i, m in enumerate(active_merchants, 1):
            print(f"{i}. {m['name']} ({m.get('specialty', 'General Goods')})")
        print("-" * 100)

        print("Whose stall would you like to visit?\n")
        choice = input("> ").strip()

        if choice == "0":
            print("Leaving the market square for now")
            back_to_main_menu(player_name, save_file, game_dictionary)

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(active_merchants):
                merchant_interaction(
                    player_name,
                    save_file,
                    game_dictionary,
                    gamemanita_data,
                    active_merchants[idx],
                )
            else:
                print("That stall doesn't exist.")
                back_to_main_menu(player_name, save_file, game_dictionary)
        except ValueError:
            print("Please enter a number.")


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

    gamemanita_data = load_gamemanita_data()

    recipe_book = game_dictionary.get("recipe_book", [])
    inventory = game_dictionary.get("inventory", {})
    rarity_table = gamemanita_data.get("rarity_time_xp", [])
    all_recipes = gamemanita_data["foraging_table"]["recipes"]

    if not recipe_book:
        print("Your recipe book is empty. Visit a merchant at the market!\n")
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
        print(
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
                print(f"\n\nCooking {choice_recipe}!")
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
                print(f"\n\nSuccess! You cooked a {choice_recipe}! (+{recipe_xp} XP)\n")
                print(
                    f"\nGive me an address (directory) so you can receive your PRIZE (a REAL recipe)!\n"
                )
                save_prize_dir = input("> ").strip()
                print_real_recipe(choice_recipe, save_prize_dir)
                ## update XP
                game_dictionary["player_information"]["XP"] += recipe_xp
                check_level_up(game_dictionary)

                print("\nGoing back to the kitchen!")
                cooking(player_name, save_file, game_dictionary)

            else:
                print(
                    "\nNot enough ingredients to cook this recipe! Go foraging or visit a merchant at the market!\n"
                )
                cooking(player_name, save_file, game_dictionary)

    else:

        print(
            "Not enough ingredients to cook! Go foraging or visit a merchant at the market!\n"
        )
        back_to_main_menu(player_name, save_file, game_dictionary)


def print_real_recipe(recipe_name, save_prize_dir):
    """Downloads a public file (recipe) using the raw.githubusercontent URL."""

    recipe_name2 = recipe_name.replace(" ", "_").lower().strip()
    url = f"https://raw.githubusercontent.com/LedaKatopodi/mushroom-recipes/refs/heads/main/{recipe_name2}.md"
    response = requests.get(url)

    if response.status_code == 200:
        content = response.text

    with open(f"{save_prize_dir}/{recipe_name2}.md", "w") as f:
        f.write(content)

    print(f"\nRecipe saved to {save_prize_dir}/{recipe_name2}.md. ENJOY!")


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
        f"-------------{RED}ooooooooo{RESET}{ORANGE}OOOO-(___)-OOOOO{RESET}{RED}ooooooooo{RESET}-------------"
    ]

    print("\n")
    for line in lines:
        print(line)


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
        f"            v0.2.5             ;   ;           ",
        f"                              ;    ;         ",
        f"{BLUE}_\\//_________\\|/___________\\//_\\|//___\\|/____{RESET}",
    ]

    print("\n")
    for line in lines:
        print(line)


def main():

    print("Welcome to the AMaNITA game!\n")
    print_banner()
    time.sleep(1)

    print("\n\nWhat's your name?\n")
    player_name = input("> ")
    player_name_lwr = player_name.lower()
    time.sleep(1)

    print("Hi " + player_name + "!\n")
    time.sleep(1)

    current_directory = os.getcwd()
    save_file = current_directory + "/." + player_name_lwr + ".json"

    if os.path.exists(save_file):
        print(
            "We already have your history available, would you like to continue with the existing save file? [yes/no]\n"
        )
        use_save_file = input("> ")
        time.sleep(1)
        if use_save_file == "yes" or use_save_file == "y":
            print("Alrighty! Loading up your history ^.^")
            time.sleep(1)
            option_load_file = True
        elif use_save_file == "no" or use_save_file == "n":
            print("Overwriting existing file :O")
            time.sleep(1)
            os.remove(save_file)
            option_load_file = False
        else:
            print("Unknown option, shutting down >.<")
            time.sleep(1)
            sys.exit()
    else:
        print("Welcome new player! You look like a fungi to be around!")
        time.sleep(1)
        print("We will be creating a new save file for you :D")
        time.sleep(1)
        option_load_file = False

    if option_load_file:
        with open(save_file, "r") as f:
            game_dictionary = json.load(f)
    else:
        game_dictionary = new_game(player_name)

    print("\n")
    menu_options()
    time.sleep(1)

    do_next = int(input("> "))
    select_menu_option(do_next, player_name, save_file, game_dictionary)


if __name__ == "__main__":
    main()
>>>>>>> 3b10b54 (aes improvements)
