import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="your_password",
        database="library_db"
    )

    cursor = conn.cursor()

    def print_results(title, query):
        print("\n" + "="*50)
        print(title)
        print("="*50)

        cursor.execute(query)
        rows = cursor.fetchall()

        if cursor.description:
            columns = [col[0] for col in cursor.description]

            for row in rows:
                for col, val in zip(columns, row):
                    print(f"{col}: {val}")
                print("-"*30)

    # Query 1
    print_results(
        "Books after 2000 (Highest Rated First)",
        "SELECT * FROM books WHERE year > 2000 ORDER BY rating DESC"
    )

    # Query 2
    print_results(
        "Fiction Books with Rating > 4.0",
        "SELECT * FROM books WHERE genre='Fiction' AND rating > 4.0"
    )

    # Query 3
    cursor.execute("SELECT AVG(rating) FROM books")
    avg = cursor.fetchone()[0]
    print("\nAverage Rating:", round(avg, 2))

    # Query 4
    cursor.execute("SELECT genre, COUNT(*) FROM books GROUP BY genre")
    print("\nBooks per Genre:")
    for genre, count in cursor.fetchall():
        print(f"{genre}: {count} books")

except Exception as e:
    print("Error:", e)

finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()