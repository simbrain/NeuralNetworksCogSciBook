"""Micro-, meso-, and macro-level models (Applications of Neural Networks chapter).

Left: a cable model of a made-up pyramidal cell, drawn in 3d. The cell is divided into short cylinders, and the
steady-state voltage in each one is computed from the passive cable equation while current is injected at a few places
in the upper dendrites. Middle and right: panels cropped from 3typesmodels.png.

The dendrites are grown by joining random points to the nearest part of the tree, with a penalty for long routes back
to the cell body (the idea behind the minimum spanning tree method of Cuntz et al., 2010).
"""
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from figure_style import IMAGES, finish, new_fig

RI, RM = 150.0, 15000.0      # axial resistivity (ohm cm), membrane resistance (ohm cm^2)
STEP = 3.0                   # compartment length (microns)
BACK = np.array([42, 42, 42]) / 255      # background, matching the middle panel
rng = np.random.default_rng(3)

# Grow the cell. Coordinates are in microns: x right, y up, z toward the viewer ---------------------------------------


def ball(n, center, radii):
    """Random points in an ellipsoid."""
    p = rng.normal(size=(n, 3))
    p *= rng.uniform(0, 1, (n, 1)) ** (1 / 3) / np.linalg.norm(p, axis=1, keepdims=True)
    return p * radii + center


TRUNK = 330
t = np.linspace(0, 1, 60)[1:]
trunk = np.c_[9 * np.sin(4 * t), TRUNK * t, 7 * np.sin(3 * t + 1) - 6]
basal = ball(190, (0, -35, 0), (165, 110, 150))
side = ball(130, (0, 165, 0), (145, 115, 130))
tuft = ball(250, (0, 440, 0), (175, 110, 150))
basal = basal[np.linalg.norm(basal, axis=1) > 25]
side = side[np.hypot(side[:, 0], side[:, 2]) > 18]
tuft = tuft[np.hypot(tuft[:, 0], tuft[:, 2]) < 25 + 0.95 * (tuft[:, 1] - 325)]      # a cone opening upward

nodes, parent, route = [np.zeros(3)], [-1], [0.0]
for q in trunk:
    nodes.append(q); parent.append(len(nodes) - 2)
    route.append(route[-1] + np.linalg.norm(q - nodes[-2]))


def join(points, allowed, penalty):
    """Attach points to the tree one at a time, always the cheapest next. allowed: nodes that may be joined to."""
    left = list(range(len(points)))
    ids = list(allowed)
    base = {i: route[i] for i in ids}
    root = min(base.values())
    cost = np.full(len(points), np.inf); best = np.zeros(len(points), int)

    def offer(i):
        d = np.linalg.norm(points - nodes[i], axis=1) + penalty * (route[i] - root)
        better = d < cost
        cost[better] = d[better]; best[better] = i

    for i in ids:
        offer(i)
    while left:
        k = min(left, key=lambda j: cost[j])
        left.remove(k)
        p = best[k]
        nodes.append(points[k]); parent.append(int(p)); route.append(route[p] + np.linalg.norm(points[k] - nodes[p]))
        offer(len(nodes) - 1)


join(basal, [0], 0.55)
join(side, range(5, 52, 4), 0.5)
join(tuft, [len(trunk)], 0.55)

# Divide into compartments, with a little wander, and set diameters from the number of tips each one feeds -------------

pos, par = [nodes[0]], [-1]
end = {0: 0}
for i in range(1, len(nodes)):
    a, b = nodes[parent[i]], nodes[i]
    n = max(int(np.linalg.norm(b - a) / STEP), 1)
    here = end[parent[i]]
    bow = rng.normal(0, 0.05 * np.linalg.norm(b - a), 3) if i > len(trunk) else np.zeros(3)
    for s in np.arange(1, n + 1) / n:
        pos.append(a + s * (b - a) + np.sin(np.pi * s) * bow)
        par.append(here); here = len(pos) - 1
    end[i] = here
pos, par = np.array(pos), np.array(par)
N = len(pos)
tips = np.zeros(N)
tips[np.setdiff1d(np.arange(N), par)] = 1
for i in range(N - 1, 0, -1):
    tips[par[i]] += tips[i]
diam = 0.75 + 0.48 * tips ** 0.55
is_trunk = np.zeros(N, bool); is_trunk[1:end[len(trunk)] + 1] = True
diam[is_trunk] = np.minimum(diam[is_trunk], np.linspace(10, 7, is_trunk.sum()))
diam[0] = 30

# Steady-state voltage: at every compartment, current in = current out ------------------------------------------------

