#!/usr/bin/env python3
"""Shows how things from the Yuki shop look, without the app, and checks their files.

    pip install pillow
    python3 shop/tools/preview.py shop/items/bubbles/dragon.json          draws preview-bubble.dragon.png
    python3 shop/tools/preview.py my.json -o out.png                      another name for the picture
    python3 shop/tools/preview.py my.json --gif                           also shows how it moves
    python3 shop/tools/preview.py --check                                 checks every file of the shop

It needs only Python 3.8+ and Pillow 10.1+. Nothing is sent anywhere. Files are read as data and never run.
It draws what the app draws, in the same places and sizes. It does not draw the ready-made "fx" and cues: it says so then.
The last word has the page "Yuki team > Shop" in the app, which checks the folder again on the server.
"""
import argparse, json, math, os, re, sys
from pathlib import Path
try:
    from PIL import Image, ImageChops, ImageDraw, ImageFont
except ImportError:
    sys.exit('This needs Pillow: pip install pillow')

SHOP = Path(__file__).resolve().parent.parent
# ---- The same lists as in the server. A test there tells when they are not the same any more. ----
KINDS = ['bubble', 'font', 'color', 'frame', 'cue', 'cloth', 'dot', 'pack', 'profile', 'theme', 'badge', 'effect', 'stickers', 'board', 'cards', 'dice', 'domino', 'pieces', 'set']
SHAPES = ['heart', 'star', 'spark', 'snow', 'leaf', 'flower', 'cloud', 'bolt', 'ghost', 'bat', 'skull', 'moon', 'paw', 'diamond', 'triangle', 'ring', 'dot', 'maple']
KNOWN = ['id', 'kind', 'name', 'ar', 'about', 'aboutAr', 'price', 'free', 'sale', 'from', 'until', 'new', 'limit', 'level', 'streak', 'who', 'test', 'order', 'in', 'colors', 'art', 'fx', 'font', 'file', 'text', 'voice', 'glow', 'picture', 'pattern', 'corner', 'top', 'character', 'background', 'border', 'strength', 'size', 'move', 'speed', 'layers', 'emoji', 'pictures', 'items', 'folder', 'note']
LAYER = ['type', 'picture', 'pictures', 'shape', 'colors', 'at', 'x', 'y', 'size', 'turn', 'strength', 'width', 'neon', 'front', 'move', 'speed', 'count', 'when', 'note']
FIGURE = ['picture', 'pictures', 'at', 'size', 'sit', 'x', 'move', 'speed', 'when', 'note']
TYPES = ['picture', 'pattern', 'shape', 'fill', 'border', 'glow', 'many', 'grid', 'sun', 'shine']
MOVES = ['none', 'spin', 'float', 'pulse', 'swing', 'twinkle', 'fall', 'rise', 'shine', 'flow']
PLACES = ['center', 'top', 'bottom', 'left', 'right', 'topleft', 'topright', 'bottomleft', 'bottomright', 'start', 'end']
STANDS = ['top', 'topleft', 'topright', 'side']
WHEN = ['always', 'dark', 'light', 'first', 'big']
LAYERED = ['bubble', 'frame', 'profile', 'theme', 'badge', 'effect', 'cards', 'domino', 'set']
COLORS = {'bubble': 1, 'color': 1, 'frame': 1, 'cue': 3, 'cloth': 2, 'dot': 1, 'profile': 2, 'theme': 2, 'board': 2, 'cards': 2, 'dice': 2, 'domino': 2}
PIECES = ['wk', 'wq', 'wr', 'wb', 'wn', 'wp', 'bk', 'bq', 'br', 'bb', 'bn', 'bp']
PICTURE_KB = 400

D = 4          # everything is drawn with 4 points for each dp of the phone ...
OUT = 2        # ... and made smaller to 2 at the end, so edges are smooth
DARK = dict(bg='#000000', text='#E3E6EB', bubble='#333333', sub='#B1B4B9')
LIGHT = dict(bg='#FFFFFF', text='#080809', bubble='#F0F0F0', sub='#65686C')

# ---- Checking ----
class Report:
    def __init__(self): self.bad, self.hints = [], []
    def error(self, t): self.bad.append(t)
    def hint(self, t): self.hints.append(t) if t not in self.hints else None

def picture_path(name): return SHOP / 'pictures' / name
def is_number(v): return isinstance(v, (int, float)) and not isinstance(v, bool)
def listed(v): return v if isinstance(v, list) else [v]

def check_picture(name, r, clear=True):
    if not isinstance(name, str) or not re.fullmatch(r'[\w-]+(/[\w-]+)?\.(webp|png|jpg)', name, re.I | re.A):
        return r.error(f'picture "{name}": only letters, numbers, - and _, at most one folder, and .webp, .png or .jpg at the end')
    p = picture_path(name)
    if not p.exists() or p.name not in os.listdir(p.parent): return r.error(f'picture "{name}" was not found in shop/pictures (big and small letters count)')
    if p.stat().st_size > PICTURE_KB * 1024: r.error(f'picture "{name}" is {p.stat().st_size // 1024} KB, at most {PICTURE_KB} KB')
    try:
        im = Image.open(p).convert('RGBA')
    except Exception as e:
        return r.error(f'picture "{name}" cannot be read: {e}')
    if clear:
        a = im.getchannel('A'); w, h = im.size; box = a.getbbox()
        if min(a.getpixel(q) for q in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1))) > 200: r.hint(f'picture "{name}" has no see-through background, it will show as a box')
        elif box and (box[2] - box[0] < w * .8 and box[3] - box[1] < h * .8): r.hint(f'picture "{name}" has a wide empty edge, so it looks smaller than it should. Cut it to the drawing')
        if max(w, h) < 128: r.hint(f'picture "{name}" is only {w} x {h}, it may look soft. 256 or more is better')

def check_number(o, k, lo, hi, r, where=''):
    if k in o and (not is_number(o[k]) or not lo <= o[k] <= hi): r.error(f'{where}"{k}" goes from {lo} to {hi}')

