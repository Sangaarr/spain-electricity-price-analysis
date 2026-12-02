import requests
import os
import time 


for year in range(2022, 2026):
    filename = f"MIBGAS_Data_{year}.xlsx"
    path = f"data/raw/{filename}"
    
    if os.path.exists(path):
        print(f"Already downloaded: {filename}")
        continue 
     
    url = f"https://www.mibgas.es/es/file-access/MIBGAS_Data_{year}.xlsx?path=AGNO_{year}/XLS"
    response = requests.get(url)
    time.sleep(1)
    
    if response.status_code == 200:
 
        with open(path, "wb") as f:
            f.write(response.content)
        print(f"Saved: {path}")
    else:
        print(f"Failed: {filename}, Status code: {response.status_code}")