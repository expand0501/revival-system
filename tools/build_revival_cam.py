"""Builds the camera animations (.anm) of Revival System and checks them.

Run from the mod folder:  python -I tools/build_revival_cam.py

Method, file writer, the per-stance / per-pitch file set and the wake-up curve are taken from
Sleep Animation by Феникс (denis_62587), tools/build_sleep_anim.py, with thanks.

Files (anims/camera_effects/revival_system/):
  fall_<tag>.anm  collapse to the ground, then holds the lying pose for an hour (removed by the script).
                  Modelled on the engine's first-person death camera (the camera rides the ragdoll's head):
                  short flinch, knees give way, the body drops faster and faster, the head hits the ground
                  on its right side with a small bounce, then lies still.
  wake_<tag>.anm  gets up from the same lying pose (Sleep Animation's wake-up curve).
  breath.anm      tiny breathing motion, played cyclic on top of the fall file while lying.

A camera effector works in the camera's own frame, so every start pitch and stance needs its own file
for the pose to end up the same in the world. tag = <stance s|c>_<m|p><pitch 0..75 by 15>.

Engine conventions (from Sleep Animation): X right, Y up, Z forward, radians, P < 0 looks up.
"""
import math
import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANM_DIR = os.path.join(ROOT, "src", "gamedata", "anims", "camera_effects", "revival_system")

FPS = 30
EYE = {"s": 1.60, "c": 1.05}  # eye height above the feet per stance tag
PITCHES = range(-75, 76, 15)

# lying pose: eye height, forward, right (m), pitch (deg, + up), roll (deg, < 0 = right ear down)
# Higher than Sleep Animation's bed pose (0.28 m): knockdowns happen on uneven ground (0.34 m still clipped
# into slopes in testing; Expand: raise it).
LYING = (0.45, 0.28, 0.10, -6.0, -80.0)

# fall
FLINCH = 0.10          # s: the hit throws the head back a little
FALL_STAND = 0.90      # s from the flinch to the ground when standing (crouching: shorter, see fall_time)
                       # (0.1.4: 0.07 / 0.80; 0.1.5: 1.15; Expand: head on the ground at 1.0 s)
H_IMPACT = 0.43        # eye height when the head hits the ground
ROLL_IMPACT = -86.0
PITCH_IMPACT = -12.0
PITCH_DIP = -14.0      # looks down at the ground coming closer
BOUNCE_H = 0.035       # m
BOUNCE_ROLL = 7.0      # deg
BOUNCE_PITCH = -4.0    # deg
BOUNCE_LEN = 0.16      # s per bounce
BOUNCE_DAMP = 7.0
SETTLE = 1.0           # s from the impact to the lying pose
HOLD = 3600.0          # s: the fall file holds the lying pose this long

WAKE_LEN = 10.0        # 0.1.4: 9.0 (Sleep Animation timing); getting up is 1.26x slower now (Expand: 10 s)
BREATH_PERIOD = 3.6    # s per breath (fast and shallow)
BREATH_Y = 0.007       # m
BREATH_P = 0.5         # deg

SHAPE_LINEAR = 3
SHAPE_STEP = 4
BEHAVIOUR_CONSTANT = 1
Q16_ZERO = struct.pack("<H", 0x8000) * 7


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


