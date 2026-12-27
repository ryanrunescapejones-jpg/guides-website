"""Draws a mechanic as a looping GIF on the game's tile grid, one step per game tick.
build.py calls this for every ```mechanic block in a guide. How to write one is in CLAUDE.md."""
import os
import yaml
from PIL import Image, ImageDraw, ImageFont

TILE, TOP, BOTTOM = 48, 44, 48          # sizes in pixels: one tile, the tick bar above, the caption below
TICK_MS = 600                           # a real game tick
MOVE_STEPS, MOVE_MS = 5, 30             # frames of movement at the start of a tick
SIDE = 112                              # width of the prayer sidebar
PRAYERS = {'magic': ('protectFromMagic', 'Magic'), 'ranged': ('protectFromMissiles', 'Ranged'), 'melee': ('protectFromMelee', 'Melee')}
SHOTS = {'lightning': 'magic', 'cheese': 'ranged'}      # projectile, prayer that blocks it
FLIGHT_STEPS = 6                        # frames per tick while a projectile is in the air
SPEEDS = [('Full', '-full', 1), ('Half', '', 2), ('1/4', '-quarter', 4)]   # button, end of the file name, times slower
DEFAULT = 'Half'
FLOORS = {'grass': ([(74, 92, 44), (69, 86, 41)], (52, 66, 31)), 'stone': ([(98, 92, 82), (91, 85, 76)], (68, 63, 55))}   # tile colours, line between them
STONE, INK, ORANGE, YELLOW, WHITE = (58, 51, 41), (0, 0, 1), (255, 152, 31), (255, 255, 0), (255, 255, 255)
WARN, HIT, SAFE = (214, 84, 40, 120), (230, 24, 16, 205), (0, 255, 255)
here = os.path.dirname(os.path.abspath(__file__))
font = ImageFont.truetype(os.path.join(here, 'assets/plain12.woff2'), 32)

width = lambda d: d['grid'][0] * TILE + (SIDE if d['side'] else 0)

def parse(text):
    """The block's settings, and a list of what is wrong with them."""
    try: d = yaml.safe_load(text)
    except yaml.YAMLError as e: return None, [f'a mechanic block is not valid: {e}']
    missing = [k for k in ('name', 'alt', 'grid', 'boss', 'player', 'ticks') if not (d or {}).get(k)]
    if missing: return None, ['a mechanic block is missing: ' + ', '.join(missing)]
    bad, (w, h), size = [], d['grid'], d['boss']['size']
    boss, player = d['boss']['at'], d['player']
    inside = lambda x, y, s=1: 0 <= x and 0 <= y and x + s <= w and y + s <= h
    if not os.path.exists(os.path.join(here, f"icons/{d['boss']['icon']}.png")): bad.append(f"no icon called {d['boss']['icon']}")
    if d.get('floor', 'grass') not in FLOORS: bad.append('floor must be one of: ' + ', '.join(FLOORS))
    if not 5 <= w <= 9 or not 5 <= h <= 9: bad.append('grid must be 5 to 9 tiles each way')
    d['side'] = any(t.get('pray') for t in d['ticks'])
    steps, shots, pray = [], [], None
    for n, t in enumerate(d['ticks']):
        boss, player = t.get('boss', boss), t.get('player', player)
        hit, warn, pray = t.get('hit', []), t.get('warn', []), t.get('pray', pray)
        if d['side'] and pray not in PRAYERS: bad.append(f'tick {n}: pray must be one of: ' + ', '.join(PRAYERS))
        if t.get('shoot'):
            shot = dict(t['shoot'], start=n)
            if shot.get('what') not in SHOTS or type(shot.get('ticks')) is not int or shot['ticks'] < 1: bad.append(f'tick {n}: shoot needs a what ({", ".join(SHOTS)}) and a number of ticks')
            else: shots.append(dict(shot, end=n + shot['ticks']))
        if not t.get('text'): bad.append(f'tick {n} needs a text')
        elif font.getlength(t['text']) > width(d) - 16: bad.append(f"tick {n}: \"{t['text']}\" is too wide for the diagram")
        if not inside(*player) or not inside(*boss, size): bad.append(f'tick {n}: someone is standing outside the grid')
        if not all(inside(*c) for c in hit + warn): bad.append(f'tick {n}: a marked tile is outside the grid')
        if player in hit: bad.append(f'tick {n}: the player is standing on a tile that gets hit')
        steps.append(dict(t, boss=boss, player=player, hit=hit, warn=warn, pray=pray))
    for s in shots:
        if s['end'] >= len(steps): bad.append(f"the {s['what']} from tick {s['start']} lands after the last tick")
        elif steps[s['end']]['pray'] != SHOTS[s['what']]: bad.append(f"tick {s['end']}: the {s['what']} lands without Protect from {SHOTS[s['what']].title()}")
    return dict(d, steps=steps, size=size, shots=shots), [f"mechanic {d['name']}: {b}" for b in bad]

