import requests

date = "20240101"
url = f"https://www.omie.es/es/file-download?parents=marginalpdbc&filename=marginalpdbc_{date}.1"
response = requests.get(url)
print(response.status_code)
print(response.text[:200])  

path = f"data/raw/marginalpdbc_{date}.1"
with open(path, "wb") as f:
    f.write(response.content)
print(f"Saved: {path}")