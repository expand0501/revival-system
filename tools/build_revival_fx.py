"""Builds the post-process (.ppe) files of Revival System and checks them.

Run from the mod folder:  python -I tools/build_revival_fx.py

The .ppe writer, the monotone interpolation and the wake-up eyelid curve are taken from
Sleep Animation by Феникс (denis_62587), tools/build_sleep_anim.py, with thanks.

Screen darkening uses the add colour (negative = darker): lid 0 = eyes open, 1 = black.
Blur uses the blur channel of the effector.

BLINK_CLOSE / BLINK_HOLD / BLINK_OPEN and the smoothstep shape are also in aaa_revival_system.script
(BLINK, lid_at): the world sound dips with each blink in step with the screen. Keep both the same.
"""
import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PPE_DIR = os.path.join(ROOT, "src", "gamedata", "anims")

SHAPE_LINEAR = 3
BEHAVIOUR_CONSTANT = 1
Q16_ZERO = struct.pack("<H", 0x8000) * 7
EMPTY_ENV = struct.pack("<BBH", 1, 1, 0)
STEP = 0.1  # seconds between sampled keys

# (time s, lid 0..1): drifting in and out of consciousness, loops every 12 s (played cyclic)
# 0.1.0 was far too dark (an add colour of -0.5 already looks almost black): eyes half open now is 0.08..0.32,
# with one short slide toward black (0.9) per loop.
# Smoother (Expand): fewer, wider swings. The slide toward black comes right when the head hits the ground
# (fall_*.anm: 0.78 .. 1.0 s), eyes open while falling. Expand found the first dark phase too long: it stays
# darker than 0.6 for about 1.0 s (was about 2.1 s).
# 0.2.8: this curve is the MCM "Knockdown darkness" 100 % (revival_system_knockdown_dark.ppe, darkness only, scaled
# by the script with level.set_pp_effector_factor); the blur is in revival_system_knockdown.ppe, unscaled. Both
# files are 12 s long so the cyclic effects stay in step.
# 0.6.26: the darkness loop below is no longer built (replaced by the blinks); kept for reference.
KNOCKDOWN_LID = [
    (0.0, 0.10), (0.75, 0.12), (1.15, 0.78), (1.5, 0.86), (2.2, 0.52), (3.2, 0.30), (4.7, 0.22),
    (6.3, 0.18), (7.9, 0.28), (9.5, 0.16), (10.9, 0.10), (12.0, 0.10),
]
NO_KEYS = [(0.0, 0.0), (12.0, 0.0)]
KNOCKDOWN_BLUR = [
    (0.0, 0.30), (0.75, 0.34), (1.2, 0.70), (2.2, 0.60), (4.0, 0.46), (7.6, 0.54), (9.8, 0.40),
    (12.0, 0.30),
]

# 0.6.26 (Expand): slow blinks while down, played once per blink by aaa_revival_system.script (aft.fx, every
# 6-10 s). Closing, shut, opening in seconds; smoothstep edges, the same curve as lid_at() there (BLINK.close /
# hold / open): keep both the same. A little more blur while the eyes are shut (adds to the knockdown blur).
BLINK_CLOSE, BLINK_HOLD, BLINK_OPEN = 1.0, 0.6, 1.6  # 0.6.27: 2x slower (Expand)
BLINK_BLUR = 0.3


def blink_lid(t):
    if t < BLINK_CLOSE:
        x = t / BLINK_CLOSE
        return x * x * (3 - 2 * x)
    t -= BLINK_CLOSE
    if t < BLINK_HOLD:
        return 1.0
    x = min(1.0, (t - BLINK_HOLD) / BLINK_OPEN)
    return 1 - x * x * (3 - 2 * x)


BLINK_LEN = BLINK_CLOSE + BLINK_HOLD + BLINK_OPEN
BLINK_LID = [(round(i * 0.05, 4), blink_lid(i * 0.05)) for i in range(int(round(BLINK_LEN / 0.05)) + 1)]
BLINK_BLUR_KEYS = [(t, v * BLINK_BLUR) for t, v in BLINK_LID]

