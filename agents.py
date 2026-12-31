
import sqlite3

DB_NAME = "data/donate_smart.db"


# AGENT 1: INVENTORY AGENT

def inventory_agent(item_name):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            centres.id,
            centres.name,
            centres.location,
            centres.accepted_items,
            centres.quantity_limit,
            centres.storage_capacity,
            inventory.quantity,
            inventory.required_quantity
        FROM centres
        JOIN inventory
        ON centres.id = inventory.centre_id
        WHERE LOWER(inventory.item_name) = LOWER(?)
    """, (item_name,))

    results = cursor.fetchall()
    conn.close()

    return results


# AGENT 2: MATCHING AGENT

def matching_agent(item_name, donation_quantity):

    inventory = inventory_agent(item_name)

    matches = []

    for centre in inventory:

        centre_id = centre[0]
        name = centre[1]
        location = centre[2]
        accepted_items = centre[3]
        quantity_limit = centre[4]
        storage_capacity = centre[5]
        current_stock = centre[6]
        required_quantity = centre[7]

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute("""
            SELECT COALESCE(SUM(quantity), 0)
            FROM inventory
            WHERE centre_id = ?
        """, (centre_id,))

        total_stock = cursor.fetchone()[0]
        conn.close()

        free_capacity = storage_capacity - total_stock

        accepted = [
            item.strip().lower()
            for item in accepted_items.split(",")
        ]

        if (
            item_name.lower() in accepted
            and required_quantity > 0
            and donation_quantity <= quantity_limit
            and donation_quantity <= free_capacity
        ):

            matches.append({
                "id": centre_id,
                "name": name,
                "location": location,
                "need": required_quantity,
                "current_stock": current_stock,
                "free_capacity": free_capacity
            })

    return matches


# AGENT 3: RECOMMENDATION AGENT

def recommendation_agent(item_name, donation_quantity):

    matches = matching_agent(
        item_name,
        donation_quantity
    )

    matches.sort(
        key=lambda centre: centre["need"],
        reverse=True
    )

    return matches


# TEST THE AGENTS

if __name__ == "__main__":

    item = "Books"
    quantity = 20

    print("\nDONATE SMART - AI AGENT REPORT")

    recommendations = recommendation_agent(
        item,
        quantity
    )

    if recommendations:

        print("\nRecommended Donation Centres:\n")

        for centre in recommendations:

            print("Centre:", centre["name"])
            print("Location:", centre["location"])
            print("Required Quantity:", centre["need"])
            print("Available Storage:", centre["free_capacity"])
            print("--------------------------")

    else:

        print("No suitable donation centre found.")