def smoothstep(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def fall_time(eye):
    # same drop "speed" for both stances: time grows with the square root of the height
    return FALL_STAND * math.sqrt((eye - H_IMPACT) / (EYE["s"] - H_IMPACT))


def fall_pose(t, eye, p0):
    """World pose (eye height, forward, right, pitch, roll) of the fall at time t."""
    ly_h, ly_f, ly_r, ly_p, ly_roll = LYING
    if t <= FLINCH:
        u = t / FLINCH
        return eye - 0.01 * u, -0.02 * u, 0.0, p0 + 3.0 * u, 2.0 * u
    h_a, f_a, p_a, roll_a = eye - 0.01, -0.02, p0 + 3.0, 2.0
    tf = fall_time(eye)
    if t <= FLINCH + tf:
        u = (t - FLINCH) / tf
        h = h_a - (h_a - H_IMPACT) * u * u                     # accelerates until the impact
        f = f_a + (ly_f - f_a) * u * u
        r = ly_r * u * u
        roll = roll_a + (ROLL_IMPACT - roll_a) * u ** 3        # the head turns late, as it hits the ground
        pitch = p_a + (PITCH_IMPACT - p_a) * u ** 1.5 + PITCH_DIP * math.sin(math.pi * u)
        return h, f, r, pitch, roll
    tau = t - FLINCH - tf
    bounce = abs(math.sin(math.pi * tau / BOUNCE_LEN)) * math.exp(-BOUNCE_DAMP * tau)
    s = smoothstep(tau / SETTLE)
    return (H_IMPACT + (ly_h - H_IMPACT) * s + BOUNCE_H * bounce,
            ly_f, ly_r,
            PITCH_IMPACT + (ly_p - PITCH_IMPACT) * s + BOUNCE_PITCH * bounce,
            ROLL_IMPACT + (ly_roll - ROLL_IMPACT) * s + BOUNCE_ROLL * bounce)


def fall_end(eye):
    return FLINCH + fall_time(eye) + 1.0


def wake_keys(eye, p0):
    """Sleep Animation's wake-up keys, starting from our lying pose; getting up (after 4.6 s) 1.26x slower."""
    knee = min(1.05, eye - 0.03)
    ly_h, ly_f, ly_r, _, _ = LYING
    return [
        (0.0,) + LYING,
        (4.6,) + LYING,
        (5.60, 0.52, ly_f * 0.6, ly_r * 0.7, -8.0, -38.0),
        (6.61, 0.74, ly_f * 0.25, -0.02, -6.0, 1.0),
        (7.74, knee, 0.04, 0.0, -20.0, 3.0),
        (9.50, eye, 0.0, 0.0, p0, 0.0),
        (WAKE_LEN, eye, 0.0, 0.0, p0, 0.0),
    ]


def breath(t, start, end):
    """One slow breath between start and end, zero at both ends so the seams match."""
    if t <= start or t >= end:
        return 0.0
    return math.sin(2 * math.pi * (t - start) / (end - start))


def to_channels(pose, eye, p0):
    """World pose -> effector channels X Y Z H P B (camera frame of the start view)."""
    h, f, r, pitch, roll = pose
    p0r = math.radians(p0)
    cp, sp = math.cos(p0r), math.sin(p0r)
    up = h - eye
    return (r, up * cp - f * sp, up * sp + f * cp, 0.0, -math.radians(pitch - p0), math.radians(roll))


def fall_samples(eye, p0):
    end = fall_end(eye)
    out = []
    frame = 0
    while frame / FPS < end - 1e-6:                           # every frame: the impact is a hard corner
        t = frame / FPS
        out.append((t, to_channels(fall_pose(t, eye, p0), eye, p0)))
        frame += 1
    lying = to_channels(LYING, eye, p0)
    out.append((end, lying))                                  # exact lying pose (the bounce has died out)
    out.append((HOLD, lying))
    return int(HOLD * FPS), out


def wake_samples(eye, p0):
    keys = wake_keys(eye, p0)
    ts = [k[0] for k in keys]
    curves = [pchip(ts, [k[i] for k in keys]) for i in range(1, 6)]
    frames = int(round(WAKE_LEN * FPS))
    out = []
    for frame in range(0, frames + 1, 2):
        t = frame / FPS
        h, f, r, pitch, roll = [c(t) for c in curves]
        b = breath(t, 0.0, 4.6)
        out.append((t, to_channels((h + 0.006 * b, f, r, pitch + 0.6 * b, roll), eye, p0)))
    return frames, out


def breath_samples():
    frames = int(round(BREATH_PERIOD * FPS))
    out = []
    for frame in range(0, frames + 1, 2):
        t = frame / FPS
        s = math.sin(2 * math.pi * t / BREATH_PERIOD)
        out.append((t, (0.0, BREATH_Y * s, 0.0, 0.0, -math.radians(BREATH_P * s), 0.0)))
    out[-1] = (BREATH_PERIOD, (0.0,) * 6)
    return frames, out


def envelope(keys):
    data = struct.pack("<BBH", BEHAVIOUR_CONSTANT, BEHAVIOUR_CONSTANT, len(keys))
    for t, v in keys:
        data += struct.pack("<ffB", v, t, SHAPE_LINEAR) + Q16_ZERO
    return data


def constant_envelope(value):
    return (struct.pack("<BBH", BEHAVIOUR_CONSTANT, BEHAVIOUR_CONSTANT, 1)
            + struct.pack("<ffB", value, 0.0, SHAPE_STEP))


def write_anm(path, frames, samples):
    body = b"\0" + struct.pack("<IIfH", 0, frames, float(FPS), 5)
    for ch in range(6):
        vals = [(t, v[ch]) for t, v in samples]
        if all(abs(v) < 1e-7 for _, v in vals):
            body += constant_envelope(0.0)
        else:
            body += envelope(vals)
    with open(path, "wb") as f:
        f.write(struct.pack("<II", 0x1100, len(body)) + body)


def tag(stance, p0):
    return "%s_%s%d" % (stance, "m" if p0 < 0 else "p", abs(p0))


def build():
    os.makedirs(ANM_DIR, exist_ok=True)
    for stance, eye in EYE.items():
        for p0 in PITCHES:
            write_anm(os.path.join(ANM_DIR, "fall_%s.anm" % tag(stance, p0)), *fall_samples(eye, p0))
            write_anm(os.path.join(ANM_DIR, "wake_%s.anm" % tag(stance, p0)), *wake_samples(eye, p0))
    write_anm(os.path.join(ANM_DIR, "breath.anm"), *breath_samples())


# ---------------------------------------------------------------- checks


def read_anm(path):
    d = open(path, "rb").read()
    cid, size = struct.unpack_from("<II", d, 0)
    assert cid == 0x1100 and size == len(d) - 8, path
    assert d[8] == 0
    fs, fe, fps, ver = struct.unpack_from("<IIfH", d, 9)
    assert (fs, fps, ver) == (0, FPS, 5), path
    o = 23
    envs = []
    for _ in range(6):
        b0, b1, n = struct.unpack_from("<BBH", d, o)
        o += 4
        keys = []
        for _ in range(n):
            v, t, shape = struct.unpack_from("<ffB", d, o)
            o += 9 + (0 if shape == SHAPE_STEP else 14)
            keys.append((t, v))
        envs.append(keys)
    assert o == len(d), path
    return fe, envs


def at(keys, t):
    if len(keys) == 1 or t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return keys[-1][1]


def world(envs, t, eye, p0):
    """Eye height, forward offset, pitch and roll in the world, composed the way the engine does."""
    x, y, z, _, p, b = [at(k, t) for k in envs]
    p0r = math.radians(p0)
    up = y * math.cos(p0r) + z * math.sin(p0r)
    fwd = -y * math.sin(p0r) + z * math.cos(p0r)
    return eye + up, fwd, p0 - math.degrees(p), math.degrees(b)


def check():
    count = 0
    for stance, eye in EYE.items():
        for p0 in PITCHES:
            t = tag(stance, p0)
            fall_fe, fall = read_anm(os.path.join(ANM_DIR, "fall_%s.anm" % t))
            wake_fe, wake = read_anm(os.path.join(ANM_DIR, "wake_%s.anm" % t))
            assert fall_fe == HOLD * FPS and wake_fe == WAKE_LEN * FPS, t
            # starts / ends exactly at the player's own view
            assert all(abs(at(k, 0.0)) < 1e-5 for k in fall), t
            assert all(abs(at(k, WAKE_LEN)) < 1e-5 for k in wake), t
            # the wake-up file takes over from the lying pose without a jump
            for a, b in zip(fall, wake):
                assert abs(at(a, HOLD) - at(b, 0.0)) < 1e-4, t
                assert abs(at(a, fall_end(eye)) - at(a, HOLD)) < 1e-6, t
            h, f, pitch, roll = world(fall, 100.0, eye, p0)
            assert abs(h - LYING[0]) < 0.01 and abs(f - LYING[1]) < 0.01 and abs(pitch - LYING[3]) < 0.5, (t, h, f, pitch)
            assert abs(roll - LYING[4]) < 0.5, (t, roll)
            # never below the ground
            for frame in range(0, int(math.ceil(fall_end(eye) * FPS)) + 1):
                assert world(fall, frame / FPS, eye, p0)[0] >= H_IMPACT - 1e-3, (t, frame)
            for frame in range(0, int(WAKE_LEN * FPS) + 1):
                assert world(wake, frame / FPS, eye, p0)[0] >= LYING[0] - 0.01, (t, frame)
            count += 2
    fe, br = read_anm(os.path.join(ANM_DIR, "breath.anm"))
    assert all(abs(at(k, 0.0)) < 1e-6 and abs(at(k, BREATH_PERIOD)) < 1e-6 for k in br)  # seamless loop
    count += 1
    print("checked", count, "anm files")
    for label, stance, p0 in (("standing, level", "s", 0), ("standing, looking down", "s", -45),
                              ("crouching, looking up", "c", 30)):
        eye = EYE[stance]
        _, fall = read_anm(os.path.join(ANM_DIR, "fall_%s.anm" % tag(stance, p0)))
        print("%s (impact at %.2f s)" % (label, FLINCH + fall_time(eye)))
        for t in (0.0, 0.1, 0.4, 0.7, 1.0, FLINCH + fall_time(eye), FLINCH + fall_time(eye) + 0.08, 2.0, 2.5, 60.0):
            h, f, pitch, roll = world(fall, t, eye, p0)
            print("  t=%5.2f  eye %.2f m  forward %+.2f m  pitch %+6.1f  roll %+6.1f" % (t, h, f, pitch, roll))
    size = sum(os.path.getsize(os.path.join(ANM_DIR, n)) for n in os.listdir(ANM_DIR))
    print("anm total %.2f MB in %d files" % (size / 1048576, len(os.listdir(ANM_DIR))))


if __name__ == "__main__":
    build()
    check()
