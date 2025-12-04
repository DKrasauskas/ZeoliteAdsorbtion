#get data from website-Tin
# Form of the data: 
# 
#
#                   DATA STRUCTURE
# ---------------------------------------------------------------------
#     a    |  b    |  c
#    alpha |  beta | gamma
#    Volume 
#    R_DLS
#    sd_a  |  sd_b |  sd_c
#    Framework density
#    Accessible volume
# ----------------------------------------------------------------------
#  

import os
import requests
import re
import pandas as pd
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed

# Folder management
abspath = os.path.abspath(__file__)
dname = os.path.dirname(abspath)
os.chdir(dname)
os.makedirs("cif_files", exist_ok=True)

# Initialize HTTP session
session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Referer": "IZA-SC chemical search"
})

# ----------------- YOUR SELECTIONS  -----------------
present_fw = ["Si"]
absent_fw  = ["Al", "P", "Ge","B","Mg","Zn","Ga","Co","Be"]
fw_elements = ["Si","Al","P","Ge","B","Mg","Zn","Ga","Co","Be"]

non_fw_elements = ["H", "Na", "K", "Rb", "Cs","Mg","Ca","OSDA"]
present_non_fw = []
absent_non_fw  = ["H", "Na", "K", "Rb", "Cs","Mg","Ca","OSDA"]

ratio = ""
molecule = ""

# Build search FORM payload
form_data = {}
for el in fw_elements:
    form_data[f"{el}_op"] = "eq" if el in present_fw else "neq" if el in absent_fw else ""

for el in non_fw_elements:
    form_data[f"{el}_op"] = "eq" if el in present_non_fw else "neq" if el in absent_non_fw else ""

form_data.update({
    "mol_op": "=",
    "molecule": molecule,
    "Si_Al_op": "gt",
    "Si_Al_ratio": ratio,
    "Order_by": "STC",
    "asc_desc": "ASC",
    "sub": "Search"
})

# Submit search FORM
search_url = "https://europe.iza-structure.org/IZA-SC/search-results_chem.php"
print("Submitting selection form...")
response = session.post(search_url, data=form_data)
soup = BeautifulSoup(response.text, "lxml")

# Extract links from 1st column
first_col_links = [a["href"] for a in soup.select("table tr td:first-child a[href]")]

# -------- Deduplicate links by framework name --------
seen_frameworks = set()
filtered_links = []
for link in first_col_links:
    fw_name = link.rstrip("/").split("-")[-1]
    if fw_name not in seen_frameworks:
        seen_frameworks.add(fw_name)
        filtered_links.append(link)

print(f"{len(filtered_links)} unique frameworks found (duplicate links skipped)")

# -------- Scraping functions --------
def grab(pattern, txt):
    m = re.search(pattern, txt, flags=re.DOTALL)
    return float(m.group(1)) if m else None

def grab_str(pattern, txt):
    m = re.search(pattern, txt, flags=re.DOTALL)
    return m.group(1).strip() if m else None

def download_cif(structure_name, cif_url):
    filename = f"cif_files/{structure_name.replace('/', '_')}.cif"
    try:
        r = session.get(cif_url)
        if r.status_code == 200:
            with open(filename, "wb") as f:
                f.write(r.content)
            return filename
        return None
    except:
        return None

def scrape_structure(link):
    full_url = urljoin("https://europe.iza-structure.org/IZA-SC/", link)
    r = session.get(full_url)
    soup = BeautifulSoup(r.text, "lxml")
    txt = soup.get_text(" ", strip=True)

    header_div = soup.find("div", class_="Header2")
    name = header_div.b.text.strip() if (header_div and header_div.b) else link

    cif_tag = soup.find("a", href=re.compile(r"download_cif\.php", re.IGNORECASE))
    cif_url = urljoin("https://europe.iza-structure.org/IZA-SC/", cif_tag["href"]) if cif_tag else None
    cif_file = download_cif(name, cif_url) if cif_url else None

    return {
        "structure": name,
        "a": grab(r"a\s*=\s*([\d.]+)\s*Å", txt),
        "b": grab(r"b\s*=\s*([\d.]+)\s*Å", txt),
        "c": grab(r"c\s*=\s*([\d.]+)\s*Å", txt),
        "alpha": grab(r"α\s*=\s*([\d.]+)°", txt),
        "beta":  grab(r"β\s*=\s*([\d.]+)°", txt),
        "gamma": grab(r"γ\s*=\s*([\d.]+)°", txt),
        "volume": grab(r"Volume\s*=\s*([\d.]+)\s*Å", txt),
        "R_DLS": grab(r"R\s*DLS\s*=\s*([\d.]+)", txt),
        "FD_Si_density": grab(r"Framework\s*density.*?([\d.]+)\s*T/1000", txt),
        "essential_rings": grab_str(r"Essential\s*rings\s*:\s*(\[[^\]]+\])", txt),
        "sphere_diffuse_a": grab(r"that can diffuse along.*?a:\s*([\d.]+)\s*Å", txt),
        "sphere_diffuse_b": grab(r"that can diffuse along.*?b:\s*([\d.]+)\s*Å", txt),
        "sphere_diffuse_c": grab(r"that can diffuse along.*?c:\s*([\d.]+)\s*Å", txt),
        "accessible_volume": grab(r"Accessible\s*volume\s*:\s*([\d.]+)\s*%", txt),
        "cif_file": cif_file
    }

# -------- Run scraping in parallel --------
scraped = []
with ThreadPoolExecutor(max_workers=8) as executor:
    futures = [executor.submit(scrape_structure, link) for link in filtered_links]
    for future in as_completed(futures):
        scraped.append(future.result())

# -------- Deduplicate scraped RESULTS by structure name --------
unique_records = {}
for entry in scraped:
    fname = entry["structure"].split()[-1]  # framework code from structure name
    if fname not in unique_records:
        unique_records[fname] = entry  # first occurrence stored, duplicates ignored

records = list(unique_records.values())

# -------- SAVE only unique structures --------
df = pd.DataFrame(records)
df.to_csv("zeolite_structures_first_column.csv", index=False, encoding="utf-8")

with open("zeolite_structures.txt", "w", encoding="utf-8") as file:
    for _, row in df.iterrows():
        file.write("Cell parameters:\n")
        file.write(f"{row['a']}   {row['b']}   {row['c']}\n")
        file.write(f"{row['alpha']}   {row['beta']}   {row['gamma']}\n")
        file.write(f"{row['volume']}\n")
        file.write(f"{row['R_DLS']}\n")
        file.write(f"{row['sphere_diffuse_a']}   {row['sphere_diffuse_b']}   {row['sphere_diffuse_c']}\n")
        file.write(f"{row['FD_Si_density']}\n")
        file.write(f"{row['accessible_volume']}\n")
        file.write("\n---\n\n")

print(f"{len(df)} datapoints acquired :)")
