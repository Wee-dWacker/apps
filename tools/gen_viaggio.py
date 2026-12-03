#!/usr/bin/env python3
"""gen_viaggio.py - writes apps/cluster_themes/hud/layouts/viaggio.json

The Viaggio theme (Dec 3 2026): Waze's map over the whole panel ("Show Waze map inside the theme"), darker toward its
edges; a small rev counter at the left in a smoked glass housing (its face white, yellow, silver, red or black:
"viaggioFace"; warmer at night) with the speed and the gear in it; a glass bar of gauges bottom right; the next turn's
card top right while a route sends turns (BMW's guidance service: Apple Maps over CarPlay, BMW's own; Waze over CarPlay
sends none), its edge lit in the face's colour when the turn is near. While Waze doesn't show, a dark backdrop with the
speed big in the middle, the clock and the outside temperature under it, and the gear big in the dial.

Two effect layers (shaders.js): vibase the map's vignette, the backdrop, the bar and the card's plate; vitach the rev
counter. The turn picture is the "nav" widget (Redline's, MIT). Every word and number is a text layer.

    python3 tools/gen_viaggio.py .
"""
import json
import math
import sys

W, H = 1920, 660
CX, CY, R = 236, 462, 170           # the rev counter: centre, the face's radius (its housing reaches R + 32)
FAST = 45
FACES = {'white': ('ink', 'numRedB'), 'yellow': ('ink', 'numRed'), 'silver': ('ink', 'numRedB'),
         'red': ('numWhite', 'ink'), 'black': ('numWhite', 'numRedB')}