def check(x, r):
    """Tells what the server would say. True when the thing would be in the shop."""
    if not isinstance(x, dict): r.error('the file has to start with { and end with }'); return False
    for k in x:
        if k not in KNOWN: r.error(f'"{k}" is not known and does nothing. Is it written right?')
    kind = x.get('kind')
    if kind not in KINDS: r.error(f'"kind" can be: {", ".join(KINDS)}'); return False
    if not re.fullmatch(rf'{kind}\.[a-z0-9_-]{{1,40}}', str(x.get('id', ''))): r.error(f'"id" has to be "{kind}." and a short name in small letters, like "{kind}.dragon"')
    if not x.get('name'): r.error('"name" is missing')
    if not x.get('ar'): r.hint('"ar", the Arabic name, is missing')
    who = x.get('who', 'all')
    if not re.fullmatch(r'all|team|orange|season|prize|list:[\w-]{1,30}', str(who)): r.error('"who" can be: all, team, prize, or "list:vip"')
    if who in ('all', 'team') and x.get('free') is not True and not (isinstance(x.get('price'), int) and x['price'] > 0): r.error('"price" has to be a whole number of coins, or write "free": true')
    for k in ('from', 'until', 'new'):
        if k in x and not re.fullmatch(r'\d{4}-\d\d-\d\d( \d\d:\d\d)?', str(x[k])): r.error(f'"{k}" has to be a day like "2027-02-01"')
    def colors(l, where=''):
        if not isinstance(l, list): r.error(f'{where}"colors" has to be a list like ["#FF0066", "#3300FF"]'); return
        for c in l:
            if not re.fullmatch(r'#[0-9a-fA-F]{6}', str(c)): r.error(f'{where}colour "{c}" is wrong, write it like "#FF0066"')
    if 'colors' in x: colors(x['colors'])
    if len(x.get('colors') or []) < COLORS.get(kind, 0): r.error(f'"colors" needs at least {COLORS[kind]}')
    for k in ('text', 'voice', 'glow'):
        if k in x and not re.fullmatch(r'#[0-9a-fA-F]{6}', str(x[k])): r.error(f'"{k}" has to be a colour like "#FFFFFF"')
    for k in ('picture', 'corner', 'top'):
        if k in x: check_picture(x[k], r)
    if 'background' in x: check_picture(x['background'], r, clear=False)
    if 'pattern' in x and x['pattern'] not in SHAPES if isinstance(x.get('pattern'), str) else 'pattern' in x:
        for n in listed(x['pattern']): check_picture(n, r)
    check_number(x, 'strength', 0, 100, r); check_number(x, 'speed', 1, 10, r)
    if 'character' in x:
        f = x['character'] if isinstance(x['character'], dict) else {'picture': x['character']}
        if kind != 'bubble': r.error('"character" is only for bubbles')
        for k in f:
            if k not in FIGURE: r.error(f'character: "{k}" is not known')
        names = [n for n in [f.get('picture'), *listed(f.get('pictures', []))] if n is not None]
        if not names: r.error('character: "picture" is missing')
        for n in names: check_picture(n, r)
        if f.get('at', 'top') not in STANDS: r.error(f'character: "at" can be: {", ".join(STANDS)}')
        check_number(f, 'size', 20, 90, r, 'character: '); check_number(f, 'sit', 0, 8, r, 'character: '); check_number(f, 'x', -100, 100, r, 'character: ')
        if f.get('move', 'none') not in ('none', 'float', 'pulse', 'swing', 'twinkle'): r.hint('character: it can move with float, pulse, swing or twinkle')
    if 'layers' in x:
        if kind not in LAYERED: r.error(f'layers do nothing for the kind "{kind}"')
        if not isinstance(x['layers'], list): r.error('"layers" has to be a list [ { ... }, { ... } ]')
        else:
            for i, l in enumerate(x['layers']):
                at = f'layer {i + 1}: '
                if not isinstance(l, dict): r.error(at + 'has to be { ... }'); continue
                for k in l:
                    if k not in LAYER: r.error(f'{at}"{k}" is not known')
                for k, good in (('type', TYPES), ('shape', SHAPES), ('at', PLACES), ('move', MOVES), ('when', WHEN)):
                    if k in l and l[k] not in good: r.error(f'{at}"{k}" can be: {", ".join(good)}')
                if 'type' not in l: r.error(at + '"type" is missing')
                if 'colors' in l: colors(l['colors'], at)
                for k, lo, hi in (('x', -100, 100), ('y', -100, 100), ('size', 1, 300), ('turn', -360, 360), ('strength', 0, 100), ('width', .5, 12), ('speed', 1, 10), ('count', 1, 30)): check_number(l, k, lo, hi, r, at)
                names = [n for n in [l.get('picture'), *listed(l.get('pictures', []))] if n is not None]
                for n in names: check_picture(n, r, clear=l.get('size', 0) < 100)
                if l.get('type') == 'picture' and not names: r.error(at + 'needs a "picture"')
                if l.get('type') in ('shape', 'pattern', 'many') and not names and 'shape' not in l: r.error(at + 'needs a picture or a shape')
    l = [] if r.bad else layers_of(x)
    if any(v.get('figure') == 'side' for v in l) and 'corner' in x: r.hint('"corner" and a character at the "side" stand in the same place. Use only one of them')
    if len(l) > 8: r.error('at most 8 layers')
    if sum(1 for y in l if y.get('move', 'none') != 'none') > 3: r.error('only 3 layers of one thing can move')
    if kind == 'stickers':
        if not x.get('pictures'): r.error('"pictures" needs the names of the stickers')
        if len(x.get('pictures', [])) > 60: r.error('at most 60 stickers')
        for n in x.get('pictures', []): check_picture(n, r)
    if kind == 'badge' and not x.get('emoji') and not l and not r.bad: r.error('a badge needs a "picture" or an "emoji"')
    if kind == 'effect' and not l and not r.bad: r.error('an effect needs "layers"')
    if kind in ('font', 'pack') and not (SHOP / ('fonts' if kind == 'font' else 'emoji') / str(x.get('file'))).is_file(): (r.error if kind == 'font' else r.hint)(f'file "{x.get("file")}" was not found in shop/{"fonts" if kind == "font" else "emoji"}')
    if kind == 'pieces':
        if 'folder' in x:
            miss = [n for n in PIECES if not piece_file(x['folder'], n)]
            if miss: r.error(f'missing in shop/pictures/{x["folder"]}: {", ".join(miss)}')
        elif len(x.get('colors') or []) < 4: r.error('chess pieces need a "folder" with 12 pictures, or 4 colours')
    if kind == 'set' and len(x.get('items') or []) < 2: r.error('a set needs "items", two ids or more')
    return not r.bad

def piece_file(folder, n): return next((p for e in ('webp', 'png', 'jpg') if (p := picture_path(f'{folder}/{n}.{e}')).exists()), None)

# ---- The short words become layers, the same way as on the server ----
def layers_of(x):
    raw, k, speed = [], x['kind'], x.get('speed', 5)
    if 'background' in x: raw.append(dict(type='picture', picture=x['background'], size=100, strength=x.get('strength', 100), cover=True))
    if 'picture' in x: raw.append(dict(type='picture', picture=x['picture'], size=x.get('size', 100), front=True, move=x.get('move', 'none'), speed=speed) if k == 'frame' else dict(type='picture', picture=x['picture'], size=x.get('size', 100 if k in ('badge', 'cards', 'domino') else 40), strength=x.get('strength', 100), move=x.get('move', 'none'), speed=speed))
    if 'pattern' in x: raw.append({'type': 'pattern', **({'shape': x['pattern']} if x['pattern'] in SHAPES else {'pictures': listed(x['pattern'])}) , 'strength': x.get('strength', 20), 'size': x.get('size', 0), 'move': x.get('move', 'none'), 'speed': speed} if isinstance(x['pattern'], str) else {'type': 'pattern', 'pictures': x['pattern'], 'strength': x.get('strength', 20), 'size': x.get('size', 0), 'move': x.get('move', 'none'), 'speed': speed})
    if 'border' in x: raw.append({'type': 'border', **(x['border'] if isinstance(x['border'], dict) else {'colors': listed(x['border'])})})
    if 'corner' in x: raw.append(dict(type='picture', picture=x['corner'], at='bottomright', size=34, front=True, when='big', corner=True))
    if 'top' in x: raw.append(dict(type='picture', picture=x['top'], at='top', size=34, front=True, when='first', top=True))
    if 'character' in x:
        f = x['character'] if isinstance(x['character'], dict) else {'picture': x['character']}
        raw.append({**f, 'type': 'picture', 'front': True, 'at': f.get('at', 'top'), 'size': f.get('size', 44), 'sit': f.get('sit', 4), 'when': f.get('when', 'first'), 'figure': 'side' if f.get('at') == 'side' else 'top'})
    return raw + list(x.get('layers') or [])
