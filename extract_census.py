import requests
import snowflake.connector
from dotenv import load_dotenv
import os

load_dotenv()

conn = snowflake.connector.connect(
    account=os.getenv('SNOWFLAKE_ACCOUNT'),
    user=os.getenv('SNOWFLAKE_USER'),
    password=os.getenv('SNOWFLAKE_PASSWORD'),
    database=os.getenv('SNOWFLAKE_DATABASE'),
    schema=os.getenv('SNOWFLAKE_SCHEMA')
)

cursor = conn.cursor()

# Census API - Population and Income and Rent
url = "https://api.census.gov/data/2023/acs/acs1"
params = {
    "get": "NAME,B01003_001E,B19013_001E,B25064_001E,B23025_005E,B23025_002E,B25077_001E",
    "for": "place:*",
    "key": os.getenv('CENSUS_API_KEY')
}

response = requests.get(url, params=params)
data = response.json()

# after the print statements add this:

rows_to_insert = []

for row in data[1:]:
    city_name = row[0]
    population = int(row[1]) if row[1] else None
    income = float(row[2]) if row[2] else None
    rent = float(row[3]) if row[3] else None
    unemployed = int(row[4]) if row[4] else None
    labor_force = int(row[5]) if row[5] else None
    home_value = float(row[6]) if row[6] else None
    state_code = row[7]
    
    rows_to_insert.append((city_name, state_code, income, rent, 2023, population, unemployed, labor_force, home_value))

cursor.executemany("""
    INSERT INTO raw.city_income_rent
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
""", rows_to_insert)

conn.commit()
print("Census data loaded into Snowflake!")
conn.close()