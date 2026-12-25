#!/usr/bin/env python3
"""Proud Cat, Obvious Crime Scene: Wordless Picture Contest - make.fun program/v1 entry. Draws one 1024x1024 PNG to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png locally) with a pure
stdlib rasteriser. No network. No text or lettering in the picture."""

import math, os, struct, zlib
S = 2; W = H = 1024
buf = bytearray(W * S * H * S * 3)
def put(x, y, c):
    if 0 <= x < W * S and 0 <= y < H * S:
        i = (y * W * S + x) * 3; buf[i:i+3] = bytes(c)
def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0*S)), min(W*S, int(x1*S))
    if x1 <= x0: return
    row = bytes(c) * (x1 - x0)
    for y in range(max(0, int(y0*S)), min(H*S, int(y1*S))):
        a = (y * W * S + x0) * 3; buf[a:a+len(row)] = row
def ellipse(cx, cy, rx, ry, c):
    for yy in range(int((cy-ry)*S), int((cy+ry)*S)+1):
        t = (yy/S - cy) / ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1 - t*t)
        rect(cx-dx, yy/S, cx+dx, yy/S + 1/S, c)
def circle(cx, cy, r, c): ellipse(cx, cy, r, r, c)
def poly(pts, c):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)*S), int(max(ys)*S)+1):
        y = yy / S; xs = []
        for (x1, y1), (x2, y2) in zip(pts, pts[1:] + pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y-y1) * (x2-x1) / (y2-y1))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]): rect(a, y, b, y + 1/S, c)
def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2-x1, y2-y1) * 2))
    for i in range(n+1):
        t = i / n; circle(x1+(x2-x1)*t, y1+(y2-y1)*t, w/2, c)
def paw(x, y, s, c, ang=0):
    ellipse(x, y, 16*s, 13*s, c)
    for dx, dy in ((-20,-16),(-7,-24),(7,-24),(20,-16)):
        ca, sa = math.cos(ang), math.sin(ang)
        ellipse(x+(dx*ca-dy*sa)*s, y+(dx*sa+dy*ca)*s, 7*s, 9*s, c)
def heart(cx, cy, s, c):
    circle(cx-14*s, cy-8*s, 16*s, c); circle(cx+14*s, cy-8*s, 16*s, c)
    poly([(cx-28*s, cy-2*s), (cx+28*s, cy-2*s), (cx, cy+34*s)], c)
def save():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"); os.makedirs(out, exist_ok=True)
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        for x in range(W):
            acc = [0, 0, 0]
            for dy in range(S):
                base = ((y*S+dy) * W * S + x*S) * 3
                for dx in range(S):
                    i = base + dx*3
                    acc[0] += buf[i]; acc[1] += buf[i+1]; acc[2] += buf[i+2]
            raw += bytes(v // (S*S) for v in acc)
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 6)) + chunk(b"IEND", b""))
    p = os.path.join(out, "entry.png"); tmp = p + ".tmp"
    with open(tmp, "wb") as f: f.write(png)
    os.chmod(tmp, 0o644); os.replace(tmp, p)
    print(f"wrote {p} ({len(png)} bytes, {W}x{H})")


