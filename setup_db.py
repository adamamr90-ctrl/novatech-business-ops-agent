import sqlite3
from datetime import date, timedelta
import config


def setup_database():
    """Create and seed the NovaTech business SQLite database."""
    conn = sqlite3.connect(config.DB_PATH)
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")

    cursor.execute("DROP TABLE IF EXISTS ORDERS")
    cursor.execute("DROP TABLE IF EXISTS PRODUCTS")
    cursor.execute("DROP TABLE IF EXISTS CUSTOMERS")

    cursor.execute(
        """
        CREATE TABLE CUSTOMERS (
            customer_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            tier TEXT NOT NULL CHECK (tier IN ('VIP', 'Standard'))
            )
        """
    )

    cursor.execute(
        """
        CREATE TABLE PRODUCTS (
            product_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            price REAL NOT NULL CHECK (price > 0),
            stock INTEGER NOT NULL CHECK (stock >= 0)
            )
        """
    )

    cursor.execute("""
        CREATE TABLE ORDERS(
        order_id INTEGER PRIMARY KEY,
        customer_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL CHECK (quantity > 0),
        total_amount REAL NOT NULL CHECK (total_amount > 0),
        status TEXT NOT NULL CHECK (status IN ('Delivered','Pending','Cancelled','Returned')),
        order_date TEXT NOT NULL,
        FOREIGN KEY (customer_id) REFERENCES CUSTOMERS(customer_id),
        FOREIGN KEY (product_id) REFERENCES PRODUCTS(product_id)
        )
    """)

    customers = [
        ("Ahmed Hassan",      "ahmed.hassan@gmail.com",        "VIP"),
        ("Mohamed Ali",       "mohamed.ali92@gmail.com",       "Standard"),
        ("Sara Mahmoud",      "sara.mahmoud@outlook.com",      "VIP"),
        ("Omar Khaled",       "omar.khaled@yahoo.com",         "Standard"),
        ("Nour El-Din",       "nour.eldin@gmail.com",          "Standard"),
        ("Mariam Samir",      "mariam.samir@hotmail.com",      "Standard"),
        ("Youssef Tarek",     "youssef.tarek@gmail.com",       "VIP"),
        ("Hana Ibrahim",      "hana.ibrahim@gmail.com",        "Standard"),
        ("Karim Mostafa",     "karim.mostafa@yahoo.com",       "Standard"),
        ("Laila Fathy",       "laila.fathy@outlook.com",       "Standard"),
        ("Mahmoud Adel",      "mahmoud.adel@gmail.com",        "Standard"),
        ("Salma Nabil",       "salma.nabil@gmail.com",         "VIP"),
        ("Ali Sherif",        "ali.sherif@hotmail.com",        "Standard"),
        ("Dina Magdy",        "dina.magdy@gmail.com",          "Standard"),
        ("Hossam Gamal",      "hossam.gamal@yahoo.com",        "Standard"),
    ]

    cursor.executemany(
        "INSERT INTO CUSTOMERS (name, email, tier) VALUES (?, ?, ?)",
        customers
    )

    products = [
        ("Wireless Mouse",              "Accessories", 450.0,   120),
        ("Mechanical Keyboard",         "Accessories", 1850.0,  45),
        ("USB-C Hub",                   "Accessories", 780.0,   8),
        ("Noise Cancelling Headphones", "Audio",       3200.0,  30),
        ("Bluetooth Speaker",           "Audio",       1450.0,  60),
        ("27-inch Monitor",             "Displays",    6500.0,  15),
        ("Laptop Stand",                "Accessories", 620.0,   75),
        ("HD Webcam",                   "Peripherals", 1100.0,  0),
    ]

    cursor.executemany(
        "INSERT INTO PRODUCTS (name, category, price, stock) VALUES (?, ?, ?, ?)",
        products
    )

    prices = {pid: p[2] for pid, p in enumerate(products, start=1)}

    # (customer_id, product_id, quantity, status, days_ago)
    orders_data = [
        # VIP: repeated orders
        (1, 6, 1, "Delivered", 45), (1, 4, 1, "Delivered", 28),
        (1, 2, 1, "Delivered", 12), (1, 1, 2, "Pending",    1),
        (3, 5, 2, "Delivered", 38), (3, 7, 1, "Returned",  21),
        (3, 4, 1, "Pending",    2),
        (7, 2, 1, "Delivered", 33), (7, 6, 1, "Delivered", 15),
        (7, 3, 2, "Cancelled",  6),
        (12, 4, 1, "Delivered", 19), (12, 5, 1, "Pending",  0),
        # Standard: two orders
        (2, 1, 1, "Delivered", 40), (2, 7, 2, "Delivered",  9),
        (6, 3, 1, "Delivered", 31), (6, 5, 1, "Cancelled",  4),
        # Standard: one order
        (4, 8, 1, "Returned",  26),
        (5, 1, 3, "Delivered", 17),
        (8, 7, 1, "Pending",    3),
        (9, 2, 1, "Delivered", 52),
        (11, 8, 1, "Delivered", 23),
        (14, 1, 2, "Delivered",  8),
        # Customers 10, 13, 15: no orders
    ]

    today = date.today()
    orders = []
    for customer_id, product_id, quantity, status, days_ago in orders_data:
        total = round(prices[product_id] * quantity, 2)
        order_date = (today - timedelta(days=days_ago)).isoformat()
        orders.append((customer_id, product_id, quantity, total, status, order_date))

    cursor.executemany(
        """INSERT INTO ORDERS
           (customer_id, product_id, quantity, total_amount, status, order_date)
           VALUES (?, ?, ?, ?, ?, ?)""",
        orders
    )

    conn.commit()

    tables = ["CUSTOMERS", "PRODUCTS", "ORDERS"]
    print("\nDatabase Summary")
    print("-" * 30)
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        row_count = cursor.fetchone()[0]
        print(f"{table}: {row_count} rows")
    print("-" * 30)

    conn.close()


if __name__ == "__main__":
    setup_database()
