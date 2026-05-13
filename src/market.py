"""
game-manita MARKET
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


def market(player_name, save_file, game_dictionary):
    """Going to the market to either sell or buy merchandise"""

    from src.gameplay_manager import type_print

    type_print(f"\nWelcome to the Market!")
    type_print("Would you like to [B]uy or [S]ell?\n")
    choice = input("> ").lower()

    if choice == "s":
        market_sell(player_name, save_file, game_dictionary)
    elif choice == "b":
        market_buy(player_name, save_file, game_dictionary)
    else:
        type_print("Invalid option.\n")
        back_to_main_menu(player_name, save_file, game_dictionary)


def market_sell(player_name, save_file, game_dictionary):
    """Selling items at the market"""

    from src.gameplay_manager import type_print

    state.gamemanita_data = load_gamemanita_data()

    # flattened lookup for all item prices from game data
    price_lookup = {}
    foraging_table = state.gamemanita_data.get("foraging_table", {})
    for category_list in foraging_table.values():
        for item in category_list:
            price_lookup[item["name"]] = item.get("price", 0)

    selling = True
    while selling:

        inventory = game_dictionary["inventory"]
        player_info = game_dictionary["player_information"]

        if not inventory:
            type_print("\nYour backpack is empty. Go foraging first!\n")
            back_to_main_menu(player_name, save_file, game_dictionary)

        print("\n" + "=" * 100)
        type_print(f"{player_name}'s Stall at the Market")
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
                type_print("Leaving the market stalls...\n")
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

                type_print(
                    f"\n[Success] Sold {qty_to_sell}x {item_to_sell} for {total_gold} Gold!"
                )
                type_print(f"Current Balance: {player_info['Gold']} Gold")
            else:
                type_print("\n[Error] Invalid quantity. Transaction cancelled.")
                back_to_main_menu(player_name, save_file, game_dictionary)

        except (ValueError, IndexError):
            type_print("\n[Error] Invalid selection. Please enter a number from the list.")



def get_active_merchants(data):
    current_hour = datetime.datetime.now().hour
    # This creates a list of all merchants currently awake
    active = [m for m in data.get("merchants", []) if current_hour in m["active_hours"]]
    return active


def merchant_interaction(
    player_name,
    save_file,
    game_dictionary,
    gamemanita_data,
    merchant
):
    """The individual shop menu for a specific merchant."""

    from src.gameplay_manager import type_print

    type_print(f"\n--- You are at {merchant['name']}'s stall ---")
    type_print(f"Greetings, traveler!\n")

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
        type_print(f"\n[PRICE UPDATE] {merchant_name} has adjusted their price rates.")

    # merchandise update (every 1h)
    banned_items = ["Amanita muscaria"]
    last_refresh = m_data.get("last_stock_refresh", 0)
    stock_names = m_data.get("current_stock", [])
    stock_names = [item for item in stock_names if item.strip() not in banned_items]
    all_possible = gamemanita_data["foraging_table"].get(specialty, [])
    all_possible = [item for item in all_possible if item["name"].strip() not in banned_items]

    if (current_time - last_refresh > one_hour_in_seconds) or not stock_names:
        num_to_show = random.randint(2, min(6, len(all_possible)))
        chosen_items = random.sample(all_possible, num_to_show)
        chosen_items = [item for item in chosen_items if item["name"].strip() not in banned_items]

        stock_names = [item["name"] for item in chosen_items]
        m_data["current_stock"] = stock_names
        m_data["last_stock_refresh"] = current_time
        type_print(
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

        type_print("\nWhat would you like to buy?")
        choice = input("> ").strip()
        if choice == "0":
            type_print("Leaving the market stalls...")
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
                        type_print(f"\nYou already know how to make {selected['name']}!")
                        type_print(f"Maybe choose something else?\n")
                        time.sleep(1)

                else:
                    # Process Transaction
                    game_dictionary["player_information"]["Gold"] -= final_price

                    # Add item to inventory
                    inventory = game_dictionary["inventory"]
                    inventory[selected["name"]] = inventory.get(selected["name"], 0) + 1

                    type_print(f"\nPurchased {selected['name']} for {final_price} Gold!")

            else:
                type_print("\nYou don't have enough gold! Transaction cancelled")
                buying = False
                back_to_main_menu(player_name, save_file, game_dictionary)

        except (ValueError, IndexError):
            type_print("\nInvalid selection.")



def market_buy(player_name, save_file, game_dictionary):
    """Buying items at the market"""

    from src.gameplay_manager import type_print

    state.gamemanita_data = load_gamemanita_data()
    active_merchants = get_active_merchants(state.gamemanita_data)

    if not active_merchants:
        type_print("\nThe stalls are empty. Check back later (or earlier!)")
        back_to_main_menu(player_name, save_file, game_dictionary)

    while True:
        print("\n" + "=" * 100)
        type_print("MARKET SQUARE")
        print("=" * 100)
        print("0. Leave Market")
        for i, m in enumerate(active_merchants, 1):
            print(f"{i}. {m['name']} ({m.get('specialty', 'General Goods')})")
        print("-" * 100)

        type_print("These are the available merchants.")
        type_print("If you are looking for someone specific, check back later (or earlier!)\n")
        time.sleep(1)

        type_print("Whose stall would you like to visit?\n")
        choice = input("> ").strip()

        if choice == "0":
            type_print("Leaving the market square for now")
            back_to_main_menu(player_name, save_file, game_dictionary)

        try:
            idx = int(choice) - 1
            if 0 <= idx < len(active_merchants):
                merchant_interaction(
                    player_name,
                    save_file,
                    game_dictionary,
                    state.gamemanita_data,
                    active_merchants[idx],
                )
            else:
                type_print("That stall doesn't exist.")
                back_to_main_menu(player_name, save_file, game_dictionary)
        except ValueError:
            type_print("Please enter a number.")


