import requests
import pandas as pd
import time 
import os     
import zipfile
import glob

dates = pd.date_range(start="2023-01-01", end= "2025-12-31", freq="D")

for day in dates:
    date = day.strftime("%Y%m%d")
    
    if glob.glob(f"data/raw/marginalpdbc_{date}.*"):
       print(f"Skipped: {date}")    
    else:
        for version in range(1, 6):
            filename = f"marginalpdbc_{date}.{version}"
            url = f"https://www.omie.es/es/file-download?parents=marginalpdbc&filename={filename}"
            response = requests.get(url)
            time.sleep(0.5)
            if response.status_code == 200:
                version_path = f"data/raw/{filename}"
                with open(version_path, "wb") as f:
                    f.write(response.content)
                print(f"Saved: {version_path}")
                break
        else:
            print(f"Failed: {date} (no version 1-5 found)")
        
        
year = "2022"
zip_url = f"https://www.omie.es/es/file-download?parents=marginalpdbc&filename=marginalpdbc_{year}.zip"
zip_path = f"data/raw/marginalpdbc_{year}.zip"

if not os.path.exists(zip_path): 
    zip_response = requests.get(zip_url)
    if zip_response.status_code == 200:
        with open(zip_path, "wb") as f:
            f.write(zip_response.content)
        print(f"Saved: {zip_path}")
    else:
        print(f"Failed: {year} zip (Status {zip_response.status_code})")
        
zipfile.ZipFile(zip_path).extractall("data/raw")
