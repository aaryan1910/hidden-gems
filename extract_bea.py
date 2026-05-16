import requests
import snowflake.connector
import os
from dotenv import load_dotenv

load_dotenv()

BEA_API_KEY = os.getenv('BEA_API_KEY')

conn = snowflake.connector.connect(
    account=os.getenv('SNOWFLAKE_ACCOUNT'),
    user=os.getenv('SNOWFLAKE_USER'),
    password=os.getenv('SNOWFLAKE_PASSWORD'),
    database=os.getenv('SNOWFLAKE_DATABASE'),
    schema=os.getenv('SNOWFLAKE_SCHEMA')
)

cursor = conn.cursor()

def get_rpp(line_code):
    url = "https://apps.bea.gov/api/data"
    params = {
        "UserID": BEA_API_KEY,
        "method": "GetData",
        "datasetname": "Regional",
        "TableName": "MARPP",
        "LineCode": line_code,
        "GeoFips": "MSA",
        "Year": "2023",
        "ResultFormat": "JSON"
    }
    response = requests.get(url, params=params)
    return response.json()['BEAAPI']['Results']['Data']

# Pull all three line codes
all_items = get_rpp(1)
goods = get_rpp(2)
other_services = get_rpp(4)

# Build a dictionary keyed by GeoFips for easy lookup
goods_dict = {row['GeoFips']: float(row['DataValue']) for row in goods}
services_dict = {row['GeoFips']: float(row['DataValue']) for row in other_services}

# Combine into rows
rows_to_insert = []
for row in all_items:
    geo_fips = row['GeoFips']
    city_name = row['GeoName']
    all_items_val = float(row['DataValue'])
    goods_val = goods_dict.get(geo_fips)
    services_val = services_dict.get(geo_fips)
    rows_to_insert.append((city_name, geo_fips, all_items_val, goods_val, services_val, 2023))

cursor.executemany("""
    INSERT INTO raw.city_price_parity
    VALUES (%s, %s, %s, %s, %s, %s)
""", rows_to_insert)

conn.commit()
print(f"Loaded {len(rows_to_insert)} metro price parity rows into Snowflake!")
conn.close()