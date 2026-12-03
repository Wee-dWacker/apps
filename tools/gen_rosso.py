#!/usr/bin/env python3
"""gen_rosso.py - writes apps/cluster_themes/hud/layouts/rosso.json

The Rosso theme (Dec 2 2026): a round rev counter with the gear in its middle (sliding out and in on a change), fuel and
coolant arcs inside it, the outside and oil temperatures at its foot, 0..8 round it in the dark and a glow from under
its edge to the revs; between two lens-shaped panels on red carbon ("rossoBg": red, grey or plain): the speed, the drive
mode and now playing on the left, four gauge bars (with held peaks), the range and the clock on the right. Three effect
layers (shaders.js): robase the background and the panels, ropod the rev counter and its glow, rogear the gear. Every
other word and number is a text layer.

    python3 tools/gen_rosso.py .
"""
import json
import math
import sys

W, H = 1920, 660
CX, CY, R = 960, 338, 240           # the tach: centre, the pod's radius
CUT, DARK = 312, 306                # the panels' cut round it, the dark disc under its glow
NUM_R = 276                         # the numbers' radius (centred in the dark between the pod and the panels)
FAST = 45


def build(fonts):
    cell = lambda f: fonts[f]['cellHeight']
    adv = lambda f, ch: fonts[f]['glyphs'][ch]['advance']
    widgets = []

    def text(id_, x, ymid, w, t, font, color='fg', align='center', **kw):
        x0 = x if align == 'left' else x - w if align == 'right' else x - w / 2.0
        d = {'id': id_, 'type': 'text', 'z': 5, 'x': int(round(x0)), 'y': int(round(ymid - cell(font) / 2.0)), 'w': int(w),
             'h': cell(font), 'text': t, 'font': font, 'color': color, 'align': align}
        d.update({k: v for k, v in kw.items() if v is not None})
        widgets.append(d)

    def icon(id_, name, cx, cy, size, color='icon', **kw):
        d = {'id': id_, 'type': 'icon', 'icon': name, 'z': 5, 'x': int(round(cx - size / 2)), 'y': int(round(cy - size / 2)),
             'w': int(size), 'h': int(size), 'color': color}
        d.update(kw)
        widgets.append(d)

    # --- the three effect layers
    bars = [
        {'signal': 'boost', 'min': 0, 'max': 2.758, 'alt': 'coolant', 'altMin': 40, 'altMax': 130, 'altWhen': 'showBoost'},
        {'signal': 'oil', 'min': 50, 'max': 150},
        {'signal': 'oilP', 'min': 0, 'max': 6.205},
        {'signal': 'intake', 'min': 0, 'max': 100},
    ]
    RX0, RX1, RY0, RSTEP = 1396, 1726, 224, 92          # the right panel's rows: labels at RY0 + k RSTEP, bars 32 below
    LX0, LX1 = 160, 560                                  # the left panel's block
    LDY = 12                                             # its drop: centred up and down in the panel
    widgets.append({'id': 'base', 'type': 'robase', 'class': 'content', 'z': 0, 'x': 0, 'y': 0, 'w': W, 'h': H, 'conn': 0,
                    'geo': [CX, CY, CUT, DARK], 'rows': [RX0, RX1, RY0 + 32, RSTEP], 'bars': bars,
                    'prog': [LX0, LX1, 510 + LDY], 'left': [342 + LDY, LX0, 370 + LDY, 100]})
    widgets.append({'id': 'pod', 'type': 'ropod', 'class': 'content', 'z': 1, 'x': CX - DARK, 'y': CY - DARK, 'w': 2 * DARK,
                    'h': 2 * DARK, 'conn': 0, 'tach': [CX, CY, R]})
    RI = int(0.51 * R)
    widgets.append({'id': 'gear', 'type': 'rogear', 'class': 'content', 'z': 6, 'x': CX - RI, 'y': CY - RI, 'w': 2 * RI,
                    'h': 2 * RI, 'conn': 0, 'font': 'ro_gear', 'disc': RI, 'travel': 132, 'color': 'fg'})

    # --- the tach: 0..8 round it (7 and 8 red), the A / M badge, the arcs' icons, the temperatures at its foot
    for k in range(9):
        a = math.radians(-135 + 270 * k / 8)
        text('n%d' % k, CX + NUM_R * math.sin(a), CY - NUM_R * math.cos(a), 34, str(k), 'ro_num', 'accent' if k >= 7 else 'fg',
             rate=60000)
    text('am', CX + 64, CY - 56, 24, '{{progAM}}', 'ro_badge', 'fg')
    icon('fuel_i', 'fuel', CX - 0.42 * R, CY + 0.47 * R, 37)
    icon('cool_i', 'coolant', CX + 0.42 * R, CY + 0.47 * R, 38)
    by = CY + 0.70 * R
    text('amb', CX - 54, by, 80, '{{ambientN}}°', 'ro_temp', 'fg', 'right')
    icon('amb_i', 'therm', CX - 34, by, 30)
    text('oilt', CX + 64, by, 80, '{{oil}}°', 'ro_temp', 'fg', 'right', smart=False)
    icon('oil_i', 'oilcan', CX + 88, by, 35)

    # --- the left panel: the speed, its unit, the drive mode (red in Sport); now playing under a fine line
    text('speed', 430, 270 + LDY, 300, '{{speed}}', 'ro_speed', 'fg', 'right', rate=FAST, own=True)
    text('speed_u', 446, 232 + LDY, 120, '{{u:speed}}', 'ro_mph', 'fg', 'left')
    text('mode', 446, 270 + LDY, 230, '{{mode}}', 'ro_mode', 'dim', 'left', sportColor='accent')
    icon('note', 'note', 210, 420 + LDY, 56, 'accent')
    text('song', 280, 402 + LDY, 300, '{{mediaTitle}}', 'ro_title', 'fg', 'left', ellipsis=True)
    text('artist', 280, 436 + LDY, 300, '{{mediaArtist}}', 'ro_artist', 'dim', 'left', ellipsis=True)
    text('idle', 280, 418 + LDY, 300, 'NOTHING PLAYING', 'ro_lab', 'dim', 'left', showWhen='!media', rate=1000)
    text('t_el', LX0, 546 + LDY, 60, '{{mediaElapsed}}', 'ro_time', 'dim', 'left')
    text('t_left', LX1, 546 + LDY, 70, '{{mediaLeft}}', 'ro_time', 'dim', 'right')

    # --- the right panel: four rows (boost, or coolant with Show boost off; oil temp; oil pressure; intake), range, clock
    rows = [('boost', 'BOOST', '{{boost}}', '{{u:boostLc}}', 'showBoost', 0), ('coolant', 'COOLANT', '{{coolant}}', '{{u:temp}}', '!showBoost', 0),
            ('oil', 'OIL TEMP', '{{oil}}', '{{u:temp}}', None, 1), ('oilP', 'OIL PRESS', '{{oilP}}', '{{u:boostLc}}', None, 2),
            ('intake', 'INTAKE', '{{intake}}', '{{u:temp}}', None, 3)]
    for key, lab, val, unit, tg, k in rows:
        y = RY0 + k * RSTEP
        text('g_%s_l' % key, RX0, y, 200, lab, 'ro_lab', 'dim', 'left', toggle=tg, rate=60000)
        text('g_%s_v' % key, RX1 - 38, y - 4, 130, val, 'ro_val', 'fg', 'right', toggle=tg, rate=FAST if key == 'boost' else None)
        text('g_%s_u' % key, RX1 - 32, y, 40, unit, 'ro_unit', 'dim', 'left', toggle=tg)
    text('range_l', RX0, 586, 80, 'RANGE', 'ro_lab', 'dim', 'left', rate=60000)
    text('range', RX0 + 160, 584, 90, '{{range}}', 'ro_big', 'fg', 'right')
    text('range_u', RX0 + 166, 586, 30, '{{u:distLc}}', 'ro_unit', 'dim', 'left')
    text('clock', RX1, 584, 140, '{{time}} {{ampm}}', 'ro_big', 'fg', 'right')

    # --- the strip: covered, nothing in it; BMW's gear and programme block left clear
    widgets += [
        {'id': 'strip_cover_l', 'type': 'fill', 'class': 'content', 'z': 0, 'x': 0, 'y': 660, 'w': 1214, 'h': 60,
         'color': 'bg', 'stripRow': 'l'},
        {'id': 'strip_cover_r', 'type': 'fill', 'class': 'content', 'z': 0, 'x': 1525, 'y': 660, 'w': 395, 'h': 60,
         'color': 'bg', 'stripRow': 'r'},
    ]
    # connections: the backdrop, the tach and the middle on 0; the right panel on 1; the left panel on 2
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
            if any(t in ('oil', 'intake', 'oilP', 'coolant', 'mode', 'range', 'mediaTitle', 'mediaArtist', 'mediaElapsed',
                         'mediaLeft', 'progAM', 'ambientN') for t in toks):
                continue
            w['rate'] = 2000 if all(t.startswith('u:') for t in toks) else 1000
    for w in widgets:
        w.pop('smart', None)
    return {
        'schemaVersion': 2,
        'name': 'Rosso',
        'theme': 'rosso',
        '_about': 'A round rev counter with the gear in its middle between two lens panels on red carbon, generated by '
                  'tools/gen_rosso.py (edit that and regenerate): robase draws the background and the panels, ropod the '
                  'rev counter and its glow, rogear the gear. Left: speed, drive mode, now playing; right: gauges, range, '
                  'clock. Nothing in the strip.',
        'widgets': widgets,
    }


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    fdir = root + '/apps/cluster_themes/hud/fonts/'
    names = ('ro_num', 'ro_gear', 'ro_badge', 'ro_temp', 'ro_speed', 'ro_mph', 'ro_mode', 'ro_lab', 'ro_val', 'ro_unit',
             'ro_title', 'ro_artist', 'ro_time', 'ro_big')
    fonts = {}
    for f in names:
        j = json.load(open(fdir + f + '.json'))
        fonts[f] = {'cellHeight': j['cellHeight'], 'glyphs': j['glyphs']}
    path = root + '/apps/cluster_themes/hud/layouts/rosso.json'
    with open(path, 'w') as f:
        json.dump(build(fonts), f, indent=2)
    print('wrote ' + path)
