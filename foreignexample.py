import mysql.connector
import csv
from datetime import date
import random

try:
    # -------------------------
    # CONNECT TO MYSQL
    # -------------------------
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="your_password",
        database="store_db"
    )

    cursor = conn.cursor()

    # -------------------------
    # INSERT CUSTOMERS (NO DUPLICATES)
    # -------------------------
    customers = [
        ("Restra", "Kathmandu"),
        ("Binal", "Bhaktapur"),
        ("Celsie", "Lalitpur"),
        ("Daniel", "Dolakha"),
        ("Elise", "Kathmandu"),
        ("Franky", "Pokhara"),
        ("Goro", "Lalitpur"),
        ("Hana", "Bhaktapur"),
        ("Seter", "Chitwan"),
        ("Jackline", "Chitwan")
    ]

    cursor.executemany(
        "INSERT IGNORE INTO customers (name, city) VALUES (%s, %s)",
        customers
    )

    # -------------------------
    # INSERT PRODUCTS (NO DUPLICATES)
    # -------------------------
    products = [
        ("Laptop", 600),
        ("Phone", 500),
        ("Tablet", 500),
        ("Game-Console", 150),
        ("Key-Board", 130),
        ("Mouse", 20),
        ("Router", 30),
        ("Charger", 20)
    ]

    cursor.executemany(
        "INSERT IGNORE INTO products (product_name, price) VALUES (%s, %s)",
        products
    )

    conn.commit()

    # -------------------------
    # GET REAL IDS (SAFE)
    # -------------------------
    cursor.execute("SELECT customer_id FROM customers")
    customer_ids = [row[0] for row in cursor.fetchall()]

    cursor.execute("SELECT product_id FROM products")
    product_ids = [row[0] for row in cursor.fetchall()]

    # -------------------------
    # INSERT ORDERS
    # -------------------------
    orders = []

    for _ in range(20):
        customer_id = random.choice(customer_ids)
        product_id = random.choice(product_ids)
        quantity = random.randint(1, 5)
        order_date = date(2026, random.randint(1, 12), random.randint(1, 28))

        orders.append((customer_id, product_id, quantity, order_date))

    cursor.executemany(
        "INSERT INTO orders (customer_id, product_id, quantity, order_date) VALUES (%s, %s, %s, %s)",
        orders
    )

    conn.commit()

    # -------------------------
    # QUERY 1 (FIXED - OPTION 3)
    # -------------------------
    print("\n--- Total Money Spent Per Customer ---")

    query1 = """
    SELECT c.customer_id, c.name, SUM(p.price * o.quantity) AS total_spent
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN products p ON o.product_id = p.product_id
    GROUP BY c.customer_id, c.name
    ORDER BY total_spent DESC;
    """

    cursor.execute(query1)
    result1 = cursor.fetchall()

    for row in result1:
        print(row)

    # -------------------------
    # QUERY 2
    # -------------------------
    print("\n--- Most Ordered Product ---")

    query2 = """
    SELECT p.product_name, SUM(o.quantity) AS total_quantity
    FROM orders o
    JOIN products p ON o.product_id = p.product_id
    GROUP BY p.product_id
    ORDER BY total_quantity DESC
    LIMIT 1;
    """

    cursor.execute(query2)
    for row in cursor.fetchall():
        print(row)

    # -------------------------
    # QUERY 3
    # -------------------------
    print("\n--- Customers With More Than 2 Orders ---")

    query3 = """
    SELECT c.customer_id, c.name, COUNT(o.order_id) AS total_orders
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    GROUP BY c.customer_id, c.name
    HAVING COUNT(o.order_id) > 2;
    """

    cursor.execute(query3)
    for row in cursor.fetchall():
        print(row)

    # -------------------------
    # QUERY 4
    # -------------------------
    print("\n--- Average Order Value Per City ---")

    query4 = """
    SELECT c.city, AVG(p.price * o.quantity) AS avg_order_value
    FROM orders o
    JOIN customers c ON o.customer_id = c.customer_id
    JOIN products p ON o.product_id = p.product_id
    GROUP BY c.city;
    """

    cursor.execute(query4)
    for row in cursor.fetchall():
        print(row)

    # -------------------------
    # EXPORT CSV
    # -------------------------
    with open("revenue_report.csv", "w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["Customer ID", "Customer Name", "Total Spent"])

        for row in result1:
            writer.writerow(row)

    print("\nCSV file 'revenue_report.csv' created successfully!")

# -------------------------
# ERROR HANDLING
# -------------------------
except mysql.connector.Error as err:
    print("Database Error:", err)
    if conn:
        conn.rollback()

except Exception as e:
    print("General Error:", e)

# -------------------------
# CLEANUP
# -------------------------
finally:
    if 'cursor' in locals():
        cursor.close()
    if 'conn' in locals() and conn.is_connected():
        conn.close()
        print("Database connection closed.")