def pictures_of(l): return [n for n in [l.get('picture'), *listed(l.get('pictures', []))] if n]

def room_above(x):
    """How much free place the app keeps above a bubble"""
    best = {'cat': 16, 'bunny': 16}.get(x.get('art'), 10) if x.get('art') else 3
    for l in layers_of(x):
        if l['type'] != 'picture' or not l.get('front'): continue
        if l.get('figure') == 'top': best = max(best, l['size'] - l['sit'] + 2)
        elif l.get('figure') == 'side': best = max(best, l['size'] - 34)
        elif 'top' in l.get('at', ''): best = max(best, (l.get('size') or 34) / 2 - 1 - l.get('y', 0))
    return min(best, 92)

# ---- Drawing ----
def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def mix(a, b, t): return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))
def faded(im, k):
    if k >= .999: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: round(v * max(0, k)))); return im
def rnd(k, s): v = math.sin(k * 127.1 + s * 311.7) * 43758.5453; return v - math.floor(v)
_cache = {}
def picture(name):
    if name not in _cache: _cache[name] = Image.open(picture_path(name)).convert('RGBA')
    return _cache[name]
def font(px, file=None):
    try: return ImageFont.truetype(str(file), px) if file else ImageFont.load_default(px)
    except Exception: return ImageFont.load_default(px)

def curve(p0, p1, p2, p3, n=14): return [tuple((1 - t) ** 3 * p0[i] + 3 * (1 - t) ** 2 * t * p1[i] + 3 * (1 - t) * t * t * p2[i] + t ** 3 * p3[i] for i in (0, 1)) for t in (j / n for j in range(1, n + 1))]
def bend(p0, p1, p2, n=10): return [tuple((1 - t) ** 2 * p0[i] + 2 * (1 - t) * t * p1[i] + t * t * p2[i] for i in (0, 1)) for t in (j / n for j in range(1, n + 1))]
def circle(x, y, r, ry=None): return [(x + r * math.cos(a / 24 * math.tau), y + (ry or r) * math.sin(a / 24 * math.tau)) for a in range(24)]
def rays(points, inner): return [((1 if i % 2 == 0 else inner) * math.cos(-math.pi / 2 + i * math.pi / points), (1 if i % 2 == 0 else inner) * math.sin(-math.pi / 2 + i * math.pi / points)) for i in range(points * 2)]
def path(*steps):
    out = [steps[0]]
    for s in steps[1:]: out += [s] if not isinstance(s[0], tuple) else (curve(out[-1], *s) if len(s) == 3 else bend(out[-1], *s))
    return out
def shape(name):
    """(what is filled, holes) around the point 0, 0 with half the size 1"""
    if name == 'heart': return [path((0, .9), ((-1.5, -.1), (-.75, -1.15), (0, -.4)), ((.75, -1.15), (1.5, -.1), (0, .9)))], []
    if name == 'snow': return [rays(6, .28)], []
    if name == 'spark': return [path((0, -1), ((.12, -.12), (1, 0)), ((.12, .12), (0, 1)), ((-.12, .12), (-1, 0)), ((-.12, -.12), (0, -1)))], []
    if name == 'leaf': return [path((-.8, .8), ((-1, -.5), (0, -1), (.9, -.9)), ((1, 0), (.5, 1), (-.8, .8)))], []
    if name == 'flower': return [circle(.58 * math.cos(-math.pi / 2 + i * math.tau / 5), .58 * math.sin(-math.pi / 2 + i * math.tau / 5), .42) for i in range(5)], []
    if name == 'cloud': return [circle(-.55, .15, .42), circle(0, -.15, .58), circle(.6, .15, .42), [(-.55, .1), (.6, .1), (.6, .57), (-.55, .57)]], []
    if name == 'bolt': return [[(.25, -1), (-.65, .2), (-.05, .2), (-.25, 1), (.65, -.25), (.05, -.25)]], []
    if name == 'paw': return [circle(0, .35, .55, .45), circle(-.72, -.22, .25), circle(-.27, -.62, .27), circle(.27, -.62, .27), circle(.72, -.22, .25)], []
    if name == 'moon': return [path((.45, -.95), ((-1.25, -.95), (-1.25, .95), (.45, .95)), ((-.4, .45), (-.4, -.45), (.45, -.95)))], []
    if name == 'ghost': return [path((-.8, .95), (-.8, -.15), ((-.8, -1.3), (.8, -1.3), (.8, -.15)), (.8, .95), ((.533, .4), (.267, .95)), ((0, .4), (-.267, .95)), ((-.533, .4), (-.8, .95)))], [circle(-.32, -.21, .15, .21), circle(.32, -.21, .15, .21)]
    if name == 'skull': return [path((-.45, .95), (-.45, .5), ((-1.25, .3), (-1.05, -1), (0, -1)), ((1.05, -1), (1.25, .3), (.45, .5)), (.45, .95))], [circle(-.38, -.12, .23), circle(.38, -.12, .23), [(0, .18), (.13, .42), (-.13, .42)]]
    if name == 'bat': return [path((-1.15, -.45), ((-.6, -.5), (-.25, -.05)), (-.19, -.5), (0, -.24), (.19, -.5), (.25, -.05), ((.6, -.5), (1.15, -.45)), ((.85, 0), (.8, .4)), ((.55, .1), (.4, .45)), ((.2, .2), (0, .7)), ((-.2, .2), (-.4, .45)), ((-.55, .1), (-.8, .4)), ((-.85, 0), (-1.15, -.45)))], []
    if name == 'diamond': return [[(0, -1), (.72, 0), (0, 1), (-.72, 0)]], []
    if name == 'triangle': return [[(0, -.9), (.95, .75), (-.95, .75)]], []
    if name == 'dot': return [circle(0, 0, .8)], []
    if name == 'ring': return [circle(0, 0, .97)], [circle(0, 0, .83)]
    if name == 'maple': return [[(x / 17, y / 17) for x, y in ((0, -17), (4, -9), (9, -12), (8, -4), (17, -5), (13, 1), (16, 4), (7, 8), (8, 12), (1.5, 10.5), (1.5, 18), (-1.5, 18), (-1.5, 10.5), (-8, 12), (-7, 8), (-16, 4), (-13, 1), (-17, -5), (-8, -4), (-9, -12), (-4, -9))]], []
    return [rays(5, .45)], []
def shape_image(name, size, color, neon=False):
    """One shape with this size, with room around it for light"""
    n = max(4, round(size * 1.8)); k, r, m = (2 if n < 200 else 1), size / 2, n / 2; full, holes = shape(name); im = Image.new('RGBA', (n * k, n * k), (*color, 0)); d = lambda l: [((x * r + m) * k, (y * r + m) * k) for x, y in l]
    def layer(col, alpha, width=0):
        a = Image.new('L', im.size, 0); g = ImageDraw.Draw(a)
        for p in full:
            p = d(p); g.line(p + p[:2], 255, max(1, round(width * k)), 'curve') if width else g.polygon(p, 255)
        if not width:
            for p in holes: g.polygon(d(p), 0)
        im.alpha_composite(Image.merge('RGBA', [Image.new('L', im.size, v) for v in col] + [a.point(lambda v: round(v * alpha))]))
    if neon:
        for wide, alpha in ((.34, .16), (.18, .35), (.1, 1)): layer(color, alpha, size * wide)
        layer((255, 255, 255), .85, size * .035)
    else: layer(color, 1)
    return im.resize((n, n), Image.LANCZOS) if k > 1 else im

