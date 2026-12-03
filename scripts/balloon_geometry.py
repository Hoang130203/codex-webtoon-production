"""Speaker-anchored vector balloons. Coordinates are final page pixels.

Bodies, mouth/face anchors, optional routing waypoints and protected hand/face
rectangles are authored from the inspected art. No semantic left/right preset
is accepted as a substitute for the actual speaker position.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw


def distance(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def unit(v):
    n = math.hypot(*v)
    return [v[0] / n, v[1] / n] if n else [1.0, 0.0]


def inside(p, r, pad=0):
    x, y, w, h = r
    return x - pad < p[0] < x + w + pad and y - pad < p[1] < y + h + pad


def _build_tail_geometry(cx, cy, rx, ry, mx, my, theta, protected, gap, via_pt=None):
    delta = min(0.14, 12 / min(rx, ry))
    arc = [
        [
            cx + rx * math.cos(theta + delta + (math.tau - 2 * delta) * i / 240),
            cy + ry * math.sin(theta + delta + (math.tau - 2 * delta) * i / 240),
        ]
        for i in range(241)
    ]
    a, b = arc[0], arc[-1]
    root = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]
    outward = unit([(root[0] - cx) / (rx * rx), (root[1] - cy) / (ry * ry)])
    heading = unit([mx - root[0], my - root[1]])
    # Reject backward-folding tails that cut back over the balloon body.
    if outward[0] * heading[0] + outward[1] * heading[1] < 0.08:
        return None
    length = min(88.0, distance(root, [mx, my]) - gap)
    if length < 10:
        return None
    # Stop before the speaker face or obstacle rather than crossing eyes/hands.
    for t in range(1, max(2, math.ceil(length) + 1)):
        q = [root[0] + heading[0] * t, root[1] + heading[1] * t]
        if any(inside(q, r, 3) for r in protected):
            length = min(length, t - 12)
            break
    if length < 10:
        return None

    tip = [root[0] + heading[0] * length, root[1] + heading[1] * length]
    if via_pt is not None:
        to_via = unit([via_pt[0] - root[0], via_pt[1] - root[1]])
        c1_dir = unit([outward[0] * 0.55 + to_via[0] * 0.45, outward[1] * 0.55 + to_via[1] * 0.45])
    else:
        c1_dir = outward
    c1 = [root[0] + c1_dir[0] * length * 0.38, root[1] + c1_dir[1] * length * 0.38]
    c2 = [tip[0] - heading[0] * length * 0.28, tip[1] - heading[1] * length * 0.28]

    center = []
    for i in range(61):
        t = i / 60
        s = 1 - t
        center.append([
            s**3 * root[0] + 3 * s * s * t * c1[0] + 3 * s * t * t * c2[0] + t**3 * tip[0],
            s**3 * root[1] + 3 * s * s * t * c1[1] + 3 * s * t * t * c2[1] + t**3 * tip[1],
        ])

    accum = [0.0]
    for p, q in zip(center, center[1:]):
        accum.append(accum[-1] + distance(p, q))
    total = accum[-1]
    if total < 10:
        return None
    bw = distance(a, b) / 2
    tangent = unit([center[1][0] - center[0][0], center[1][1] - center[0][1]])
    normal = [-tangent[1], tangent[0]]
    sign = 1 if normal[0] * (b[0] - root[0]) + normal[1] * (b[1] - root[1]) >= 0 else -1
    sideb, sidea = [], []
    for i, p in enumerate(center):
        prev = center[max(0, i - 1)]
        nxt = center[min(len(center) - 1, i + 1)]
        t_vec = unit([nxt[0] - prev[0], nxt[1] - prev[1]])
        n_vec = [-t_vec[1] * sign, t_vec[0] * sign]
        radius = bw * max(0.0, 1 - accum[i] / total) ** 0.82
        sideb.append([p[0] + n_vec[0] * radius, p[1] + n_vec[1] * radius])
        sidea.append([p[0] - n_vec[0] * radius, p[1] - n_vec[1] * radius])
    sideb[0] = b
    sidea[0] = a
    sideb[-1] = tip
    sidea[-1] = tip

    # Validate the entire tail footprint (center + both edges), not only centerline.
    if any(inside(p, r, 2) for p in center + sidea + sideb for r in protected):
        return None

    outline = arc + sideb[1:] + list(reversed(sidea[:-1]))
    outline.append(outline[0])
    return dict(
        arc=arc, a=a, b=b, root=root, heading=heading, tip=tip,
        center=center, sidea=sidea, sideb=sideb, outline=outline, total=total,
    )


def plan_balloon(body, mouth, face=None, via=None, obstacles=None, gap=16):
    x, y, w, h = map(float, body)
    cx = x + w / 2
    cy = y + h / 2
    rx = w / 2 - 2
    ry = h / 2 - 2
    protected = list(obstacles or [])
    if mouth is None:
        outline = [[cx + rx * math.cos(i * math.tau / 240), cy + ry * math.sin(i * math.tau / 240)] for i in range(241)]
        outline[-1] = outline[0]
        return dict(body=body, mouth=None, tip=None, terminal_direction=None, outline=outline, tail=[], collisions=[])

    mx, my = map(float, mouth)
    if face:
        protected.append(face)

    preferred = math.atan2((my - cy) / ry, (mx - cx) / rx)
    via_pt = [float(via[0][0]), float(via[0][1])] if via else None

    # Build candidate attachment angles: if a routing waypoint `via` is supplied,
    # also test angles biased toward `via[0]` before sweeping wider offsets.
    candidate_thetas = []
    if via_pt is not None:
        via_angle = math.atan2((via_pt[1] - cy) / ry, (via_pt[0] - cx) / rx)
        for offset in (0, -10, 10, -22, 22):
            candidate_thetas.append((via_angle + math.radians(offset), via_pt))
    for offset in (0, -15, 15, -30, 30, -45, 45, -60, 60, -75, 75, -90, 90):
        candidate_thetas.append((preferred + math.radians(offset), None))

    solution = None
    for theta, wp in candidate_thetas:
        cand = _build_tail_geometry(cx, cy, rx, ry, mx, my, theta, protected, gap, via_pt=wp)
        if cand is not None:
            solution = cand
            break

    if solution is None:
        raise ValueError('No short unobstructed tail route: move the balloon body away from protected art.')

    collisions = []
    for j, r in enumerate(protected):
        if any(inside(p, r) for p in solution['sidea'] + solution['sideb'] + solution['center']):
            collisions.append({'obstacle': j, 'box': r})

    return dict(
        body=body,
        mouth=mouth,
        face=face,
        tip=solution['tip'],
        terminal_direction=solution['heading'],
        outline=solution['outline'],
        tail=solution['center'],
        collisions=collisions,
        tail_length=solution['total'],
    )


def render_balloon(name, body, mouth=None, face=None, via=None, obstacles=None, out_dir='.', gap=16):
    g = plan_balloon(body, mouth, face, via, obstacles, gap)
    if g['collisions']:
        raise ValueError(f'Balloon tail crosses protected art: {g["collisions"]}')
    pts = g['outline']
    pad = 4
    x0 = math.floor(min(p[0] for p in pts)) - pad
    y0 = math.floor(min(p[1] for p in pts)) - pad
    x1 = math.ceil(max(p[0] for p in pts)) + pad
    y1 = math.ceil(max(p[1] for p in pts)) + pad
    W = x1 - x0
    H = y1 - y0
    scale = 3
    im = Image.new('RGBA', (W * scale, H * scale), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    p = [(round((px - x0) * scale), round((py - y0) * scale)) for px, py in pts]
    d.polygon(p, fill='white')
    d.line(p, fill='#14202A', width=round(2.2 * scale), joint='curve')
    folder = Path(out_dir)
    folder.mkdir(exist_ok=True, parents=True)
    path = folder / f'{name}.png'
    im.resize((W, H), Image.Resampling.LANCZOS).save(path)
    commands = 'M ' + ' L '.join(f'{px - x0:.2f} {py - y0:.2f}' for px, py in pts) + ' Z'
    (folder / f'{name}.svg').write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        f'<path d="{commands}" fill="white" stroke="#14202A" stroke-width="2.2" stroke-linejoin="round"/></svg>',
        encoding='utf-8',
    )
    g['asset_box'] = [x0, y0, W, H]
    g['path'] = str(path)
    return g