def label(draw, xy, text, fill, anchor):
    draw.fontmode = '1'                 # keeps the pixel font sharp
    draw.text((xy[0] + 2, xy[1] + 2), text, INK, font, anchor); draw.text(xy, text, fill, font, anchor)

def projectile(draw, what, x, y, flip):
    """Chunky pixels, 4 to a game pixel, centred on x, y."""
    if what == 'lightning':
        rows, colours = ['..ab.', '.ab..', 'ab...', 'abbba', '..aba', '..ba.', '.ba..', 'ba...'], {'a': (74, 160, 255), 'b': (222, 244, 255)}
    else:
        rows, colours = ['.aba.', 'abbca', 'bbcbb', 'acbba', '.aba.'], {'a': (74, 118, 28), 'b': (136, 190, 48), 'c': (206, 232, 96)}
    if flip: rows = [row[::-1] for row in rows]
    k, x, y = 5, round(x) - 12, round(y) - len(rows) * 5 // 2
    cells = [(x + i * k, y + j * k, colours[c]) for j, row in enumerate(rows) for i, c in enumerate(row) if c != '.']
    for a, b, _ in cells: draw.rectangle((a - 2, b - 2, a + k + 1, b + k + 1), INK)
    for a, b, c in cells: draw.rectangle((a, b, a + k - 1, b + k - 1), c)

