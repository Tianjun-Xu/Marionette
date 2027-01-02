"""The look that all pictures share: studio light, labels and charts.

MuJoCo draws a scene many times, each time with one light from another direction. The mean of these
pictures has soft light and soft shadows, like a product photo.
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mujoco
import numpy as np
from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont

FLOOR, BACK = "#424a58", "#1b1f27"                          # floor of the scenes, background of the charts
INK, SOFT, GRID = "#f0f3f7", "#a9b3c1", "#343b47"           # text, secondary text, lines
BLUE, AMBER, GREEN, VIOLET = HUES = "#3987e5", "#c98500", "#199e70", "#9085e9"
FONTS = ["Inter", "Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans"]
COUNT = 400                                                 # lights, one picture each
LIGHT = ('<light directional="true" pos="0 0 1" dir="0 0 -1" diffuse=".9 .9 .9" specular=".9 .9 .9" ambient="0 0 0" castshadow="true"/>'
         '<geom name="floor" type="plane" size="%g %g 1" pos="0 0 %g" material="floor" contype="0" conaffinity="0"/>')
HEADLIGHT = '<headlight ambient=".05 .05 .05" diffuse="0 0 0" specular="0 0 0"/>'


def rgb(code):
    """A colour as written for the web, as amounts of light."""
    return (np.array([int(code[k:k + 2], 16) for k in (1, 3, 5)]) / 255) ** 2.2


def materials(looks):
    """MuJoCo materials look0, look1, ... from rows of (words in the part's name, colour, gloss, sharpness), and the floor's."""
    row = '<material name="%s" rgba="%.5g %.5g %.5g 1" specular="%g" shininess="%g"/>'
    return "".join(row % ("look%d" % k, *rgb(c), a, b) for k, (_, c, a, b) in enumerate(looks)) + row % ("floor", *rgb(FLOOR), 0, 0)


def paint(m, geom, material):
    k = m.material(material).id
    m.geom_matid[geom], m.geom_rgba[geom] = k, m.mat_rgba[k]


class Studio:
    """unit: how many of the model's length units make a metre. extra(scene) may add shapes to every picture."""

    def __init__(self, m, size=(1920, 1080), unit=1.0, fovy=20):
        self.m, self.size, self.unit = m, size, unit
        m.vis.global_.fovy = fovy
        m.vis.map.shadowclip, m.vis.map.znear, m.vis.map.zfar = 1.0, 0.1, 400
        self.half = np.tan(np.radians(fovy) / 2)
        self.r = mujoco.Renderer(m, size[1], size[0], max_geom=6000)
        self.opt = mujoco.MjvOption()
        self.opt.flags[mujoco.mjtVisFlag.mjVIS_ACTUATOR] = False
        self.opt.sitegroup[:] = 0

    def aim(self, look, distance, azimuth, elevation, reach=0.30):
        """look: the point in the middle. distance in metres."""
        az, el = np.radians([azimuth, elevation])
        self.look, self.distance = np.array(look, float), distance * self.unit
        self.ahead = np.array([np.cos(el) * np.cos(az), np.cos(el) * np.sin(az), np.sin(el)])
        self.right = np.cross(self.ahead, [0, 0, 1.0])
        self.right /= np.linalg.norm(self.right)
        self.up = np.cross(self.right, self.ahead)
        self.m.stat.extent, self.m.stat.center[:] = reach * self.unit, look
        self.cam = mujoco.MjvCamera()
        self.cam.lookat[:], self.cam.distance, self.cam.azimuth, self.cam.elevation = look, self.distance, azimuth, elevation
        return self

    def where(self, point):
        """The pixel at which a point of the scene is drawn."""
        p = np.asarray(point, float) - self.look + self.ahead * self.distance
        f = self.size[1] / 2 / self.half / (p @ self.ahead)
        return self.size[0] / 2 + f * (p @ self.right), self.size[1] / 2 - f * (p @ self.up)

    def photo(self, d, count=COUNT, lens=0.0015, bright=2.1, seed=0, extra=None):
        """The mean of many pictures. The point looked at is sharp, and what is nearer or farther a little less."""
        size, rng, z = self.size, np.random.default_rng(seed), np.array([0, 0, 1.0])
        level = np.cross(z, self.right)
        unit = lambda a: a / np.linalg.norm(a)
        key, rim = unit(-0.75 * self.right - 0.25 * level + z), unit(0.7 * self.right + level + 0.6 * z)
        total = np.zeros((size[1], size[0], 3))
        sky = (np.arange(count) * 0.6180339887) % 1, (np.arange(count) + 0.5) / count
        for n in rng.permutation(count):
            kind, b = n % 20, rng.random()
            if kind < 9:                                     # a large window, a strip from behind, and the sky
                to = unit(key + 0.42 * unit(rng.normal(size=3)) * b ** 0.5)
            elif kind < 12:
                to = unit(rim + 0.35 * unit(rng.normal(size=3)) * b ** 0.5)
            else:
                t, h = 2 * np.pi * sky[0][n], np.sqrt(sky[1][n]) * 0.97 + 0.03
                to = np.array([np.cos(t) * np.sqrt(1 - h * h), np.sin(t) * np.sqrt(1 - h * h), h])
            d.light_xdir[0], d.light_xpos[0] = -to, self.look + to * self.unit
            self.r.update_scene(d, self.cam, self.opt)
            if extra:
                extra(self.r.scene)
            t, q = 2 * np.pi * rng.random(), lens * self.unit * rng.random() ** 0.5
            off, px = np.array([np.cos(t), np.sin(t)]) * q, (rng.random(2) - 0.5)
            for c in self.r.scene.camera:
                up = np.array(c.up)
                side = np.cross(c.forward, up)
                high = (c.frustum_top - c.frustum_bottom) / size[1]
                c.pos[:] = np.array(c.pos) + side * off[0] + up * off[1]
                back = c.frustum_near / self.distance
                c.frustum_center += px[0] * high - off[0] * back
                c.frustum_top += px[1] * high - off[1] * back
                c.frustum_bottom += px[1] * high - off[1] * back
            total += self.r.render()
        light = total / count / 255 * bright
        y, x = np.mgrid[-1:1:size[1] * 1j, -1:1:size[0] * 1j]
        light *= (1 - 0.13 * (x * x + y * y))[..., None]                                     # a little darker at the corners
        light = np.where(light > 0.8, 0.8 + 0.2 * np.tanh((light - 0.8) / 0.2), light)       # soft in the brightest spots
        return Image.fromarray((np.clip(light, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8))

    def close(self):
        self.r.close()


def font(size, bold=False):
    path = font_manager.findfont(font_manager.FontProperties(family=FONTS, weight="semibold" if bold else "normal"))
    return ImageFont.truetype(path, size)


def label(image, rows, size=30):
    """Names for parts. rows: (text, second line or None, pixel of the part, pixel of the text, 'l' or 'r': the side the text starts from)."""
    k = 3                                                   # drawn larger, then made smaller, for smooth edges
    veil = Image.new("RGBA", (image.size[0] * k, image.size[1] * k), (0, 0, 0, 0))
    draw, big, small = ImageDraw.Draw(veil), font(size * k, True), font(round(size * 0.72) * k)
    for text, more, part, at, side in rows:
        x, y = at[0] * k, at[1] * k
        end = (x - 12 * k if side == "l" else x + 12 * k, y)
        tip = (part[0] * k, part[1] * k)
        draw.line([end, tip], fill=(240, 243, 247, 215), width=2 * k)
        for r, c in ((6, (240, 243, 247, 255)), (3, (27, 31, 39, 255))):
            draw.ellipse([tip[0] - r * k, tip[1] - r * k, tip[0] + r * k, tip[1] + r * k], fill=c)
        draw.text((x, y), text, font=big, fill=(240, 243, 247, 255), anchor=side + "m", stroke_width=4 * k, stroke_fill=(50, 56, 67, 150))
        if more:
            draw.text((x, y + size * 1.02 * k), more, font=small, fill=(199, 207, 218, 255), anchor=side + "m", stroke_width=3 * k, stroke_fill=(50, 56, 67, 150))
    veil = veil.resize(image.size, Image.LANCZOS)
    return Image.alpha_composite(image.convert("RGBA"), veil).convert("RGB")


def side_by_side(images, titles, gap=6, size=30):
    """Pictures next to each other, each with a title in its upper left corner."""
    w, h = images[0].size
    out = Image.new("RGB", (len(images) * w + (len(images) - 1) * gap, h), BACK)
    for k, (im, title) in enumerate(zip(images, titles)):
        out.paste(im, (k * (w + gap), 0))
        ImageDraw.Draw(out).text((k * (w + gap) + 34, 44), title, font=font(size, True), fill=INK, anchor="lm")
    return out


def chart(wide, high, rows=1, cols=1, **more):
    """A figure in the shared style. Sizes in pixels."""
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": FONTS, "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT,
        "axes.facecolor": BACK, "figure.facecolor": BACK, "savefig.facecolor": BACK, "axes.edgecolor": GRID, "axes.titlecolor": INK,
        "axes.titlesize": 13, "axes.titleweight": "semibold", "axes.titlelocation": "left", "axes.titlepad": 12, "axes.grid": True,
        "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.8, "xtick.color": SOFT, "ytick.color": SOFT, "xtick.major.size": 0,
        "ytick.major.size": 0, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False, "legend.frameon": False,
        "lines.linewidth": 2.2, "lines.solid_capstyle": "round"})
    return plt.subplots(rows, cols, figsize=(wide / 160, high / 160), dpi=160, **more)
