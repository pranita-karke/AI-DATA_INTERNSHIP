import os
import requests
from dotenv import load_dotenv

load_dotenv()

# Get API URL from .env
url = os.getenv("API_URL")

try:
    response = requests.get(url)

    # Check if request was successful
    if response.status_code == 200:
        users = response.json()

        print("\nUser Details:\n")

        for user in users:
            name = user.get("name")
            email = user.get("email")
            city = user.get("address", {}).get("city")

            print(f"Name : {name}")
            print(f"Email: {email}")
            print(f"City : {city}")
            print("-" * 30)

    else:
        print(f"Failed to fetch data. Status code: {response.status_code}")

except Exception as e:
    print("Error occurred:", e)