import requests
import os
from dotenv import load_dotenv

load_dotenv()
FBI_API_KEY = os.getenv('FBI_API_KEY')

# This is the verified endpoint syntax for fetching state-level data
url = "https://api.usa.gov/crime/fbi/sapi/api/agencies"
params = {
    "api_key": FBI_API_KEY,
    "stateOffice": "LA"  # Filter to Louisiana agencies specifically
}

print("Attempting connection to FBI CDE API...")
response = requests.get(url, params=params)

print(f"Status Code: {response.status_code}")

if response.status_code == 200:
    data = response.json()
    # Check what key houses the array (usually 'results' or the root itself)
    if isinstance(data, dict):
        print(f"API Keys returned: {list(data.keys())}")
        if 'results' in data and len(data['results']) > 0:
            print("\nSuccessfully found agencies! Sample:")
            print(data['results'][0])
        else:
            print("\nResponse structure:", str(data)[:300])
    elif isinstance(data, list):
        print(f"Returned a list of {len(data)} items. Sample:")
        print(data[0])
else:
    print("\nHeaders back from server:", response.headers)
    print("\nRaw Text Response:")
    print(response.text[:500])