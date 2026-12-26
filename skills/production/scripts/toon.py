"""A flat cartoon person drawn by code: no downloads, no account, no picture service. Used by feed_post.py.

draw(size, pose, who) paints one pose. A pose is points in pixels (neck, pelvis, hands, feet) and a face; arms and legs
bend by themselves to reach their points. `who` uses the cast fields of animate.py: hair_style, hair, skin, shirt, beard.
Original people only: never a known character, a brand mascot or a real person's likeness.
"""
import math

import numpy as np
from PIL import Image, ImageDraw

LINE = (38, 20, 26)
HAIR = ("short", "long", "curly", "bald", "hijab")
WHO = {"hair_style": "short", "hair": "#2B1A18", "skin": "#D9975F", "shirt": "#FFF6E6", "trim": "#C8363B", "trousers": "#2F4F86",
       "shoes": "#FFFFFF", "apron": "", "beard": False}
MOUTH = (38.0, 47.0)          # on the head, in head units (the face is about 100 across from its middle)
ARM, LEG = (80, 78), (96, 96)


def rgb(c, default=(0, 0, 0)):
    if not isinstance(c, str):
        return tuple(c)
    h = c.lstrip("#")
    h = "".join(x * 2 for x in h) if len(h) == 3 else h
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return default


def mix(a, b, p):
    return tuple(int(round(x + (y - x) * p)) for x, y in zip(rgb(a), rgb(b)))


def v(x, y):
    return np.array([x, y], float)


def turn(p, deg):
    r = math.radians(deg)
    c, s = math.cos(r), math.sin(r)
    p = np.asarray(p, float)
    return np.stack([p[..., 0] * c - p[..., 1] * s, p[..., 0] * s + p[..., 1] * c], -1)


def curve(pts, closed=False, n=10):
    """A smooth line through the points."""
    p = np.asarray(pts, float)
    k = len(p)
    idx = (lambda i: i % k) if closed else (lambda i: min(max(i, 0), k - 1))
    t = np.linspace(0, 1, n, endpoint=False)[:, None]
    out = []
    for i in range(k if closed else k - 1):
        a, b, c, d = p[idx(i - 1)], p[i], p[idx(i + 1)], p[idx(i + 2)]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    if not closed:
        out.append(p[-1:])
    return np.concatenate(out)


def bend(a, b, l1, l2, side):
    """The elbow or knee between a and b. The limb stretches a little when b is out of reach."""
    d = b - a
    far = math.hypot(*d) + 1e-6
    k = max(1.0, far / ((l1 + l2) * 0.985))
    l1, l2 = l1 * k, l2 * k
    ang = math.degrees(math.acos(max(-1.0, min(1.0, (l1 * l1 + far * far - l2 * l2) / (2 * l1 * far))))) * side
    return a + turn(d / far * l1, ang)


