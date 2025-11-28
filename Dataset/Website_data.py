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
import requests
import re
import pandas as pd
from urllib.parse import urljoin
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Referer": "IZA-SC chemical search"
})

# ----------------- YOUR SELECTIONS  -----------------
present_fw = ["Si", "Al"]
absent_fw  = ["Mg", "P", "Zn"]
fw_elements = ["Si","Al","P","Ge","B","Mg","Zn","Ga","Co","Be"]

non_fw_elements = ["H", "Na", "K", "Rb", "Cs","Mg","Ca","OSDA"]
present_non_fw = []
absent_non_fw  = []

ratio = "8-12"
molecule = ""

# ----------------- BUILD PAYLOAD -----------------
form_data = {}

for el in fw_elements:
    if el in present_fw:
        form_data[f"{el}_op"] = "eq"
    elif el in absent_fw:
        form_data[f"{el}_op"] = "neq"
    else:
        form_data[f"{el}_op"] = ""

for el in non_fw_elements:
    if el in present_non_fw:
        form_data[f"{el}_op"] = "eq"
    elif el in absent_non_fw:
        form_data[f"{el}_op"] = "neq"
    else:
        form_data[f"{el}_op"] = ""

form_data.update({
    "mol_op": "=",
    "molecule": molecule,
    "Si_Al_op": "between",
    "Si_Al_ratio": ratio,
    "Order_by": "STC",
    "asc_desc": "ASC",
    "sub": "Search"
})

# ----------------- SUBMIT FORM -----------------
search_url = "https://europe.iza-structure.org/IZA-SC/search-results_chem.php"
print("Submitting selection form...")
response = session.post(search_url, data=form_data)
# print("HTTP status:", response.status_code)

soup = BeautifulSoup(response.text, "lxml")  # faster parser

table = soup.find("table")
if not table:
    print("❌ No result table found, stopping.")
    exit()

# Extract only links from first column
first_col_links = [a["href"] for a in soup.select("table tr td:first-child a[href]")]
# print("✅ First column structure links:", len(first_col_links))

# ----------------- SCRAPE STRUCTURE PAGES IN PARALLEL -----------------
records = []

def grab(pattern, txt):
    """Tolerant regex extractor returning float"""
    m = re.search(pattern, txt, flags=re.DOTALL)
    return float(m.group(1)) if m else None

def grab_str(pattern, txt):
    """Returns text"""
    m = re.search(pattern, txt, flags=re.DOTALL)
    return m.group(1).strip() if m else None

def scrape_structure(link):
    full_url = urljoin("https://europe.iza-structure.org/IZA-SC/", link)
    r = session.get(full_url)

    soup = BeautifulSoup(r.text, "lxml")
    txt = soup.get_text(" ", strip=True)

    name = soup.find("h1").text.strip() if soup.find("h1") else link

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
        # "TD": grab(r"TD\s*=\s*([\d.]+)", txt),
        "FD_Si_density": grab(r"Framework\s*density.*?([\d.]+)\s*T\/1000", txt),
        "essential_rings": grab_str(r"Essential\s*rings\s*:\s*(\[[^\]]+\])", txt),
        "sphere_diffuse_a": grab(r"that can diffuse along.*?a:\s*([\d.]+)\s*Å", txt),
        "sphere_diffuse_b": grab(r"that can diffuse along.*?b:\s*([\d.]+)\s*Å", txt),
        "sphere_diffuse_c": grab(r"that can diffuse along.*?c:\s*([\d.]+)\s*Å", txt),
        "accessible_volume": grab(r"Accessible\s*volume\s*:\s*([\d.]+)\s*%", txt)
    }

# Run threaded scraping
with ThreadPoolExecutor(max_workers=8) as executor:
    futures = [executor.submit(scrape_structure, l) for l in first_col_links]

    for f in as_completed(futures):
        data = f.result()
        if data:
            records.append(data)

# ----------------- SAVE DATASET + TXT FILES -----------------
df = pd.DataFrame(records)
df.to_csv("zeolite_structures_first_column.csv", index=False, encoding="utf-8")
# print("\n✅ Scraping complete:", len(df), "structures saved.")

# Save combined structured text
with open("zeolite_structures.txt", "w", encoding="utf-8") as file:
    for _, row in df.iterrows():
        file.write("Cell parameters:\n")
        file.write(f"{row['a']}   {row['b']}   {row['c']}\n")
        file.write(f"{row['alpha']}   {row['beta']}   {row['gamma']}\n")
        file.write(f"{row['volume']}\n")
        file.write(f"{row['R_DLS']}\n")
        file.write(f"{row['sphere_diffuse_a']}   {row['sphere_diffuse_b']}   {row['sphere_diffuse_c']}\n")
        file.write(f"{row['FD_Si_density']}\n")
        # file.write(f"{row['TD']}\n")
        file.write(f"{row['accessible_volume']}\n")
        file.write("\n---\n\n")

# print("✅ Also saved combined zeolite_structures.txt")
print( f"✅ {len(df)} datapoints aquired :) ")
