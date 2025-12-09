import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
import os

thisfile = os.path.realpath(__file__)
directoryplace = os.path.join(os.path.dirname(thisfile), "..")
os.chdir(directoryplace)


framework = "MOR"

cssr_file = os.path.join("cssr_files", framework + ".cssr")
block_file = os.path.join("cssr_files", framework + ".block")

# ===============================
# 1. Define CSSR cell parameters
# ===============================

counter = 0
with open(cssr_file) as f:
    for line in f:
        if counter == 0:
            print(line.split()[1])
            a = float(line.split()[0])
            b = float(line.split()[1])
            c = float(line.split()[2])
        elif counter == 1:
            alpha = np.radians(float(line.split()[0]))
            beta  = np.radians(float(line.split()[1]))
            gamma = np.radians(float(line.split()[2]))
        else:
            break
        counter += 1


# ====================================
# 2. Build lattice vectors (Cartesian)
# ====================================
Ax = np.array([a, 0, 0])

Bx = np.array([
    b * np.cos(gamma),
    b * np.sin(gamma),
    0
])

Cx = np.array([
    c * np.cos(beta),
    c * (np.cos(alpha) - np.cos(beta)*np.cos(gamma)) / np.sin(gamma),
    c * np.sqrt(
        1 - np.cos(beta)**2 -
        ((np.cos(alpha) - np.cos(beta)*np.cos(gamma)) / np.sin(gamma))**2
    )
])


# ==================================================
# 3. Load spheres (fractional coords → Cartesian)
# ==================================================
def load_spheres(filename):
    with open(filename) as f:
        n = int(f.readline().strip())

        spheres = []
        for line in f:
            xf, yf, zf, r = map(float, line.split())

            # Convert fractional → Cartesian
            cart = xf * Ax + yf * Bx + zf * Cx
            # I think this r is actually the diameter so i'm halving it here.
            spheres.append((cart[0], cart[1], cart[2], r/2))

    return spheres


# ==================================================
# 4. Draw spheres using matplotlib
# ==================================================
def plot_spheres(spheres):
    fig = plt.figure(figsize=(10, 8))
    ax = fig.add_subplot(111, projection='3d')

    # Draw spheres
    for (x, y, z, r) in spheres:
        # Make a sphere mesh
        u, v = np.mgrid[0:2*np.pi:20j, 0:np.pi:10j]
        xs = x + r * np.cos(u) * np.sin(v)
        ys = y + r * np.sin(u) * np.sin(v)
        zs = z + r * np.cos(v)
        ax.plot_surface(xs, ys, zs, color='skyblue', shade=True, linewidth=0)

    # Draw unit cell edges
    corners = np.array([
        [0, 0, 0],
        Ax,
        Bx,
        Cx,
        Ax + Bx,
        Ax + Cx,
        Bx + Cx,
        Ax + Bx + Cx
    ])

    edges = [
        (0,1),(0,2),(0,3),
        (1,4),(1,5),
        (2,4),(2,6),
        (3,5),(3,6),
        (4,7),(5,7),(6,7)
    ]

    for i,j in edges:
        xs = [corners[i][0], corners[j][0]]
        ys = [corners[i][1], corners[j][1]]
        zs = [corners[i][2], corners[j][2]]
        ax.plot(xs, ys, zs, color='black', linewidth=1)
    max_x = np.linalg.norm(Ax)
    max_y = np.linalg.norm(Bx)
    max_z = np.linalg.norm(Cx)

    max_range = max(max_x, max_y, max_z)
    ax.set_box_aspect([max_x/max_range, max_y/max_range, max_z/max_range])
    ax.set_xlim([0, max_x])
    ax.set_ylim([0, max_y])
    ax.set_zlim([0, max_z])

    ax.set_xlabel("X (Å)")
    ax.set_ylabel("Y (Å)")
    ax.set_zlabel("Z (Å)")

    plt.tight_layout()
    plt.show()


spheres = load_spheres(block_file)
plot_spheres(spheres)