# 0.6.26 (Expand): finished off by an enemy: the death screen fades to black in 0.2 s, then stays black
DEATH_LID = [(0.0, 0.0), (0.2, 1.0), (3600.0, 1.0)]

# 0.6.39: calculation black screen: 1.5 s linear fade in (aft.fade in the core script), then black until removed
CALC_LID = [(0.0, 0.0), (1.5, 1.0), (3600.0, 1.0)]

# fade from the knockdown look to full black, then stay black (removed by the script)
# 0.6.5 (Expand: "a little more smoothly"): 4.5 s, slow start and slow end (was 2.5 s)
BLACKOUT_LID = [(0.0, 0.17), (1.2, 0.27), (3.0, 0.72), (4.5, 1.0), (3600.0, 1.0)]
BLACKOUT_BLUR = [(0.0, 0.55), (4.5, 0.70), (3600.0, 0.70)]

# waking up: black, eyes open with a few blinks (curve from Sleep Animation), blur clears slowly
WAKE_LID = [
    (0.0, 1.0), (2.2, 1.0), (2.7, 0.55), (3.0, 0.72), (3.5, 0.25), (3.7, 0.4), (4.3, 0.0), (9.0, 0.0),
]
WAKE_BLUR = [(0.0, 0.80), (2.2, 0.80), (4.5, 0.50), (7.5, 0.15), (9.0, 0.0)]


def pchip(xs, ys):
    """Monotone cubic interpolation: no overshoot, flat at the local extrema."""
    n = len(xs)
    d = [(ys[i + 1] - ys[i]) / (xs[i + 1] - xs[i]) for i in range(n - 1)]
    m = [0.0] * n
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1 = 2 * (xs[i + 1] - xs[i]) + (xs[i] - xs[i - 1])
            w2 = (xs[i + 1] - xs[i]) + 2 * (xs[i] - xs[i - 1])
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])

    def f(x):
        if x <= xs[0]:
            return ys[0]
        if x >= xs[-1]:
            return ys[-1]
        i = 0
        while x > xs[i + 1]:
            i += 1
        h = xs[i + 1] - xs[i]
        t = (x - xs[i]) / h
        return ((2 * t ** 3 - 3 * t ** 2 + 1) * ys[i]
                + (t ** 3 - 2 * t ** 2 + t) * h * m[i]
                + (-2 * t ** 3 + 3 * t ** 2) * ys[i + 1]
                + (t ** 3 - t ** 2) * h * m[i + 1])
    return f


def sampled(keys, scale, step=STEP):
    """Smooth the key list and sample it every step seconds (long flat tails keep 2 keys)."""
    ts = [k[0] for k in keys]
    f = pchip(ts, [k[1] for k in keys])
    out = []
    t = 0.0
    end = ts[-1]
    while t < end:
        out.append((t, f(t) * scale))
        # skip long constant stretches (the 1 hour hold of the blackout)
        nxt = [x for x in ts if x > t + 1e-6]
        if nxt and nxt[0] - t > 60 and abs(f(nxt[0]) - f(t)) < 1e-6:
            t = nxt[0]
        else:
            t = round(t + step, 4)
    out.append((end, f(end) * scale))
    return out


def envelope(keys):
    data = struct.pack("<BBH", BEHAVIOUR_CONSTANT, BEHAVIOUR_CONSTANT, len(keys))
    for t, v in keys:
        data += struct.pack("<ffB", v, t, SHAPE_LINEAR) + Q16_ZERO
    return data


def write_ppe(path, lid_keys, blur_keys, step=STEP):
    add = envelope(sampled(lid_keys, -1.0, step))
    blur = envelope(sampled(blur_keys, 1.0, step))
    data = struct.pack("<I", 2)
    data += struct.pack("<f", 0.0) + EMPTY_ENV * 3            # base colour
    data += struct.pack("<f", 0.0) + add * 3                  # add colour (r, g, b)
    data += struct.pack("<f", 0.0) + EMPTY_ENV * 3            # gray colour
    data += EMPTY_ENV                                         # gray value
    data += blur                                              # blur
    data += EMPTY_ENV * 6                                     # duality h, v, noise i, g, f, cm influence
    data += b"\0"                                             # no colour-map texture
    with open(path, "wb") as f:
        f.write(data)


