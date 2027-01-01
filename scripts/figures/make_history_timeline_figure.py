"""Opening figure for History.tex: timeline whose labels follow the chapter's section titles.

Keeps the style of the original by Pamela Payne (red line, italic labels, color photos). The portraits, the PDP books,
and the transformer diagram (figure 1 of Vaswani et al. 2017) are in data/history.
"""
import os
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from matplotlib.colors import to_rgb
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Circle, Polygon, Rectangle
from figure_style import DATA, IMAGES, save

ASSETS = DATA / "history"
RED = "#A31D21"

# The original's typeface, which ships with Acrobat; otherwise fall back to the default
ACROBAT = "/Applications/Adobe Acrobat DC/Adobe Acrobat.app/Contents/Resources/Resource/Font/MyriadPro-"
ROMAN, ITALIC = (FontProperties(fname=f"{ACROBAT}{n}.otf") if os.path.exists(f"{ACROBAT}{n}.otf")
                 else FontProperties(style=s) for n, s in (("Regular", "normal"), ("It", "italic")))

# Coordinates are pixels of the original artwork at 200 dpi, with y down
TOP, LINE, BOX, BOTTOM = 68, 294, 369, 603
SCALE = 200


def text(ax, x, y, s, size=10.5, font=ITALIC, va="baseline", **kw):
    ax.text(x, y, s, fontproperties=font, fontsize=size, ha=kw.pop("ha", "center"), va=va, zorder=8, **kw)


def photo(ax, path, x, y, w, h, box=None):
    im = Image.open(path).convert("RGB")
    if box:
        im = im.crop(box)
    im.thumbnail((int(w * 3), int(h * 3)), Image.LANCZOS)     # 600 dpi
    ax.imshow(np.asarray(im), extent=(x, x + w, y + h, y), zorder=4, interpolation="none")


def panel(ax, x0, x1, dot):
    for x in (x0, x1):
        ax.plot([dot, x], [LINE, BOX], color=RED, lw=0.5, zorder=2)
    ax.add_patch(Rectangle((x0, BOX), x1 - x0, BOTTOM - BOX, fc="white", ec="0.6", lw=0.6, zorder=3))


def deep_net(ax, x0):
    layers = [(x0 + 40 * i, [498 + 24.3 * (j - (n - 1) / 2) for j in range(n)])
              for i, n in enumerate((5, 6, 7, 7, 6, 5))]
    for (xa, a), (xb, b) in zip(layers, layers[1:]):
        for p in a:
            for q in b:
                ax.plot([xa, xb], [p, q], color="0.25", lw=0.25, zorder=4)
    for x, d in ((layers[0][0], -24), (layers[-1][0], 24)):
        for y in layers[0][1]:
            ax.plot([x, x + d], [y, y], color="0.4", lw=0.4, zorder=4)
    for x, ys in layers:
        for y in ys:
            ax.add_patch(Circle((x, y), 5, fc="white", ec="black", lw=1, zorder=5))


def fade_out(alpha, solid=0):
    """A one-row image in red at the given opacity, fading to transparent after the solid fraction of its width."""
    fade = np.zeros((1, 2048, 4))
    fade[..., :3] = to_rgb(RED)
    fade[..., 3] = alpha * np.clip((1 - np.linspace(0, 1, 2048)) / (1 - solid), 0, 1)
    return fade


def main():
    end = 1576
    fig, ax = plt.subplots(figsize=(end / SCALE, 620 / SCALE))
    ax.set_position([0, 0, 1, 1])
    ax.axis("off")

    # Shading from the modern period down to the lower line, fading to the right
    im = ax.imshow(fade_out(0.32), extent=(157, end, LINE, TOP), aspect="auto", zorder=0, interpolation="none")
    fan = Polygon([(1005, TOP), (end, TOP), (end, LINE), (157, LINE)], fc="none", ec="none")
    ax.add_patch(fan)
    im.set_clip_path(fan)

    # Both lines, with dots for the periods, fading out at the present
    eras = ((157, "Birth of\nNeural Networks"), (510, "Age of the\nPerceptron"), (722, "Dark\nAges"),
            (890, "First\nResurgence"), (1040, "Second\nDecline"), (1190, "Second\nResurgence"),
            (1446, "Age of\nGenerative AI"))
    for x0, y, dots in ((0, TOP, (207, 483, 1005)), (157, LINE, [x for x, _ in eras])):
        ax.imshow(fade_out(1, solid=(end - 90 - x0) / (end + 26 - x0)), extent=(x0, end + 26, y + 3.4, y - 3.4), aspect="auto", zorder=3,
                  interpolation="none")
        for x in dots:
            ax.add_patch(Circle((x, y), 14, color=RED, zorder=5))
    for x, s in ((98, "Ancient"), (345, "Medieval"), (744, "Modern")):
        text(ax, x, 50, s, font=ROMAN)
    text(ax, 1005, 40, "1940", font=ROMAN)
    text(ax, end + 26, 40, "Present", font=ROMAN, ha="right")
    for x, s in eras:
        text(ax, x, 270, s, va="bottom", linespacing=1.15)

    panel(ax, 0, 312, 157)
    text(ax, 79, 398, "McCulloch")
    photo(ax, ASSETS / "mcculloch.jpg", 15, 408, 127, 182, box=(3, 3, 180, 256))
    text(ax, 228, 398, "Pitts")
    photo(ax, ASSETS / "pitts.jpg", 166, 408, 124, 182)
    panel(ax, 328, 682, 510)
    text(ax, 505, 398, "Rosenblatt")
    photo(ax, IMAGES / "perceptron.png", 343, 408, 165, 182, box=(26, 24, 590, 650))
    photo(ax, IMAGES / "perceptron.png", 523, 408, 145, 182, box=(646, 28, 1143, 650))
    panel(ax, 782, 998, 890)
    text(ax, 890, 398, "PDP Books")
    photo(ax, ASSETS / "pdp_books.jpg", 796, 408, 188, 182)
    panel(ax, 1053, 1327, 1190)
    text(ax, 1190, 398, "Deep Learning")
    deep_net(ax, 1090)
    panel(ax, 1338, 1554, 1446)
    text(ax, 1446, 398, "Transformer")
    w = 182 * 1512 / 2225
    photo(ax, ASSETS / "transformer_figure1.png", 1446 - w / 2, 408, w, 182)

    ax.set_xlim(-4, end + 30)
    ax.set_ylim(610, 4)
    ax.set_aspect("equal")
    ax.set_autoscale_on(False)
    save(fig, "historyTimeline")


if __name__ == "__main__":
    main()