cm = 1e-4
length = np.r_[diam[0], np.linalg.norm(pos[1:] - pos[par[1:]], axis=1)]
diag = np.pi * diam * length * cm**2 / RM
i = np.arange(1, N); p = par[1:]
g = np.pi * (diam[1:] * cm)**2 / (4 * RI * length[1:] * cm)
np.add.at(diag, i, g); np.add.at(diag, p, g)
A = coo_matrix((np.r_[-g, -g, diag], (np.r_[i, p, np.arange(N)], np.r_[p, i, np.arange(N)]))).tocsc()
leaf = np.flatnonzero(tips == 1)
leaf = leaf[~np.isin(leaf, par)]
I = np.zeros(N)
for spot in ((110, 485, 40), (95, 435, 60), (40, 505, 60), (100, 200, 50)):      # where current is injected
    I[leaf[np.argmin(np.linalg.norm(pos[leaf] - spot, axis=1))]] = 1
v = np.log10(spsolve(A, I))
v = np.clip((v - v.min()) / (np.quantile(v, 0.995) - v.min()), 0, 1)
color = plt.cm.plasma(0.27 + 0.69 * v ** 0.8)[:, :3]

# Draw as lit tubes: spheres packed along each compartment, nearest one wins at each pixel ------------------------------

PW, PH, SS = 640, 1207, 2                # panel size in pixels, drawn SS times larger and shrunk
w, h = PW * SS, PH * SS
turn = np.radians(18)
R = np.array([[np.cos(turn), 0, np.sin(turn)], [0, 1, 0], [-np.sin(turn), 0, np.cos(turn)]])
q = pos @ R.T
persp = 1 / (1 - q[:, 2] / 1300)
xy = q[:, :2] * persp[:, None]
lo, hi = xy.min(0), xy.max(0)
scale = min(0.92 * w / (hi[0] - lo[0]), 0.95 * h / (hi[1] - lo[1]))
sx = (xy[:, 0] - (lo[0] + hi[0]) / 2) * scale + w / 2
sy = h / 2 - (xy[:, 1] - (lo[1] + hi[1]) / 2) * scale
THICK = 1.0 + 1.3 * (1 - np.clip(diam / 10, 0, 1))      # thin branches are drawn thicker than they are, to be visible
rad = diam * THICK / 2 * persp * scale
img = np.tile(BACK, (h, w, 1)); zbuf = np.full((h, w), -np.inf)
LIGHT = np.array([-0.5, 0.65, 0.6]); LIGHT /= np.linalg.norm(LIGHT)
HALF = LIGHT + [0, 0, 1]; HALF /= np.linalg.norm(HALF)
zmin, zmax = np.quantile(q[:, 2], [0.02, 0.98])


def sphere(cx, cy, cz, r, rgb):
    x0, x1, y0, y1 = int(cx - r), int(cx + r) + 2, int(cy - r), int(cy + r) + 2
    x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, w), min(y1, h)
    X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1))
    nx, ny = (X - cx) / r, -(Y - cy) / r
    d2 = nx**2 + ny**2
    nz = np.sqrt(np.clip(1 - d2, 0, 1))
    z = cz * scale + nz * r
    win = (d2 <= 1) & (z > zbuf[y0:y1, x0:x1])
    lit = 0.42 + 0.95 * np.clip(nx * LIGHT[0] + ny * LIGHT[1] + nz * LIGHT[2], 0, 1)
    shine = 0.35 * np.clip(nx * HALF[0] + ny * HALF[1] + nz * HALF[2], 0, 1) ** 24
    fog = np.clip((cz - zmin) / (zmax - zmin), 0, 1) * 0.6 + 0.4             # far branches fade into the background
    c = np.clip(rgb * lit[..., None] + shine[..., None], 0, 1) * fog + BACK * (1 - fog)
    img[y0:y1, x0:x1][win] = c[win]; zbuf[y0:y1, x0:x1][win] = z[win]


for k in range(1, N):
    a = par[k]
    ra = rad[k] if a == 0 else rad[a]
    d = np.hypot(sx[k] - sx[a], sy[k] - sy[a])
    for s in np.linspace(0, 1, max(int(d / max(0.35 * rad[k], 1)), 1) + 1):
        sphere(sx[a] + s * (sx[k] - sx[a]), sy[a] + s * (sy[k] - sy[a]), q[a, 2] + s * (q[k, 2] - q[a, 2]),
               ra + s * (rad[k] - ra), color[a] + s * (color[k] - color[a]))
sphere(sx[0], sy[0], q[0, 2], rad[0], color[0])
cell = Image.fromarray((img * 255).astype(np.uint8)).resize((PW, PH), Image.LANCZOS)

# Put the three panels side by side -----------------------------------------------------------------------------------

H, GAP = 566, 18
fig, ax = new_fig((9.6, 4.6))
old = Image.open(IMAGES / "3typesmodels.png").convert("RGB")
x = 0
for im in (cell, old.crop((322, 14, 715, 580)), old.crop((730, 15, 1182, 580))):
    width = im.size[0] * H / im.size[1]
    ax.imshow(np.asarray(im), extent=(x, x + width, 0, H), interpolation="lanczos", zorder=1)
    x += width + GAP
finish(fig, ax, "neuralScales", (-2, x - GAP + 2), (-2, H + 2))