GLYPH = {
'A':'..#...#.#.#...#######...#',
'B':'####.#...#####.#...#####.',
'C':'.###.#....#....#.....###.',
'D':'####.#...##...##...#####.',
'E':'######....####.#....#####',
'F':'######....####.#....#....',
'G':'.###.#....#.####...#.###.',
'H':'#...##...#######...##...#',
'I':'.###...#....#....#...###.',
'J':'..###....#....##...#.###.',
'K':'#...##..#.###..#..#.#...#',
'L':'#....#....#....#....#####',
'M':'#...###.###.#.##...##...#',
'N':'#...###..##.#.##..###...#',
'O':'.###.#...##...##...#.###.',
'P':'####.#...#####.#....#....',
'Q':'.###.#...##...##.#.#.##.#',
'R':'####.#...#####.#..#.#...#',
'S':'.#####.....###.....#####.',
'T':'#####..#....#....#....#..',
'U':'#...##...##...##...#.###.',
'V':'#...##...##...#.#.#...#..',
'W':'#...##...##.#.###.###...#',
'X':'#...#.#.#...#...#.#.#...#',
'Y':'#...#.#.#...#....#....#..',
'Z':'#####...#...#...#...#####',
'0':'.###.#..###.#.###..#.###.',
'1':'..#...##....#....#...###.',
'2':'.###.#...#...#...#..#####',
'3':'.###.#...#..##.#...#.###.',
'4':'...#...##..#.#.#####...#.',
'5':'######....####.....#####.',
'6':'.###.#....####.#...#.###.',
'7':'#####....#...#...#....#..',
'8':'.###.#...#.###.#...#.###.',
'9':'.###.#...#.####....#.###.',
' ':'.........................',
'.':'......................#..',
',':'.................#...#...',
"'":'..#....#.................',
'-':'..........#####..........',
'/':'....#...#...#...#...#....',
':':'.......#.........#.......',
'!':'..#....#....#.........#..',
'?':'.###.#...#...#........#..',
'&':'.##..#.#...#...#.#.#.##.#',
'(':'...#...#....#....#.....#.',
')':'.#.....#....#....#...#...',
}
def text(x, y, s, px, c, align="left"):
    w = len(s) * 6 * px - px
    if align == "center": x -= w / 2
    if align == "right": x -= w
    for ch in s.upper():
        g = GLYPH.get(ch, GLYPH[" "])
        for i, bit in enumerate(g):
            if bit == "#":
                rect(x + (i % 5) * px, y + (i // 5) * px, x + (i % 5 + 1) * px, y + (i // 5 + 1) * px, c)
        x += 6 * px


rect(0,0,1024,1024,(242,234,218)); rect(0,740,1024,1024,(190,156,116))
for x in range(0,1024,170): rect(x,740,x+5,1024,(170,138,100))
rect(640,80,950,400,(206,224,232)); rect(640,80,950,102,(150,120,90)); rect(640,378,950,400,(150,120,90)); rect(784,80,806,400,(150,120,90))
circle(880,160,38,(250,214,110))
# spilled coffee, overturned mug, paw prints leading to the cat
ellipse(690,870,265,64,(104,62,36)); ellipse(605,838,155,44,(126,78,44)); ellipse(815,898,135,36,(90,52,30))
for x,y,r in [(455,905,16),(925,805,13),(885,935,18),(500,815,11)]: circle(x,y,r,(104,62,36))
for x,y,a in [(520,930,.4),(610,958,-.3),(705,938,.25)]: paw(x,y,.85,(104,62,36),a)
poly([(705,695),(868,642),(908,765),(745,822)],(64,116,150)); ellipse(888,702,35,68,(96,152,184)); ellipse(888,702,23,50,(104,62,36))
line(725,705,642,768,18,(64,116,150)); line(642,768,705,822,18,(64,116,150))
heart(790,725,0.9,(250,246,236))
# black cat sitting tall and proud, chin up, tail curled high
line(238,890,128,800,46,(52,52,62)); line(128,800,150,640,42,(52,52,62)); circle(152,628,30,(52,52,62))
ellipse(392,720,182,218,(62,62,74)); ellipse(392,782,108,148,(96,96,110))
poly([(262,362),(298,188),(394,300)],(52,52,62)); poly([(522,362),(486,188),(390,300)],(52,52,62))
poly([(290,332),(307,240),(360,306)],(245,190,200)); poly([(494,332),(477,240),(424,306)],(245,190,200))
circle(392,418,166,(68,68,82))
# smug closed crescent eyes, tiny satisfied mouth
for cx in (326,458):
    for i in range(21):
        a=math.pi*(i/20); circle(cx-34+68*(i/20),432-16*math.sin(a),7,(240,238,230))
poly([(378,478),(406,478),(392,496)],(235,130,150))
line(360,524,392,514,7,(200,190,190)); line(424,524,392,514,7,(200,190,190))
for s in (-1,1):
    for dy in (-14,0,14): line(392+s*54,488+dy,392+s*176,476+dy*2,5,(210,208,216))
ellipse(296,918,72,30,(52,52,62)); ellipse(492,918,72,30,(52,52,62))
paw(296,905,.75,(104,62,36))
save()