class Pen:
    """Draws large and shrinks, so every edge is smooth."""

    def __init__(self, w, h, ss=3, lw=5.4):
        self.ss, self.lw = ss, lw
        self.im = Image.new("RGBA", (int(w * ss), int(h * ss)), LINE + (0,))
        self.d = ImageDraw.Draw(self.im)

    def pts(self, p):
        return [(float(x) * self.ss, float(y) * self.ss) for x, y in np.asarray(p, float)]

    def dot(self, c, r, col):
        s = self.ss
        self.d.ellipse(((c[0] - r) * s, (c[1] - r) * s, (c[0] + r) * s, (c[1] + r) * s), fill=tuple(col) + (255,))

    def line(self, p, w, col=LINE):
        q = self.pts(p)
        self.d.line(q, fill=tuple(col) + (255,), width=max(1, int(round(w * self.ss))), joint="curve")
        for e in (p[0], p[-1]):
            self.dot(e, w / 2, col)

    def shape(self, p, fill, w=None):
        w = self.lw if w is None else w
        if w:
            self.line(np.vstack([p, p[:2]]), w)
        self.d.polygon(self.pts(p), fill=tuple(fill) + (255,))

    def tube(self, q, widths, col, w=None, open_end=False, flat=False):
        """A limb: `widths` along the line q, with an outline. Round at both ends unless told otherwise."""
        open_end, w = open_end or flat, self.lw if w is None else w
        q = np.asarray(q, float)
        d = np.gradient(q, axis=0)
        d /= np.hypot(d[:, 0], d[:, 1])[:, None] + 1e-6
        n = np.stack([-d[:, 1], d[:, 0]], 1) * (np.asarray(widths, float) / 2)[:, None]
        body = np.vstack([q + n, (q - n)[::-1]])
        if w:
            self.line(np.vstack([body, body[:1]]), w)
            if not flat:
                self.dot(q[0], widths[0] / 2 + w / 2, LINE)
            if not open_end:
                self.dot(q[-1], widths[-1] / 2 + w / 2, LINE)
        self.d.polygon(self.pts(body), fill=tuple(col) + (255,))
        run = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
        for c, r, s in zip(q, widths, run):        # a tight bend must not leave a hole
            if min(s, run[-1] - s) > r / 2:
                self.dot(c, r / 2, col)
        if not flat:
            self.dot(q[0], widths[0] / 2, col)
        if not open_end:
            self.dot(q[-1], widths[-1] / 2, col)

    def done(self):
        return self.im.reduce(self.ss)


