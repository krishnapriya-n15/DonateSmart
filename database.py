
import sqlite3
import os

# Create data folder
os.makedirs("data", exist_ok=True)

DB_NAME = "data/donate_smart.db"


def get_connection():
    return sqlite3.connect(DB_NAME)


def create_tables():

    conn = get_connection()
    cursor = conn.cursor()

    # Donation centres
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS centres (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT NOT NULL,
            accepted_items TEXT,
            quantity_limit INTEGER,
            storage_capacity INTEGER
        )
    """)

    # Inventory
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            centre_id INTEGER,
            item_name TEXT,
            quantity INTEGER,
            required_quantity INTEGER,
            FOREIGN KEY (centre_id) REFERENCES centres(id)
        )
    """)

    # Donation requests
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS donations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            donor_name TEXT,
            item_name TEXT,
            quantity INTEGER,
            centre_id INTEGER,
            status TEXT DEFAULT 'Pending'
        )
    """)

    conn.commit()
    conn.close()


def add_sample_data():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM centres")

    if cursor.fetchone()[0] == 0:

        centres = [
            ("Helping Hands", "Tirupati", "Clothes,Books", 50, 100),
            ("Hope Foundation", "Tirupati", "Books,Food", 100, 200),
            ("Care Centre", "Chandragiri", "Clothes,Food", 30, 80)
        ]

        cursor.executemany("""
            INSERT INTO centres
            (name, location, accepted_items,
             quantity_limit, storage_capacity)
            VALUES (?, ?, ?, ?, ?)
        """, centres)

        inventory = [
            (1, "Clothes", 80, 10),
            (1, "Books", 20, 30),
            (2, "Books", 10, 50),
            (2, "Food", 30, 20),
            (3, "Clothes", 10, 40),
            (3, "Food", 15, 25)
        ]

        cursor.executemany("""
            INSERT INTO inventory
            (centre_id, item_name, quantity, required_quantity)
            VALUES (?, ?, ?, ?)
        """, inventory)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    add_sample_data()
    print("Donate Smart database created successfully!")
