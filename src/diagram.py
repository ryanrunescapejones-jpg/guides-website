"""Draws a mechanic as a looping GIF on the game's tile grid, one step per game tick.
build.py calls this for every ```mechanic block in a guide. How to write one is in CLAUDE.md."""
import math
import os
import yaml
from PIL import Image, ImageDraw, ImageFilter, ImageFont

TILE, TOP, BOTTOM = 48, 44, 48          # sizes in pixels: one tile, the tick bar above, the caption below
TICK_MS = 600                           # a real game tick
MOVE_STEPS, MOVE_MS = 5, 30             # frames of movement at the start of a tick
SIDE = 112                              # width of the prayer sidebar
PRAYERS = {'magic': ('protectFromMagic', 'Magic'), 'ranged': ('protectFromMissiles', 'Ranged'), 'melee': ('protectFromMelee', 'Melee')}
SHOTS = {'lightning': 'magic', 'cheese': 'ranged', 'redjug': 'magic', 'rock': 'ranged'}      # projectile, prayer that blocks it
FLIGHT_STEPS = 6                        # frames per tick while a projectile is in the air
SPEEDS = [('Full', '-full', 1), ('Half', '', 2), ('1/4', '-quarter', 4)]   # button, end of the file name, times slower
DEFAULT = 'Half'
FLOORS = {'grass': ([(74, 92, 44), (69, 86, 41)], (52, 66, 31)), 'stone': ([(98, 92, 82), (91, 85, 76)], (68, 63, 55))}   # tile colours, line between them
STONE, INK, ORANGE, YELLOW, WHITE = (58, 51, 41), (0, 0, 1), (255, 152, 31), (255, 255, 0), (255, 255, 255)
WARN, HIT, SAFE, GLOW = (214, 84, 40, 120), (230, 24, 16, 205), (0, 255, 255), (255, 226, 90, 150)
POISON, WAVE, GONE = (70, 168, 48, 170), (40, 120, 220, 215), (18, 15, 12)
here = os.path.dirname(os.path.abspath(__file__))
font = ImageFont.truetype(os.path.join(here, 'assets/plain12.woff2'), 32)

AURAS = {'lightning': ((40, 110, 255), (190, 232, 255)), 'cheese': ((84, 150, 24), (206, 232, 96))}  # colours of the glow before each projectile

SQUARES = {'red': (222, 60, 28), 'black': (14, 12, 16), 'yellow': (255, 214, 40), 'white': (240, 246, 252)}      # marks: squares that light up in their own colour
SHAKES = 8                              # frames per tick while tiles shake, a hand moves or something falls

tile = lambda d: d.get('tile', TILE)     # tile: a smaller size in pixels, for a fight that needs a bigger grid
top = lambda d: TOP if d.get('count', True) else 0      # no tick bar with count: false
width = lambda d: d['grid'][0] * tile(d) + (SIDE if d['side'] else 0)

