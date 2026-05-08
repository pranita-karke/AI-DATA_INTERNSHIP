import requests
import mysql.connector
import csv
import os

from dotenv import load_dotenv
from datetime import datetime

load_dotenv()

API_URL = os.getenv("FIFTH_POSTS_URL")

if not API_URL:
    print("ENV ERROR: FIFTH_POSTS_URL not found.")
    exit()

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "",
    "database": "capstone_db"
}

CSV_FILE = "report_output.csv"
TEXT_FILE = "report_summary.txt"


def fetch_data():

    try:

        print("Fetching data from API...")

        response = requests.get(API_URL, timeout=10)

        response.raise_for_status()

        data = response.json()

        if not isinstance(data, list):
            print("API ERROR: Expected list data.")
            return []

        print(f"Fetched {len(data)} records successfully.\n")

        return data

    except requests.exceptions.Timeout:
        print("API ERROR: Request timed out.")
        return []

    except requests.exceptions.ConnectionError:
        print("API ERROR: Connection failed.")
        return []

    except requests.exceptions.HTTPError as e:
        print("API ERROR:", e)
        return []

    except requests.exceptions.RequestException as e:
        print("API ERROR:", e)
        return []


def connect_db():

    try:

        conn = mysql.connector.connect(
            host=DB_CONFIG["host"],
            user=DB_CONFIG["user"],
            password=DB_CONFIG["password"]
        )

        cursor = conn.cursor()

        cursor.execute("CREATE DATABASE IF NOT EXISTS capstone_db")

        conn.database = DB_CONFIG["database"]

        print("Database connected successfully.\n")

        return conn, cursor

    except mysql.connector.Error as e:
        print("DATABASE CONNECTION ERROR:", e)
        return None, None


def create_table(cursor):

    try:

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id INT PRIMARY KEY,
                user_id INT,
                title VARCHAR(255),
                body TEXT,
                fetched_at DATETIME
            )
        """)

        print("Table ready.\n")

    except mysql.connector.Error as e:
        print("TABLE CREATION ERROR:", e)


def store_data(cursor, conn, data):

    if not data:
        print("No data to store.\n")
        return

    try:

        insert_query = """
            INSERT INTO posts (
                id,
                user_id,
                title,
                body,
                fetched_at
            )
            VALUES (%s, %s, %s, %s, %s)

            ON DUPLICATE KEY UPDATE
            title = VALUES(title),
            body = VALUES(body)
        """

        records = []

        for item in data:

            records.append((
                item.get("id"),
                item.get("userId"),
                item.get("title"),
                item.get("body"),
                datetime.now()
            ))

        cursor.executemany(insert_query, records)

        conn.commit()

        print(f"{cursor.rowcount} rows inserted/updated.\n")

    except mysql.connector.Error as e:

        conn.rollback()

        print("DATA INSERT ERROR:", e)


def run_reports(cursor):

    report_results = {}

    try:

        print("REPORT 1: Total Posts")

        cursor.execute("""
            SELECT COUNT(*) FROM posts
        """)

        total_posts = cursor.fetchone()[0]

        print("Total Posts:", total_posts)
        print()

        report_results["Total Posts"] = total_posts

        print("REPORT 2: Posts Per User")

        cursor.execute("""
            SELECT user_id,
                   COUNT(*) AS total_posts
            FROM posts
            GROUP BY user_id
            ORDER BY total_posts DESC
        """)

        posts_per_user = cursor.fetchall()

        for row in posts_per_user:
            print(f"User {row[0]} -> {row[1]} posts")

        print()

        report_results["Posts Per User"] = posts_per_user

        print("REPORT 3: Longest Titles")

        cursor.execute("""
            SELECT id,
                   title,
                   LENGTH(title) AS title_length
            FROM posts
            ORDER BY title_length DESC
            LIMIT 5
        """)

        longest_titles = cursor.fetchall()

        for row in longest_titles:
            print(f"Post ID {row[0]} -> {row[2]} characters")

        print()

        report_results["Longest Titles"] = longest_titles

        return report_results

    except mysql.connector.Error as e:
        print("REPORT ERROR:", e)
        return {}


def export_csv(report_data):

    try:

        if "Posts Per User" not in report_data:
            print("CSV EXPORT ERROR: No report data.")
            return

        with open(
            CSV_FILE,
            mode="w",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.writer(file)

            writer.writerow(["User ID", "Total Posts"])

            for row in report_data["Posts Per User"]:
                writer.writerow(row)

        print(f"CSV exported successfully -> {CSV_FILE}\n")

    except PermissionError:
        print("CSV EXPORT ERROR: File is open.")

    except Exception as e:
        print("CSV EXPORT ERROR:", e)


def export_text(report_data):

    try:

        with open(TEXT_FILE, "w", encoding="utf-8") as file:

            file.write("CAPSTONE SYSTEM REPORT\n")
            file.write("=" * 40 + "\n\n")

            file.write(
                f"Total Posts: "
                f"{report_data.get('Total Posts', 0)}\n\n"
            )

            file.write("Posts Per User:\n")

            for row in report_data.get("Posts Per User", []):
                file.write(
                    f"User {row[0]} -> {row[1]} posts\n"
                )

            file.write("\nTop 5 Longest Titles:\n")

            for row in report_data.get("Longest Titles", []):
                file.write(
                    f"Post ID {row[0]} "
                    f"-> {row[2]} characters\n"
                )

        print(f"Text report exported -> {TEXT_FILE}\n")

    except PermissionError:
        print("TEXT EXPORT ERROR: File is open.")

    except Exception as e:
        print("TEXT EXPORT ERROR:", e)


def main():

    try:

        data = fetch_data()

        conn, cursor = connect_db()

        if conn is None or cursor is None:
            print("System stopped.")
            return

        create_table(cursor)

        store_data(cursor, conn, data)

        reports = run_reports(cursor)

        export_csv(reports)

        export_text(reports)

        cursor.close()
        conn.close()

        print("System completed successfully.")

    except Exception as e:
        print("SYSTEM ERROR:", e)


if __name__ == "__main__":
    main()