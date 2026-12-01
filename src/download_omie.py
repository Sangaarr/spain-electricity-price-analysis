import requests
import pandas as pd
import time     

dates = pd.date_range(start="2027-01-01", end= "2027-01-02", freq="D")

for day in dates:
    date = day.strftime("%Y%m%d")
    
    url = f"https://www.omie.es/es/file-download?parents=marginalpdbc&filename=marginalpdbc_{date}.1"
    response = requests.get(url)
    if response.status_code == 200:
        path = f"data/raw/marginalpdbc_{date}.1"
        with open(path, "wb") as f:
            f.write(response.content)
        print(f"Saved: {path}")
    else:     
        print(f"Failed: {date} (status {response.status_code})")
    time.sleep(1)

