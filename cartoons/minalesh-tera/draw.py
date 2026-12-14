#!/usr/bin/env python3
"""Ledesta editorial cartoon: ምናለሽ ተራ — pen-and-ink SVG generator (1920x1080 viewBox)."""
import base64, math, random, os

random.seed(7)
HERE = os.path.dirname(os.path.abspath(__file__))
INK = "#161412"
PAPER = "#f7f4ec"
out = []
def add(s): out.append(s)

def path(d, sw=2.0, fill="none", extra=""):
    stk = "" if "stroke=" in extra else f'stroke="{INK}"'
    add(f'<path d="{d}" {stk} stroke-width="{sw}" fill="{fill}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')
def line(x1, y1, x2, y2, sw=2.0, extra=""):
    add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{INK}" stroke-width="{sw}" stroke-linecap="round" {extra}/>')
def rect(x, y, w, h, sw=2.0, fill="none", extra=""):
    add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" stroke="{INK}" stroke-width="{sw}" fill="{fill}" {extra}/>')
def circ(x, y, r, sw=2.0, fill="none", extra=""):
    add(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" stroke="{INK}" stroke-width="{sw}" fill="{fill}" {extra}/>')
def ell(x, y, rx, ry, sw=2.0, fill="none", extra=""):
    add(f'<ellipse cx="{x:.1f}" cy="{y:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" stroke="{INK}" stroke-width="{sw}" fill="{fill}" {extra}/>')
def poly(pts, sw=2.0, fill="none", close=False, extra=""):
    d = "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts) + (" Z" if close else "")
    path(d, sw, fill, extra)

def hatch_region(x, y, w, h, gap=5, ang=45, sw=0.8, clip_id=None):
    """Diagonal hatch lines clipped to a rect."""
    cid = clip_id or f"c{random.randint(0, 10**9)}"
    add(f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#{cid})">')
    L = w + h
    t = math.radians(ang)
    dx, dy = math.cos(t), math.sin(t)
    k = -L
    while k < L:
        cx, cy = x + w / 2 + k * -dy, y + h / 2 + k * dx
        line(cx - dx * L, cy - dy * L, cx + dx * L, cy + dy * L, sw)
        k += gap
    add('</g>')

# ---------------------------------------------------------------- people
POSES = {
    "stand":  dict(aL=[(-9,-78),(-13,-60),(-12,-44)], aR=[(9,-78),(13,-60),(12,-44)], lL=[(-5,-45),(-6,-22),(-7,0)], lR=[(5,-45),(6,-22),(7,0)]),
    "walk":   dict(aL=[(-9,-78),(-15,-62),(-18,-48)], aR=[(9,-78),(14,-60),(20,-50)], lL=[(-4,-45),(-11,-22),(-16,0)], lR=[(4,-45),(9,-22),(15,0)]),
    "sit":    dict(aL=[(-9,-78),(-8,-60),(4,-52)], aR=[(9,-78),(12,-60),(18,-52)], lL=[(-4,-45),(14,-45),(14,-2)], lR=[(4,-45),(20,-44),(20,0)]),
    "eat":    dict(aL=[(-9,-78),(-8,-60),(4,-52)], aR=[(9,-78),(18,-66),(8,-86)], lL=[(-4,-45),(14,-45),(14,-2)], lR=[(4,-45),(20,-44),(20,0)]),
    "reach":  dict(aL=[(-9,-78),(-8,-60),(4,-52)], aR=[(9,-78),(22,-62),(34,-56)], lL=[(-4,-45),(14,-45),(14,-2)], lR=[(4,-45),(20,-44),(20,0)]),
    "dance":  dict(aL=[(-9,-78),(-20,-88),(-22,-104)], aR=[(9,-78),(20,-90),(24,-104)], lL=[(-4,-45),(-12,-24),(-12,0)], lR=[(4,-45),(12,-26),(18,-4)]),
    "eskista":dict(aL=[(-9,-78),(-20,-66),(-10,-52)], aR=[(9,-78),(20,-66),(10,-52)], lL=[(-5,-45),(-9,-22),(-8,0)], lR=[(5,-45),(9,-22),(8,0)]),
    "point":  dict(aL=[(-9,-78),(-13,-60),(-12,-44)], aR=[(9,-78),(24,-82),(38,-86)], lL=[(-5,-45),(-6,-22),(-7,0)], lR=[(5,-45),(6,-22),(7,0)]),
    "handout":dict(aL=[(-9,-78),(-13,-60),(-12,-44)], aR=[(9,-78),(20,-64),(33,-60)], lL=[(-5,-45),(-6,-22),(-7,0)], lR=[(5,-45),(6,-22),(7,0)]),
    "carry":  dict(aL=[(-9,-78),(-14,-94),(-6,-104)], aR=[(9,-78),(14,-94),(6,-104)], lL=[(-4,-45),(-11,-22),(-16,0)], lR=[(4,-45),(9,-22),(15,0)]),
    "work":   dict(aL=[(-9,-78),(4,-70),(18,-72)], aR=[(9,-78),(20,-74),(30,-80)], lL=[(-5,-45),(-9,-22),(-12,0)], lR=[(5,-45),(9,-22),(12,0)]),
    "hold":   dict(aL=[(-9,-78),(-4,-62),(6,-58)], aR=[(9,-78),(12,-62),(6,-58)], lL=[(-5,-45),(-6,-22),(-7,0)], lR=[(5,-45),(6,-22),(7,0)]),
    "play":   dict(aL=[(-9,-78),(-2,-66),(10,-70)], aR=[(9,-78),(16,-62),(10,-56)], lL=[(-4,-45),(14,-45),(14,-2)], lR=[(4,-45),(20,-44),(20,0)]),
    "groundsit": dict(aL=[(-9,-78),(-6,-60),(6,-52)], aR=[(9,-78),(12,-60),(8,-50)], lL=[(-4,-45),(12,-40),(-4,-34)], lR=[(4,-45),(18,-38),(6,-34)]),
}

def person(x, y, s=1.0, pose="stand", flip=False, kind="man", hat=None, face=0, scarf=False, child=False):
    p = POSES[pose]
    sw = 1.9 / s
    fx = -1 if flip else 1
    dy = 34 if pose == "groundsit" else 0
    add(f'<g transform="translate({x:.1f},{y+dy*s:.1f}) scale({fx*s:.3f},{s:.3f})" stroke="{INK}" stroke-width="{sw:.2f}" fill="none" stroke-linecap="round" stroke-linejoin="round">')
    def pl(pts, w=None):
        add('<path d="M' + " L".join(f"{a},{b}" for a, b in pts) + f'" {"stroke-width=\"%.2f\"" % w if w else ""}/>')
    # legs (trousers as thick strokes)
    if kind == "woman" and pose not in ("sit", "eat", "reach", "play", "groundsit"):
        add(f'<path d="M-9,-78 L-15,-8 Q0,-3 15,-8 L9,-78 Z" fill="{PAPER}"/>')
        add('<path d="M-11,-50 Q0,-46 11,-50" stroke-width="%.2f"/>' % (sw * .6))
        pl([(-6, -8), (-7, 0)]); pl([(6, -8), (7, 0)])
    else:
        pl(p["lL"], sw * 1.45); pl(p["lR"], sw * 1.45)
        add(f'<path d="M{p["lL"][-1][0]-4},{p["lL"][-1][1]} l7,0" stroke-width="{sw*1.3:.2f}"/>')
        add(f'<path d="M{p["lR"][-1][0]-2},{p["lR"][-1][1]} l7,0" stroke-width="{sw*1.3:.2f}"/>')
        if kind == "woman":
            add(f'<path d="M-9,-78 L-11,-44 L{p["lR"][1][0]+3},{p["lR"][1][1]+6} L9,-78 Z" fill="{PAPER}"/>')
    # torso
    add(f'<path d="M-9,-79 Q-11,-62 -8,-45 L8,-45 Q11,-62 9,-79 Q0,-83 -9,-79 Z" fill="{PAPER}"/>')
    if kind == "suit":
        add('<path d="M-3,-80 L0,-68 L3,-80 M0,-68 L0,-48" />')
    if scarf or kind == "woman":
        add(f'<path d="M-10,-80 Q-4,-66 6,-72 Q10,-76 10,-80 M6,-72 L12,-56" stroke-width="{sw*.8:.2f}"/>')
    # arms
    pl(p["aL"], sw * 1.1); pl(p["aR"], sw * 1.1)
    # head
    add(f'<circle cx="0" cy="-90" r="7.5" fill="{PAPER}"/>')
    if kind == "woman":
        add(f'<path d="M-8,-90 Q-9,-100 0,-100 Q9,-100 8,-90 Q6,-95 0,-95 Q-6,-95 -8,-90 Z" fill="{INK}"/>')
        add(f'<path d="M-8,-92 Q-11,-80 -8,-76" stroke-width="{sw*.8:.2f}"/>')
    else:
        add(f'<path d="M-7.5,-92 Q-6,-99 0,-99 Q6,-99 7.5,-92 Q4,-95 0,-95 Q-4,-95 -7.5,-92 Z" fill="{INK}"/>')
    if hat == "hard":
        add(f'<path d="M-9,-93 Q0,-107 9,-93 Z M-11,-93 L11,-93" fill="{PAPER}"/>')
    if hat == "cap":
        add(f'<path d="M-8,-94 Q0,-102 8,-94 Z M8,-94 l6,1" fill="{INK}"/>')
    if hat == "bundle":
        add(f'<ellipse cx="0" cy="-104" rx="10" ry="6" fill="{PAPER}"/><path d="M-6,-104 Q0,-100 6,-104" />')
    # face (profile hint)
    add(f'<circle cx="{2.5 + face}" cy="-91" r="0.9" fill="{INK}" stroke="none"/><circle cx="{-2.5 + face}" cy="-91" r="0.9" fill="{INK}" stroke="none"/>')
    add(f'<path d="M{-2+face},-86.5 Q{face},-85.5 {2+face},-86.5" stroke-width="{sw*.6:.2f}"/>')
    add('</g>')

# ---------------------------------------------------------------- room box (elevated 3/4 cutaway)
def room(x, y, w, h):
    bx, by, bw, bh = x + 16, y + 10, w - 32, h - 42
    rect(x, y, w, h, 1.6, PAPER)
    rect(bx, by, bw, bh, 1.2)
    for (ax, ay), (cx, cy) in [((x, y), (bx, by)), ((x + w, y), (bx + bw, by)), ((x, y + h), (bx, by + bh)), ((x + w, y + h), (bx + bw, by + bh))]:
        line(ax, ay, cx, cy, 1.1)
    # floor boards converging
    for i in range(1, 6):
        fx0 = bx + bw * i / 6; fx1 = x + w * i / 6
        line(fx0, by + bh, fx1, y + h, 0.5, 'stroke-opacity=".6"')
    # identical showcase spotlight (the building lights every room the same way)
    sx = x + w / 2
    add(f'<path d="M{sx-7},{y+2} L{sx+7},{y+2} L{sx+4},{y+8} L{sx-4},{y+8} Z" fill="{INK}"/>')
    add(f'<path d="M{sx-4},{y+8} L{bx+12},{by+bh} M{sx+4},{y+8} L{bx+bw-12},{by+bh}" stroke="{INK}" stroke-width="0.6" stroke-dasharray="2 4" stroke-opacity=".55"/>')
    return bx, by, bw, bh

def glint(x, y, w, h):
    for k, l in ((0, 26), (9, 14)):
        add(f'<path d="M{x+w-34+k},{y+h*0.18} l{l*0.55:.1f},{-l*0.55:.1f}" stroke="#ffffff" stroke-width="3" stroke-linecap="round" opacity=".95"/>')
        add(f'<path d="M{x+w-34+k},{y+h*0.18} l{l*0.55:.1f},{-l*0.55:.1f}" stroke="{INK}" stroke-width="0.6" stroke-linecap="round" opacity=".45" transform="translate(1.5,1.5)"/>')

def house_shack(x, y, w, h, broken=0.0):
    """Addis-style plastered house with corrugated (chereka) roof. y = ground."""
    rect(x, y - h, w, h, 1.6, PAPER)
    hatch_region(x, y - h, w, h, gap=6, ang=60, sw=0.4)
    rx0, rx1 = x - 6, x + w + 6
    roof = [(rx0, y - h), (x + w * .5, y - h - h * .45), (rx1, y - h)]
    if broken:
        roof = [(rx0, y - h), (x + w * .3, y - h - h * .3), (x + w * .45, y - h - h * .15), (x + w * .55, y - h + 4)]
    poly(roof, 1.8, PAPER, close=not broken)
    for i in range(1, 8 if not broken else 4):
        t = i / 8
        line(rx0 + (x + w * .5 - rx0) * t, y - h - h * .45 * t if not broken else y - h - h * .3 * t, rx0 + (x + w * .5 - rx0) * t, y - h, 0.5)
    rect(x + w * .14, y - h * .62, w * .2, h * .62, 1.4, PAPER)
    rect(x + w * .55, y - h * .75, w * .26, h * .3, 1.4, PAPER)
    line(x + w * .68, y - h * .75, x + w * .68, y - h * .45, 1)

# ---------------------------------------------------------------- scenes
def scene_architecture(x, y, w, h):
    bx, by, bw, bh = room(x, y, w, h)
    x, w = x + (w - 228) / 2, 228
    g = y + h - 12
    # gallery table with skyscraper model
    rect(x + 50, g - 30, 120, 8, 1.6, PAPER); line(x + 58, g - 22, x + 58, g, 1.6); line(x + 162, g - 22, x + 162, g, 1.6)
    towers = [(62, 40, 14), (78, 70, 16), (96, 92, 14), (112, 58, 16), (130, 78, 12), (144, 46, 14)]
    for ox, th, tw in towers:
        rect(x + ox, g - 30 - th, tw, th, 1.3, PAPER)
        for k in range(6, th, 7):
            line(x + ox + 2, g - 30 - th + k, x + ox + tw - 2, g - 30 - th + k, 0.5)
    path(f"M{x+103},{g-122} L{x+103},{g-136}", 1.2)
    person(x + 32, g + 2, .58, "point", kind="suit", face=1.5)
    person(x + 198, g + 2, .56, "hold", flip=True, kind="woman", face=1.5)
    glint(x, y, w, h)

def scene_demolition(x, y, w, h):
    bx, by, bw, bh = room(x, y, w, h)
    x, w = x + (w - 228) / 2, 228
    g = y + h - 12
    house_shack(x + 92, g, 88, 52, broken=1)
    # rubble
    for i in range(16):
        rx, ry = x + 120 + random.uniform(-25, 70), g - random.uniform(0, 12)
        poly([(rx, ry), (rx + random.uniform(4, 9), ry - random.uniform(2, 6)), (rx + random.uniform(6, 12), ry)], 1, PAPER, close=True)
    # excavator arm entering from right
    path(f"M{x+w-18},{g-20} L{x+w-40},{g-96} L{x+176},{g-70}", 6.5)
    path(f"M{x+w-18},{g-20} L{x+w-40},{g-96} L{x+176},{g-70}", 3.8, extra=f'stroke="{PAPER}"')
    path(f"M{x+176},{g-70} l-16,4 l2,18 l18,-4 Z", 1.8, PAPER)
    for k in range(3):
        line(x + 162 + k * 5, g - 48 + k, x + 164 + k * 5, g - 42 + k, 1.2)
    # family with belongings, standing aside
    person(x + 34, g + 2, .55, "carry", kind="woman", hat="bundle")
    person(x + 58, g + 2, .36, "hold", kind="woman", child=True)
    person(x + 74, g + 2, .55, "hold", kind="man")
    rect(x + 70, g - 26, 14, 10, 1.2, PAPER)
    # bed frame & mattress carried out
    rect(x + 20, g - 12, 34, 8, 1.2, PAPER)
    glint(x, y, w, h)

def scene_war(x, y, w, h):
    bx, by, bw, bh = room(x, y, w, h)
    x, w = x + (w - 228) / 2, 228
    g = y + h - 12
    # ruined wall
    poly([(bx + 20, by + bh), (bx + 20, by + 30), (bx + 40, by + 18), (bx + 52, by + 40), (bx + 70, by + 26), (bx + 74, by + bh)], 1.6, PAPER, close=True)
    hatch_region(bx + 20, by + 18, 54, bh - 18, gap=4, ang=-30, sw=0.5)
    rect(bx + 34, by + 46, 14, 14, 1.4, PAPER)
    # abandoned, burnt-out armoured vehicle (no people inside)
    tx, ty = x + 120, g
    path(f"M{tx},{ty-6} Q{tx-6},{ty-12} {tx},{ty-18} L{tx+78},{ty-18} Q{tx+84},{ty-12} {tx+78},{ty-6} Z", 2, PAPER)
    for k in range(6):
        circ(tx + 8 + k * 12.5, ty - 12, 4.2, 1.2)
    path(f"M{tx+10},{ty-18} L{tx+16},{ty-36} L{tx+60},{ty-36} L{tx+70},{ty-18} Z", 2, PAPER)
    hatch_region(tx + 12, ty - 36, 58, 18, gap=3, ang=45, sw=0.6)
    path(f"M{tx+24},{ty-44} Q{tx+38},{ty-48} {tx+46},{ty-40} L{tx+46},{ty-36} L{tx+24},{ty-36} Z", 1.8, PAPER)
    path(f"M{tx+46},{ty-42} L{tx+96},{ty-56}", 3.5)  # gun barrel, drooping
    # smoke curls
    for k in range(4):
        cx_, cy_ = tx + 30 + k * 6, ty - 56 - k * 12
        path(f"M{cx_},{cy_} q-8,-6 0,-12 q8,-6 0,-12", 1.2, extra='stroke-opacity=".7"')
    # displaced mother and child walking away, bundle on head
    person(x + 44, g + 2, .55, "carry", kind="woman", hat="bundle", flip=True)
    person(x + 62, g + 2, .34, "walk", kind="man", flip=True)
    # broken pole, wires
    line(x + 214, g, x + 206, by + 6, 2.2); path(f"M{x+206},{by+10} Q{x+190},{by+30} {x+172},{by+20}", 1)
    glint(x, y, w, h)

def scene_construction(x, y, w, h):
    bx, by, bw, bh = room(x, y, w, h)
    x, w = x + (w - 228) / 2, 228
    g = y + h - 12
    # scaffold
    sx0, sx1, st = x + 70, x + 190, by + 6
    for xx in (sx0, sx0 + 40, sx0 + 80, sx1):
        line(xx, g, xx, st, 1.6)
    for yy in (g - 30, g - 60, st + 4):
        line(sx0 - 4, yy, sx1 + 4, yy, 1.6)
        rect(sx0, yy - 3, sx1 - sx0, 3, 0.8, PAPER)
    for k in range(3):
        line(sx0 + k * 40, g - 30 - 30 * (k % 2), sx0 + k * 40 + 40, g - 30 * (1 - k % 2), 0.8)
    # block wall being laid
    for r in range(3):
        for c in range(6):
            rect(sx0 + 2 + c * 19 + (r % 2) * 9, g - 10 - r * 10, 18, 9, 0.9, PAPER)
    # crane hook with rebar bundle
    line(x + 40, by - 2, x + 40, by + 34, 1); path(f"M{x+40},{by+34} q-5,4 0,8", 1.4)
    for k in range(4):
        line(x + 22, by + 46 + k * 2, x + 60, by + 44 + k * 2, 1.2)
    # workers in hard hats
    person(x + 108, g - 58, .5, "work", hat="hard")
    person(x + 160, g - 28, .5, "work", hat="hard", flip=True)
    person(x + 40, g + 2, .55, "carry", hat="hard")
    rect(x + 32, g - 64, 18, 8, 1.2, PAPER)
    # wheelbarrow
    path(f"M{x+200},{g-14} l22,0 l-6,10 l-14,0 Z", 1.4, PAPER); circ(x + 206, g - 3, 3.5, 1.2)
    glint(x, y, w, h)

def tree(cx, g, r=22, trunk=30):
    path(f"M{cx-3},{g} L{cx-2},{g-trunk} M{cx+3},{g} L{cx+2},{g-trunk}", 1.6)
    pts = []
    n = 11
    for i in range(n + 1):
        a = math.pi * 2 * i / n
        rr = r * (0.9 + 0.12 * math.sin(i * 2.7))
        pts.append((cx + rr * math.cos(a), g - trunk - r * .7 + rr * .8 * math.sin(a)))
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(1, len(pts)):
        mx = (pts[i - 1][0] + pts[i][0]) / 2 + (pts[i][0] - cx) * .25
        my = (pts[i - 1][1] + pts[i][1]) / 2 + (pts[i][1] - (g - trunk - r * .7)) * .25
        d += f" Q{mx:.1f},{my:.1f} {pts[i][0]:.1f},{pts[i][1]:.1f}"
    path(d, 1.5, PAPER)
    for k in range(6):
        a = random.uniform(0, 6.28); rr = random.uniform(2, r * .7)
        path(f"M{cx+rr*math.cos(a):.1f},{g-trunk-r*.7+rr*.7*math.sin(a):.1f} q3,-3 6,0", 0.8)

def scene_park(x, y, w, h):
    bx, by, bw, bh = room(x, y, w, h)
    x, w = x + (w - 228) / 2, 228
    g = y + h - 12
    path(f"M{bx},{by+bh} Q{x+w/2},{by+bh-14} {bx+bw},{by+bh}", 0.8)
    tree(x + 40, g - 4, 24, 34); tree(x + 206, g - 2, 22, 32); tree(x + 120, by + bh + 2, 14, 18)
    # fountain
    ell(x + 120, g - 6, 30, 6, 1.6, PAPER)
    path(f"M{x+120},{g-8} L{x+120},{g-30} M{x+120},{g-30} q-12,2 -16,20 M{x+120},{g-30} q12,2 16,20", 1.1)
    # bench + elder reading
    rect(x + 160, g - 20, 40, 4, 1.4, PAPER); line(x + 164, g - 16, x + 164, g, 1.4); line(x + 196, g - 16, x + 196, g, 1.4)
    person(x + 172, g + 2, .5, "hold", kind="man", scarf=True)
    # child with balloon, couple strolling
    person(x + 78, g + 2, .34, "walk")
    line(x + 84, g - 30, x + 92, g - 66, 0.8); ell(x + 92, g - 74, 7, 9, 1.4, PAPER)
    person(x + 58, g + 2, .52, "walk", kind="woman")
    glint(x, y, w, h)

def scene_hunger(x, y, w, h):
    bx, by, bw, bh = room(x, y, w, h)
    x, w = x + (w - 228) / 2, 228
    g = y + h - 12
    # dry ground cracks
    for k in range(6):
        sx = x + 24 + k * 34
        path(f"M{sx},{g} l6,-4 l4,3 l7,-3", 0.7)
    # mother seated with child, empty mesob
    person(x + 50, g, .55, "groundsit", kind="woman", face=1)
    person(x + 66, g + 4, .3, "groundsit", kind="man")
    mx_, my_ = x + 100, g - 4
    path(f"M{mx_-12},{my_} L{mx_-8},{my_-16} L{mx_+8},{my_-16} L{mx_+12},{my_} Z", 1.4, PAPER)
    ell(mx_, my_ - 16, 12, 3, 1.4, PAPER)
    for k in range(3):
        line(mx_ - 10 + k, my_ - 4 - k * 4, mx_ + 10 - k, my_ - 4 - k * 4, 0.6)
    # queue with jerrycans
    for i, px in enumerate((150, 176, 202)):
        person(x + px, g + 2 - i * 2, .5 - i * .03, "hold", kind="woman" if i % 2 == 0 else "man", flip=True)
        rect(x + px - 4, g - 12 - i * 2, 9, 12, 1.2, PAPER)
    # last grain sack, folded over
    path(f"M{x+126},{g} l-4,-20 q8,-6 16,0 l-2,20 Z", 1.4, PAPER)
    path(f"M{x+122},{g-20} q8,4 16,0", 0.8)
    glint(x, y, w, h)

def scene_restaurant(x, y, w, h):
    bx, by, bw, bh = room(x, y, w, h)
    x, w = x + (w - 228) / 2, 228
    g = y + h - 12
    # hanging lamps
    for lx in (x + 70, x + 170):
        line(lx, y + 10, lx, y + 30, 0.8); path(f"M{lx-8},{y+38} Q{lx},{y+26} {lx+8},{y+38} Z", 1.2, PAPER)
    # big mesob table with injera
    for cx_ in (x + 72, x + 168):
        path(f"M{cx_-16},{g} L{cx_-10},{g-24} L{cx_+10},{g-24} L{cx_+16},{g} Z", 1.4, PAPER)
        hatch_region(cx_ - 14, g - 24, 28, 24, gap=3.5, ang=35, sw=0.5)
        ell(cx_, g - 26, 26, 5, 1.6, PAPER)
        for k in range(4):
            circ(cx_ - 14 + k * 9, g - 27, 2.4, 1)
        # diners around
        person(cx_ - 34, g + 2, .5, "eat", face=1.5)
        person(cx_ + 34, g + 2, .5, "reach", flip=True, kind="woman", face=1.5)
    person(x + 120, g - 4, .42, "eat", kind="woman", face=0)
    # waiter with tray and jebena
    person(x + 214, g + 2, .52, "hold", flip=True, kind="suit")
    ell(x + 210, g - 32, 10, 2.5, 1.2, PAPER)
    path(f"M{x+206},{g-34} q-2,-8 4,-10 q6,2 4,10 M{x+210},{g-44} l0,-4", 1.1)
    glint(x, y, w, h)

def scene_empty(x, y, w, h):
    bx, by, bw, bh = room(x, y, w, h)
    x, w = x + (w - 228) / 2, 228
    g = y + h - 12
    # bare bulb
    line(x + w / 2 + 40, y + 10, x + w / 2 + 40, by + 26, 0.8); circ(x + w / 2 + 40, by + 31, 5, 1.2, PAPER)
    # pale rectangle where a picture used to hang + nail
    rect(bx + 30, by + 14, 34, 26, 0.8, extra='stroke-dasharray="3 3"'); circ(bx + 47, by + 12, 1.2, 1, INK)
    # window with curtain-less frame
    rect(bx + bw - 64, by + 12, 40, 38, 1.4, PAPER); line(bx + bw - 44, by + 12, bx + bw - 44, by + 50, 1); line(bx + bw - 64, by + 31, bx + bw - 24, by + 31, 1)
    # light square on floor, dust, corner cobweb
    poly([(bx + bw - 70, by + bh + 2), (bx + bw - 30, by + bh + 2), (bx + bw - 10, g - 6), (bx + bw - 58, g - 6)], 0.6, extra='stroke-dasharray="2 3"')
    path(f"M{bx},{by+18} Q{bx+8},{by+8} {bx+18},{by} M{bx},{by+10} Q{bx+4},{by+4} {bx+10},{by} M{bx+3},{by+3} L{bx+14},{by+14}", 0.6)
    # floor outline where a carpet lay
    poly([(x + 60, g - 22), (x + 150, g - 22), (x + 160, g - 6), (x + 50, g - 6)], 0.7, close=True, extra='stroke-dasharray="3 4"')
    glint(x, y, w, h)

def scene_music(x, y, w, h):
    bx, by, bw, bh = room(x, y, w, h)
    x, w = x + (w - 228) / 2, 228
    g = y + h - 12
    # little stage
    rect(bx + 4, g - 18, 86, 6, 1.4, PAPER)
    # masinko player (seated)
    person(x + 40, g - 12, .48, "play", face=1)
    path(f"M{x+50},{g-56} l-4,30 M{x+46},{g-28} l-6,4 l8,4 l6,-4 Z", 1.3, PAPER)
    # krar player
    person(x + 84, g - 12, .48, "play", flip=True, kind="woman")
    path(f"M{x+70},{g-36} l-14,-28 M{x+82},{g-36} l2,-30 M{x+56},{g-64} L{x+84},{g-66}", 1.2)
    ell(x + 76, g - 32, 8, 6, 1.3, PAPER)
    # kebero drum
    path(f"M{x+110},{g} L{x+106},{g-20} L{x+124},{g-20} L{x+120},{g} Z", 1.3, PAPER); ell(x + 115, g - 20, 9, 2.5, 1.2, PAPER)
    # eskista dancers
    person(x + 158, g + 2, .55, "eskista", face=1)
    person(x + 200, g + 2, .55, "dance", kind="woman", flip=True)
    for k in range(3):
        path(f"M{x+150+k*20},{by+14+k*4} q3,-4 6,0 q3,4 6,0", 0.8)  # music notes as wavy marks
        circ(x + 150 + k * 20, by + 22 + k * 4, 1.8, 1, INK)
    glint(x, y, w, h)

def scene_bribery(x, y, w, h):
    bx, by, bw, bh = room(x, y, w, h)
    x, w = x + (w - 228) / 2, 228
    g = y + h - 12
    # file cabinets & stacks
    for k in range(3):
        rect(bx + 6 + k * 22, by + 14, 20, bh - 14, 1.2, PAPER)
        for j in range(3):
            line(bx + 9 + k * 22, by + 26 + j * 16, bx + 23 + k * 22, by + 26 + j * 16, 0.8)
    # desk
    rect(x + 86, g - 34, 96, 7, 1.6, PAPER); rect(x + 90, g - 27, 26, 27, 1.4, PAPER)
    for j in range(5):
        rect(x + 140 + j * 1.5, g - 40 - j * 4, 30, 4, 0.9, PAPER)
    # stamp
    rect(x + 118, g - 42, 8, 6, 1.1, INK); line(x + 122, g - 42, x + 122, g - 50, 1.6)
    # official (seated, eyes elsewhere) receives envelope below desk edge
    person(x + 196, g + 2, .55, "reach", flip=True, kind="suit", face=-2)
    # citizen passing envelope, looking away
    person(x + 70, g + 2, .55, "handout", kind="man", face=-2, scarf=True)
    rect(x + 86, g - 32, 14, 9, 1.3, PAPER); path(f"M{x+86},{g-32} l7,5 l7,-5", 0.9)
    glint(x, y, w, h)

# ---------------------------------------------------------------- the man (stand-in for the Ledesta character)
def our_man(x, y, s):
    """Feet at (x, y); s = px per unit; ~100 units tall."""
    sw = 2.2 / s * 1.0
    add(f'<g transform="translate({x},{y}) scale({s})" stroke="{INK}" stroke-width="{sw:.3f}" fill="none" stroke-linecap="round" stroke-linejoin="round">')
    W = f'fill="{PAPER}"'
    # shoes
    add(f'<path d="M-12,-1 Q-14,-6 -8,-6 L-2,-5 Q-1,0 -3,0 L-12,0 Z" fill="{INK}"/>')
    add(f'<path d="M5,-1 Q4,-6 9,-6 L15,-4 Q18,-1 15,0 L6,0 Z" fill="{INK}"/>')
    # arms first, so the jacket overlaps the shoulders
    add(f'<path d="M-11,-74 Q-21,-62 -21,-46 L-21,-38 L-14,-38 L-14,-50 Q-13,-60 -7,-68 Z" {W}/>')
    add(f'<path d="M-21,-38 q-1,6 1,8 q2,1 3,-1 q1,2 3,0 q1,-3 0,-7 Z" {W} stroke-width="{sw*.8:.3f}"/>')
    add(f'<path d="M-19,-37 l0,5 M-16,-37 l0,5" stroke-width="{sw*.5:.3f}"/>')
    add(f'<path d="M9,-75 Q24,-76 27,-88 Q28,-97 15,-103 L10,-97 Q19,-93 19,-87 Q17,-80 8,-66 Z" {W}/>')
    # trousers (slightly baggy, one knee turned in = bewildered stance)
    add(f'<path d="M-11,-44 Q-12,-22 -11,-6 L-2,-6 Q-2,-24 0,-36 Q2,-24 4,-6 L14,-6 Q13,-24 11,-44 Z" {W}/>')
    add('<path d="M0,-36 L0,-42 M-7,-20 q2,-2 3,0 M9,-22 q-2,-1 -3,1" stroke-width="%.3f"/>' % (sw * .6))
    # shirt + jacket (a touch too big)
    add(f'<path d="M-14,-74 Q-18,-58 -15,-40 L15,-40 Q18,-58 14,-74 Q0,-80 -14,-74 Z" {W}/>')
    hatch = []
    add(f'<path d="M-4,-76 L0,-64 L4,-76" {W}/>')
    add('<path d="M0,-64 L0,-41 M-1.6,-58 h0.2 M-1.6,-51 h0.2 M-1.6,-45 h0.2" />')
    add(f'<path d="M-14,-74 L-5,-62 L-6,-41 M14,-74 L5,-62 L6,-41" stroke-width="{sw*.8:.3f}"/>')
    add(f'<path d="M-12,-50 h5 M7,-50 h5" stroke-width="{sw*.7:.3f}"/>')
    # netela scarf over the shoulders, tibeb border
    add(f'<path d="M-15,-73 Q-8,-66 -2,-74 Q-4,-62 -12,-56 Q-17,-62 -15,-73 Z" {W}/>')
    add(f'<path d="M-13,-60 l2,-1 l1,2 l2,-1 l1,2" stroke-width="{sw*.5:.3f}"/>')
    add(f'<path d="M12,-74 Q16,-60 17,-48 L20,-36" stroke-width="{sw*.9:.3f}"/>')
    # neck & head group (tilted)
    add('<g transform="rotate(-11 0 -78)">')
    add(f'<path d="M-3,-77 L-3,-82 M3,-77 L3,-82" />')
    add(f'<path d="M-10,-92 Q-11,-104 0,-106 Q11,-104 10,-92 Q10,-82 0,-80 Q-10,-82 -10,-92 Z" {W}/>')
    # ears
    add(f'<path d="M-10,-94 q-3,1 -2,5 q1,2 2,1 M10,-94 q3,1 2,5 q-1,2 -2,1" {W}/>')
    # short curly hair with receding line
    curls = "".join(f"M{cx:.1f},{cy:.1f} q1.2,-1.6 2.4,0 " for cx, cy in [(-9, -98), (-7, -101), (-4.5, -103), (2, -103.5), (5, -102), (7.5, -99.5), (-8.5, -95), (8.5, -95.5)])
    add(f'<path d="M-10,-93 Q-12,-104 -4,-106.5 Q-1,-103.5 0,-104 Q1,-103.5 4,-106.5 Q12,-104 10,-93 Q9,-98 6,-100 Q2,-101 0,-101 Q-2,-101 -6,-100 Q-9,-98 -10,-93 Z" fill="{INK}" stroke-width="{sw*.6:.3f}"/>')
    add(f'<path d="{curls}" stroke-width="{sw*.7:.3f}" stroke="{INK}"/>')
    # eyebrows raised high
    add(f'<path d="M-7.5,-96.5 Q-5,-99.5 -2,-97 M2,-97.5 Q5,-100.5 8,-97.5" stroke-width="{sw*.9:.3f}"/>')
    # eyes: wide, pupils looking in different directions
    add(f'<ellipse cx="-4.5" cy="-92.5" rx="2.6" ry="3" {W} stroke-width="{sw*.7:.3f}"/>')
    add(f'<ellipse cx="4.5" cy="-92.5" rx="2.6" ry="3" {W} stroke-width="{sw*.7:.3f}"/>')
    add(f'<circle cx="-6" cy="-93.6" r="1.1" fill="{INK}" stroke="none"/>')
    add(f'<circle cx="5.9" cy="-91.4" r="1.1" fill="{INK}" stroke="none"/>')
    # nose, moustache, small puzzled mouth
    add(f'<path d="M0,-91.5 Q-1.8,-87.5 0,-87 Q1.4,-87 1.6,-88" stroke-width="{sw*.8:.3f}"/>')
    add(f'<path d="M-3.6,-85.4 Q-2,-86.6 0,-85.8 Q2,-86.6 3.6,-85.4 Q2,-84.7 0,-85.2 Q-2,-84.7 -3.6,-85.4 Z" fill="{INK}" stroke-width="{sw*.5:.3f}"/>')
    add(f'<ellipse cx="0.4" cy="-82.6" rx="1" ry="1.25" fill="{INK}" stroke-width="{sw*.4:.3f}"/>')
    # cheek folds
    add(f'<path d="M-7,-86 q-1,2 0,3 M7,-86.5 q1,2 0,3" stroke-width="{sw*.5:.3f}"/>')
    add(f'<path d="M1,-102 Q3,-110 11,-108 Q16,-102 11,-97 Q4,-96 1,-102 Z" {W} stroke-width="{sw*.8:.3f}"/>')
    add(f'<path d="M2,-104 q1,-4 3,-5 M5,-106 q1,-3 3,-3 M8,-106 q2,-2 4,-1" stroke-width="{sw*.7:.3f}"/>')
    add(f'<path d="M19,-110 q3,-2 4,1 M20,-105 q3,-1 4,2" stroke-width="{sw*.6:.3f}"/>')
    add('</g>')
    add(f'<path d="M16,-103 L10.5,-97 L3,-99 L5,-106 Z" {W} stroke-width="{sw*.8:.3f}"/>')
    add('</g>')

# ---------------------------------------------------------------- composition
W_, H_ = 1920, 1080
X0, X1 = 480, 1440          # main tower body
AX0, AX1 = 780, 1140        # the corridor atrium (central spine, full height)
ROW1 = 250
RH = 130
ROWS = [ROW1 + i * RH for i in range(6)]   # 250 .. 900
GF, STREET = 900, 1010

def lerp(a, b, t): return a + (b - a) * t

# ---- background: Entoto hills, distant Addis, cranes
path("M0,690 Q140,620 260,656 Q360,690 480,640 L480,1010 L0,1010 Z", 1.4, PAPER)
for k in range(40):
    tx = random.uniform(10, 470); ty = 680 - 40 * math.sin(tx / 130) + random.uniform(-6, 6)
    path(f"M{tx:.0f},{ty:.0f} l0,-14 M{tx-4:.0f},{ty-10:.0f} q4,-12 8,0", 0.8)
path("M1510,680 Q1700,630 1920,668 L1920,1010 L1510,1010 Z", 1.4, PAPER)
for bx_, bw_, bh_ in [(20, 40, 190), (70, 30, 140), (110, 52, 230), (170, 36, 160), (215, 44, 260), (270, 30, 120),
                      (310, 46, 300), (366, 34, 210), (410, 48, 170),
                      (1530, 44, 280), (1584, 30, 190), (1626, 50, 230), (1700, 40, 200), (1750, 56, 150), (1815, 34, 240), (1858, 48, 170)]:
    rect(bx_, 1010 - bh_, bw_, bh_, 1.3, PAPER)
    for yy in range(1010 - bh_ + 10, 1006, 12):
        line(bx_ + 5, yy, bx_ + bw_ - 5, yy, 0.5)
for cx_ in (1880, 60):
    d = 1 if cx_ < 1000 else -1
    path(f"M{cx_},1010 L{cx_},690 M{cx_-80*d},698 L{cx_+30*d},698 M{cx_},690 L{cx_-14*d},710 L{cx_},730 L{cx_-14*d},750 L{cx_},770", 1.2)
    line(cx_ - 60 * d, 698, cx_ - 60 * d, 760, 0.8)

# ---- upper tower rising into the clouds (it keeps going, out of frame)
TX0, TX1 = 560, 1360
rect(TX0, 0, TX1 - TX0, ROW1, 2.2, PAPER)
for yy in range(ROW1 - 44, -10, -44):
    line(TX0, yy, TX1, yy, 1.6)
for xx in range(TX0, TX1 + 1, 50):
    line(xx, 0, xx, ROW1, 0.7)
for k in range(22):
    fx = random.choice(range(TX0 + 8, TX1 - 20, 50)) + random.uniform(4, 28)
    fy = random.choice(range(ROW1 - 44, 90, -44)) + 42
    person(fx, fy, .25, random.choice(["stand", "walk", "hold", "dance", "carry"]), kind=random.choice(["man", "woman", "suit"]), flip=random.random() < .5)
for k in range(7):
    xx = TX0 + 40 + k * 115
    add(f'<path d="M{xx},{ROW1-6} l70,-70" stroke="{INK}" stroke-width="0.6" stroke-opacity=".35"/>')
# right side face (three-quarter)
SD = 70
poly([(X1, ROW1), (X1 + SD, ROW1 - 34), (X1 + SD, STREET - 34), (X1, STREET)], 2, PAPER, close=True)
hatch_region(X1, ROW1 - 34, SD, STREET - ROW1 + 34, gap=7, ang=75, sw=0.5)
for k in range(1, 7):
    xx = X1 + k * SD / 7
    line(xx, ROW1 - 34 * k / 7, xx, STREET - 34 * k / 7, 0.7)
poly([(TX1, 0), (TX1 + SD, 0), (TX1 + SD, ROW1 - 34), (X1 + SD, ROW1 - 34), (X1, ROW1), (TX1, ROW1)], 2, PAPER, close=True)
hatch_region(TX1, 0, X1 - TX1 + SD, ROW1, gap=7, ang=75, sw=0.5)
for xx in list(range(X0 + 8, TX0 - 8, 22)) + list(range(TX1 + 8, X1 - 8, 22)):
    path(f"M{xx},{ROW1} l2,-10 l10,0 l2,10", 1, PAPER)
    path(f"M{xx+7},{ROW1-10} q-5,-10 0,-14 q5,4 0,14", 0.8)

def cloud(cx, cy, s):
    pts = [(-60, 0), (-48, -24), (-18, -38), (16, -36), (44, -26), (62, 0)]
    dd = f"M{cx+pts[0][0]*s:.1f},{cy:.1f}"
    for i in range(1, len(pts)):
        x0_, y0_ = pts[i - 1]; x1_, y1_ = pts[i]
        dd += f" Q{cx+(x0_+x1_)/2*s:.1f},{cy+(min(y0_,y1_)-18)*s:.1f} {cx+x1_*s:.1f},{cy+y1_*s:.1f}"
    path(dd + " Z", 1.6, PAPER)
cloud(640, 110, 1.9); cloud(960, 64, 2.4); cloud(1290, 120, 1.9); cloud(1560, 60, 1.5); cloud(330, 50, 1.4)
cloud(140, 270, 1.1); cloud(1790, 240, 1.2); cloud(1650, 420, .8)
for bx_, by_ in [(240, 170), (270, 186), (1700, 320), (1730, 306), (1660, 160)]:
    path(f"M{bx_-7},{by_} q4,-5 7,0 q3,-5 7,0", 1.1)

# ---- façade frame
rect(X0, ROW1, X1 - X0, STREET - ROW1, 3.2, PAPER)

# ---- rooms: left column / right column, contrasting pairs side by side (as in the sketch)
left = [scene_architecture, scene_construction, scene_park, scene_restaurant, scene_music]
right = [scene_demolition, scene_war, scene_bribery, scene_hunger, scene_empty]
for i in range(5):
    y0 = ROWS[i]
    left[i](X0 + 6, y0 + 6, AX0 - X0 - 12, RH - 12)
    right[i](AX1 + 6, y0 + 6, X1 - AX1 - 12, RH - 12)
for yy in ROWS[:-1] + [GF]:
    rect(X0 - 8, yy - 4, AX0 - X0 + 8, 8, 1.8, PAPER)
    rect(AX1, yy - 4, X1 - AX1 + 8, 8, 1.8, PAPER)
rect(X0 - 8, GF - 4, X1 - X0 + 16, 8, 2.2, PAPER)
rect(X0 - 8, ROW1 - 4, X1 - X0 + 16, 8, 2.2, PAPER)
for xx in (X0, AX0, AX1, X1):
    rect(xx - 4, ROW1, 8, GF - ROW1, 1.6, PAPER)

# ---- THE CORRIDOR: a magnificent full-height atrium linking every floor
CT, CB = ROW1 + 4, GF - 4
VX, VY, SC = 960, 440, 0.5           # vanishing point and back-wall scale
def P(x, y, t):                      # point at depth t (0 = façade, 1 = back wall)
    s = 1 - (1 - SC) * t
    return VX + (x - VX) * s, VY + (y - VY) * s
add(f'<rect x="{AX0}" y="{CT}" width="{AX1-AX0}" height="{CB-CT}" fill="{PAPER}"/>')
b_tl, b_tr, b_br, b_bl = P(AX0, CT, 1), P(AX1, CT, 1), P(AX1, CB, 1), P(AX0, CB, 1)
for a_, b_ in [((AX0, CT), b_tl), ((AX1, CT), b_tr), ((AX1, CB), b_br), ((AX0, CB), b_bl)]:
    line(*a_, *b_, 2)
rect(b_tl[0], b_tl[1], b_tr[0] - b_tl[0], b_bl[1] - b_tl[1], 2, PAPER)
# back wall: tall Aksumite stele relief with stepped "monkey-head" windows
bwx0, bwx1, bwy0, bwy1 = b_tl[0], b_tr[0], b_tl[1], b_bl[1]
sx0, sx1 = VX - 34, VX + 34
path(f"M{sx0},{bwy1-70} L{sx0},{bwy0+40} Q{VX},{bwy0+6} {sx1},{bwy0+40} L{sx1},{bwy1-70}", 1.6, PAPER)
for k in range(7):
    yy = bwy0 + 50 + k * 30
    if yy > bwy1 - 80: break
    rect(sx0 + 6, yy, 56, 22, 0.9)
    rect(sx0 + 22, yy + 5, 24, 12, 0.9)
    for c in (sx0 + 6, sx1 - 6):
        circ(c, yy + 2, 1.8, 0.6, INK); circ(c, yy + 20, 1.8, 0.6, INK)
# opening to a garden behind, at floor level
go = (VX - 70, bwy1 - 62, 140, 62)
rect(*go, 1.6, PAPER)
tree(go[0] + 30, bwy1, 14, 24); tree(go[0] + 110, bwy1, 12, 20); tree(go[0] + 70, bwy1, 9, 14)
# side walls: each floor opens onto the corridor through arched doorways, glass balustrades
for side in (0, 1):
    fx = AX0 if side == 0 else AX1
    for i, yy in enumerate(ROWS):
        if 0 < i < 5:
            a_, b_ = (fx, yy), P(fx, yy, 1)
            line(*a_, *b_, 1.6)
            # glass balustrade + hanging greenery
            r0, r1 = (fx, yy - 16), P(fx, yy - 16, 1)
            line(*r0, *r1, 0.8)
            for t in (0.1, 0.25, 0.4, 0.55, 0.7, 0.85):
                px_, py_ = P(fx, yy, t); qx_, qy_ = P(fx, yy - 16, t)
                line(px_, py_, qx_, qy_, 0.5)
            for t in (0.18, 0.5, 0.78):
                px_, py_ = P(fx, yy, t); s_ = 1 - .5 * t
                path(f"M{px_:.1f},{py_:.1f} q{-3*s_:.1f},{10*s_:.1f} 0,{20*s_:.1f} q3,{8*s_:.1f} 0,{14*s_:.1f}", 0.9)
                path(f"M{px_+3*s_:.1f},{py_:.1f} q4,{8*s_:.1f} 1,{15*s_:.1f}", 0.8)
        if i < 5:
            top, bot = yy + 10, ROWS[i + 1] - 4
            for t0, t1 in ((0.12, 0.38), (0.55, 0.8)):
                q = [P(fx, bot, t0), P(fx, top + 24, t0), P(fx, top + 24, t1), P(fx, bot, t1)]
                (ax_, ay_), (bx2, by2), (cx2, cy2), (dx2, dy2) = q
                mxp, myp = P(fx, top + 8, (t0 + t1) / 2)
                path(f"M{ax_:.1f},{ay_:.1f} L{bx2:.1f},{by2:.1f} Q{mxp:.1f},{myp-6:.1f} {cx2:.1f},{cy2:.1f} L{dx2:.1f},{dy2:.1f}", 1.3, PAPER)
# floor tiles (polished stone)
for k in range(1, 9):
    x_ = lerp(AX0, AX1, k / 9)
    line(x_, CB, *P(x_, CB, 1), 0.7)
for k in range(1, 10):
    t = 1 - 1 / (1 + k * 0.42)
    (lx, ly), (rx2, ry2) = P(AX0, CB, t), P(AX1, CB, t)
    line(lx, ly, rx2, ry2, 0.7)
# ceiling coffers
for k in range(1, 6):
    t = 1 - 1 / (1 + k * 0.5)
    (lx, ly), (rx2, ry2) = P(AX0, CT, t), P(AX1, CT, t)
    line(lx, ly, rx2, ry2, 0.6)
# pendant chandeliers dropping down the atrium
for t, drop in ((0.3, 170), (0.62, 230), (0.85, 120)):
    cx_, cy_ = P(VX, CT, t); s_ = 1 - .5 * t
    line(cx_, cy_, cx_, cy_ + drop * s_, 0.7)
    yb = cy_ + drop * s_
    path(f"M{cx_-14*s_:.1f},{yb+8*s_:.1f} Q{cx_:.1f},{yb-6*s_:.1f} {cx_+14*s_:.1f},{yb+8*s_:.1f} Z", 1.1, PAPER)
    for k in (-1, 0, 1):
        line(cx_ + k * 8 * s_, yb + 8 * s_, cx_ + k * 8 * s_, yb + 14 * s_, 0.6)
# planters with olive trees and modern lamps along the floor
for side in (0, 1):
    fx = AX0 + 16 if side == 0 else AX1 - 16
    for t in (0.2, 0.62):
        px_, py_ = P(fx, CB - 4, t); s_ = 1 - .5 * t
        rect(px_ - 16 * s_, py_ - 15 * s_, 32 * s_, 15 * s_, 1.3, PAPER)
        tree(px_, py_ - 15 * s_, 17 * s_, 22 * s_)
    for t in (0.42, 0.8):
        px_, py_ = P(fx + (10 if side == 0 else -10), CB - 4, t); s_ = 1 - .5 * t
        line(px_, py_, px_, py_ - 120 * s_, 1.8 * s_ + .5)
        d_ = 1 if side == 0 else -1
        path(f"M{px_:.1f},{py_-120*s_:.1f} q{12*d_*s_:.1f},-6 {22*d_*s_:.1f},0", 1.3 * s_ + .4)
        ell(px_ + 22 * d_ * s_, py_ - 117 * s_, 6 * s_, 2.2 * s_, 0.9, PAPER)
# people genuinely enjoying the corridor, far back
person(*P(1060, CB, 0.82), .3, "walk", kind="woman", flip=True)
person(*P(1086, CB, 0.82), .3, "walk", kind="man", flip=True)
person(*P(830, CB, 0.66), .36, "walk", kind="man", hat="cap")
px_, py_ = P(1110, CB - 4, 0.92)
rect(px_ - 40, py_ - 10, 40, 4, 1, PAPER); line(px_ - 37, py_ - 6, px_ - 37, py_, 1); line(px_ - 3, py_ - 6, px_ - 3, py_, 1)

# hanging sign — የኮሪደር ልማት (frame here; text set outside the ink filter for clean spelling)
SGW, SGH = 330, 64
SGX, SGY = VX - SGW / 2, 300
line(SGX + 36, CT, SGX + 36, SGY, 1.4); line(SGX + SGW - 36, CT, SGX + SGW - 36, SGY, 1.4)
rect(SGX, SGY, SGW, SGH, 2.6, PAPER, 'rx="6"')
rect(SGX + 6, SGY + 6, SGW - 12, SGH - 12, 1.0, extra='rx="4"')

# glass façade over the atrium: faint mullions + reflections only at the edges
for xx in (AX0 + 60, AX1 - 60):
    line(xx, CT, xx, CB, 0.8, 'stroke-opacity=".3"')
for xx in (AX0 + 10, AX1 - 70):
    add(f'<path d="M{xx},{CT+140} l50,-50 M{xx+12},{CT+150} l30,-30" stroke="{INK}" stroke-width="0.7" stroke-opacity=".3"/>')

# OUR MAN, front and centre on the corridor floor, one eye to each column
add(f'<ellipse cx="962" cy="886" rx="50" ry="6" fill="{INK}" opacity=".18"/>')
our_man(960, 884, 2.75)

# ---------------------------------------------------------------- ground floor & entrance
rect(X0, GF + 4, X1 - X0, STREET - GF - 4, 2, PAPER)
# shopfront glazing with Merkato goods (shoes, fabrics, spices, plastic jerrycans)
for sx in list(range(X0, 790 - 110, 108)) + list(range(1132, X1 - 100, 108)):
    rect(sx + 8, GF + 20, 104, STREET - GF - 30, 1.2)
    for j in range(3):
        line(sx + 12, GF + 40 + j * 20, sx + 108, GF + 40 + j * 20, 0.7)
        for m in range(6):
            kind = (i + j + m) % 4
            gx, gy = sx + 18 + m * 15, GF + 40 + j * 20
            if kind == 0: rect(gx - 3, gy - 9, 7, 9, 0.8, PAPER)
            elif kind == 1: ell(gx, gy - 4, 4, 4, 0.8, PAPER)
            elif kind == 2: path(f"M{gx-4},{gy} l3,-9 l3,0 l3,9 Z", 0.8, PAPER)
            else: path(f"M{gx-4},{gy} q4,-12 8,0", 0.8)
# entrance canopy + doors
EX0, EX1 = 800, 1120
rect(EX0, GF + 6, EX1 - EX0, 46, 2.6, PAPER, 'rx="3"')
rect(EX0 + 6, GF + 12, EX1 - EX0 - 12, 34, 1.0)
rect(900, GF + 56, 120, STREET - GF - 56, 2, PAPER)
line(960, GF + 56, 960, STREET, 1.6)
line(948, GF + 80, 948, GF + 100, 2.4); line(972, GF + 80, 972, GF + 100, 2.4)
path(f"M880,{STREET} L1040,{STREET} L1048,{STREET+6} L872,{STREET+6} Z", 1.4, PAPER)

# ---------------------------------------------------------------- street of Merkato
line(0, STREET, W_, STREET, 2.2)
line(0, STREET + 24, W_, STREET + 24, 1)
# market umbrellas and stalls
for ux in (60, 210, 1640, 1810):
    path(f"M{ux-50},{STREET-46} Q{ux},{STREET-84} {ux+50},{STREET-46} Z", 1.6, PAPER)
    for k in range(-2, 3):
        line(ux, STREET - 74, ux + k * 25, STREET - 46, 0.7)
    line(ux, STREET - 46, ux, STREET + 4, 1.6)
    rect(ux - 40, STREET - 22, 80, 14, 1.4, PAPER)
    for k in range(6):
        ell(ux - 32 + k * 13, STREET - 25, 6, 4, 0.9, PAPER)
# sacks
for sx_ in (290, 304, 318, 1580, 1596):
    path(f"M{sx_-7},{STREET+2} q-2,-16 7,-20 q9,4 7,20 Z", 1.2, PAPER)
# people of Merkato
crowd = [(120, "carry", "man", "bundle", False), (150, "walk", "woman", None, True), (260, "hold", "man", None, False),
         (330, "walk", "woman", "bundle", False), (1100, "walk", "man", "cap", True), (1200, "carry", "man", "bundle", True),
         (1280, "walk", "woman", None, False), (1520, "hold", "woman", None, True), (1720, "walk", "man", None, True), (1880, "carry", "woman", "bundle", True),
         (520, "walk", "suit", None, False), (600, "walk", "woman", None, True), (820, "stand", "man", "cap", False)]
for px, pose, kind, hat, fl in crowd:
    person(px, STREET + 22, .62, pose, kind=kind, hat=hat, flip=fl)
# porter with a loaded hand-cart (gari)
person(436, STREET + 22, .62, "work", kind="man", hat="cap")
path(f"M452,{STREET-14} L520,{STREET-14} L516,{STREET+6} L456,{STREET+6} Z", 1.6, PAPER)
for k in range(4):
    path(f"M{458+k*15},{STREET-14} q6,-14 13,0", 1.1, PAPER)
circ(470, STREET + 14, 8, 1.6, PAPER); circ(504, STREET + 14, 8, 1.6, PAPER)
# three-wheeler (bajaj)
bxj = 1380
path(f"M{bxj},{STREET+18} L{bxj},{STREET-14} Q{bxj+4},{STREET-34} {bxj+34},{STREET-34} L{bxj+66},{STREET-34} L{bxj+70},{STREET+18} Z", 1.8, PAPER)
circ(bxj + 12, STREET + 20, 6, 1.6, PAPER); circ(bxj + 60, STREET + 20, 6, 1.6, PAPER)
rect(bxj + 20, STREET - 28, 26, 16, 1.2)

drawing = "\n".join(out)

font = base64.b64encode(open(os.path.join(HERE, "eth700.woff2"), "rb").read()).decode()

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W_} {H_}" width="{W_}" height="{H_}">
<defs>
<style>@font-face{{font-family:"EthSerif";src:url(data:font/woff2;base64,{font}) format("woff2");font-weight:700;}}
.sign{{font-family:"EthSerif";font-weight:700;fill:{INK};}}</style>
<filter id="ink" x="-2%" y="-2%" width="104%" height="104%">
  <feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="4" result="n"/>
  <feDisplacementMap in="SourceGraphic" in2="n" scale="2.2" xChannelSelector="R" yChannelSelector="G"/>
</filter>
<filter id="paper"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="3" seed="2"/><feColorMatrix values="0 0 0 0 0.09  0 0 0 0 0.08  0 0 0 0 0.07  0 0 0 0.05 0"/></filter>
</defs>
<rect width="100%" height="100%" fill="{PAPER}"/>
<g filter="url(#ink)">
{drawing}
</g>
<text class="sign" x="{SGX+SGW/2}" y="{SGY+SGH/2+16}" font-size="44" text-anchor="middle">የኮሪደር ልማት</text>
<text class="sign" x="{(EX0+EX1)/2}" y="{GF+42}" font-size="32" text-anchor="middle" letter-spacing="3">ምናለሽ ተራ</text>
<rect width="100%" height="100%" filter="url(#paper)" opacity="1"/>
</svg>'''
open(os.path.join(HERE, "minalesh-tera.svg"), "w", encoding="utf-8").write(svg)
print("ok", len(svg))
