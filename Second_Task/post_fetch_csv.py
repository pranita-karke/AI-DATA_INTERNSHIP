import os
import requests
import csv
from dotenv import load_dotenv

load_dotenv()

API_URL = os.getenv("POSTS_URL")

original_file = "posts.csv"
filtered_file = "filtered_posts.csv"

try:
    response = requests.get(API_URL)

    if response.status_code == 200:
        posts = response.json()

        with open(original_file, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["id", "title", "body"])
            writer.writeheader()

            for post in posts:
                writer.writerow({
                    "id": post["id"],
                    "title": post["title"],
                    "body": post["body"]
                })

        print("Posts saved to posts.csv")

        with open(original_file, mode="r", encoding="utf-8") as file:
            reader = csv.DictReader(file)

            filtered_posts = []

            for row in reader:
                title = row["title"]
                word_count = len(title.split())

                if word_count > 5:
                    filtered_posts.append(row)

        with open(filtered_file, mode="w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=["id", "title", "body"])
            writer.writeheader()
            writer.writerows(filtered_posts)

        print("Filtered posts saved to filtered_posts.csv")

    else:
        print("Failed to fetch data. Status code:", response.status_code)

except Exception as e:
    print("Error occurred:", e)