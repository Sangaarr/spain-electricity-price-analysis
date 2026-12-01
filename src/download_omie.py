import requests
import pandas as pd
import time 
import os     

dates = pd.date_range(start="2024-01-01", end= "2024-01-10", freq="D")

for day in dates:
    date = day.strftime("%Y%m%d")
    path = f"data/raw/marginalpdbc_{date}.1"
    
    if os.path.exists(path):
        print(f"skipped: {path}")
    else:
    
        url = f"https://www.omie.es/es/file-download?parents=marginalpdbc&filename=marginalpdbc_{date}.1"
        response = requests.get(url)
        if response.status_code == 200:
            with open(path, "wb") as f:
                f.write(response.content)
            print(f"Saved: {path}")
        else:     
            print(f"Failed: {date} (status {response.status_code})")
        time.sleep(1)