def parse(text):
    """The block's settings, and a list of what is wrong with them."""
    try: d = yaml.safe_load(text)
    except yaml.YAMLError as e: return None, [f'a mechanic block is not valid: {e}']
    missing = [k for k in ('name', 'alt', 'grid', 'boss', 'player', 'ticks') if not (d or {}).get(k)]
    if missing: return None, ['a mechanic block is missing: ' + ', '.join(missing)]
    bad, (w, h), size = [], d['grid'], d['boss']['size']
    boss, player, cut = d['boss']['at'], d['player'], d['boss'].get('cut')     # cut: a boss too big for the grid, partly off its edge
    inside = lambda x, y, s=1: 0 <= x and 0 <= y and x + s <= w and y + s <= h
    if not os.path.exists(os.path.join(here, f"icons/{d['boss']['icon']}.png")): bad.append(f"no icon called {d['boss']['icon']}")
    if d.get('floor', 'grass') not in FLOORS: bad.append('floor must be one of: ' + ', '.join(FLOORS))
    if not 5 <= w or not 5 <= h or max(w, h) * tile(d) > 9 * TILE: bad.append('grid must be 5 to 9 tiles each way, or more with a smaller tile')
    marks = d.get('marks', {})
    if set(marks) - set(SQUARES): bad.append('marks must be: ' + ', '.join(SQUARES))
    falls = {t['fall']['icon'] for t in d['ticks'] if t.get('fall')} | ({'wardenHand'} if any(t.get('hands') for t in d['ticks']) else set())
    for i in falls:
        if not os.path.exists(os.path.join(here, f'icons/{i}.png')): bad.append(f'no icon called {i}')
    d['side'] = any(t.get('pray') for t in d['ticks'])
    steps, shots, pray, adds, props, poison, gaps = [], [], None, [], {}, [], []
    for i in {x['icon'] for x in d.get('props', {}).values()}:
        if not os.path.exists(os.path.join(here, f'icons/{i}.png')): bad.append(f'no icon called {i}')
    kind = d.get('adds')
    for i in ([kind['icon']] + ([f"hitsplat{kind['hp']}"] if kind.get('hp') is not None else []) if kind else []):
        if not os.path.exists(os.path.join(here, f'icons/{i}.png')): bad.append(f'no icon called {i}')
    for n, t in enumerate(d['ticks']):
        boss, player = t.get('boss', boss), t.get('player', player)
        hit, warn, glow, pray = t.get('hit', []), t.get('warn', []), t.get('glow', []), t.get('pray', pray)
        if d['side'] and pray not in PRAYERS: bad.append(f'tick {n}: pray must be one of: ' + ', '.join(PRAYERS))
        props, poison, gaps, wave = t.get('props', props), t.get('poison', poison), t.get('gaps', gaps), t.get('wave', [])   # the first three stay until changed
        solid = []
        for k, places in props.items():
            if k not in d.get('props', {}): bad.append(f'tick {n}: say what the prop {k} is at the top of the block'); continue
            size_of = d['props'][k].get('size', 1)
            if not d['props'][k].get('slide') and not all(inside(*c, size_of) for c in places): bad.append(f'tick {n}: a prop is outside the grid')
            solid += [[x + i, y + j] for x, y in places for i in range(size_of) for j in range(size_of)]
        if player in solid + poison + gaps + wave: bad.append(f'tick {n}: the player is standing on a prop, poison, a gap or a wave')
        adds, kill, aura = t.get('adds', adds), t.get('kill', []), t.get('aura')
        if (adds or kill) and not kind: bad.append(f'tick {n}: say what the adds are at the top of the block')
        elif not all(a is None or inside(*a, kind['size']) for a in adds): bad.append(f'tick {n}: an add is outside the grid')
        if any(i >= len(adds) or adds[i] is None for i in kill): bad.append(f'tick {n}: kill names an add that is not there')
        if kill and kind and kind.get('hp') is None: bad.append(f'tick {n}: kill needs the hp of the adds')
        if aura and aura not in AURAS: bad.append(f'tick {n}: aura must be one of: ' + ', '.join(AURAS))
        elif aura and pray != SHOTS[aura]: bad.append(f'tick {n}: the {aura} aura needs Protect from {SHOTS[aura].title()}')
        if t.get('shoot'):
            shot = dict(t['shoot'], start=n)
            if shot.get('what') not in SHOTS or type(shot.get('ticks')) is not int or shot['ticks'] < 1: bad.append(f'tick {n}: shoot needs a what ({", ".join(SHOTS)}) and a number of ticks')
            else: shots.append(dict(shot, end=n + shot['ticks']))
        if t.get('lit') and t['lit'] not in marks: bad.append(f'tick {n}: lit must be one of the marks')
        if set(t.get('hands', [])) - {'left', 'right'}: bad.append(f'tick {n}: hands must be left, right or both')
        if t.get('fall') and not inside(*t['fall']['at']): bad.append(f'tick {n}: something falls outside the grid')
        if not t.get('text'): bad.append(f'tick {n} needs a text')
        elif font.getlength(t['text']) > width(d) - 16: bad.append(f"tick {n}: \"{t['text']}\" is too wide for the diagram")
        if not inside(*player) or not cut and not inside(*boss, size): bad.append(f'tick {n}: someone is standing outside the grid')
        if not all(inside(*c) for c in hit + warn + glow + poison + gaps + wave): bad.append(f'tick {n}: a marked tile is outside the grid')
        if player in hit: bad.append(f'tick {n}: the player is standing on a tile that gets hit')
        steps.append(dict(t, boss=boss, player=player, hit=hit, warn=warn, glow=glow, props=props, poison=poison, gaps=gaps, wave=wave, pray=pray, adds=adds, kill=kill, aura=aura))
        adds = [None if i in kill else a for i, a in enumerate(adds)]
    for s in shots:
        if s['end'] >= len(steps): bad.append(f"the {s['what']} from tick {s['start']} lands after the last tick")
        elif s.get('to'): pass              # thrown at a tile instead of the player, so there is nothing to pray against
        elif steps[s['end']]['pray'] != SHOTS[s['what']]: bad.append(f"tick {s['end']}: the {s['what']} lands without Protect from {SHOTS[s['what']].title()}")
    return dict(d, steps=steps, size=size, shots=shots), [f"mechanic {d['name']}: {b}" for b in bad]