def limb(a, j, b, n=26, r=0.34):
    """Shoulder to hand (or hip to foot) with a soft corner at the joint."""
    p0, p1 = a + (j - a) * (1 - r), j + (b - j) * r
    t = np.linspace(0, 1, n // 2)[:, None]
    mid = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * j + t ** 2 * p1
    ends = np.linspace(0, 1, n // 4, endpoint=False)[:, None]
    return np.vstack([a + (p0 - a) * ends, mid, p1 + (b - p1) * (ends + 1.0 / (n // 4))])


def widths(n, *w):
    return np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(w)), w)


# ---------- head ----------
FACE = [(8, -92), (50, -82), (78, -52), (86, -14), (85, 24), (72, 62), (46, 88), (16, 93), (-22, 80), (-52, 50), (-66, 10), (-64, -40), (-36, -78)]


def head_point(neck, tilt, p, k):
    """Where a point of the head lands: the head turns about the top of the neck."""
    return np.asarray(neck, float) + turn((np.asarray(p, float) - v(-8, 104)) * k, tilt)


def _head(pen, neck, tilt, k, who, face):
    H = lambda p: head_point(neck, tilt, p, k)      # noqa: E731
    skin, hair = rgb(who["skin"]), rgb(who["hair"])
    deep, lw = mix(skin, (120, 40, 30), 0.28), pen.lw
    style = who["hair_style"]
    chew = float(face.get("chew", 0))
    f = np.array(FACE, float)
    low = np.clip((f[:, 1] - 10) / 60, 0, 1)
    f[:, 0] += chew * 9 * low * np.where(f[:, 0] > 10, 1, -0.5)
    jaw = float(face.get("jaw", 0))
    f[:, 1] += np.clip((f[:, 1] - 20) / 60, 0, 1) * 26 * jaw
    if style == "hijab":
        cloth = rgb(who["hair"])
        pen.shape(H(curve([(6, -112), (66, -98), (100, -52), (102, 10), (88, 66), (52, 108 + 20 * jaw), (4, 116 + 20 * jaw), (-48, 98), (-88, 48), (-98, -14), (-82, -72), (-44, -104)], True)), cloth, lw)
    if style == "curly":
        for x, y, r in ((-70, -10, 34), (-66, 34, 26), (-74, -52, 34), (-44, -88, 36), (0, -104, 36), (44, -94, 32), (72, -66, 26)):
            pen.dot(H((x, y)), r * k + pen.lw / 2, LINE)
    pen.shape(H(curve(f, True)), skin, lw)
    if style != "hijab":
        ear = curve([(-60, -8), (-78, -12), (-88, 8), (-78, 30), (-60, 28)])
        pen.shape(H(ear), skin, 0)
        pen.line(H(ear), lw)
        pen.line(H(curve([(-66, 2), (-76, 6), (-70, 18)])), 3.2)
    if who.get("beard"):
        b = [(-64, 14), (-50, 34), (-26, 38), (0, 34), (20, 26), (40, 28), (58, 26), (76, 36), (80, 40), (70, 66 + 20 * jaw), (46, 91 + 26 * jaw), (16, 96 + 26 * jaw), (-22, 83 + 18 * jaw), (-52, 52)]
        b = np.array(b, float)
        b[:, 0] += chew * 9 * np.where(b[:, 0] > 10, 1, -0.5) * np.clip((b[:, 1] - 10) / 60, 0, 1)
        pen.shape(H(curve(b, True)), hair, 0)
        pen.line(H(curve(b[7:], False)), lw)
        pen.shape(H(curve([(12, 47), (24, 38), (42, 37), (60, 40), (68, 50), (58, 64 + 24 * jaw), (38, 70 + 26 * jaw), (18, 63 + 22 * jaw)], True)), skin, 0)
    for x, r in ((-6, 15), (72, 9)):
        c = np.array([[x + r * math.cos(a), 30 + 0.62 * r * math.sin(a)] for a in np.linspace(0, 2 * math.pi, 24)])
        if not who.get("beard"):
            pen.shape(H(c), mix(skin, (232, 84, 84), 0.42), 0)
    _face(pen, H, k, who, face, skin, deep, jaw)
    _hair(pen, H, k, style, hair, lw)


def _face(pen, H, k, who, face, skin, deep, jaw):
    oval = lambda x, y, rx, ry, n=30: np.array([[x + rx * math.cos(a), y + ry * math.sin(a)] for a in np.linspace(0, 2 * math.pi, n, endpoint=False)])  # noqa: E731
    eyes, look = face.get("eyes", "open"), face.get("look", (0.4, 0.0))
    up = {"open": 0, "happy": -5, "shut": 3}.get(eyes, 0) - 4 * float(face.get("brow", 0))
    for x, rx, ry in ((14, 17, 22), (61, 13, 20)):
        y = -12
        if eyes == "open":
            pen.shape(H(oval(x, y, rx, ry)), (255, 255, 255), 4.2)
            px, py = x + look[0] * rx * 0.42, y + look[1] * ry * 0.42
            pen.shape(H(oval(px, py, rx * 0.6, ry * 0.62)), LINE, 0)
            pen.shape(H(oval(px + rx * 0.2, py - ry * 0.24, rx * 0.2, ry * 0.18)), (255, 255, 255), 0)
        else:
            s = -1 if eyes == "happy" else 1
            pen.line(H(curve([(x - rx * 1.05, y + 3), (x - rx * 0.5, y + 3 + s * 10), (x + rx * 0.5, y + 3 + s * 10), (x + rx * 1.05, y + 3)])), 6.4)
        b = rgb(who["hair"]) if who["hair_style"] not in ("hijab", "bald") else (60, 36, 30)
        inner, outer = (rx, -rx * 1.1) if x < 38 else (-rx, rx * 1.1)
        pen.line(H(curve([(x + outer, y - ry - 5 + up), (x + outer * 0.2, y - ry - 14 + up), (x + inner, y - ry - 13 + up)])), 7, b)
    pen.line(H(curve([(42, -2), (55, 14), (50, 24), (38, 23)])), 4.6, mix(deep, LINE, 0.35))
    m, (x, y) = face.get("mouth", "smile"), MOUTH
    red, tongue, white = (112, 20, 34), (232, 96, 100), (255, 255, 255)
    if m == "smile":
        w = 27
        p = curve([(x - w, y - 7), (x, y - 1), (x + w * 0.98, y - 9), (x + w * 0.62, y + 15 + 10 * jaw), (x - 2, y + 24 + 14 * jaw), (x - w * 0.66, y + 13 + 8 * jaw)], True)
        pen.shape(H(p), red, 4.6)
        pen.shape(H(curve([(x - 16, y + 14 + 8 * jaw), (x + 2, y + 8 + 8 * jaw), (x + 18, y + 13 + 8 * jaw), (x, y + 22 + 13 * jaw)], True)), tongue, 0)
        pen.shape(H(curve([(x - 21, y - 4), (x, y + 1), (x + 21, y - 6), (x + 16, y + 3), (x, y + 7), (x - 16, y + 4)], True)), white, 0)
    elif m == "wide":            # head back, waiting for the drop
        rx, ry = 21 + 7 * jaw, 17 + 15 * jaw
        pen.shape(H(oval(x, y + ry * 0.35, rx, ry)), red, 4.8)
        pen.shape(H(oval(x - 1, y + ry * 0.86, rx * 0.66, ry * 0.40)), tongue, 0)
    elif m == "bite":
        h = 24 + 24 * jaw
        p = curve([(x - 26, y - 10), (x + 4, y - 18), (x + 34, y - 14), (x + 36, y + h * 0.4), (x + 14, y + h * 0.92), (x - 14, y + h * 0.86), (x - 28, y + h * 0.35)], True)
        pen.shape(H(p), red, 4.8)
        pen.shape(H(curve([(x - 18, y + h * 0.66), (x + 4, y + h * 0.42), (x + 26, y + h * 0.60), (x + 6, y + h * 0.84)], True)), tongue, 0)
        pen.shape(H(curve([(x - 22, y - 8), (x + 4, y - 15), (x + 31, y - 11), (x + 28, y), (x + 4, y - 2), (x - 18, y + 2)], True)), white, 0)
    elif m == "o":
        pen.shape(H(oval(x, y + 6, 11, 14)), red, 4.6)
    elif m == "grit":
        p = curve([(x - 26, y - 4), (x, y - 9), (x + 26, y - 8), (x + 25, y + 12), (x, y + 16), (x - 23, y + 14)], True)
        pen.shape(H(p), white, 4.8)
        pen.line(H([(x - 24, y + 5), (x + 25, y + 1)]), 3.2)
        for g in (-12, 1, 14):
            pen.line(H([(x + g, y - 6), (x + g, y + 13)]), 2.8)
    else:                        # closed, chewing or patient
        c = float(face.get("chew", 0))
        pen.line(H(curve([(x - 20, y + 4), (x - 6, y + 9 + 5 * c), (x + 8, y + 7 - 4 * c), (x + 21, y + 1)])), 5.2)


def _hair(pen, H, k, style, hair, lw):
    shine = mix(hair, (255, 255, 255), 0.16)
    if style == "hijab":
        pen.line(H(curve([(-40, -88), (4, -99), (52, -88), (82, -54)])), 3.4, mix(hair, LINE, 0.35))
    elif style == "curly":
        for x, y, r in ((-70, -10, 34), (-66, 34, 26), (-74, -52, 34), (-44, -88, 36), (0, -104, 36), (44, -94, 32), (72, -66, 26), (-40, -60, 34), (4, -78, 32), (42, -72, 26)):
            pen.dot(H((x, y)), r * k, hair)
        for x, y, r in ((-78, -58, 12), (-40, -96, 13), (8, -110, 12), (48, -98, 10)):
            pen.line(H(curve([(x - r, y + r * 0.4), (x - r * 0.2, y - r * 0.7), (x + r, y - r * 0.2)])), 3.4, shine)
    elif style in ("short", "long"):
        if style == "short":
            p = [(76, -46), (88, -78), (66, -104), (28, -120), (-24, -114), (-66, -90), (-86, -48), (-82, -6), (-66, 10), (-60, -14), (-48, -34), (-30, -54), (4, -58), (38, -50), (62, -62)]
        else:
            p = [(80, -40), (78, -78), (44, -108), (0, -116), (-48, -104), (-86, -64), (-96, -8), (-90, 40), (-70, 56), (-58, 20), (-52, -14), (-28, -44), (10, -66), (46, -70)]
        pen.shape(H(curve(p, True)), hair, lw)
        pen.line(H(curve([(-56, -72), (-26, -96), (14, -102)])), 5, shine)


# ---------- body ----------
def _hand(pen, at, way, kind, skin, k):
    """`way` is where the fingers point, in degrees."""
    T = lambda x, y: at + turn(np.array([x, y], float) * k, way)     # noqa: E731
    if kind == "open":
        parts = [((-4, 0), (9, 0), 27)] + [((8, i * 7.2), (28 - abs(i) * 2.5, i * 11.5), 10) for i in (-1.5, -0.5, 0.5, 1.5)] + [((-2, -10), (9, -24), 10)]
        marks = []
    elif kind == "fist":
        parts = [((0, -1), (11, -1), 29), ((11, -11), (16, -11), 10), ((12, -3), (18, -3), 10), ((11, 6), (16, 6), 10)]
        marks = [((9, -7), (20, -7)), ((9, 1), (20, 1))]
    elif kind == "thumb":
        parts = [((2, -2), (10, -2), 29), ((1, -10), (-1, -36), 12)] + [((8, i * 7.6 - 2), (16, i * 7.6 - 2), 10) for i in (-1, 0, 1)]
        marks = [((6, -6), (21, -6)), ((6, 2), (21, 2))]
    else:
        parts = [((-3, 0), (8, 0), 26)] + [((9, i * 6.6), (24 - abs(i) * 2, i * 6.2), 9) for i in (-1.5, -0.5, 0.5, 1.5)] + [((-2, -10), (10, -18), 9)]
        marks = [((14, -6.6), (25, -6.2)), ((14, 0), (26, 0)), ((14, 6.6), (25, 6.2))]
    for grow, col in ((pen.lw, LINE), (0, skin)):
        for a, b, w in parts:
            pen.line(np.array([T(*a), T(*b)]), w * k + grow, col)
    for a, b in marks:
        pen.line(np.array([T(*a), T(*b)]), 2.2)


def _arm(pen, shoulder, hand, who, k, back=False):
    at, kind, side, way = hand["at"], hand.get("kind", "rest"), hand.get("bend", 1), hand.get("way")
    elbow = bend(shoulder, at, ARM[0] * k, ARM[1] * k, side)
    q = limb(shoulder, elbow, at)
    skin, shirt = rgb(who["skin"]), rgb(who["shirt"])
    if back:
        skin, shirt = mix(skin, LINE, 0.08), mix(shirt, LINE, 0.08)
    if way is None:
        way = math.degrees(math.atan2(*(at - q[-6])[::-1]))
    long_sleeve = who["hair_style"] == "hijab" or who.get("sleeves") == "long"
    if not long_sleeve:
        pen.tube(q, widths(len(q), 38, 35, 31, 25) * k, skin)
        _hand(pen, at, way, kind, skin, k)
        n = 11
        pen.tube(q[:n], widths(n, 54, 52) * k, shirt, open_end=True)
        pen.tube(q[n - 2:n + 1], widths(3, 55, 55) * k, rgb(who["trim"]), flat=True)
    else:
        _hand(pen, at, way, kind, skin, k)
        pen.tube(q[:-2], widths(len(q) - 2, 52, 50, 46, 42) * k, shirt, open_end=True)


def _leg(pen, hip, foot, who, k, back=False):
    at, side, way = foot["at"], foot.get("bend", -1), foot.get("way", 0)
    knee = bend(hip, at, LEG[0] * k, LEG[1] * k, side)
    q = limb(hip, knee, at, 32)
    col = mix(who["trousers"], LINE, 0.16) if back else rgb(who["trousers"])
    shoe(pen, at, way, who, k, foot.get("flip", 1))
    pen.tube(q, widths(len(q), 66, 58, 48) * k, col, open_end=True)
    pen.tube(q[-4:], widths(4, 53, 53) * k, mix(col, (255, 255, 255), 0.28), flat=True)


def shoe(pen, at, way, who, k, flip=1):
    T = lambda p: at + turn(np.asarray(p, float) * v(flip, 1) * k, way)     # noqa: E731
    pen.shape(T(curve([(-27, -18), (-30, 12), (-28, 33), (10, 35), (58, 35), (72, 27), (66, 10), (44, 0), (24, -20)], True)), rgb(who["shoes"]))
    pen.shape(T(curve([(-29, 22), (-28, 33), (10, 35), (58, 35), (71, 27), (68, 20), (20, 24)], True)), rgb(who["trim"]), 0)
    for x in (20, 31, 42):
        pen.line(T([(x - 4, -7 + (x - 20) * 0.42), (x + 7, 1 + (x - 20) * 0.42)]), 3)


def _torso(pen, N, Q, who, k, lean):
    ax = Q - N
    L = math.hypot(*ax)
    d = ax / L
    n = v(d[1], -d[0])
    T = lambda x, y: N + n * x * k + d * y * k       # noqa: E731
    L /= k
    P = lambda pts: np.array([T(*p) for p in pts])   # noqa: E731
    shirt = rgb(who["shirt"])
    pen.shape(P(curve([(-58, L - 30), (-60, L + 10), (-38, L + 32), (0, L + 30), (38, L + 32), (58, L + 10), (56, L - 30)], True)), rgb(who["trousers"]))
    top = head_point(N, 0, (-8, 84), k)
    pen.tube(np.array([T(0, 14), N, top + (N - top) * 0.2]), [44 * k] * 3, mix(who["skin"], (120, 40, 30), 0.12))
    b = [(-28, 2), (-54, 8), (-74, 28), (-68, 56), (-62, 96), (-66, L + 2), (-32, L + 9), (0, L + 11), (34, L + 9), (66, L), (62, 96), (68, 56), (72, 28), (52, 7), (28, 2), (0, 15)]
    pen.shape(P(curve(b, True)), shirt)
    pen.shape(P(curve([(66, 60), (46, L * 0.6), (42, L + 6), (64, L - 2), (60, 96)], True)), mix(shirt, LINE, 0.09), 0)
    if who.get("apron"):
        a = rgb(who["apron"])
        for s in (-1, 1):
            pen.line(P([(s * 34, 6), (s * 36, 60)]), 13, LINE)
            pen.line(P([(s * 34, 6), (s * 36, 60)]), 8, a)
        pen.shape(P(curve([(-42, 54), (0, 58), (42, 54), (48, L * 0.62), (66, L + 14), (50, L + 44), (0, L + 52), (-50, L + 44), (-66, L + 14), (-48, L * 0.62)], True)), a)
        for x in (-30, -10, 10, 30):
            pen.line(P(curve([(x * 0.8, 64), (x, L * 0.62), (x * 1.35, L + 36)])), 5.5 * k, mix(a, (255, 255, 255), 0.34))
        pen.line(P(curve([(-49, L * 0.62), (0, L * 0.66), (49, L * 0.62)])), 7, mix(a, LINE, 0.4))
    elif who["hair_style"] != "hijab":
        pen.line(P(curve([(-29, 3), (-19, 17), (0, 23), (19, 17), (29, 3)])), 15 * k)
        pen.line(P(curve([(-28, 4), (-19, 17), (0, 23), (19, 17), (28, 4)])), 10 * k, rgb(who["trim"]))
    return T, L


def hanging(pen, N, tilt, who, k):
    """Long hair or the back of a scarf: it hangs straight down whatever the head does."""
    H = lambda p: head_point(N, tilt, p, k)      # noqa: E731
    if who["hair_style"] == "long":
        a, b = H((-40, -96)), H((-88, 20))
        low = N + v(-92, 196) * k
        p = [a, b + v(-22, 6) * k, (b + low) / 2 + v(-34, 0) * k, low + v(-14, 0) * k, low + v(26, 26) * k, low + v(62, -20) * k, N + v(-18, 60) * k, H((-20, 40)), H((0, -40))]
        pen.shape(curve(p, True), rgb(who["hair"]))
        pen.line(curve([b + v(2, 30) * k, (b + low) / 2 + v(-6, 10) * k, low + v(16, -10) * k]), 4.5, mix(who["hair"], (255, 255, 255), 0.16))


def draw(size, pose, who=None):
    """One picture of the person, RGBA, transparent around them. pose: neck, pelvis, hands {L, R}, feet {L, R}, face, tilt, k."""
    who = {**WHO, **{k: x for k, x in (who or {}).items() if x is not None}}
    k = float(pose.get("k", 1.0))
    pen = Pen(*size, lw=5.4 * max(1.0, k) ** 0.8)
    N, Q, tilt = pose["neck"], pose["pelvis"], float(pose.get("tilt", 0))
    ax = Q - N
    d = ax / math.hypot(*ax)
    n = v(d[1], -d[0])
    shoulder = {"L": N + n * -54 * k + d * 26 * k, "R": N + n * 52 * k + d * 24 * k}
    hip = {"L": Q - n * 28 * k, "R": Q + n * 26 * k}
    hanging(pen, N, tilt, who, k)
    hands, feet = pose["hands"], pose["feet"]
    for s in ("R", "L"):
        if hands[s].get("layer", 1) == 0:
            _arm(pen, shoulder[s], hands[s], who, k, True)
    if not pose.get("sit"):
        for s in ("R", "L"):
            _leg(pen, hip[s], feet[s], who, k, s == "R")
    else:
        _crossed(pen, Q, who, k)
    _torso(pen, N, Q, who, k, 0)
    if who["hair_style"] == "hijab":      # the scarf covers the neck and falls on the chest
        c = N + v(4, 0) * k
        pen.shape(curve([c + v(-58, -36) * k, c + v(-84, 30) * k, c + v(-50, 74) * k, c + v(6, 92) * k, c + v(58, 66) * k, c + v(80, 24) * k, c + v(56, -36) * k], True), rgb(who["hair"]))
        pen.line(curve([c + v(-44, 10) * k, c + v(-4, 46) * k, c + v(48, 26) * k]), 3.4, mix(who["hair"], LINE, 0.35))
    for s in ("R", "L"):
        if hands[s].get("layer", 1) == 1:
            _arm(pen, shoulder[s], hands[s], who, k)
    _head(pen, N, tilt, k, who, pose.get("face") or {})
    for s in ("R", "L"):
        if hands[s].get("layer", 1) == 2:
            _arm(pen, shoulder[s], hands[s], who, k)
    return pen.done()


def _crossed(pen, Q, who, k):
    """Sitting on the floor with crossed legs."""
    col, dark = rgb(who["trousers"]), mix(who["trousers"], LINE, 0.16)
    P = lambda *pts: np.array([Q + v(*p) * k for p in pts])       # noqa: E731
    for s, c in ((1, dark), (-1, col)):
        q = curve(P((s * 24, -8), (s * 104, -8), (s * 164, 20), (s * 146, 46), (s * 92, 54), (s * 46, 60)), n=14)
        w = widths(len(q), 76, 74, 62, 56, 52, 46) * k
        pen.tube(q, w, c)
        pen.shape(curve(P((s * 20, -6), (s * 100, 0), (s * 150, 26), (s * 110, 44), (s * 40, 44)), True), c, 0)
        pen.line(curve(P((s * 132, 26), (s * 92, 27), (s * 46, 33))), 4)
    pen.shape(curve(P((-44, 20), (44, 20), (40, 62), (-40, 62)), True), dark, 0)
    for s in (1, -1):
        shoe(pen, Q + v(s * 34, 66) * k, s * 6, who, k * 0.9, s)