def build(fonts):
    cell = lambda f: fonts[f]['cellHeight']
    widgets = []

    def text(id_, x, ymid, w, t, font, color='fg', align='center', **kw):
        x0 = x if align == 'left' else x - w if align == 'right' else x - w / 2.0
        d = {'id': id_, 'type': 'text', 'z': 5, 'x': int(round(x0)), 'y': int(round(ymid - cell(font) / 2.0)), 'w': int(w),
             'h': cell(font), 'text': t, 'font': font, 'color': color, 'align': align}
        d.update({k: v for k, v in kw.items() if v is not None})
        widgets.append(d)

    BAR = [1360, 556, 1884, 636]
    CARD = [1612, 170, 1840, 266]
    # --- the two effect layers. The map from the middle of the tach to the middle of the gauge bar, the whole height
    # (about 1.45x Waze's picture: sharper than the full width's 1.76x), its sides fading into black over 170 px; its
    # middle a little above the window's (0.47: as high as it goes at this size)
    widgets.append({'id': 'base', 'type': 'vibase', 'class': 'content', 'z': 0, 'x': 0, 'y': 0, 'w': W, 'h': H, 'conn': 0,
                    'geo': [CX, CY, R + 32], 'aim': [960, 360], 'bar': BAR, 'card': CARD,
                    'hole': [190, 0, 1540, H], 'holeWhen': 'mapUp', 'holeInset': 0, 'holeAim': [0.5, 0.47]})
    HR = R + 34
    widgets.append({'id': 'tach', 'type': 'vitach', 'class': 'content', 'z': 1, 'x': CX - HR, 'y': CY - HR, 'w': 2 * HR,
                    'h': 2 * HR, 'conn': 2, 'tach': [CX, CY, R]})

    # --- the dial: 0..8 on the band per face, the speed and the gear (map up), or the gear big (no map)
    rr = R * 0.69
    for k in range(9):
        a = math.radians(-127 + 254 * k / 8)
        for face, (lo, hi) in FACES.items():
            text('n%d_%s' % (k, face), CX + rr * math.sin(a), CY - rr * math.cos(a), 34, str(k), 'vi_num', hi if k >= 7 else lo,
                 toggle='viaggioFace=' + face, rate=60000)
    text('mode', CX, CY - 46, 140, '{{mode}}', 'vi_mode', 'accent', showWhen='mapUp')
    text('speed', CX, CY - 4, 150, '{{speed}}', 'vi_spd', 'accent', rate=FAST, own=True, showWhen='mapUp')
    text('speed_u', CX, CY + 30, 60, '{{u:speedLc}}', 'vi_mph', 'dim', showWhen='mapUp')
    text('gear', CX, CY + R * 0.52, 60, '{{gearnum}}', 'vi_gear', 'fg', rate=FAST, showWhen='mapUp')
    text('am', CX + 26, CY + R * 0.52 - 14, 20, '{{progAM}}', 'vi_am', 'accent', 'left', showWhen='mapUp')
    text('gearB', CX, CY - 2, 100, '{{gearnum}}', 'vi_gearB', 'fg', rate=FAST, showWhen='!mapUp')
    text('amB', CX + 34, CY - 36, 20, '{{progAM}}', 'vi_am', 'accent', 'left', showWhen='!mapUp')
    text('modeB', CX, CY + R * 0.52, 140, '{{mode}}', 'vi_mode', 'accent', showWhen='!mapUp')

    # --- no map: the speed big in the middle, its unit, the clock and the outside temperature under a fine line
    text('bigspeed', 1010, 300, 520, '{{speed}}', 'vi_big', 'fg', rate=FAST, own=True, showWhen='!mapUp')
    text('bigunit', 1010, 420, 160, '{{u:speed}}', 'vi_bigu', 'dim', showWhen='!mapUp')
    text('info', 1010, 482, 300, '{{time}} {{ampm}}   ·   {{ambientN}}{{u:temp}}', 'vi_info', 'fg', showWhen='!mapUp')

    # --- the gauges' glass bar: boost (intake with Show boost off), oil, coolant, range
    cols = [('boost', 'BOOST', '{{boost}}', '{{u:boostLc}}', 'showBoost', 0), ('intake', 'INTAKE', '{{intake}}', '{{u:temp}}', '!showBoost', 0),
            ('oil', 'OIL', '{{oil}}', '{{u:temp}}', None, 1), ('coolant', 'COOLANT', '{{coolant}}', '{{u:temp}}', None, 2),
            ('range', 'RANGE', '{{range}}', '{{u:distLc}}', None, 3)]
    for key, lab, val, unit, tg, i in cols:
        xx = 1408 + i * 120
        text('g_%s_l' % key, xx, 582, 100, lab, 'vi_lab', 'dim', 'left', toggle=tg, rate=60000)
        text('g_%s_v' % key, xx, 610, 70, val, 'vi_val', 'fg', 'left', toggle=tg, rate=FAST if key == 'boost' else None)
        text('g_%s_u' % key, xx + 70, 613, 34, unit, 'vi_unit', 'dim', 'left', toggle=tg)

    # --- the next turn: Redline's picture (arrow, distance, street or lanes, the turn after) on the card's plate
    widgets.append({'id': 'turn', 'type': 'nav', 'z': 5, 'x': CARD[0] + 14, 'y': CARD[1] + 10, 'w': 200, 'h': 76, 'color': 'fg',
                    'align': 'left', 'toggle': '!navDirections=off'})

    # --- the strip: covered, nothing in it; BMW's gear and programme block left clear
    widgets += [
        {'id': 'strip_cover_l', 'type': 'fill', 'class': 'content', 'z': 0, 'x': 0, 'y': 660, 'w': 1214, 'h': 60,
         'color': 'bg', 'stripRow': 'l'},
        {'id': 'strip_cover_r', 'type': 'fill', 'class': 'content', 'z': 0, 'x': 1525, 'y': 660, 'w': 395, 'h': 60,
         'color': 'bg', 'stripRow': 'r'},
    ]
    # connections: the backdrop and the middle on 0; the right side (bar, card) on 1; the dial on 2
    for w in widgets:
        if 'conn' in w or w['id'].startswith('strip'):
            continue
        if w['x'] >= 1215:
            w['conn'] = 1
        elif w['x'] + w['w'] <= 705:
            w['conn'] = 2
    for w in widgets:
        if w['type'] == 'text' and 'rate' not in w and not w.get('own'):
            toks = [t.split('}}')[0] for t in w['text'].split('{{')[1:]]
            if any(t in ('oil', 'intake', 'coolant', 'mode', 'range', 'progAM', 'ambientN', 'time') for t in toks):
                continue
            w['rate'] = 2000 if all(t.startswith('u:') for t in toks) else 1000
    return {
        'schemaVersion': 2,
        'name': 'Viaggio',
        'theme': 'viaggio',
        '_about': 'Waze\'s map over the whole panel with a small rev counter at the left, a glass gauge bar and the next '
                  'turn\'s card, generated by tools/gen_viaggio.py (edit that and regenerate): vibase draws the map\'s '
                  'vignette, the backdrop without it, the bar and the card\'s plate; vitach the rev counter (its face by '
                  '"viaggioFace"). Nothing in the strip.',
        'widgets': widgets,
    }


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    fdir = root + '/apps/cluster_themes/hud/fonts/'
    names = ('vi_num', 'vi_spd', 'vi_mph', 'vi_mode', 'vi_gear', 'vi_am', 'vi_gearB', 'vi_lab', 'vi_val', 'vi_unit', 'vi_big',
             'vi_bigu', 'vi_info')
    fonts = {}
    for f in names:
        j = json.load(open(fdir + f + '.json'))
        fonts[f] = {'cellHeight': j['cellHeight'], 'glyphs': j['glyphs']}
    path = root + '/apps/cluster_themes/hud/layouts/viaggio.json'
    with open(path, 'w') as f:
        json.dump(build(fonts), f, indent=2)
    print('wrote ' + path)