def label(draw, xy, text, fill, anchor):
    draw.fontmode = '1'                 # keeps the pixel font sharp
    draw.text((xy[0] + 2, xy[1] + 2), text, INK, font, anchor); draw.text(xy, text, fill, font, anchor)

def projectile(draw, what, x, y, flip):
    """Chunky pixels, 4 to a game pixel, centred on x, y."""
    if what == 'lightning':
        rows, colours = ['..ab.', '.ab..', 'ab...', 'abbba', '..aba', '..ba.', '.ba..', 'ba...'], {'a': (74, 160, 255), 'b': (222, 244, 255)}
    elif what == 'redjug':
        rows, colours = ['.ccc.', '..a..', '.aaa.', 'abaaa', 'abaaa', '.aaa.'], {'a': (206, 26, 20), 'b': (255, 150, 126), 'c': (150, 14, 12)}
    elif what == 'rock':
        rows, colours = ['.abb.', 'abbba', 'bbbac', 'abacc', '.acc.'], {'a': (140, 134, 126), 'b': (186, 180, 170), 'c': (92, 87, 80)}
    else:
        rows, colours = ['.aba.', 'abbca', 'bbcbb', 'acbba', '.aba.'], {'a': (74, 118, 28), 'b': (136, 190, 48), 'c': (206, 232, 96)}
    if flip: rows = [row[::-1] for row in rows]
    k, x, y = 5, round(x) - 12, round(y) - len(rows) * 5 // 2
    cells = [(x + i * k, y + j * k, colours[c]) for j, row in enumerate(rows) for i, c in enumerate(row) if c != '.']
    for a, b, _ in cells: draw.rectangle((a - 2, b - 2, a + k + 1, b + k + 1), INK)
    for a, b, c in cells: draw.rectangle((a, b, a + k - 1, b + k - 1), c)

