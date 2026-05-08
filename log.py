import mysql.connector
import urllib.request
import json
from datetime import datetime

API_URL = "https://jsonplaceholder.typicode.com/posts"

try:
   
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="monitor_db"
    )

    cursor = conn.cursor()

 
    try:
        with urllib.request.urlopen(API_URL) as response:
            data = response.read()
            posts_data = json.loads(data.decode("utf-8"))
    except Exception as e:
        print("API Error:", e)
        posts_data = []

    
    cursor.execute("SELECT COUNT(*) FROM posts")
    count = cursor.fetchone()[0]


    
    if count == 0:
        print("\nFirst run detected: inserting all posts...\n")

        for post in posts_data:
            cursor.execute(
                "INSERT INTO posts (id, userId, title, body) VALUES (%s, %s, %s, %s)",
                (post["id"], post["userId"], post["title"], post["body"])
            )

            cursor.execute(
                "INSERT INTO change_log (post_id, change_type, old_title, new_title) VALUES (%s, %s, %s, %s)",
                (post["id"], "NEW", None, post["title"])
            )

        conn.commit()
        print("Initial data inserted successfully.")

    
    
    else:
        print("\nChecking for changes...\n")

        for post in posts_data:
            cursor.execute("SELECT title FROM posts WHERE id = %s", (post["id"],))
            result = cursor.fetchone()

            if result:
                stored_title = result[0]
                api_title = post["title"]

               
                
                if stored_title != api_title:
                    print(f"Change detected in post {post['id']}")

                    cursor.execute(
                        "UPDATE posts SET title=%s, body=%s WHERE id=%s",
                        (api_title, post["body"], post["id"])
                    )

                    cursor.execute(
                        "INSERT INTO change_log (post_id, change_type, old_title, new_title) VALUES (%s, %s, %s, %s)",
                        (post["id"], "MODIFIED", stored_title, api_title)
                    )

        conn.commit()

   
   
    print("\n--- Post Count Per User ---")

    cursor.execute("""
        SELECT userId, COUNT(*) 
        FROM posts 
        GROUP BY userId
    """)

    for row in cursor.fetchall():
        print(row)

    
    
    print("\n--- Change Log (Latest Run) ---")

    cursor.execute("""
        SELECT post_id, change_type, old_title, new_title, changed_at
        FROM change_log
        ORDER BY changed_at DESC
        LIMIT 10
    """)

    for row in cursor.fetchall():
        print(row)

    
   
    print("\n--- User with Most Changes ---")

    cursor.execute("""
        SELECT p.userId, COUNT(c.log_id) AS changes
        FROM change_log c
        JOIN posts p ON c.post_id = p.id
        GROUP BY p.userId
        ORDER BY changes DESC
        LIMIT 1
    """)

    for row in cursor.fetchall():
        print(row)

except mysql.connector.Error as err:
    print("Database Error:", err)
    if conn:
        conn.rollback()

except Exception as e:
    print("General Error:", e)

finally:
    if 'cursor' in locals():
        cursor.close()
    if 'conn' in locals() and conn.is_connected():
        conn.close()
        print("\nConnection closed.")