def put(im, top, cx, cy, turn=0, alpha=1.0, pivot=None):
    """Lays a picture with its middle on a point. pivot: this point of the picture goes there instead, and it turns around it."""
    if alpha <= .01: return
    w, h = top.size; px, py = pivot or (w / 2, h / 2)
    if turn:
        dx, dy = w / 2 - px, h / 2 - py; a = math.radians(turn); cx, cy = cx + dx * math.cos(a) - dy * math.sin(a), cy + dx * math.sin(a) + dy * math.cos(a)
        top = top.rotate(-turn, Image.BICUBIC, expand=True); w, h = top.size; px, py = w / 2, h / 2
    x, y = round(cx - px), round(cy - py); box = (max(0, -x), max(0, -y), min(w, im.width - x), min(h, im.height - y))
    if box[2] > box[0] and box[3] > box[1]: im.alpha_composite(faded(top, alpha).crop(box), (x + box[0], y + box[1]))

def gradient(w, h, colors, turn=0):
    """Colours from top to bottom, turned by some degrees"""
    colors = [rgb(c) if isinstance(c, str) else c for c in colors]; colors = [c if len(c) == 4 else (*c, 255) for c in colors]; colors = colors * 2 if len(colors) == 1 else colors
    small = Image.new('RGBA', (48, 48)); a = math.radians(turn); vx, vy = math.sin(a), math.cos(a); long = abs(vx) * w + abs(vy) * h or 1
    for y in range(48):
        for x in range(48):
            t = min(1, max(0, (((x + .5) / 48 - .5) * w * vx + ((y + .5) / 48 - .5) * h * vy) / long + .5)) * (len(colors) - 1); i = min(int(t), len(colors) - 2); small.putpixel((x, y), mix(colors[i], colors[i + 1], t - i))
    return small.resize((max(1, round(w)), max(1, round(h))), Image.BILINEAR)
def glow(size, c1, c2, strength):
    n = max(2, round(size)); s = 96; small = Image.new('RGBA', (s, s), (*c2, 0))
    for y in range(s):
        for x in range(s):
            t = math.hypot(x - s / 2 + .5, y - s / 2 + .5) / (s / 2)
            if t < 1: c = mix((*c1, 204), (*c2, 71), t * 2) if t < .5 else mix((*c2, 71), (*c2, 0), t * 2 - 1); small.putpixel((x, y), (*c[:3], round(c[3] * strength)))
    return small.resize((n, n), Image.BICUBIC)
def sweep(w, h, colors, start):
    colors = [rgb(c) for c in colors]; colors.append(colors[0]); s = 96; small = Image.new('RGB', (s, s))
    for y in range(s):
        for x in range(s):
            a = math.degrees(math.atan2(((y + .5) / s - .5) * h, ((x + .5) / s - .5) * w)) - start; t = (a % 360) / 360 * (len(colors) - 1); i = min(int(t), len(colors) - 2); small.putpixel((x, y), mix(colors[i], colors[i + 1], t - i))
    return small.resize((w, h), Image.BILINEAR)
def rounded(w, h, radii):
    """A mask with its own corner at each side: top left, top right, bottom right, bottom left"""
    m = Image.new('L', (w, h), 255); g = ImageDraw.Draw(m)
    for (x, y, sx, sy), r in zip(((0, 0, 0, 0), (w, 0, 1, 0), (w, h, 1, 1), (0, h, 0, 1)), radii):
        r = round(min(r, w / 2, h / 2)); q = Image.new('L', (r, r), 0); ImageDraw.Draw(q).ellipse((-sx * r, -sy * r, 2 * r - sx * r - 1, 2 * r - sy * r - 1), 255); m.paste(q, (x - sx * r, y - sy * r))
    return m

