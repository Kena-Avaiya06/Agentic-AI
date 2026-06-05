import urllib.request
import zipfile
import os
import shutil

url = "https://github.com/kenaavaiya06/AGENTIC-AI/archive/refs/heads/master.zip"
zip_path = "AGENTIC-AI.zip"

print(f"Downloading from {url}...")
urllib.request.urlretrieve(url, zip_path)

print(f"Extracting {zip_path}...")
with zipfile.ZipFile(zip_path, 'r') as zip_ref:
    zip_ref.extractall(".")

print("Extraction complete.")
