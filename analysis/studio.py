"""The one look that all figures share: light, background, colours, text, labels and charts.

MuJoCo draws a scene many times, each time with one light from another direction. The mean of these
pictures has soft light and soft shadows, like a product photo. The floor comes out in exactly the
background colour of the charts, so that pictures, titles, colour scales and charts all match.

What a colour means is the same everywhere:
    HEAT    how much: pull in a tendon, stress in a part, current in the copper
    OWN     the wearer's own squeeze, and everything without the glove
    GLOVE   the glove
    LOAD    arrows for forces
    HUES    the fingers: index, middle, ring, little
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import mujoco
import numpy as np
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap
from PIL import Image, ImageDraw, ImageFont

WIDE = 1920                                                 # pixels: the width of every still figure. Films have half of it
BACK, SHADE, GRID = "#2f3641", "#3b4451", "#47505e"         # background, a phase in a chart, grid lines
INK, SOFT = "#f2f5f9", "#b7c0cd"                            # titles and names, everything else
OWN, GLOVE, LOAD = "#a7b1bf", "#f2b13c", "#2fd08c"
SHADES = "#ffe2a8", "#f2b13c", "#bd7f16"                     # with the glove: thin, medium and thick handle
HUES = "#0593e6", "#e08256", "#64f7b3", "#ceb6fc"           # chosen so that colour-blind readers can tell them apart
HEAT = LinearSegmentedColormap.from_list("heat", ("#d6dde6", "#f2c14e", "#ee7a2b", "#cf2a1f"))
PART = dict(shell="#2459d8", soft="#3a76ee", sled="#78859b", hard="#aab4c4", red="#d8281c", steel="#b9bcc2", brass="#c9973a",
            housing="#8b9099", rubber="#26272b", cord="#e9eaec", wire="#1d1e22")                     # the same part, the same colour
FONTS = ["Inter", "Segoe UI", "Helvetica Neue", "Arial", "DejaVu Sans"]
BIG, MID, SMALL = 34, 29, 24                                # text in pixels: titles, names, everything else
COUNT, BRIGHT = 400, 2.1                                    # lights, one picture each; exposure
LIGHT = ('<light directional="true" pos="0 0 1" dir="0 0 -1" diffuse=".9 .9 .9" specular=".9 .9 .9" ambient="0 0 0" castshadow="true"/>'
         '<geom name="floor" type="plane" size="%g %g 1" pos="0 0 %g" material="floor" contype="0" conaffinity="0"/>')
HEADLIGHT = '<headlight ambient=".05 .05 .05" diffuse="0 0 0" specular="0 0 0"/>'


def rgb(code):
    """A colour as written for the web, or from a colour map, as amounts of light."""
    c = [int(code[k:k + 2], 16) / 255 for k in (1, 3, 5)] if isinstance(code, str) else code[:3]
    return np.array(c, float) ** 2.2


def materials(looks):
    """MuJoCo materials look0, look1, ... from rows of (words in the part's name, colour, gloss, sharpness), and the floor's."""
    row = '<material name="%s" rgba="%.5g %.5g %.5g 1" specular="%g" shininess="%g"/>'
    return "".join(row % ("look%d" % k, *rgb(c), a, b) for k, (_, c, a, b) in enumerate(looks)) + row % ("floor", *rgb(BACK), 0, 0)


def paint(m, geom, material):
    k = m.material(material).id
    m.geom_matid[geom], m.geom_rgba[geom] = k, m.mat_rgba[k]


def arrow(scene, tip, way, length, thick):
    """Adds an arrow for a force. Lengths in the units of the model."""
    g = scene.geoms[scene.ngeom]
    tip, way = np.asarray(tip, float), np.asarray(way, float) / np.linalg.norm(way)
    mujoco.mjv_initGeom(g, mujoco.mjtGeom.mjGEOM_ARROW, np.zeros(3), np.zeros(3), np.eye(3).ravel(), np.array([*rgb(LOAD), 1], np.float32))
    mujoco.mjv_connector(g, mujoco.mjtGeom.mjGEOM_ARROW, thick, tip - way * length, tip + way * length)     # drawn at half its length
    g.emission = 0.4
    scene.ngeom += 1


def lights(count, rng, right=(1.0, 0, 0)):
    """Directions of the lights: a large window, a strip from behind, and the sky. right: to the right of the camera."""
    z = np.array([0, 0, 1.0])
    level = np.cross(z, right)
    unit = lambda a: a / np.linalg.norm(a)
    key, rim = unit(-0.75 * np.array(right) - 0.25 * level + z), unit(0.7 * np.array(right) + level + 0.6 * z)
    sky, out = ((np.arange(count) * 0.6180339887) % 1, (np.arange(count) + 0.5) / count), []
    for n in range(count):
        kind, b = n % 20, rng.random()
        if kind < 9:
            out.append(unit(key + 0.42 * unit(rng.normal(size=3)) * b ** 0.5))
        elif kind < 12:
            out.append(unit(rim + 0.35 * unit(rng.normal(size=3)) * b ** 0.5))
        else:
            t, h = 2 * np.pi * sky[0][n], np.sqrt(sky[1][n]) * 0.97 + 0.03
            out.append(np.array([np.cos(t) * np.sqrt(1 - h * h), np.sin(t) * np.sqrt(1 - h * h), h]))
    return out


def level(count=None):
    """A level surface of some colour times this comes out in exactly that colour."""
    return 1 / BRIGHT / (0.05 + 0.9 * np.mean([max(0, a[2]) for a in lights(count or COUNT, np.random.default_rng(0))]))


class Studio:
    """unit: how many of the model's length units make a metre."""

    def __init__(self, m, size=(WIDE, 1080), unit=1.0, fovy=20):
        self.m, self.size, self.unit = m, size, unit
        m.vis.global_.fovy = fovy
        m.vis.map.shadowclip, m.vis.map.znear, m.vis.map.zfar = 1.0, 0.1, 400
        m.vis.quality.shadowsize = 8192 if size[0] > WIDE / 2 else 4096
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

    def photo(self, d, count=None, lens=0.0015, extra=None):
        """The mean of many pictures. extra(scene) may add arrows to every one.
        The point looked at is sharp, and what is nearer or farther a little less."""
        size, rng, count = self.size, np.random.default_rng(0), count or COUNT
        suns, total = lights(count, rng, self.right), np.zeros((size[1], size[0], 3))
        self.m.mat_rgba[self.m.material("floor").id, :3] = rgb(BACK) * level(count)
        for to in suns:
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
        light = (total / count + 0.25) / 255 * BRIGHT                                        # (the pictures are rounded, mostly down)
        light = np.where(light > 0.8, 0.8 + 0.2 * np.tanh((light - 0.8) / 0.2), light)       # soft in the brightest spots
        return Image.fromarray((np.clip(light, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype(np.uint8))

    def close(self):
        self.r.close()


# ---- text, the same on every figure

def font(size, bold=False):
    path = font_manager.findfont(font_manager.FontProperties(family=FONTS, weight="semibold" if bold else "normal"))
    return ImageFont.truetype(path, round(size))


def head(image, title, more=None, x=0, y=0, s=None):
    """The title of a figure or of one panel, and a line under it. s: size of the text, smaller in a film if left out."""
    s, draw = s or image.size[0] / WIDE, ImageDraw.Draw(image)
    draw.text((x + 36 * s, y + 44 * s), title, font=font(BIG * s, True), fill=INK, anchor="lm")
    if more:
        draw.text((x + 36 * s, y + 88 * s), more, font=font(SMALL * s), fill=SOFT, anchor="lm")
    return image


def label(image, rows):
    """Names for parts. rows: (name, second line or None, pixel of the part, pixel of the text, 'l' or 'r': the side the text starts from)."""
    k = 3                                                   # drawn larger, then made smaller, for smooth edges
    veil = Image.new("RGBA", (image.size[0] * k, image.size[1] * k), (0, 0, 0, 0))
    draw, big, small = ImageDraw.Draw(veil), font(MID * k, True), font(SMALL * k)
    ink, soft, edge = (tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) for c in (INK, SOFT, BACK))
    for text, more, part, at, side in rows:
        x, y = at[0] * k, at[1] * k
        end, tip = (x - 14 * k if side == "l" else x + 14 * k, y), (part[0] * k, part[1] * k)
        draw.line([end, tip], fill=(*ink, 225), width=2 * k)
        for r, c in ((6, ink), (3, edge)):
            draw.ellipse([tip[0] - r * k, tip[1] - r * k, tip[0] + r * k, tip[1] + r * k], fill=(*c, 255))
        draw.text((x, y), text, font=big, fill=(*ink, 255), anchor=side + "m", stroke_width=4 * k, stroke_fill=(*edge, 170))
        if more:
            draw.text((x, y + 33 * k), more, font=small, fill=(*soft, 255), anchor=side + "m", stroke_width=3 * k, stroke_fill=(*edge, 170))
    return Image.alpha_composite(image.convert("RGBA"), veil.resize(image.size, Image.LANCZOS)).convert("RGB")


def heat(image, text, ticks, where=None):
    """Adds a strip with the scale of HEAT under a figure. where(tick): its place from 0 to 1, in proportion if left out."""
    w, h = image.size
    out = Image.new("RGB", (w, h + 130), BACK)
    out.paste(image, (0, 0))
    draw, n, y = ImageDraw.Draw(out), 560, h + 52
    x = (w - n) // 2
    for k in range(n):
        draw.line([(x + k, y), (x + k, y + 15)], fill=tuple(int(255 * c + 0.5) for c in HEAT(k / (n - 1))[:3]))
    draw.text((x, y - 26), text, font=font(SMALL, True), fill=INK, anchor="lm")
    where = where or (lambda v: (v - ticks[0]) / (ticks[-1] - ticks[0]))
    for v in ticks:
        draw.text((x + n * where(v), y + 36), "%g" % v, font=font(SMALL), fill=SOFT, anchor="mm")
    return out


def panels(images, titles, cols=2):
    """Pictures side by side, each under its title: (title, line under it or None)."""
    w, h = images[0].size
    top = 116 if any(t[1] for t in titles) else 78
    out = Image.new("RGB", (cols * w, -(-len(images) // cols) * (h + top)), BACK)
    for k, (im, (title, more)) in enumerate(zip(images, titles)):
        x, y = k % cols * w, k // cols * (h + top)
        out.paste(im, (x, y + top))
        head(out, title, more, x, y, 1.0)
    return out


def save(image, path):
    image.save(path, optimize=True)


def film(images, path, ms):
    """A film as an animated picture. ms: how long each picture stays."""
    images[0].save(path, save_all=True, append_images=images[1:], loop=0, quality=80, method=4, duration=ms)


def chart(high, rows=1, cols=1, **more):
    """A chart in the shared style, WIDE pixels wide."""
    dpi = 160
    pt = lambda px: px * 72 / dpi
    plt.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": FONTS, "font.size": pt(SMALL), "text.color": INK, "axes.labelcolor": SOFT,
        "axes.facecolor": BACK, "figure.facecolor": BACK, "savefig.facecolor": BACK, "axes.titlecolor": INK,
        "axes.titlesize": pt(BIG), "axes.titleweight": "semibold", "axes.titlelocation": "left", "axes.titlepad": 14, "axes.labelpad": 8,
        "axes.labelsize": pt(SMALL), "xtick.labelsize": pt(SMALL), "ytick.labelsize": pt(SMALL), "legend.fontsize": pt(SMALL),
        "axes.grid": True, "axes.axisbelow": True, "grid.color": GRID, "grid.linewidth": 0.9, "xtick.color": SOFT, "ytick.color": SOFT,
        "xtick.major.size": 0, "ytick.major.size": 0, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
        "axes.spines.bottom": False, "legend.frameon": False, "legend.labelcolor": INK, "lines.linewidth": 2.4, "lines.solid_capstyle": "round"})
    return plt.subplots(rows, cols, figsize=(WIDE / dpi, high / dpi), dpi=dpi, **more)
