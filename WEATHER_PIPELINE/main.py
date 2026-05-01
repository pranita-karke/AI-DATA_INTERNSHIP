import requests
import os
from dotenv import load_dotenv
from db import get_connection

load_dotenv() 

conn = get_connection()
cursor = conn.cursor()

cities = {
    "Kathmandu": (27.7172, 85.3240),
    "Tokyo": (35.6762, 139.6503),
    "Seoul": (37.5665, 126.9780)
}

API_URL = os.getenv("Metro_URL")

for city, (lat, lon) in cities.items():
    response = requests.get(API_URL, params={
        "latitude": lat,
        "longitude": lon,
        "daily": ["temperature_2m_max", "temperature_2m_min"],
        "timezone": "auto"
    }).json()

    dates = response["daily"]["time"]
    max_temps = response["daily"]["temperature_2m_max"]
    min_temps = response["daily"]["temperature_2m_min"]

    for i in range(7):
        cursor.execute("""
            INSERT INTO forecasts (city, date, max_temp, min_temp)
            VALUES (%s, %s, %s, %s)
        """, (
            city,
            dates[i],
            max_temps[i],
            min_temps[i]
        ))

conn.commit()

print("\n CITY WITH HIGHEST AVG MAX TEMP")

cursor.execute("""
SELECT city, AVG(max_temp) AS avg_temp
FROM forecasts
GROUP BY city
ORDER BY avg_temp DESC
LIMIT 1
""")

top_city = cursor.fetchone()
print(top_city)

print("\n HOTTEST DAY OVERALL")

cursor.execute("""
SELECT city, date, max_temp
FROM forecasts
ORDER BY max_temp DESC
LIMIT 1
""")

print(cursor.fetchone())

print("\n HIGH TEMPERATURE DIFFERENCE DAYS")

cursor.execute("""
SELECT city, date, (max_temp - min_temp) AS diff
FROM forecasts
WHERE (max_temp - min_temp) > 10
""")

diff_rows = cursor.fetchall()

for row in diff_rows:
    print(row)

with open("summary.txt", "w") as f:
    f.write("WEATHER ANALYSIS REPORT\n\n")

    f.write(f"Top City: {top_city}\n\n")

    cursor.execute("""
        SELECT city, date, max_temp
        FROM forecasts
        ORDER BY max_temp DESC
        LIMIT 1
    """)
    hottest = cursor.fetchone()
    f.write(f"Hottest Day: {hottest}\n\n")

    f.write("High Temp Difference Days:\n")
    for row in diff_rows:
        f.write(str(row) + "\n")

cursor.close()
conn.close()