def write_pale_ppe(path):
    """Constant full desaturation (gray value 1, gray colour = the engine default weights 0.333 each, so the colour
    deltas stay 0). The script scales it with level.set_pp_effector_factor (MCM "Pale screen while down")."""
    gray = envelope([(0.0, 1.0), (1.0, 1.0)])
    data = struct.pack("<I", 2)
    data += struct.pack("<f", 0.0) + EMPTY_ENV * 3            # base colour
    data += struct.pack("<f", 0.0) + EMPTY_ENV * 3            # add colour
    data += struct.pack("<f", 0.0) + EMPTY_ENV * 3            # gray colour (deltas)
    data += gray                                              # gray value
    data += EMPTY_ENV                                         # blur
    data += EMPTY_ENV * 6                                     # duality h, v, noise i, g, f, cm influence
    data += b"\0"                                             # no colour-map texture
    with open(path, "wb") as f:
        f.write(data)
    o = 4 + (4 + 12) * 3
    keys, o = read_env(data, o)
    assert keys == [(0.0, 1.0), (1.0, 1.0)] and o + 4 * 7 + 1 == len(data), path
    print("%-32s gray 1.0, cyclic, scaled by the script" % os.path.basename(path))


def read_env(d, o):
    b0, b1, n = struct.unpack_from("<BBH", d, o)
    o += 4
    keys = []
    for _ in range(n):
        v, t, shape = struct.unpack_from("<ffB", d, o)
        assert shape == SHAPE_LINEAR
        o += 23
        keys.append((t, v))
    return keys, o


def check_ppe(path):
    d = open(path, "rb").read()
    assert struct.unpack_from("<I", d, 0)[0] == 2
    o = 4 + 4 + 12 + 4                       # version, base colour, add colour float
    adds = []
    for _ in range(3):
        k, o = read_env(d, o)
        adds.append(k)
    o += 4 + 12 + 4                          # gray colour float + 3 empty, gray value
    blur, o = read_env(d, o)
    o += 6 * 4
    assert d[o:o + 1] == b"\0" and o + 1 == len(d), path
    lid = [-v for _, v in adds[0]]
    assert min(lid) >= -1e-4 and max(lid) <= 1.0001, path
    assert min(v for _, v in blur) >= -1e-4, path
    print("%-32s keys %4d length %7.1f s  lid %.2f..%.2f  blur %.2f..%.2f" % (
        os.path.basename(path), len(adds[0]), adds[0][-1][0], min(lid), max(lid),
        min(v for _, v in blur), max(v for _, v in blur)))


def build():
    os.makedirs(PPE_DIR, exist_ok=True)
    files = {
        "revival_system_knockdown.ppe": (NO_KEYS, KNOCKDOWN_BLUR),
        "revival_system_blackout.ppe": (BLACKOUT_LID, BLACKOUT_BLUR),
        "revival_system_wake.ppe": (WAKE_LID, WAKE_BLUR),
    }
    for name, (lid, blur) in files.items():
        p = os.path.join(PPE_DIR, name)
        write_ppe(p, lid, blur)
        check_ppe(p)
    # short effects: finer keys (the engine interpolates linearly between them)
    fine = {
        "revival_system_blink.ppe": (BLINK_LID, BLINK_BLUR_KEYS),
        "revival_system_calc.ppe": (CALC_LID, [(0.0, 0.0), (3600.0, 0.0)]),
        "revival_system_death.ppe": (DEATH_LID, [(0.0, 0.0), (3600.0, 0.0)]),
    }
    for name, (lid, blur) in fine.items():
        p = os.path.join(PPE_DIR, name)
        write_ppe(p, lid, blur, 0.05)
        check_ppe(p)
    write_pale_ppe(os.path.join(PPE_DIR, "revival_system_pale.ppe"))


if __name__ == "__main__":
    build()
