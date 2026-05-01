import requests
import os
from dotenv import load_dotenv
from db import get_connection

load_dotenv() 


conn = get_connection()
cursor = conn.cursor()

users_url = os.getenv("USERS_URL")

users = requests.get(users_url).json()

for u in users:
    try:
        cursor.execute("""
            INSERT INTO users (id, name, email, phone, city, company_name)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (
            u["id"],
            u["name"],
            u["email"],
            u["phone"],
            u["address"]["city"],
            u["company"]["name"]
        ))
    except Exception as e:
        print("User insert error:", e)

conn.commit()

print("\n USERS SORTED BY NAME")

cursor.execute("SELECT * FROM users ORDER BY name ASC")
for row in cursor.fetchall():
    print(row)

print("\n CITIES WITH MULTIPLE USERS")

cursor.execute("""
SELECT city, COUNT(*) 
FROM users 
GROUP BY city 
HAVING COUNT(*) > 1
""")

import json

for row in cursor.fetchall():
    print(json.dumps({
        "id": row[0],
        "user_id": row[1],
        "title": row[2],
        "body": row[3]
    }, indent=2))


posts_url = os.getenv("POSTedS_URL")
posts = requests.get(posts_url).json()

for p in posts:
    try:
        if p["userId"] in [1, 2, 3]:
            cursor.execute("""
                INSERT INTO posts (id, user_id, title, body)
                VALUES (%s, %s, %s, %s)
            """, (
                p["id"],
                p["userId"],
                p["title"],
                p["body"]
            ))
    except Exception as e:
        print("Post error:", e)

conn.commit()

cursor.close()
conn.close()