class Look:
    """Draws the layers of one thing into a box at x, y of a picture. Everything is in real points (dp * D)."""
    def __init__(self, item, kind, im, x, y, w, h, mask=None, dark=True, first=True, free_left=True, t=1.3):
        self.item, self.kind, self.im, self.x, self.y, self.w, self.h, self.mask, self.dark, self.first, self.left, self.t = item, kind, im, x, y, w, h, mask, dark, first, free_left, t
        self.bubble = kind == 'bubble'; self.u = D if self.bubble else (min(w, h) if kind in ('frame', 'badge') else min(w, h * 1.1)) / 100; self.front = []
    def shows(self, l):
        s = l.get('when', 'always'); return {'dark': self.dark, 'light': not self.dark, 'first': self.first, 'big': (self.w >= 110 * D and self.h >= 44 * D) if self.bubble else min(self.w, self.h) >= 40 * D}.get(s, True)
    def free(self, l): return l['type'] == 'border' or self.kind == 'frame' or (self.bubble and l.get('front'))
    def draw(self, item_layers):
        l = [v for v in item_layers if self.shows(v)]; inside = Image.new('RGBA', (self.w, self.h), (0, 0, 0, 0))
        for v in l:
            if not self.free(v): self.one_layer(inside, 0, 0, v)
        if any(not self.free(v) for v in l):
            if self.mask: inside.putalpha(ImageChops.multiply(inside.getchannel('A'), self.mask))
            put(self.im, inside, self.x + self.w / 2, self.y + self.h / 2)
        for v in l:
            if self.free(v):
                over = Image.new('RGBA', self.im.size, (0, 0, 0, 0)); self.one_layer(over, self.x, self.y, v); self.im.alpha_composite(over); self.front.append((v, over))
    def wave(self, l, k=0): return math.sin((self.t / 60 * self.turns(l) + rnd(k, 1)) * math.tau)
    @staticmethod
    def turns(l): return max(1, round(l.get('speed', 5) * 3))
    def size(self, l):
        d = dict(picture=34, pattern=15, many=9, glow=60) if self.bubble else dict(picture=40, pattern=9, many=5, glow=90, sun=46); return (l.get('size') or d.get(l['type'], 20)) * self.u
    def middle(self, l, big):
        at, u, w, h = l.get('at', 'center'), self.u, self.w, self.h
        a = 0 if 'left' in at else 1 if 'right' in at else (0 if self.left else 1) if at == 'start' else (1 if self.left else 0) if at == 'end' else .5; b = 0 if 'top' in at else 1 if 'bottom' in at or at in ('start', 'end') else .5
        if self.bubble and l.get('corner'): a = 0 if self.left else 1
        mx, my = l.get('x', 0) * u, l.get('y', 0) * u
        if self.kind == 'frame':
            r = min(w, h) * .46; p, q = a * 2 - 1, b * 2 - 1; n = .7071 if p and q else 1; return w / 2 + p * r * n + mx, h / 2 + q * r * n + my
        if self.bubble:
            side = (-5 if self.left else 5) if l.get('corner') else 6 if a == 0 else -6 if a == 1 else 0
            return a * w + side * u + mx, (h - 5 * u if l.get('corner') or at in ('start', 'end') else b * h + (u if b == 0 else -3 * u if b == 1 else 0)) + my
        g = big / 2; fit = lambda v, full: min(max(v, min(g, full / 2)), max(full - g, full / 2)); return fit(a * w, w) + mx, fit(b * h, h) + my
    def stamp(self, l, k, big):
        """One picture or shape, big points long"""
        names = pictures_of(l); big = max(2, big)
        if names:
            p = picture(names[k % len(names)]); s = big / max(p.size); return p.resize((max(1, round(p.width * s)), max(1, round(p.height * s))), Image.LANCZOS)
        c = l.get('colors') or ['#FFFFFF']; return shape_image(l.get('shape', 'star'), big, rgb(c[k % len(c)]), l.get('neon'))
    def place(self, im, ox, oy, l, k, big, x, y, alpha=1.0, scale=1.0, extra=0.0):
        m = l.get('move', 'none'); alpha *= l.get('strength', 100) / 100 * (.6 + .4 * self.wave(l, k) if m == 'twinkle' else 1); turn = l.get('turn', 0) + extra + (self.t / 60 * self.turns(l) * 180 if m == 'spin' else self.wave(l, k) * 11 if m == 'swing' else 0)
        if m == 'pulse': scale *= 1 + .08 * self.wave(l, k)
        if m == 'float' and l['type'] != 'pattern': y += self.wave(l, k) * big * .09
        put(im, self.stamp(l, k, big * scale), ox + x, oy + y, turn, min(1, alpha))
    def figure(self, im, ox, oy, l):
        u, w, h = self.u, self.w, self.h; p = picture(pictures_of(l)[0]); k = min(l['size'] * u / p.height, 112 * u / p.width); fw, fh = p.width * k, p.height * k; sit = l['sit'] * u; side = l['figure'] == 'side'; at = l['at']
        x = ((sit - fw / 2) if self.left else (w - sit + fw / 2)) if side else {'topleft': 10 * u + fw / 2, 'topright': w - 10 * u - fw / 2}.get(at, w / 2); x += l.get('x', 0) * u
        if not side: x = min(x, w + 4 * u - fw / 2) if self.left else max(x, fw / 2 - 4 * u)
        v = self.wave(l); m = l.get('move', 'none'); sx, sy = {'pulse': (1 + .05 * v,) * 2, 'float': (1 - .015 * v, 1 + .04 * v)}.get(m, (1, 1)); q = p.resize((round(fw * sx), round(fh * sy)), Image.LANCZOS)
        put(im, q, ox + x, oy + (h if side else sit), v * 5 if m == 'swing' else 0, .6 + .4 * v if m == 'twinkle' else 1, pivot=(q.width / 2, q.height))
    def one_layer(self, im, ox, oy, l):
        t, w, h, u, s = l['type'], self.w, self.h, self.u, l.get('strength', 100) / 100; big = self.size(l); cols = l.get('colors') or ['#FFFFFF']
        beat = {'pulse': .72 + .28 * self.wave(l), 'twinkle': .55 + .45 * self.wave(l)}.get(l.get('move'), 1); mid = self.middle(l, big)
        if t == 'picture' and l.get('figure'): self.figure(im, ox, oy, l)
        elif t == 'picture' and l.get('cover'):
            p = picture(pictures_of(l)[0]); k = max(w / p.width, h / p.height); q = p.resize((math.ceil(p.width * k), math.ceil(p.height * k)), Image.LANCZOS); a, b = (q.width - w) // 2, (q.height - h) // 2; put(im, q.crop((a, b, a + w, b + h)), ox + w / 2, oy + h / 2, 0, s)
        elif t in ('picture', 'shape'):
            whole = self.kind == 'frame' and t == 'picture' and l.get('at', 'center') == 'center' and l.get('size', 0) >= 100; n = len(pictures_of(l)) or 1
            self.place(im, ox, oy, l, int(self.t / 60 * self.turns(l) * 2 * n) % n if n > 1 else 0, big, *((w / 2, h / 2) if whole else mid))
        elif t == 'pattern':
            dx, dy = big * (2.9 if self.bubble else 2.5), big * (1.5 if self.bubble else 1.7); y, row, k = big * (.87 if self.bubble else .6), 0, 0; most = 40 if self.bubble else 90
            while y < h - (big * .3 if self.bubble else 0) and k < most:
                x = dx * (.45 if row % 2 == 0 else .95)
                while x < w - big * .4 and k < most: self.place(im, ox, oy, l, k, big, x, y); k += 1; x += dx
                y += dy; row += 1
        elif t == 'many':
            n = l.get('count', 12); m = l.get('move', 'none'); way = 'fall' if m == 'none' else m; still = {**l, 'move': 'none'}
            for k in range(n):
                z = rnd(k, 3); rounds = max(1, self.turns(l) // 6 + int(rnd(k, 4) * 2)); go = (rnd(k, 2) + self.t / 60 * rounds) % 1; x = rnd(k, 1) * w; sway = math.sin((self.t / 60 * rounds * 3 + z) * math.tau); sc = .6 + z * .7
                if way in ('fall', 'rise'): self.place(im, ox, oy, still, k, big, x + sway * big * .8, (go if way == 'fall' else 1 - go) * (h + big) - big / 2, min(1, min(go, 1 - go) * 9), sc, sway * 22 + (rnd(k, 5) - .5) * 50)
                else: self.place(im, ox, oy, still, k, big, x + sway * big * .3, rnd(k, 2) * h, .25 + .75 * abs(math.sin((self.t / 60 * self.turns(l) + z) * math.pi)) if way == 'twinkle' else 1, sc, (rnd(k, 5) - .5) * 40)
        elif t == 'fill': put(im, gradient(w, h, cols if len(cols) > 1 else [rgb(cols[0]), (*rgb(cols[0]), 0)], l.get('turn', 0)), ox + w / 2, oy + h / 2, 0, s * beat)
        elif t == 'glow': put(im, glow(big, rgb(cols[0]), rgb(cols[1] if len(cols) > 1 else cols[0]), s * beat), ox + mid[0], oy + mid[1])
        elif t == 'shine':
            n = max(2, round(h * .6 + w * .22)); c = rgb(cols[0]); put(im, gradient(n, h * 1.6, [(*c, 0), (*c, 140), (*c, 0)], 90), ox + w * .45, oy + h / 2, 20, s)
        elif t == 'border':
            wide = (l.get('width') or 1.6) * (min(w, h) / 60 if self.kind == 'frame' else D * (1 if self.bubble else 1.5)); pad = math.ceil(wide * 2.5) + 1; W, H = w + 2 * pad, h + 2 * pad
            col = sweep(W, H, cols, self.t / 60 * self.turns(l) * 180 if l.get('move') in ('spin', 'flow') else -90)
            def line(k, alpha, paint=None):
                def solid(grow):
                    g = round(grow)
                    if self.kind == 'frame': r = min(w, h) / 2 - wide * 2.2 + grow; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), 255); return m
                    m = Image.new('L', (W, H), 0); q = (self.mask or Image.new('L', (w, h), 255)).resize((max(1, w + 2 * g), max(1, h + 2 * g)), Image.LANCZOS); m.paste(q, (pad - g, pad - g)); return m
                m = ImageChops.subtract(solid(wide * k / 2), solid(-wide * k / 2)).point(lambda v: round(v * min(1, alpha * s * beat))); q = (paint or col).convert('RGBA'); q.putalpha(m); put(im, q, ox + w / 2, oy + h / 2)
            if l.get('neon'): line(4.6, .1); line(3, .18); line(1.8, .4)
            line(1, 1)
            if l.get('neon'): line(.34, .8, Image.new('RGB', (W, H), 'white'))
        elif t == 'grid':
            top = h * (min(.9, max(.1, .5 + l['y'] / 100)) if l.get('y') else .6); deep = h - top; n = max(1, round(D * l.get('width', 1.2))); c, g = rgb(cols[0]), rgb(cols[1] if len(cols) > 1 else cols[0]); q = Image.new('RGBA', (w, h), (0, 0, 0, 0)); q.alpha_composite(gradient(w, deep, [(*g, 115), (*g, 15)]), (0, round(top)))
            def ray(a, b, k):
                for width, al in ((n * 3, .2), (n, .9)): e = Image.new('RGBA', (w, h), (*c, 0)); ImageDraw.Draw(e).line((*a, *b), (*c, round(255 * al * k)), width); q.alpha_composite(e)
            for k in range(-9, 10): ray((w / 2 + k * w * .05, top), (w / 2 + k * w * .32, h), .8)
            for k in range(8): z = (k + self.t / 60 * self.turns(l) % 1) / 8; ray((0, top + deep * z * z), (w, top + deep * z * z), min(1, z * 2.2))
            ray((0, top), (w, top), 1); put(im, q, ox + w / 2, oy + h / 2, 0, s)
        elif t == 'sun':
            r = big / 2; put(im, glow(r * 3.4, rgb(cols[-1]), rgb(cols[-1]), .55 * s), ox + mid[0], oy + mid[1]); n = round(big); q = gradient(n, n, cols if len(cols) > 1 else cols * 2); m = Image.new('L', (n, n), 0); g = ImageDraw.Draw(m); g.ellipse((0, 0, n - 1, n - 1), 255)
            for k in range(6): y = r + r * (.05 + k * .17); g.rectangle((0, y, n, y + r * (.025 + k * .016)), 0)
            q.putalpha(m); put(im, q, ox + mid[0], oy + mid[1], 0, s)