def sidebar(im, draw, x, h, active, new):
    """The three protection prayers, in the order of the prayer book, with the one to have on lit up."""
    draw.rectangle((x, TOP, x + SIDE - 1, TOP + h - 1), STONE); draw.rectangle((x, TOP, x + 1, TOP + h - 1), INK)
    each = h // len(PRAYERS)
    for i, (key, (icon, name)) in enumerate(PRAYERS.items()):
        y, on = TOP + i * each, key == active
        draw.rectangle((x + 7, y + 5, x + SIDE - 7, y + each - 6), (128, 110, 62) if on else (42, 36, 27), YELLOW if on else INK, 5 if on and new else 3 if on else 2)
        art = Image.open(os.path.join(here, f'icons/{icon}.png')).convert('RGBA'); art = art.resize((art.width * 2, art.height * 2), Image.NEAREST)
        if not on: art.putalpha(art.getchannel('A').point(lambda a: a * 2 // 5))
        im.paste(art, (x + (SIDE - art.width) // 2, y + (each - 30 - art.height) // 2 + 3), art)
        label(draw, (x + SIDE // 2, y + each - 24), name, YELLOW if on else (133, 118, 88), 'mm')

def frame(d, n, boss, player, landed, part=0):
    """One picture. part is how far through the tick it is, from 0 to 1."""
    w, h = d['grid']; step, size = d['steps'][n], d['size']
    im = Image.new('RGB', (width(d), TOP + h * TILE + BOTTOM), STONE)
    draw = ImageDraw.Draw(im, 'RGBA')
    box = lambda x, y, s=1: (round(x * TILE), round(TOP + y * TILE), round((x + s) * TILE) - 1, round(TOP + (y + s) * TILE) - 1)
    tiles, line = FLOORS[d.get('floor', 'grass')]
    for x in range(w):
        for y in range(h): draw.rectangle(box(x, y), tiles[(x + y) % 2], line)
    for c in step['warn']: draw.rectangle(box(*c), WARN)
    if landed:
        for c in step['hit']: draw.rectangle(box(*c), HIT)
    draw.rectangle(box(*boss, size), (0, 0, 0, 70), ORANGE, 3)
    icon = Image.open(os.path.join(here, f"icons/{d['boss']['icon']}.png")).convert('RGBA')
    k = max(1, size * TILE * 9 // 10 // max(icon.size)); icon = icon.resize((icon.width * k, icon.height * k), Image.NEAREST)
    x, y = box(*boss, size)[:2]
    im.paste(icon, (x + (size * TILE - icon.width) // 2, y + (size * TILE - icon.height) // 2), icon)
    x, y = box(*player)[:2]
    face = Image.open(os.path.join(here, 'assets/avatar.webp')).convert('RGB').resize((TILE - 8, TILE - 8), Image.LANCZOS)
    im.paste(face, (x + 4, y + 4)); draw.rectangle((x, y, x + TILE - 1, y + TILE - 1), None, SAFE, 3)
    if landed:                          # puffs of smoke on the tiles that were hit
        for cx, cy in step['hit']:
            if step.get('smoke'):
                x, y = box(cx, cy)[:2]
                for a, b, r in ((8, 22, 12), (24, 10, 14), (22, 26, 14), (4, 8, 10)): draw.rectangle((x + a, y + b, x + a + r, y + b + r), (232, 226, 208, 215))
    for s in d['shots']:
        if s['start'] <= n < s['end']:
            k = (n + part - s['start']) / (s['end'] - s['start'])
            a, b = ((boss[0] + size / 2) * TILE, TOP + (boss[1] + size - .5) * TILE), ((player[0] + .5) * TILE, TOP + (player[1] + .5) * TILE)
            projectile(draw, s['what'], a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, int(part * FLIGHT_STEPS) % 2)
        elif n == s['end']:             # the game's own 0 hitsplat, for a blocked hit
            x, y = box(*player)[:2]
            splat = Image.open(os.path.join(here, 'icons/hitsplat0.png')).convert('RGBA'); splat = splat.resize((splat.width * 2, splat.height * 2), Image.NEAREST)
            im.paste(splat, (x + (TILE - splat.width) // 2, y + (TILE - splat.height) // 2), splat)
    if d['side']: sidebar(im, draw, w * TILE, h * TILE, step['pray'], n and step['pray'] != d['steps'][n - 1]['pray'])
    if step.get('say'):
        x, y = box(*boss, size)[:2]; label(draw, (x + size * TILE // 2, y + 24), step['say'], YELLOW, 'mm')
    draw.rectangle((0, 0, width(d), TOP - 1), STONE); draw.rectangle((0, TOP - 2, width(d), TOP - 1), INK)
    draw.rectangle((0, TOP + h * TILE, width(d), TOP + h * TILE + 1), INK)
    label(draw, (10, TOP // 2 - 2), f'Tick {n}', ORANGE, 'lm')
    for i in range(len(d['steps'])):    # one square per tick
        x = width(d) - 10 - (len(d['steps']) - i) * 22
        draw.rectangle((x, 13, x + 15, 28), YELLOW if i == n else (133, 118, 88) if i < n else (42, 36, 27), INK, 2)
    label(draw, (width(d) // 2, TOP + h * TILE + BOTTOM // 2), step['text'], WHITE, 'mm')
    return im

def render(d, path):
    """Writes a GIF per speed, and <path>.png with the key moment for people who turn animations off."""
    frames, times, start = [], [], d['steps'][0]
    boss, player = start['boss'], start['player']
    for n, s in enumerate(d['steps']):
        if (boss, player) != (s['boss'], s['player']):
            for i in range(1, MOVE_STEPS):
                mix = lambda a, b: [p + (q - p) * i / MOVE_STEPS for p, q in zip(a, b)]
                frames.append(frame(d, n, mix(boss, s['boss']), mix(player, s['player']), False)); times.append(MOVE_MS)
        moved = (boss, player) != (s['boss'], s['player'])
        boss, player = s['boss'], s['player']
        if any(a['start'] <= n < a['end'] for a in d['shots']) and not moved:
            for i in range(FLIGHT_STEPS): frames.append(frame(d, n, boss, player, True, i / FLIGHT_STEPS)); times.append(TICK_MS // FLIGHT_STEPS)
        else: frames.append(frame(d, n, boss, player, True)); times.append(TICK_MS - (MOVE_MS * (MOVE_STEPS - 1) if moved else 0))
    times[-1] += TICK_MS                # a pause before it starts again
    key = next((i for i, s in enumerate(d['steps']) if s['hit']), len(d['steps']) - 1)
    if d['shots']: key = d['shots'][0]['end'] - 1   # in the air, with the right prayer on
    frame(d, key, d['steps'][key]['boss'], d['steps'][key]['player'], True, .5 if d['shots'] else 0).save(path + '.png')
    sheet = Image.new('RGB', (frames[0].width, frames[0].height * len(frames)))
    for i, f in enumerate(frames): sheet.paste(f, (0, i * f.height))
    palette = sheet.quantize(256, dither=Image.Dither.NONE)
    frames = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    for _, end, slower in SPEEDS:
        frames[0].save(f'{path}{end}.gif', save_all=True, append_images=frames[1:], duration=[t * slower for t in times], loop=0, optimize=False)

def html(d, src):
    w, h = width(d), TOP + d['grid'][1] * TILE + BOTTOM
    alt = d['alt'].replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;')
    buttons = ''.join(f'<button type="button" data-gif="{src}{end}.gif" aria-pressed="{str(name == DEFAULT).lower()}">{name}</button>' for name, end, _ in SPEEDS)
    return (f'<figure class="mechanic"><picture><source media="(prefers-reduced-motion:reduce)" srcset="{src}.png">'
            f'<img src="{src}.gif" width="{w}" height="{h}" alt="{alt}" loading="lazy"></picture>'
            f'<figcaption><span class="speed" role="group" aria-label="Speed" hidden>Speed {buttons}</span></figcaption></figure>')
