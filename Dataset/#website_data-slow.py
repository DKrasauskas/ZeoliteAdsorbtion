#website_data-slow
import requests
import re
import time
import pandas as pd
from urllib.parse import urljoin
from bs4 import BeautifulSoup

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Referer": "IZA-SC chemical search"
})

# ---- USER SELECTIONS STEP 1 ----
present_fw = ["Si"]
absent_fw  = ["Mg", "P", "Zn"]
fw_elements = ["Si","Al","P","Ge","B","Mg","Zn","Ga","Co","Be"]
form_data = {f"{el}_op": ("eq" if el in present_fw else "neq" if el in absent_fw else "") for el in fw_elements}
form_data.update({
    "Si_Al_op": "between",
    "Si_Al_ratio": "8-12",
    "Order_by": "STC",
    "asc_desc": "ASC",
    "sub": "Search"
})

search_url = "https://europe.iza-structure.org/IZA-SC/search-results_chem.php"
response = session.post(search_url, data=form_data)
soup = BeautifulSoup(response.text, "html.parser")

print("HTTP status:", response.status_code)

table = soup.find("table")
if not table:
    print("❌ No results table found")
    exit()

first_col_links = [a["href"] for a in soup.select("table tr td:first-child a[href]")]
print("✅ Structure links found in first column:", len(first_col_links))

# ---- SCRAPE EACH STRUCTURE PAGE ----
base_url = "https://europe.iza-structure.org/IZA-SC/"
records = []

def grab(pattern, txt):
    """Return first regex capture as float or None"""
    m = re.search(pattern, txt)
    return float(m.group(1)) if m else None

def grab_str(pattern, txt):
    """Return first regex capture as string or None"""
    m = re.search(pattern, txt)
    return m.group(1).strip() if m else None

for i, link in enumerate(first_col_links, 1):
    full_url = urljoin(base_url, link)
    print(f"[{i}/{len(first_col_links)}] -> {full_url}")

    page = session.get(full_url)
    page_soup = BeautifulSoup(page.text, "html.parser")
    text = page_soup.get_text(" ", strip=True)

    # ---- EXTRACT DATA ----
    structure = page_soup.find("h1").text.strip() if page_soup.find("h1") else f"struct_{i}"

    data = {
        "structure": structure,
        "a": grab(r"a\s*=\s*([\d.]+)\s*Å", text),
        "b": grab(r"b\s*=\s*([\d.]+)\s*Å", text),
        "c": grab(r"c\s*=\s*([\d.]+)\s*Å", text),
        "alpha": grab(r"α\s*=\s*([\d.]+)°", text),
        "beta":  grab(r"β\s*=\s*([\d.]+)°", text),
        "gamma": grab(r"γ\s*=\s*([\d.]+)°", text),
        "volume": grab(r"Volume\s*=\s*([\d.]+)\s*Å", text),
        "R_DLS": grab(r"R\s*DLS\s*=\s*([\d.]+)", text),
        "FD_Si_density": grab(r"Framework\s*density\s*\(FD\s*Si\s*\)\s*:\s*([\d.]+)", text),
        "TD": grab(r"TD\s*=\s*([\d.]+)", text),
        "essential_rings": grab_str(r"Essential\s*rings.*?:\s*(\[[^\]]+\])", text),
        "channel_dim": grab_str(r"Channel\s*dimensionality.*?:\s*([^\n]+?dimensional)", text),
        "sphere_include_dia": grab(r"can\s*be included\s*([\d.]+)\s*Å", text),
        "sphere_diffuse_a": grab(r"that can diffuse along.*?a:\s*([\d.]+)\s*Å", text),
        "sphere_diffuse_b": grab(r"that can diffuse along.*?b:\s*([\d.]+)\s*Å", text),
        "sphere_diffuse_c": grab(r"that can diffuse along.*?c:\s*([\d.]+)\s*Å", text),
        "accessible_vol_percent": grab(r"Accessible\s*volume\s*:\s*([\d.]+)\s*%", text),
        "framework_type": grab_str(r"Framework\s*Type\s*([A-Z]{3,})", text)
    }

    # Save to structured text file
    txt_out = f"""
Structure: {data['structure']}

Cell parameters:
{data['a']}   {data['b']}   {data['c']}
{data['alpha']}   {data['beta']}   {data['gamma']}
{data['volume']}

R_DLS:
{data['R_DLS']}

Framework density (FD Si):
{data['FD_Si_density']}

Topological density (TD):
{data['TD']}

Essential rings:
{data['essential_rings']}

Channel dimensionality:
{data['channel_dim']}

Max sphere diameters included:
a: {data['sphere_diffuse_a']}
b: {data['sphere_diffuse_b']}
c: {data['sphere_diffuse_c']}

Accessible volume %:
{data['accessible_vol_percent']}

Framework type:
{data['framework_type']}
"""
    with open(f"{structure}.txt", "w", encoding="utf-8") as f:
        f.write(txt_out.strip())

    records.append(data)
    time.sleep(0.7)

# Save all to CSV too
df = pd.DataFrame(records)
df.to_csv("zeolite_structures_first_column.csv", index=False, encoding="utf-8")

print("\n✅ Scraping complete")
print("✅ Total structures scraped:", len(df))
print("✅ Saved individual .txt files and zeolite_structures_first_column.csv")