def light_of(c): f = lambda v: v / 255 / 12.92 if v <= 10 else ((v / 255 + .055) / 1.055) ** 2.4; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2])
def reads(a, b): a, b = light_of(a), light_of(b); return (max(a, b) + .05) / (min(a, b) + .05)
def ink(x):
    """The colour of the words: the own one, or white or dark when that one cannot be read"""
    back = [rgb(c) for c in (x.get('colors') or ['#0F6BFF'])[:2]]; worst = lambda c: min(reads(c, b) for b in back)
    if x.get('text') and worst(rgb(x['text'])) >= 2.6: return rgb(x['text'])
    return (255, 255, 255) if worst((255, 255, 255)) >= 2 or worst((255, 255, 255)) >= worst((21, 22, 26)) else (21, 22, 26)

def text_lines(text, f, most):
    out = []
    for word in text.split():
        if out and f.getlength(out[-1] + ' ' + word) <= most: out[-1] += ' ' + word
        else: out.append(word)
    return out
def bubble(im, x, text, edge, y, mine, first=True, last=True, dark=True, t=1.3, r=None):
    """One message. edge: the side of the screen it hangs on. Gives back where its lower edge is."""
    f = font(15.5 * D); beside = any(l.get('figure') == 'side' for l in layers_of(x)); lines = text_lines(text, f, (200 if beside else 236) * D); step = 20 * D; w = round(max(f.getlength(l) for l in lines) + 24 * D); h = round(len(lines) * step + 17 * D); left = edge - w if mine else edge
    big, near = 18 * D, 4 * D; a, b = (big if first else near), (big if last else near); mask = rounded(w, h, (big, a, b, big) if mine else (a, big, big, b)); col = x.get('colors') or ['#0F6BFF']
    if first and x.get('art') in ('cat', 'bunny'):
        g = ImageDraw.Draw(im)
        for s in (-1, 1): c = left + w / 2 + s * 9.5 * D; g.polygon([(c - 7 * D, y + 3 * D), (c + s * 3 * D, y - 10 * D), (c + 7 * D, y + 3 * D)], rgb(col[0])) if x['art'] == 'cat' else g.ellipse((c - s * 3 * D - 5 * D, y - 14 * D, c - s * 3 * D + 5 * D, y + 14 * D), rgb(col[0]))
    back = gradient(w, h, col[:2]); back.putalpha(mask); im.alpha_composite(back, (left, y))
    if x.get('art'):
        p = Image.new('RGBA', (w, h), (0, 0, 0, 0)); name = x['art'] if x['art'] in SHAPES else {'cat': 'paw', 'bunny': 'heart'}.get(x['art'], 'maple'); q = shape_image(name, 12 * D, (255, 255, 255)); yy, row = 13 * D, 0
        while yy < h - 6 * D:
            xx = (20 if row % 2 == 0 else 42) * D
            while xx < w - 14 * D: put(p, q, xx, yy, 0, .13); xx += 44 * D
            yy += 22 * D; row += 1
        im.alpha_composite(p, (left, y))
        if first and x['art'] not in ('cat', 'bunny'): put(im, shape_image(name, 18 * D, rgb((col + ['#FFFFFF', '#FFFFFF'])[2])), left + (7 * D if mine else w - 7 * D), y + D)
    look = Look(x, 'bubble', im, left, y, w, h, mask, dark, first, mine, t); look.draw(layers_of(x)); g = ImageDraw.Draw(im); words = Image.new('L', im.size, 0); wg = ImageDraw.Draw(words)
    for i, l in enumerate(lines): at = (left + 12 * D, y + 8.5 * D + i * step + step / 2); g.text(at, l, ink(x), f, 'lm'); wg.rectangle((at[0], at[1] - 8 * D, at[0] + f.getlength(l), at[1] + 6 * D), 255)
    if r is not None:
        for l, over in look.front:
            if l['type'] != 'picture' or l.get('strength', 100) < 45: continue
            hit = ImageChops.multiply(over.getchannel('A').point(lambda v: 255 if v > 90 else 0), words); n = hit.histogram()[255]
            if n > 8 * D * D: r.hint(f'"{l["picture"]}" covers words of a message. ' + ('Write it as "character" instead of "top": then it stands on the edge' if l.get('top') else 'Make it smaller, or move it with "x" and "y"'))
            box = over.getchannel('A').getbbox()
            if box and (box[0] <= 0 or box[2] >= im.width): r.hint(f'"{l.get("picture")}" is cut at the edge of the screen next to a long message. Make it smaller')
    return y + h

def page(w, h, theme): return Image.new('RGBA', (round(w * D), round(h * D)), rgb(theme['bg']))
def label(im, text, x, y, theme, size=11, anchor='lm'): ImageDraw.Draw(im).text((x * D, y * D), text, rgb(theme['sub']), font(size * D), anchor)
def face(im, cx, cy, size):
    """A person without a photo"""
    r = size / 2; n = round(size); m = Image.new('L', (n, n), 0); ImageDraw.Draw(m).ellipse((0, 0, n - 1, n - 1), 255); q = gradient(n, n, ['#8FA3C8', '#5A6C94']).convert('RGBA'); g = ImageDraw.Draw(q); g.ellipse((r * .66, r * .42, r * 1.34, r * 1.1), '#E9EEF8'); g.ellipse((r * .34, r * 1.24, r * 1.66, r * 2.6), '#E9EEF8'); q.putalpha(m); put(im, q, cx, cy)