def hitsplat(im, number, x, y):
    """The game's own hitsplat, centred on x, y."""
    art = Image.open(os.path.join(here, f'icons/hitsplat{number}.png')).convert('RGBA'); art = art.resize((art.width * 2, art.height * 2), Image.NEAREST)
    im.paste(art, (round(x) - art.width // 2, round(y) - art.height // 2), art)

def aura(im, draw, what, icon, k, x, y, beat):
    """A glow round the boss's outline with sparks coming off it. icon is drawn at x, y, k times its size."""
    dark, light = AURAS[what]
    shape = Image.new('L', (icon.width // k + 6, icon.height // k + 6)); shape.paste(icon.getchannel('A').resize((icon.width // k, icon.height // k), Image.NEAREST), (3, 3))
    for grow, colour in ((5, dark), (3, light)):
        glow = shape.filter(ImageFilter.MaxFilter(grow + 2 * (beat % 2 and grow == 5))); glow = glow.resize((glow.width * k, glow.height * k), Image.NEAREST)
        im.paste(colour, (x - 3 * k, y - 3 * k), glow)
    spark = [(0, 0), (1, 1), (0, 2), (1, 3)] if what == 'lightning' else [(0, 0), (1, 0), (0, 1), (1, 1)]
    for i in range(10):
        turn = math.tau * (i / 10 + beat * .035); far = 1.12 + .1 * ((i + beat) % 3)
        a, b = x + icon.width / 2 * (1 + far * math.cos(turn)), y + icon.height / 2 * (1 + far * math.sin(turn))
        cells = [(round(a) + c * 4, round(b) + e * 4) for c, e in spark]
        for c, e in cells: draw.rectangle((c - 2, e - 2, c + 5, e + 5), INK)
        for c, e in cells: draw.rectangle((c, e, c + 3, e + 3), light if i % 2 else dark)

def sidebar(im, draw, x, y0, h, active, new):
    """The three protection prayers, in the order of the prayer book, with the one to have on lit up."""
    draw.rectangle((x, y0, x + SIDE - 1, y0 + h - 1), STONE); draw.rectangle((x, y0, x + 1, y0 + h - 1), INK)
    each = h // len(PRAYERS)
    for i, (key, (icon, name)) in enumerate(PRAYERS.items()):
        y, on = y0 + i * each, key == active
        draw.rectangle((x + 7, y + 5, x + SIDE - 7, y + each - 6), (128, 110, 62) if on else (42, 36, 27), YELLOW if on else INK, 5 if on and new else 3 if on else 2)
        art = Image.open(os.path.join(here, f'icons/{icon}.png')).convert('RGBA'); art = art.resize((art.width * 2, art.height * 2), Image.NEAREST)
        if not on: art.putalpha(art.getchannel('A').point(lambda a: a * 2 // 5))
        im.paste(art, (x + (SIDE - art.width) // 2, y + (each - 30 - art.height) // 2 + 3), art)
        label(draw, (x + SIDE // 2, y + each - 24), name, YELLOW if on else (133, 118, 88), 'mm')

def frame(d, n, boss, player, adds, landed, part=0):
    """One picture. part is how far through the tick it is, from 0 to 1."""
    y0, before = top(d), d['steps'][max(n - 1, 0)]['pray']
    w, h = d['grid']; step, size, TILE = d['steps'][n], d['size'], tile(d)
    im = Image.new('RGB', (width(d), y0 + h * TILE + BOTTOM), STONE)
    draw = ImageDraw.Draw(im, 'RGBA')
    box = lambda x, y, s=1: (round(x * TILE), round(y0 + y * TILE), round((x + s) * TILE) - 1, round(y0 + (y + s) * TILE) - 1)
    tiles, line = FLOORS[d.get('floor', 'grass')]
    for x in range(w):
        for y in range(h): draw.rectangle(box(x, y), tiles[(x + y) % 2], line)
    for key, colour in (('gaps', GONE), ('poison', POISON), ('wave', WAVE)):
        for c in step[key]: draw.rectangle(box(*c), colour)
    for c in step['glow']: draw.rectangle(box(*c), GLOW)
    for c in step['warn']: draw.rectangle(box(*c), WARN)
    if landed:
        for c in step['hit']:
            a, b, e, g = box(*c); colour = HIT
            if d.get('marks'): colour = SQUARES[min(d['marks'], key=lambda k: math.dist(d['marks'][k], c))] + (185,)      # the colour of that part of the room
            if step.get('shake'):       # the tile jumps out of its hole
                draw.rectangle((a, b, e, g), GONE); jump = round(4 * math.sin(part * 25 + c[0] * 2.1 + c[1] * 1.3)); lean = round(3 * math.cos(part * 31 + c[0] + c[1] * 2))
                a, b, e, g = a + lean + 2, b + jump + 2, e + lean - 2, g + jump - 2; draw.rectangle((a, b, e, g), tiles[(c[0] + c[1]) % 2], INK, 1)
            draw.rectangle((a, b, e, g), colour)
    if d.get('cross'):                  # a line across and a line down, where the room is divided
        x, y = d['cross'][0] * TILE, y0 + d['cross'][1] * TILE
        for grow, colour in ((4, INK), (2, (196, 184, 156))): draw.rectangle((x - grow, y0, x + grow - 1, y0 + h * TILE), colour); draw.rectangle((0, y - grow, w * TILE, y + grow - 1), colour)
    for name, c in sorted(d.get('marks', {}).items(), key=lambda m: m[0] == step.get('lit')):       # the lit one last, so its edge is on top
        a, b, e, g = box(*c); lit = step.get('lit') == name
        draw.rectangle((a + 4, b + 4, e - 4, g - 4), STONE); draw.rectangle((a + 4, b + 4, e - 4, g - 4), SQUARES[name] if lit else SQUARES[name] + (90,), SQUARES[name], 3)
        if lit: draw.rectangle((a - 3, b - 3, e + 3, g + 3), SQUARES[name], SQUARES['yellow' if name != 'yellow' else 'white'], 4)
    if not step.get('gone'):             # gone: true takes the boss away for a tick
        draw.rectangle(box(*boss, size), (0, 0, 0, 70), ORANGE, 3)
        icon = Image.open(os.path.join(here, f"icons/{d['boss']['icon']}.png")).convert('RGBA')
        k = max(1, size * TILE * 9 // 10 // max(icon.size)); icon = icon.resize((icon.width * k, icon.height * k), Image.NEAREST)
        x, y = box(*boss, size)[:2]
        x, y = x + (size * TILE - icon.width) // 2, y + (size * TILE - icon.height) // 2
        if step['aura']: aura(im, draw, step['aura'], icon, k, x, y, int(part * FLIGHT_STEPS))
        im.paste(icon, (x, y), icon)
    for name, places in step['props'].items():
        s = d['props'][name].get('size', 1); art = Image.open(os.path.join(here, f"icons/{d['props'][name]['icon']}.png")).convert('RGBA')
        k = max(1, s * TILE // max(art.size)); art = art.resize((art.width * k, art.height * k), Image.NEAREST)
        slide = d['props'][name].get('slide', [0, 0])       # slide: [0, 2] rolls it 2 tiles down on every tick, ending on the tile given
        for c in places:
            x, y = box(c[0] - slide[0] * (1 - part), c[1] - slide[1] * (1 - part), s)[:2]; im.paste(art, (x + (s * TILE - art.width) // 2, y + (s * TILE - art.height) // 2), art)
    for a in adds:
        if a:
            s = d['adds']['size']; art = Image.open(os.path.join(here, f"icons/{d['adds']['icon']}.png")).convert('RGBA')
            k = max(1, s * TILE * 9 // 10 // max(art.size)); art = art.resize((art.width * k, art.height * k), Image.NEAREST)
            x, y = box(*a, s)[:2]; draw.rectangle(box(*a, s), (0, 0, 0, 50), ORANGE, 2)
            im.paste(art, (x + (s * TILE - art.width) // 2, y + (s * TILE - art.height) // 2), art)
    x, y = box(*player)[:2]
    face = Image.open(os.path.join(here, 'assets/avatar.webp')).convert('RGB').resize((TILE - 8, TILE - 8), Image.LANCZOS)
    im.paste(face, (x + 4, y + 4)); draw.rectangle((x, y, x + TILE - 1, y + TILE - 1), None, SAFE, 3)
    if landed:                          # puffs of smoke on the tiles that were hit
        for cx, cy in step['hit']:
            if step.get('smoke'):
                x, y = box(cx, cy)[:2]
                for a, b, r in ((8, 22, 12), (24, 10, 14), (22, 26, 14), (4, 8, 10)): draw.rectangle((x + a, y + b, x + a + r, y + b + r), (232, 226, 208, 215))
    if step.get('hands'):               # the boss's hands, from its base to its top as it slams. They start at the base on the tick before
        up = part if step.get('shake') else 0; art = Image.open(os.path.join(here, 'icons/wardenHand.png')).convert('RGBA'); art = art.resize((art.width * 4, art.height * 4), Image.NEAREST)
        for side in step['hands']:
            x = (boss[0] - 1 if side == 'left' else boss[0] + size + 1) * TILE; y = y0 + (boss[1] + size - .7 - (size - 1.6) * up) * TILE + (6 * math.sin(part * 40) if up else 0)
            im.paste(art := art if side == 'left' else art.transpose(Image.FLIP_LEFT_RIGHT), (round(x - art.width / 2), round(y - art.height / 2)), art)
    fall = step.get('fall')
    if fall:                            # fall: {icon, at, from, to}: how far down it is at the start and the end of the tick, from 0 to 1
        k = fall.get('from', 0) + (fall.get('to', 1) - fall.get('from', 0)) * part; art = Image.open(os.path.join(here, f"icons/{fall['icon']}.png")).convert('RGBA')
        art = art.resize((art.width * 3, art.height * 3), Image.NEAREST); x, y = (fall['at'][0] + .5) * TILE, y0 + (fall['at'][1] + .5) * TILE; far = 6 + 16 * k
        draw.ellipse((x - far, y - far * .7, x + far, y + far * .7), (0, 0, 0, 150)); im.paste(art, (round(x - art.width / 2), round(y0 - art.height + (y - y0 + art.height / 2) * k)), art)
    for s in d['shots']:
        if s['start'] <= n < s['end']:
            k = (n + part - s['start']) / (s['end'] - s['start'])
            a, b = ((boss[0] + size / 2) * TILE, y0 + (boss[1] + size / 2) * TILE), ((s.get('to', player)[0] + .5) * TILE, y0 + (s.get('to', player)[1] + .5) * TILE)
            projectile(draw, s['what'], a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, int(part * FLIGHT_STEPS) % 2)
        elif n == s['end'] and not s.get('to'):             # the game's own 0 hitsplat, for a blocked hit
            hitsplat(im, 0, (player[0] + .5) * TILE, y0 + (player[1] + .5) * TILE)
    for i in step['kill'] if landed else []:
        s = d['adds']['size'] / 2; hitsplat(im, d['adds']['hp'], (adds[i][0] + s) * TILE, y0 + (adds[i][1] + s) * TILE)
    pray = before if step['aura'] and part < .3 else step['pray']      # the aura comes first, then the prayer
    if d['side']: sidebar(im, draw, w * TILE, y0, h * TILE, pray, pray != before)
    if step.get('say'):
        x, y = box(*boss, size)[:2]; label(draw, (x + size * TILE // 2, y + 24), step['say'], YELLOW, 'mm')
    draw.rectangle((0, y0 + h * TILE, width(d), im.height), STONE)      # covers what hangs over the edge of a cut boss
    draw.rectangle((0, y0 + h * TILE, width(d), y0 + h * TILE + 1), INK)
    if y0:
        draw.rectangle((0, 0, width(d), y0 - 1), STONE); draw.rectangle((0, y0 - 2, width(d), y0 - 1), INK)
        label(draw, (10, y0 // 2 - 2), f'Tick {n}', ORANGE, 'lm')
        for i in range(len(d['steps'])):    # one square per tick
            x = width(d) - 10 - (len(d['steps']) - i) * 22
            draw.rectangle((x, 13, x + 15, 28), YELLOW if i == n else (133, 118, 88) if i < n else (42, 36, 27), INK, 2)
    label(draw, (width(d) // 2, y0 + h * TILE + BOTTOM // 2), step['text'], WHITE, 'mm')
    return im

def render(d, path):
    """Writes a GIF per speed, and <path>.png with the key moment for people who turn animations off."""
    frames, times, start = [], [], d['steps'][0]
    was = [start['boss'], start['player'], *start['adds']]
    for n, s in enumerate(d['steps']):
        now, left = [s['boss'], s['player'], *s['adds']], TICK_MS
        if len(was) != len(now): was = now      # adds that have just turned up don't slide in
        if was != now:
            for i in range(1, MOVE_STEPS):
                boss, player, *adds = [b and [p + (q - p) * i / MOVE_STEPS for p, q in zip(a or b, b)] for a, b in zip(was, now)]
                frames.append(frame(d, n, boss, player, adds, False, i * MOVE_MS / TICK_MS)); times.append(MOVE_MS); left -= MOVE_MS
        count = FLIGHT_STEPS if s['aura'] or any(a['start'] <= n < a['end'] for a in d['shots']) else SHAKES if s.get('shake') or s.get('hands') or s.get('fall') else 4 if any(d['props'][k].get('slide') and v for k, v in s['props'].items()) else 1
        for i in range(count): frames.append(frame(d, n, s['boss'], s['player'], s['adds'], True, 1 - left / TICK_MS * (1 - i / count))); times.append(left // count)
        was = now
    times[-1] += TICK_MS                # a pause before it starts again
    key = next((i for i, s in enumerate(d['steps']) if s['hit'] or s['wave']), len(d['steps']) - 1)
    if d['shots']: key = next((i for i, s in enumerate(d['steps']) if s['aura']), d['shots'][0]['end'] - 1)   # the aura or projectile, with the right prayer on
    s = d['steps'][key]
    frame(d, key, s['boss'], s['player'], s['adds'], True, .5 if d['shots'] else 0).save(path + '.png')
    sheet = Image.new('RGB', (frames[0].width, frames[0].height * len(frames)))
    for i, f in enumerate(frames): sheet.paste(f, (0, i * f.height))
    palette = sheet.quantize(256, dither=Image.Dither.NONE)
    frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    for _, end, slower in SPEEDS:
        frames[0].save(f'{path}{end}.gif', save_all=True, append_images=frames[1:], duration=[t * slower for t in times], loop=0, optimize=False)

def html(d, src):
    w, h = width(d), top(d) + d['grid'][1] * tile(d) + BOTTOM
    alt = d['alt'].replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')
    buttons = ''.join(f'<button type="button" data-gif="{src}{end}.gif" aria-pressed="{str(name == DEFAULT).lower()}">{name}</button>' for name, end, _ in SPEEDS)
    return (f'<figure class="mechanic"><picture><source media="(prefers-reduced-motion:reduce)" srcset="{src}.png">'
            f'<img src="{src}.gif" width="{w}" height="{h}" alt="{alt}" loading="lazy"></picture>'
            f'<figcaption><span class="speed" role="group" aria-label="Speed" hidden>Speed {buttons}</span></figcaption></figure>')
