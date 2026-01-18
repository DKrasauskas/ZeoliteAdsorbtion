import os
import subprocess
import re

def areaanddensity(probe_radius, cssr_file, keepfile=False):
    global networkloc
    # Accessible Surface Area (m2 per gram)
    subprocess.run([networkloc, "-ha", "-sa", probe_radius, probe_radius, "2000", cssr_file], capture_output=True)
    safile = os.path.splitext(cssr_file)[0] + ".sa"

    with open(safile, "r") as f:
        text = f.read()

    match = re.search(r"(?<!N)ASA_m\^2/g:\s*([0-9.]+)", text)
    # print(match)
    asa = float(match.group(1)) if match else None
    print("ASA(m^2/g):", asa)

    # Volumetric surface area
    match = re.search(r"(?<!N)ASA_m\^2/cm\^3:\s*([0-9.]+)", text)
    vsa = float(match.group(1)) if match else None
    print("VSA(m^2/cm^3):", vsa)

    # Density
    match = re.search(r"Density:\s*([0-9.]+)", text)
    density = float(match.group(1)) if match else None
    print("Density(g/cm^3):", density)

    if keepfile:
        pass
    else: 
        os.remove(safile)

    return (asa, vsa, density)

def voidfraction(cssr_file, keepfile=False):
    global networkloc
    # Void Fraction (Geometric)
    subprocess.run([networkloc, "-ha", "-vol", "0", "0", "50000", cssr_file], capture_output=True)
    vffile = os.path.splitext(cssr_file)[0] +".vol"

    with open(vffile, "r") as f:
        text = f.read()

    match = re.search(r"(?<!N)AV_Volume_fraction:\s*([0-9.]+)", text)
    vf = float(match.group(1)) if match else None
    print("Geometric void fraction:", vf)

    # Void Fraction (Helium)

    if keepfile:
        pass
    else: 
        os.remove(vffile)
        
    return vf

def poav(probe_radius, cssr_file, keepfile=False):
    global networkloc
    # Accessible Volume (Probe-occupiable volume) (fraction)
    subprocess.run([networkloc, "-ha", "-volpo", probe_radius, probe_radius, "50000", cssr_file], capture_output=True)
    volfile = os.path.splitext(cssr_file)[0] +".volpo"

    with open(volfile, "r") as f:
        text = f.read()

    match = re.search(r"POAV_Volume_fraction:\s*([0-9.]+)", text)
    av = float(match.group(1)) if match else None
    print("Accessible volume (PO) fraction:", av)

    if keepfile:
        pass
    else: 
        os.remove(volfile)

    return av

def diameters(cssr_file, keepfile=False):
    global networkloc
    # Largest Included Sphere (Largest Cavity diameter)
    subprocess.run([networkloc, "-ha", "-res", cssr_file], capture_output=True)
    res = os.path.splitext(cssr_file)[0] +".res"

    with open(res, "r") as f:
        text = f.read()

    match = re.findall(r"([0-9][0-9.]+)", text)
    di = float(match[0]) if match else None
    print("Largest Included Sphere(A):", di)

    # Largest free sphere
    df = float(match[1]) if match else None
    print("Largest Free Sphere(A):", df)

    # Largest sphere along free sphere path
    diondf = float(match[2]) if match else None
    print("Largest Included Sphere along free sphere path(A):", diondf)

    if keepfile:
        pass
    else: 
        os.remove(res)

    return (di, df, diondf)


# Pore limiting diameter (smallest diameter)
# Zeo++ doesn't support this, so if we want it we have to use something else

def psd(probe_radius, cssr_file, keepfile=False):
    global networkloc
    # Dominant pore size
    subprocess.run([networkloc, "-ha", "-psd", probe_radius, probe_radius, "50000", cssr_file], capture_output=True)
    psd = os.path.splitext(cssr_file)[0] +".psd_histo"

    size = []
    freq = []

    with open(psd, "r") as f:
        for line in f:
            if line[0].isdigit():
                l = line.strip().split()
                size.append(float(l[0]))
                freq.append(int(l[1]))

    maxfreq = max(freq)
    maxfreqi = freq.index(maxfreq)
    dps = size[maxfreqi]
    print("Dominant pore size(A+0.1):", dps)

    # Pore size standard deviation
    s = 0
    n = sum(freq)
    ses = 0
    for i, val in enumerate(size):
        s += val * freq[i]

    avg = s/n
    for i, val in enumerate(size):
        ses += freq[i] * (val - avg)**2

    pssd = (ses/(n-1))**0.5
    print("Pore size standard deviation(A):", pssd)

    # print(size)
    # print(freq)

    if keepfile:
        pass
    else: 
        os.remove(psd)

    return (dps, pssd)

def main():
    thisfile = os.path.realpath(__file__)
    directoryplace = os.path.join(os.path.dirname(thisfile))
    os.chdir(directoryplace)

    global networkloc 
    networkloc = "zeo++/zeo++-0.3/network"
    cssr_folder = "cssr_files"
    desc_folder = "desc_files"
    os.makedirs(desc_folder, exist_ok=True)
    #https://pubs.acs.org/doi/pdf/10.1021/acs.langmuir.7b01682 1.32 A for helium radius
    probe_radius = "1.3"
    
    for filename in os.listdir(cssr_folder):
        if filename.lower().endswith(".cssr"):
            cssr_file = os.path.join(cssr_folder, filename)
            framework = filename.replace(".cssr", "")
            print("Making descriptor file for", framework)

            descriptors = []
            aend = areaanddensity(probe_radius, cssr_file)
            for i in aend:
               descriptors.append(str(i)) 
            vf = voidfraction(cssr_file)
            descriptors.append(str(vf))
            av = poav(probe_radius, cssr_file)
            descriptors.append(str(av))
            dias = diameters(cssr_file)
            for i in dias:
                descriptors.append(str(i))
            avgnstd = psd(probe_radius, cssr_file)
            for i in avgnstd:
                descriptors.append(str(i))

            desc_file =  os.path.join(desc_folder, framework + "_desc.txt") 
            with open(desc_file, "w") as f:
                f.write("\n".join(descriptors))



if __name__ == "__main__":
    main()