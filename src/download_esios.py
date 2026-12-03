import os
import requests
import time
import pandas as pd
from dotenv import load_dotenv



load_dotenv(".env")
token = os.getenv("ESIOS_TOKEN")

headers = {
    "Accept": "application/json; application/vnd.esios-api-v1+json",
    "Content-Type": "application/json",
    "x-api-key": token,
}


indicators = [1293, 551, 1295, 1294, 552]
months = pd.date_range("2022-01-01", "2025-12-01", freq="MS")


for indicator in indicators:
    for month in months:
        month_end = month + pd.offsets.MonthEnd(0)
        start = month.strftime("%Y-%m-%d" + "T00:00:00")
        end = month_end.strftime("%Y-%m-%d" + "T23:59:59")
        path = f"data/raw/esios_{indicator}_{month.strftime('%Y-%m')}.json"


        if os.path.exists(path):
            print(f"Already downloaded: {path}")
            continue


        url = f"https://api.esios.ree.es/indicators/{indicator}?start_date={start}&end_date={end}"
        try: 
            response = requests.get(url, headers=headers, timeout=30)
        except requests.exceptions.RequestException as e:
            print(f"Connection error: {path} {e}")
            continue 
        if response.status_code == 200:

            with open(path, "wb") as f:
                f.write(response.content)
            print(f"Saved: {path}")
        else:
            print(f"Error, {response.status_code} {path}")


        time.sleep(1)
    
