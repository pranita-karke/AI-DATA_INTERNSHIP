import requests
import csv
import os
from dotenv import load_dotenv


load_dotenv()

lat = os.getenv("LAT")
lon = os.getenv("LON")
url = os.getenv("BASE_URL") 

url = "https://api.open-meteo.com/v1/forecast"

params = {
    "latitude": lat,
    "longitude": lon,
    "daily": "temperature_2m_max",
    "timezone": "auto"
}

response = requests.get(url, params=params)
data = response.json()

dates = data["daily"]["time"]
temps = data["daily"]["temperature_2m_max"]

with open("weather.csv", "w", newline="") as file:
    writer = csv.writer(file)
    writer.writerow(["Date", "Max Temperature"])
    
    for date, temp in zip(dates, temps):
        writer.writerow([date, temp])

print("CSV file saved as weather.csv")

max_temp = max(temps)
min_temp = min(temps)

max_day = dates[temps.index(max_temp)]
min_day = dates[temps.index(min_temp)]

print(f"Hottest Day: {max_day} ({max_temp}°C)")
print(f"Coldest Day: {min_day} ({min_temp}°C)")

with open("summary.txt", "w") as f:
    f.write("Weather Summary\n")
    f.write(f"Hottest Day: {max_day} ({max_temp}°C)\n")
    f.write(f"Coldest Day: {min_day} ({min_temp}°C)\n")

print("Summary saved to summary.txt")