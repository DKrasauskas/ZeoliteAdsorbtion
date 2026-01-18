import re
import csv
import time
from pathlib import Path
 
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

# Adapted by 2025 CSE minor group 9 from original code by Darshan 
 
# -----------------------------
# Regex
# -----------------------------
INIT_RE  = re.compile(r"^\s*Initialization:\s*Current cycle:\s*(\d+)\s*out of\s*(\d+)")
EQUI_RE  = re.compile(r"^\s*Equilibration:\s*Current cycle:\s*(\d+)\s*out of\s*(\d+)")
CYCLE_RE = re.compile(r"^\s*Current cycle:\s*(\d+)\s*out of\s*(\d+)")
 
ABS_RE = re.compile(
    r"^\s*absolute adsorption:\s*([\-+]?\d*\.?\d+(?:[eE][\-+]?\d+)?)\s*molecules"
)

ABS_HEADER_RE = re.compile(r"^\s*absolute adsorption:")
EXCESS_HEADER_RE = re.compile(r"^\s*excess adsorption:")
ABS_KG_RE= re.compile(
    r"^\s*([\-+]?\d*\.?\d+(?:[eE][\-+]?\d+)?)\s*mol/kg\b"
)

 
ENERGY_RE = re.compile(
    r"^\s*Total potential energy/k.*?\s+"
    r"([\-+]?\d*\.?\d+(?:[eE][\-+]?\d+)?)"
    r"(?:\s*\(.*?\))?"
    r"\s*\[K\]"
)
 
 
# -----------------------------
def parse_output_file(path: Path, lookahead: int = 800):
    """
    Returns list of tuples:
      (stage, cycle, absolute_adsorption_molecules, absolute_adsorption_molkg, total_potential_energy_K)
    """
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    n = len(lines)
 
    rows = []
    current_stage = "Initialization"
    seen_equilibration = False
 
    for i, line in enumerate(lines):
        stage = None
        cycle = None
 
        m = INIT_RE.search(line)
        if m:
            current_stage = "Initialization"
            stage = "Initialization"
            cycle = int(m.group(1))
        else:
            m = EQUI_RE.search(line)
            if m:
                current_stage = "Equilibration"
                seen_equilibration = True
                stage = "Equilibration"
                cycle = int(m.group(1))
            else:
                m = CYCLE_RE.search(line)
                if m:
                    stage = "Production" if seen_equilibration else current_stage
                    current_stage = stage
                    cycle = int(m.group(1))
 
        if stage is None:
            continue
 
        adsorption = None
        adsorption_kg = None
        energy = None
        in_absolute_block = False
 
        for j in range(i + 1, min(i + 1 + lookahead, n)):
            if adsorption is None:
                ma = ABS_RE.search(lines[j])
                if ma:
                    adsorption = float(ma.group(1))
            
              # detect absolute adsorption block start
            if ABS_HEADER_RE.search(lines[j]):
                in_absolute_block = True

            # detect end of absolute adsorption block
            if EXCESS_HEADER_RE.search(lines[j]):
                in_absolute_block = False

            if adsorption_kg is None and in_absolute_block:
                mak = ABS_KG_RE.search(lines[j])
                if mak:
                    adsorption_kg = float(mak.group(1))
            if energy is None:
                me = ENERGY_RE.search(lines[j])
                if me:
                    energy = float(me.group(1))
            if adsorption is not None and adsorption_kg is not None and energy is not None:
                break
 
        if adsorption is not None and energy is not None:
            rows.append((stage, cycle, adsorption, adsorption_kg, energy))
 
    return rows
 
 
# -----------------------------
def infer_step(cycles):
    """Infer cycle step from a list like [0,5,10,...]. Fallback to 1."""
    cycles = sorted(set(cycles))
    diffs = [b - a for a, b in zip(cycles, cycles[1:]) if (b - a) > 0]
    return min(diffs) if diffs else 1
 
 
def add_continuous_cycles(rows):
    """
    Convert (stage, cycle, ads, ads_kg, energy) -> (stage, cycle, cycle_cont, ads, ads_kg, energy)
    using cumulative stage offsets.
    """
    stage_order = ["Initialization", "Equilibration", "Production"]
 
    # collect cycles per stage
    cycles_by_stage = {st: [] for st in stage_order}
    for st, cy, _, _, _ in rows:
        if st in cycles_by_stage:
            cycles_by_stage[st].append(cy)
 
    # compute span per stage: max(cycle) + step
    span = {}
    for st in stage_order:
        if not cycles_by_stage[st]:
            span[st] = 0
            continue
        step = infer_step(cycles_by_stage[st])
        span[st] = max(cycles_by_stage[st]) + step
 
    # offsets
    offsets = {}
    running = 0
    for st in stage_order:
        offsets[st] = running
        running += span[st]
 
    # apply
    out = []
    for st, cy, ads, ads_kg, en in rows:
        cy_cont = cy + offsets.get(st, 0)
        out.append((st, cy, cy_cont, ads, ads_kg, en))
 
    # sort by continuous cycle
    out.sort(key=lambda r: r[2])
    return out
 
 
