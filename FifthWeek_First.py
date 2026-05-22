import pandas as pd
import urllib.request
import urllib.error
import json
import mysql.connector
import time

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="etl_db"
)

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS unified_users (
    id INT,
    name VARCHAR(255),
    username VARCHAR(255),
    email VARCHAR(255) UNIQUE,
    city VARCHAR(255),
    source VARCHAR(50)
)
""")

conn.commit()

def fetch_api_data(url, retries=3, delay=2):

    for attempt in range(retries):

        try:
            with urllib.request.urlopen(url, timeout=5) as response:

                if response.status != 200:
                    raise Exception(response.status)

                return json.loads(response.read().decode())

        except Exception:
            time.sleep(delay)

    return []

users_url = "https://jsonplaceholder.typicode.com/users"

users_data = fetch_api_data(users_url)

api_df = pd.json_normalize(users_data)

api_df = api_df[["id", "name", "username", "email", "address.city"]]

api_df.rename(columns={"address.city": "city"}, inplace=True)

api_df["source"] = "API"

api_df["email"] = api_df["email"].str.lower().str.strip()

csv_df = pd.read_csv("messy_users.csv")

csv_df["source"] = "CSV"

csv_df["email"] = csv_df["email"].str.lower().str.strip()

merged_df = pd.merge(
    api_df,
    csv_df,
    on="email",
    how="outer",
    suffixes=("_api", "_csv")
)

merged_df["name"] = merged_df["name_api"].combine_first(merged_df["name_csv"])
merged_df["username"] = merged_df["username_api"].combine_first(merged_df["username_csv"])
merged_df["city"] = merged_df["city_api"].combine_first(merged_df["city_csv"])
merged_df["id"] = merged_df["id_api"].combine_first(merged_df["id_csv"])
merged_df["source"] = merged_df["source_api"].combine_first(merged_df["source_csv"])

final_df = merged_df[["id", "name", "username", "email", "city", "source"]].copy()

final_df.fillna({
    "name": "Unknown",
    "username": "unknown_user",
    "city": "Unknown City"
}, inplace=True)

final_df.drop_duplicates(inplace=True)

final_df["name"] = final_df["name"].str.title().str.strip()
final_df["city"] = final_df["city"].str.title().str.strip()
final_df["email"] = final_df["email"].str.lower().str.strip()

final_df["id"] = pd.to_numeric(final_df["id"], errors="coerce")

final_df = final_df[(final_df["id"] > 0) & (final_df["id"] < 10000)]

final_df.to_csv("final_unified_users.csv", index=False)

insert_query = """
INSERT IGNORE INTO unified_users
(id, name, username, email, city, source)
VALUES (%s, %s, %s, %s, %s, %s)
"""

for row in final_df.itertuples(index=False):
    cursor.execute(insert_query, tuple(row))

conn.commit()

cursor.execute("SELECT * FROM unified_users")
for row in cursor.fetchall():
    print(row)

cursor.close()
conn.close()