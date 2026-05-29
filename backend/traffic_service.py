import requests
import os
TOMTOM_API_KEY = os.getenv("TOMTOM_API_KEY")

def get_traffic_data(lat,lon):
    if lat is None or lon is None:
        return None
    url=("https://api.tomtom.com/traffic/services/4/flowSegmentData/absolute/10/json"
          f"?point={lat},{lon}&key={TOMTOM_API_KEY}"
    )
    response=requests.get(url)
    print("STATUS CODE:",response.status_code)
    print("RESPONSE:",response.text)
    if response.status_code !=200:
        return None
    data=response.json()
    return data