# -----------------------------
def find_projects(root: Path):
    projects = []
    for txt in root.rglob("output_*.txt"):
        if txt.parent.name.lower() == "output":
            project = txt.parents[1].name
            projects.append((project, txt))
    return projects
 
 
# -----------------------------
def write_csv(rows5, out_csv: Path):
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([
            "stage",
            "cycle",
            "cycle_continuous",
            "absolute_adsorption_molecules",
            "absolute_adsorption_molkg"
            "total_potential_energy_K",
        ])
        for st, cy, cy_cont, ads, ads_kg, en in rows5:
            w.writerow([st, cy, cy_cont, ads, ads_kg, en])
 
 
# -----------------------------
def plot_all(rows5, project: str, root: Path):
    x = [r[2] for r in rows5]  # continuous cycle
    y_ads = [r[3] for r in rows5]
    y_ads_kg = [r[4] for r in rows5]
    y_E = [r[5] for r in rows5]
 
    plt.figure(figsize=(10, 6), dpi=150)
    plt.plot(x, y_ads, marker="o", markersize=3, linewidth=1)
    plt.xlabel("Cycle (continuous)")
    plt.ylabel("Absolute adsorption (molecules)")
    plt.title(f"{project} - adsorption (continuous cycles)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(root / f"{project}_adsorption_continuous.png", bbox_inches="tight")
    plt.close()
 
    plt.figure(figsize=(10, 6), dpi=150)
    plt.plot(x, y_ads_kg, marker="o", markersize=3, linewidth=1)
    plt.xlabel("Cycle (continuous)")
    plt.ylabel("Absolute adsorption (mol/kg)")
    plt.title(f"{project} - adsorption (mol/kg) (continuous cycles)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(root / f"{project}_adsorption_kg_continuous.png", bbox_inches="tight")
    plt.close()

    plt.figure(figsize=(10, 6), dpi=150)
    plt.plot(x, y_E, marker="o", markersize=3, linewidth=1)
    plt.xlabel("Cycle (continuous)")
    plt.ylabel("Total potential energy (K)")
    plt.title(f"{project} - energy (continuous cycles)")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(root / f"{project}_energy_continuous.png", bbox_inches="tight")
    plt.close()
 
 
# -----------------------------
def process_project(project: str, txt_path: Path, root: Path):
    print(f"\n=== Processing: {project} ===")
    print(f"File: {txt_path}")
    t0 = time.time()
 
    rows = parse_output_file(txt_path)
    if not rows:
        print("No records found. Skipping.")
        return
 
    rows5 = add_continuous_cycles(rows)
 
    out_csv = root / f"{project}_ads_energy_by_cycle_continuous.csv"
    write_csv(rows5, out_csv)
    plot_all(rows5, project, root)
 
    counts = {}
    for st, _, _, _, _ in rows:
        counts[st] = counts.get(st, 0) + 1
    print(f"Stage counts: {counts}")
 
    print(f"Saved CSV: {out_csv.name}")
    print(f"Saved PNGs: {project}_adsorption_continuous.png, {project}_energy_continuous.png")
    print(f"Done in {time.time() - t0:.2f} s")
 
 
# -----------------------------
def main():
    ROOT_DIR = Path(__file__).resolve().parent /"simulation_files_archaic"
 
    if not ROOT_DIR.exists():
        print(f"Directory does not exist: {ROOT_DIR}")
        return
 
    projects = find_projects(ROOT_DIR)
    print(f"Root: {ROOT_DIR.resolve()}")
    print(f"Found {len(projects)} project(s).")
 
    if not projects:
        print("No output_*.txt found under */output/output_*.txt")
        return
 
    for idx, (project, txt_path) in enumerate(projects, 1):
        print(f"\n[{idx}/{len(projects)}]")
        process_project(project, txt_path, ROOT_DIR)
 
    print("\nAll done.")
 
 
if __name__ == "__main__":
    main()
 