def framed(im, x, cx, cy, size, dark, t, r=None):
    l = layers_of(x); line = min(2.6 * D, max(1.2 * D, size * .026)); whole = any(v['type'] == 'picture' and v.get('size', 0) >= 100 for v in l); inner = size - line * (7.7 if whole else 4.4 if not l and not x.get('fx') else 6); face(im, cx, cy, inner); n = round(size)
    if l:
        look = Look(x, 'frame', im, round(cx - size / 2), round(cy - size / 2), n, n, None, dark, True, True, t); look.draw(l)
        if r is not None and size > 80 * D:
            m = Image.new('L', im.size, 0); q = inner * .36; ImageDraw.Draw(m).ellipse((cx - q, cy - q, cx + q, cy + q), 255); full = m.histogram()[255]
            for v, over in look.front:
                if v['type'] == 'picture' and ImageChops.multiply(over.getchannel('A'), m).point(lambda a: 255 if a > 110 else 0).histogram()[255] > full * .06: r.hint(f'"{v["picture"]}" covers the face. The middle of a frame has to be see-through, and the art belongs in the outer fifth')
    else:
        q = sweep(n, n, x['colors'], -90).convert('RGBA'); m = Image.new('L', (n, n), 0); ImageDraw.Draw(m).ellipse((line * .6, line * .6, n - line * .6, n - line * .6), outline=255, width=round(line)); q.putalpha(m); put(im, q, cx, cy)

