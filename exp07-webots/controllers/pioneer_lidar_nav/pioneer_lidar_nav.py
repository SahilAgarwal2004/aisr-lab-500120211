"""Follow-the-gap navigation for a Pioneer 3-DX with a SICK LMS 291.

Every step the 180-beam scan is clipped to a look-ahead distance, a safety
bubble is cut around the closest return, and the robot steers toward the
middle of the widest remaining free gap. Forward speed falls with the nearest
obstacle in front, so the robot slows down in tight spots.

Extension for Exercise 6 (Escape the loop):
When `--explore=<weight>` > 0 is passed, the controller maintains dead-reckoned
odometry from the wheel encoders (`left wheel sensor`, `right wheel sensor`)
and a coarse 0.5 m visited-cell grid. Instead of always picking the single
widest gap deterministically, every contiguous free gap (wider than 8 beams)
is scored by combining its angular width with a bonus for steering toward
less-visited cells ahead, breaking the reactive closed loop. With default
`explore=0.0`, behaviour is identical to the baseline controller.
"""
import math
import sys
from controller import Robot

PARAMS = {
    "lookahead": 2.5,  # m, beams beyond this count as free
    "free": 1.0,       # m, a beam longer than this is part of a gap
    "bubble": 0.45,    # m, safety radius cut around the closest return
    "stop": 0.35,      # m, stop driving forward (turn only) below this
    "max_v": 0.6,      # m/s, top forward speed
    "slow": 0.35,      # forward speed = slow * front distance, capped at max_v
    "k_turn": 2.0,     # turn rate per radian of heading error
    "max_w": 1.5,      # rad/s, turn-rate limit
    "explore": 0.0,    # Exercise 6: loop-escape exploration weight (0.0 = baseline)
}
for a in sys.argv[1:]:
    k, _, v = a.lstrip("-").partition("=")
    if k in PARAMS:
        PARAMS[k] = float(v)

MAX_SPEED = 12.3        # rad/s, wheel limit from the PROTO
WHEEL_RADIUS = 0.0975   # m
AXLE = 0.33             # m, wheel separation
LOOKAHEAD = PARAMS["lookahead"]
BUBBLE = PARAMS["bubble"]
STOP_DIST = PARAMS["stop"]
EXPLORE = PARAMS["explore"]

robot = Robot()
dt = int(robot.getBasicTimeStep())

lidar = robot.getDevice("Sick LMS 291")
lidar.enable(dt)
n = lidar.getHorizontalResolution()
fov = lidar.getFov()
angles = [fov / 2 - i * fov / (n - 1) for i in range(n)]

left = robot.getDevice("left wheel")
right = robot.getDevice("right wheel")
for m in (left, right):
    m.setPosition(float("inf"))
    m.setVelocity(0.0)

# Wheel encoders for odometry-based visited-cell memory (Exercise 6)
left_enc = robot.getDevice("left wheel sensor")
right_enc = robot.getDevice("right wheel sensor")
left_enc.enable(dt)
right_enc.enable(dt)

prev_l, prev_r = None, None
odom_x, odom_y, odom_th = 0.0, 0.0, 0.0
CELL = 0.5
visit_counts = {}


def all_gaps(free, min_width=6):
    gaps, start = [], None
    for i, f in enumerate(free + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            if i - start >= min_width:
                gaps.append((start, i))
            start = None
    return gaps


def widest_gap(free):
    best, start = (0, 0), None
    for i, f in enumerate(free + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            if i - start > best[1] - best[0]:
                best = (start, i)
            start = None
    return best


def choose_exploration_gap(gaps, r_scan):
    """Score each candidate gap by width and novelty of the cells along it."""
    best_score = -1e9
    best_mid = (gaps[0][0] + gaps[0][1] - 1) // 2
    for a, b in gaps:
        width_norm = (b - a) / float(n)
        # Sample up to 3 sub-headings inside wide gaps so robot can peel off loops
        samples = [a + (b - a) // 4, (a + b - 1) // 2, max(a, b - 1 - (b - a) // 4)]
        for idx in samples:
            ang = angles[idx]
            dist = min(r_scan[idx], 2.0)
            wx = odom_x + dist * math.cos(odom_th + ang)
            wy = odom_y + dist * math.sin(odom_th + ang)
            key = (int(math.floor(wx / CELL)), int(math.floor(wy / CELL)))
            visits = visit_counts.get(key, 0)
            novelty = 1.0 / (1.0 + visits)
            score = width_norm + EXPLORE * novelty
            if score > best_score:
                best_score = score
                best_mid = idx
    return best_mid


step = 0
while robot.step(dt) != -1:
    # Update dead-reckoned odometry if exploration mode is active
    cur_l = left_enc.getValue()
    cur_r = right_enc.getValue()
    if prev_l is not None and math.isfinite(cur_l) and math.isfinite(cur_r):
        dl = (cur_l - prev_l) * WHEEL_RADIUS
        dr = (cur_r - prev_r) * WHEEL_RADIUS
        ds = 0.5 * (dl + dr)
        dth = (dr - dl) / AXLE
        odom_x += ds * math.cos(odom_th + 0.5 * dth)
        odom_y += ds * math.sin(odom_th + 0.5 * dth)
        odom_th += dth
        key = (int(math.floor(odom_x / CELL)), int(math.floor(odom_y / CELL)))
        visit_counts[key] = visit_counts.get(key, 0) + 1
    prev_l, prev_r = cur_l, cur_r

    r = [min(d, LOOKAHEAD) if math.isfinite(d) else LOOKAHEAD for d in lidar.getRangeImage()]
    if not r:
        continue

    k = min(range(n), key=r.__getitem__)
    dmin = r[k]
    free = [d > PARAMS["free"] for d in r]
    if dmin < LOOKAHEAD:
        half = math.atan2(BUBBLE, max(dmin, 1e-3))
        for i in range(n):
            if abs(angles[i] - angles[k]) < half:
                free[i] = False

    if EXPLORE > 0.0:
        gaps = all_gaps(free, min_width=8)
        if gaps:
            mid = choose_exploration_gap(gaps, r)
            target = angles[mid]
        else:
            a, b = widest_gap(free)
            target = angles[(a + b - 1) // 2] if b > a else math.pi / 2
    else:
        a, b = widest_gap(free)
        if b > a:
            mid = (a + b - 1) // 2
            target = angles[mid]
        else:
            target = math.pi / 2  # boxed in: turn left

    front = min(r[n // 3: 2 * n // 3])
    v = 0.0 if front < STOP_DIST else min(PARAMS["max_v"], PARAMS["slow"] * front)
    w = max(-PARAMS["max_w"], min(PARAMS["max_w"], PARAMS["k_turn"] * target))

    wl = (v - w * AXLE / 2) / WHEEL_RADIUS
    wr = (v + w * AXLE / 2) / WHEEL_RADIUS
    s = max(1.0, abs(wl) / MAX_SPEED, abs(wr) / MAX_SPEED)
    left.setVelocity(wl / s)
    right.setVelocity(wr / s)

    step += 1
    if step % 60 == 0:
        print(f"t={robot.getTime():6.1f}s  nearest={dmin:4.2f} m  front={front:4.2f} m  "
              f"heading_cmd={math.degrees(target):+5.1f} deg  v={v:4.2f} m/s")