LONG = 'A longer message that needs more than one line, so the pattern has some room to show itself'
def scene(x, theme, t, r):
    """One picture of the thing on a phone that is 360 wide, dark or light"""
    k, dark, ls = x['kind'], theme is DARK, layers_of(x); cols = x.get('colors') or []
    if k == 'bubble':
        up = round(room_above(x) * D); im = page(360, 4 * room_above(x) + 400, theme); y = 10 * D + up; right, left = (360 - 8) * D, 52 * D
        y = bubble(im, x, 'ok', right, y, True, True, True, dark, t, r) + 10 * D + up
        y = bubble(im, x, 'Hello! This is my new bubble', right, y, True, True, False, dark, t, r) + 2 * D
        y = bubble(im, x, LONG, right, y, True, False, True, dark, t, r) + 12 * D + up
        face(im, 26 * D, y + 60 * D, 28 * D)
        y = bubble(im, x, LONG, left, y, False, True, False, dark, t, r) + 2 * D; y = bubble(im, x, 'See you later', left, y, False, False, True, dark, t, r) + 12 * D + up
        y = bubble(im, x, 'Good night', right, y, True, True, True, dark, t, r) + 14 * D; return im.crop((0, 0, im.width, y))
    if k == 'frame':
        im = page(360, 150, theme)
        for s, cx in ((110, 80), (62, 190), (48, 262), (28, 320)): framed(im, x, cx * D, 68 * D, s * D, dark, t, r); label(im, {110: 'profile', 62: 'story', 48: 'chats', 28: 'small'}[s], cx, 138, theme, anchor='mm')
        return im
    if k == 'badge':
        im = page(360, 110, theme); g = ImageDraw.Draw(im)
        def sign(cx, cy, s):
            if x.get('emoji'): label(im, f'emoji {x["emoji"].encode("unicode_escape").decode()}', cx - 20, cy, theme); return
            n = round(s * D); Look(x, 'badge', im, round((cx - s / 2) * D), round((cy - s / 2) * D), n, n, None, dark, True, True, t).draw(ls)
        for s, yy in ((24, 32), (16, 76)): f = font(s * D, None); g.text((20 * D, yy * D), 'Mina Sato', rgb(theme['text']), f, 'lm'); sign(20 + f.getlength('Mina Sato') / D + 8 + s * .7, yy, s * 1.25)
        sign(290, 54, 84); return im
    if k in ('color', 'font'):
        im = page(360, 90, theme); f = font(34 * D * (x.get('size', 100) / 100 if k == 'font' else 1), SHOP / 'fonts' / x['file'] if k == 'font' else None); m = Image.new('L', im.size, 0); ImageDraw.Draw(m).text((180 * D, 45 * D), 'Mina Sato', 255, f, 'mm')
        q = gradient(im.width, im.height, cols, 90) if cols and k == 'color' else Image.new('RGBA', im.size, rgb(theme['text'])); q.putalpha(m)
        if x.get('glow'):
            from PIL import ImageFilter
            g = Image.new('RGBA', im.size, rgb(x['glow'])); g.putalpha(m.filter(ImageFilter.GaussianBlur(5 * D))); im.alpha_composite(g)
        im.alpha_composite(q); return im
    if k == 'profile':
        im = page(360, 420, theme); im.alpha_composite(gradient(im.width, im.height, [rgb(cols[0]), rgb(cols[1]), mix(rgb(cols[1]), (0, 0, 0), .35)])); Look(x, 'profile', im, 0, 0, im.width, im.height, None, dark, True, True, t).draw(ls); face(im, 70 * D, 110 * D, 96 * D); g = ImageDraw.Draw(im); g.text((24 * D, 184 * D), 'Mina Sato', 'white', font(24 * D), 'lm'); g.text((24 * D, 212 * D), '@mina  ·  128 followers', '#E6E6E6', font(14 * D), 'lm'); g.text((24 * D, 240 * D), 'Words have to be easy to read here', 'white', font(15 * D), 'lm'); return im
    if k == 'theme':
        im = page(360, 460, theme); c = [*map(rgb, cols), rgb(cols[0])]; im.alpha_composite(faded(gradient(im.width, im.height, c[:2]), .1)); Look(x, 'theme', im, 0, 0, im.width, im.height, None, dark, True, True, t).draw(ls); mine = dict(kind='bubble', colors=cols[:2]); theirs = dict(kind='bubble', colors=[theme['bubble']]); y = 30 * D
        for text, m in (('Did you see the new theme?', 0), ('Yes, it looks great', 1), (LONG, 1), ('I want it too', 0), (LONG, 0), ('ok', 1)): y = bubble(im, mine if m else theirs, text, (352 if m else 52) * D, y, bool(m), dark=dark) + 12 * D
        return im
    if k == 'effect':
        im = page(360, 420, theme); y = 30 * D
        for text, m in (('Happy birthday!', 0), ('Thank you', 1), (LONG, 0)): y = bubble(im, dict(kind='bubble', colors=['#0F6BFF', '#4061FF'] if m else [theme['bubble']]), text, (352 if m else 52) * D, y, bool(m), dark=dark) + 12 * D
        Look(x, 'effect', im, 0, 0, im.width, im.height, None, dark, True, True, t).draw(ls); return im
    if k == 'stickers':
        n = x['pictures']; rows = math.ceil(len(n) / 4); im = page(360, rows * 88 + 10, theme)
        for i, p in enumerate(n): q = picture(p); s = 76 * D / max(q.size); put(im, q.resize((round(q.width * s), round(q.height * s)), Image.LANCZOS), (48 + i % 4 * 88) * D, (48 + i // 4 * 88) * D)
        return im
    if k in ('board', 'pieces'):
        im = page(360, 200, theme); g = ImageDraw.Draw(im); s = 45 * D; b = cols if k == 'board' else ['#EBD5B3', '#B07F55']; order = [PIECES[i] for i in (8, 10, 9, 7, 6, 9, 10, 8)], ['bp'] * 8, ['wp'] * 8, [PIECES[i] for i in (2, 4, 3, 1, 0, 3, 4, 2)]; src = x.get('folder', 'pieces-rhosgfx')
        for yy in range(4):
            for xx in range(8):
                g.rectangle((xx * s, yy * s, (xx + 1) * s, (yy + 1) * s), rgb(b[(xx + yy) % 2])); p = piece_file(src, order[yy][xx])
                if k == 'pieces' and 'folder' not in x: c = 0 if order[yy][xx][0] == 'w' else 2; g.ellipse((xx * s + 9 * D, yy * s + 9 * D, (xx + 1) * s - 9 * D, (yy + 1) * s - 9 * D), rgb(cols[c]), rgb(cols[c + 1]), 2 * D)
                elif p: q = Image.open(p).convert('RGBA'); z = s * .94 / max(q.size); put(im, q.resize((round(q.width * z), round(q.height * z)), Image.LANCZOS), (xx + .5) * s, (yy + .5) * s)
        return im.crop((0, 0, im.width, 4 * s))
    if k in ('cards', 'domino'):
        im = page(360, 180, theme); w, h = (96 * D, 144 * D) if k == 'cards' else (66 * D, 132 * D)
        def tile(cx, back):
            q = gradient(w, h, cols[:2] if k == 'cards' else [cols[2 if back and len(cols) > 2 else 0]] * 2); m = rounded(w, h, [12 * D] * 4)
            if back or k == 'cards': Look(x, k, q, 0, 0, w, h, m, dark, True, True, t).draw(ls)
            else:
                g = ImageDraw.Draw(q); c = rgb(cols[1]); g.line((10 * D, h / 2, w - 10 * D, h / 2), c, 2 * D)
                for a, b in ((.25, .12), (.75, .12), (.5, .25), (.25, .38), (.75, .38), (.25, .62), (.75, .88), (.5, .75)): g.ellipse((a * w - 5 * D, b * h - 5 * D, a * w + 5 * D, b * h + 5 * D), c)
            q.putalpha(m); put(im, q, cx * D, 90 * D)
        tile(110, False); tile(240, True); return im
    if k == 'dice':
        im = page(360, 120, theme)
        for cx, n in ((130, ((.25, .25), (.75, .25), (.25, .5), (.75, .5), (.25, .75), (.75, .75))), (230, ((.25, .25), (.75, .75), (.5, .5)))):
            q = Image.new('RGBA', (72 * D, 72 * D), rgb(cols[0])); g = ImageDraw.Draw(q)
            for a, b in n: g.ellipse(((a * 72 - 7) * D, (b * 72 - 7) * D, (a * 72 + 7) * D, (b * 72 + 7) * D), rgb(cols[1]))
            q.putalpha(rounded(72 * D, 72 * D, [15 * D] * 4)); put(im, q, cx * D, 60 * D)
        return im
    if k == 'dot':
        im = page(360, 120, theme); face(im, 180 * D, 60 * D, 96 * D); ImageDraw.Draw(im).ellipse((204 * D, 84 * D, 230 * D, 110 * D), rgb(theme['bg'])); q = gradient(20 * D, 20 * D, cols, 45); m = Image.new('L', q.size, 0); ImageDraw.Draw(m).ellipse((0, 0, *q.size), 255); q.putalpha(m); put(im, q, 217 * D, 97 * D); return im
    im = page(360, 90, theme); g = ImageDraw.Draw(im)
    for i, c in enumerate(cols): g.rounded_rectangle(((20 + i * 54) * D, 14 * D, (66 + i * 54) * D, 60 * D), 10 * D, rgb(c))
    label(im, f'{k}: only its colours are shown here' if k in ('cue', 'cloth') else ', '.join(x.get('items', [])) or x.get('file', ''), 20, 76, theme); return im

def sheet(x, t, r):
    """Dark and light side by side"""
    a, b = (scene(x, th, t, r if th is DARK else None) for th in (DARK, LIGHT)); gap, head = 8 * D, 34 * D; im = Image.new('RGBA', (a.width + b.width + 3 * gap, max(a.height, b.height) + head + gap), '#5B6070'); im.paste(a, (gap, head)); im.paste(b, (a.width + 2 * gap, head)); ImageDraw.Draw(im).text((gap, head / 2), f'{x["id"]}     {x["name"]}', 'white', font(15 * D), 'lm'); return im.resize((im.width * OUT // D, im.height * OUT // D), Image.LANCZOS).convert('RGB')

def load(p, r):
    try: return json.loads(Path(p).read_text('utf-8-sig'))
    except json.JSONDecodeError as e: r.error(f'not written right at line {e.lineno}: {e.msg}. Often a comma or a " is missing, or there is one comma too much')
    except OSError as e: r.error(str(e))

def main():
    a = argparse.ArgumentParser(description='Shows and checks things from the Yuki shop'); a.add_argument('files', nargs='*'); a.add_argument('-o', '--out', help='name of the picture'); a.add_argument('--gif', action='store_true', help='also shows how it moves'); a.add_argument('--check', action='store_true', help='only checks. Without files: the whole shop'); o = a.parse_args()
    files = o.files or (sorted(map(str, (SHOP / 'items').rglob('*.json'))) if o.check else a.error('name a file, like shop/items/bubbles/neoncat.json, or use --check')); failed, seen = 0, {}
    for p in files:
        r = Report(); x = load(p, r); good = x is not None and check(x, r)
        if good and x['id'] in seen: r.error(f'the id is already used in {seen[x["id"]]}')
        if good: seen[x['id']] = p
        if good and o.files:
            for q in (SHOP / 'items').rglob('*.json'):
                try: same = json.loads(q.read_text('utf-8-sig')).get('id') == x['id']
                except Exception: same = False
                if same and q.resolve() != Path(p).resolve(): r.error(f'the id is already used in {q}')
        if good and not o.check:
            out = Path(o.out if o.out and len(files) == 1 else f'preview-{x["id"]}.png'); sheet(x, 1.3, r).save(out); print(f'{p}: drawn as {out}')
            if x.get('fx'): r.hint(f'the ready-made "fx": "{x["fx"]}" is not in the picture, only the app draws it')
            if o.gif:
                l = [sheet(x, i * .1, None) for i in range(30)]; l[0].save(out.with_suffix('.gif'), save_all=True, append_images=l[1:], duration=100, loop=0); print(f'{p}: moves in {out.with_suffix(".gif")}')
        for t in r.bad: print(f'{p}: MISTAKE  {t}')
        if o.files:
            for t in r.hints: print(f'{p}: hint     {t}')
            if not r.bad: print(f'{p}: no mistakes')
        failed += bool(r.bad)
    if not o.files: print(f'{len(files)} files, {failed} with mistakes')
    sys.exit(1 if failed else 0)

if __name__ == '__main__': main()
