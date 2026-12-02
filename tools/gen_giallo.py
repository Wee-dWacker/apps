#!/usr/bin/env python3
"""gen_giallo.py - writes apps/cluster_themes/hud/layouts/giallo.json

The Giallo theme (Nov 29 2026): a hooded rev counter (its face yellow, red, silver or gunmetal: "gialloFace") between two
round pods. Right pod: the gauges (boost, oil, coolant, oil pressure) or the tyres ("gialloRight"), the fuel at its foot;
left pod: now playing, or Waze's map ("Show Waze map inside the theme"). Three effect layers (shaders.js): gibase the
background ("gialloBg": plain, spotlight, carbon), the housing, the pods and their panels, the tach's hood; giface the rev
counter's face; gineedle the needle, over the numbers. Every word and number is a text layer.

    python3 tools/gen_giallo.py .
"""
import json
import math
import sys

W, H = 1920, 660
CX, CY, RF, HO = 960, 362, 265, 32          # the tach: centre, face radius, the hood's circle this far above the centre
RR = RF + 26 + HO                           # the hood's rim (a circle round CX, CY - HO)
START, SWEEP, K = -127, 254, 8              # 0 at -127 deg from 12 o'clock, 254 deg to 8
PDX, PY, PR, PW = 503, 366, 292, 28         # the pods: centres CX -+ PDX, PY; outer radius; rim width
PF = PR - PW
FAST = 45


def clear_x(y, gap, side):
    """The first x clear of the tach's rim (by gap px) at height y, going out on `side` (1 right, -1 left)."""
    x = CX
    while abs(x - CX) < 900:
        if math.hypot(x - CX, y - (CY - HO)) > RR + gap:
            return x
        x += side
    return x


def span(y, gap, right=True):
    """A pod's face in view at height y: from the tach's rim (gap px clear) to its own rim (gap px in)."""
    px = CX + (PDX if right else -PDX)
    half = math.sqrt(max(PF ** 2 - (y - PY) ** 2, 0))
    if right:
        return max(clear_x(y, gap, 1), px - half + gap), px + half - gap
    return px - half + gap, min(clear_x(y, gap, -1), px + half - gap)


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

    # --- the right pod's places: the header in the middle of its gold line, the car, the gauge rows, the fuel
    hl = span(PY - 160, 4)
    HXR = (hl[0] + hl[1]) / 2
    lo, hi = span(PY + 34, 8)
    GX = (lo + hi) / 2 - 14                         # the car a little left of the middle in view: it reads as centred
    rows_y = [PY - 118 + k * 74 for k in range(4)]
    hw = min(165, min(min(HXR - a, b - HXR) for a, b in (span(y + 22, 22) for y in rows_y)))
    RX0, RX1 = HXR - hw + 18, HXR + hw
    FY = PY + 194
    f0, f1 = span(FY - 6, 10)
    fc, fw = (f0 + f1) / 2, (f1 - f0) * 0.4
    f0, f1 = fc - fw, fc + fw
    uw = adv('gi_unit', 'm') + adv('gi_unit', 'i')
    rw = 3 * adv('gi_range', '0')
    BX0, BX1 = f0 + 32, f1 - uw - 5 - rw - 16
    # --- the left pod's: the header, the art tile, the song, the progress
    ll = span(PY - 160, 4, right=False)
    HXL = (ll[0] + ll[1]) / 2
    AS = 150
    TY = PY - 115
    PGY = PY + 131

    # --- the three effect layers
    bars = [
        {'signal': 'boost', 'min': 0, 'max': 2.758, 'red': 0.8, 'alt': 'intake', 'altMin': 0, 'altMax': 100, 'altRed': 0.6, 'altWhen': 'showBoost'},
        {'signal': 'oil', 'min': 50, 'max': 150, 'red': 0.85},
        {'signal': 'coolant', 'min': 40, 'max': 130, 'red': 0.86},
        {'signal': 'oilP', 'min': 0, 'max': 6.205, 'red': 1},
    ]
    left_c = CX - PDX
    # "Left side: Full" (gialloLeft): the whole left of the hood one panel, now playing laid out round MX, the map in it
    MX, FT = 400, 230
    FTY, FPY = 178, 530
    base_full = {'id': 'base_full', 'type': 'gibase', 'class': 'content', 'z': 0, 'x': 0, 'y': 0, 'w': W, 'h': H, 'conn': 0,
                 'toggle': 'gialloLeft=full', 'leftFull': True}
    widgets.append({'id': 'base', 'type': 'gibase', 'class': 'content', 'z': 0, 'x': 0, 'y': 0, 'w': W, 'h': H, 'conn': 0,
                    'toggle': '!gialloLeft=full',
                    'geo': [CX, CY, RF, HO], 'pod': [PDX, PY, PR, PW], 'hdr': [round(HXR, 1), round(HXL, 1)],
                    'rows': [round(RX0, 1), round(RX1, 1), rows_y[0] + 26, 74], 'bars': bars,
                    'fuel': [round(BX0, 1), round(BX1, 1), FY], 'fuelL': [round(f0, 1), round(f1 + 6, 1)],
                    'car': [round(GX, 1), PY + 4, 47, 62], 'prog': [round(HXL - 135, 1), round(HXL + 135, 1), PGY],
                    'tile': [round(HXL - AS / 2, 1), TY, AS],
                    # Waze's map in the left pod ("Show Waze map inside the theme"): its face's square; the car's arrow in the
                    # middle of the part in view (Waze draws its arrow low in its picture)
                    'hole': [left_c - PF, PY - PF, 2 * PF, 2 * PF], 'holeWhen': 'mapUp', 'holeInset': 0, 'holeAim': [0.42, 0.42]})
    for k, v in widgets[-1].items():
        if k not in base_full and k not in ('toggle', 'tile', 'prog', 'hole', 'holeAim'):
            base_full[k] = v
    # the map: the left half (the hood covers its right end), the car's arrow in the middle of the part in view
    base_full.update({'tile': [MX - FT / 2, FTY, FT], 'prog': [MX - 190, MX + 190, FPY], 'hole': [0, 0, CX, H],
                      'holeWhen': 'mapUp', 'holeInset': 0, 'holeAim': [0.36, 0.5]})
    widgets.append(base_full)
    widgets.append({'id': 'face', 'type': 'giface', 'class': 'content', 'z': 1, 'x': CX - RF - 2, 'y': CY - RF - 2,
                    'w': 2 * RF + 4, 'h': 2 * RF + 4, 'conn': 0, 'tach': [CX, CY, RF, START, SWEEP, K]})
    widgets.append({'id': 'needle', 'type': 'gineedle', 'class': 'content', 'z': 6, 'x': CX - 230, 'y': CY - 230, 'w': 460,
                    'h': 460, 'conn': 1, 'tach': [CX, CY, RF, START, SWEEP, K]})

    # --- the numbers on the band, per face: ink or white, the redline's (7, 8) red or ink
    FACES = {'yellow': ('ink', 'numRed'), 'red': ('numWhite', 'ink'), 'silver': ('ink', 'numRedB'), 'dark': ('numWhite', 'numRedB')}
    nr = RF * 0.69
    for k in range(K + 1):
        a = math.radians(START + SWEEP * k / K)
        x, y = CX + nr * math.sin(a), CY - nr * math.cos(a)
        for face, (lo_c, hi_c) in FACES.items():
            # white once the needle has passed it (the band behind the needle is dark)
            text('n%d_%s' % (k, face), x, y, 56, str(k), 'gi_num', hi_c if k >= 7 else lo_c, 'center',
                 toggle='gialloFace=' + face, rate=FAST, litBand=[k * 1000, 99999], litColor='numWhite')
    # --- the middle: RPM x1000, the drive mode, the speed (two-tone gold), its unit, the gear (A / M by it), the clock line
    text('rpm_u', CX, CY - 67, 140, 'RPM x1000', 'gi_rpm', 'dim', rate=60000)
    text('mode', CX, CY - 45, 260, '{{mode}}', 'gi_mode', 'accent')
    text('speed', CX, CY + 8, 260, '{{speed}}', 'gi_speed', 'gold', color2='goldDeep', rate=FAST, own=True)
    text('speed_u', CX, CY + 53, 50, '{{u:speedLc}}', 'gi_unit', 'dim')
    text('gear', CX, CY + 0.49 * RF, 70, '{{gearnum}}', 'gi_gear', 'fg', rate=FAST)
    text('am', CX + 30, CY + 0.49 * RF - 17, 24, '{{progAM}}', 'gi_am', 'accent', 'left')
    text('clock', CX + 14, CY + 0.80 * RF, 130, '{{time}} {{ampm}}', 'gi_info', 'fg', 'right')
    # the outside temperature right-aligned, its unit right after it (a third digit or a minus grows to the left)
    TX = CX + 30 + 2 * adv('gi_info', '0')
    text('ambient', TX, CY + 0.80 * RF, 60, '{{ambientN}}', 'gi_info', 'fg', 'right')
    text('ambient_u', TX + 3, CY + 0.80 * RF + 1, 30, '{{u:temp}}', 'gi_unit', 'dim', 'left')

    # --- the right pod: its header, then the gauges or the tyres; the fuel
    text('r_head_g', HXR, PY - 178, 260, 'GAUGES', 'gi_hdr', 'head', toggle='!gialloRight=tires', rate=60000)
    text('r_head_t', HXR, PY - 178, 260, 'TIRES', 'gi_hdr', 'head', toggle='gialloRight=tires', rate=60000)
    rows = [('boost', 'BOOST', '{{boost}}', '{{u:boostLc}}', 'showBoost'), ('intake', 'INTAKE', '{{intake}}', '{{u:temp}}', '!showBoost'),
            ('oil', 'OIL TEMP', '{{oil}}', '{{u:temp}}', None), ('coolant', 'COOLANT', '{{coolant}}', '{{u:temp}}', None),
            ('oilP', 'OIL PRESS', '{{oilP}}', '{{u:boostLc}}', None)]
    k = 0
    for key, lab, val, unit, tg in rows:
        ry = rows_y[min(k, 3)]
        t = '!gialloRight=tires' + ('&' + tg if tg else '')
        text('g_%s_l' % key, RX0, ry, 180, lab, 'gi_lab', 'dim', 'left', toggle=t, rate=60000)
        text('g_%s_v' % key, RX1 - 24, ry - 2, 110, val, 'gi_val', 'fg', 'right', toggle=t, rate=FAST if key == 'boost' else None)
        text('g_%s_u' % key, RX1, ry + 2, 24, unit, 'gi_unit', 'dim', 'right', toggle=t)
        if key != 'boost':
            k += 1
    text('peak', RX1, PY - 142, 120, '{{pullPeakLabel}} {{pullPeak}}', 'gi_peak', 'accent', 'right', toggle='!gialloRight=tires&showBoost')
    widgets.append({'id': 'car', 'type': 'icon', 'icon': 'carTop', 'z': 5, 'x': int(round(GX - 54)), 'y': PY + 4 - 108, 'w': 108,
                    'h': 216, 'toggle': 'gialloRight=tires'})
    for pos, sx, sy in (('FL', -1, -1), ('FR', 1, -1), ('RL', -1, 1), ('RR', 1, 1)):
        ax, ay, al = GX + sx * 80, PY + 4 + sy * 62, 'right' if sx < 0 else 'left'
        text('tp_' + pos, ax, ay - 8, 80, '{{tyreP:%s}}' % pos, 'gi_tp', 'fg', al, toggle='gialloRight=tires')
        text('tt_' + pos, ax, ay + 22, 70, '{{tyreT:%s}}{{u:temp}}' % pos, 'gi_tt', 'faint', al, toggle='gialloRight=tires')
    widgets.append({'id': 'fuel_i', 'type': 'icon', 'icon': 'fuel', 'z': 5, 'x': int(round(f0)), 'y': FY - 11, 'w': 22, 'h': 22, 'color': 'dim'})
    text('range_u', f1, FY + 1, 24, '{{u:distLc}}', 'gi_unit', 'dim', 'right')
    text('range', f1 - uw - 5, FY, 80, '{{range}}', 'gi_range', 'fg', 'right')

    # --- the left pod: now playing (while the map is off)
    NM = '!gialloLeft=full&!mapUp'
    text('l_head', HXL, PY - 178, 260, 'NOW PLAYING', 'gi_hdr', 'head', toggle=NM, rate=60000)
    widgets.append({'id': 'note', 'type': 'icon', 'icon': 'note', 'z': 5, 'x': int(round(HXL - 32)), 'y': TY + 43, 'w': 64, 'h': 64,
                    'color': 'accent', 'toggle': NM})
    text('song', HXL, PY + 65, 300, '{{mediaTitle}}', 'gi_title', 'fg', toggle=NM, ellipsis=True)
    text('artist', HXL, PY + 95, 300, '{{mediaArtist}}', 'gi_artist', 'dim', toggle=NM, ellipsis=True)
    text('idle', HXL, PY + 75, 300, 'NOTHING PLAYING', 'gi_lab', 'dim', toggle=NM, showWhen='!media', rate=1000)
    text('t_el', HXL - 135, PGY + 20, 60, '{{mediaElapsed}}', 'gi_time', 'faint', 'left', toggle=NM)
    text('t_left', HXL + 135, PGY + 20, 70, '{{mediaLeft}}', 'gi_time', 'faint', 'right', toggle=NM)

    # --- the HV battery ("HV battery gauge", plug-in hybrids): a vertical bar in its own housing left of the left pod, the
    # charge over it, the electric range under it (learned from this car's electric driving: hud.js _evLearn)
    HX0, HX1, HY0, HY1 = 74, 96, 330, 568
    HC = (HX0 + HX1) / 2
    widgets.append({'id': 'hv', 'type': 'gihv', 'class': 'content', 'z': 4, 'x': int(HC - 50), 'y': HY0 - 64, 'w': 100,
                    'h': HY1 - HY0 + 64 + 76, 'bar': [HX0, HY0, HX1, HY1], 'toggle': 'vetroHv', 'conn': 2})
    pw = adv('gi_unit', '%')
    text('hv_l', HC, HY0 - 46, 60, 'HV', 'gi_lab', 'dim', toggle='vetroHv', rate=60000)
    text('hv_v', HC + 13 - pw / 2, HY0 - 22, 54, '{{hvSoc}}', 'gi_info', 'fg', 'right', toggle='vetroHv')
    text('hv_u', HC + 15 - pw / 2, HY0 - 21, 16, '%', 'gi_unit', 'dim', 'left', toggle='vetroHv', rate=60000)
    text('ev_l', HC, HY1 + 22, 60, 'EV', 'gi_lab', 'dim', toggle='vetroHv', rate=60000)
    uw2 = adv('gi_unit', 'm') + adv('gi_unit', 'i')
    text('ev_v', HC + 13 - uw2 / 2, HY1 + 47, 54, '{{evRange}}', 'gi_info', 'fg', 'right', toggle='vetroHv')
    text('ev_u', HC + 16 - uw2 / 2, HY1 + 48, 26, '{{u:distLc}}', 'gi_unit', 'dim', 'left', toggle='vetroHv')

    # --- the left side, Full: now playing over the whole left (while the map is off)
    FM = 'gialloLeft=full&!mapUp'
    text('lf_head', MX, FTY - 58, 300, 'NOW PLAYING', 'gi_hdr', 'head', toggle=FM, rate=60000)
    widgets.append({'id': 'lf_note', 'type': 'icon', 'icon': 'note', 'z': 5, 'x': MX - 48, 'y': FTY + FT // 2 - 48, 'w': 96, 'h': 96,
                    'color': 'accent', 'toggle': FM})
    text('lf_song', MX, FTY + FT + 40, 400, '{{mediaTitle}}', 'gi_title', 'fg', toggle=FM, ellipsis=True)
    text('lf_artist', MX, FTY + FT + 74, 400, '{{mediaArtist}}', 'gi_artist', 'dim', toggle=FM, ellipsis=True)
    text('lf_idle', MX, FTY + FT + 52, 400, 'NOTHING PLAYING', 'gi_lab', 'dim', toggle=FM, showWhen='!media', rate=1000)
    text('lf_el', MX - 190, FPY + 22, 60, '{{mediaElapsed}}', 'gi_time', 'faint', 'left', toggle=FM)
    text('lf_left', MX + 190, FPY + 22, 70, '{{mediaLeft}}', 'gi_time', 'faint', 'right', toggle=FM)

    # --- the strip: covered, nothing in it; BMW's gear and programme block left clear
    widgets += [
        {'id': 'strip_cover_l', 'type': 'fill', 'class': 'content', 'z': 0, 'x': 0, 'y': 660, 'w': 1214, 'h': 60,
         'color': 'bg', 'stripRow': 'l'},
        {'id': 'strip_cover_r', 'type': 'fill', 'class': 'content', 'z': 0, 'x': 1525, 'y': 660, 'w': 395, 'h': 60,
         'color': 'bg', 'stripRow': 'r'},
    ]
    # connections: the backdrop, the face and the middle on 0; the right pod (and the needle) on 1; the left pod on 2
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
                         'mediaLeft', 'pullPeak', 'pullPeakLabel', 'progAM', 'hvSoc', 'evRange') or t.startswith('tyre') for t in toks):
                continue
            w['rate'] = 2000 if all(t.startswith('u:') for t in toks) else 1000
    return {
        'schemaVersion': 2,
        'name': 'Giallo',
        'theme': 'giallo',
        '_about': 'A hooded rev counter between two round pods, generated by tools/gen_giallo.py (edit that and regenerate): '
                  'gibase draws the background, the housing, the pods and their panels and the tach\'s hood; giface the face '
                  '(its colour by "gialloFace"); gineedle the needle. Right pod: gauges or tyres ("gialloRight") and the fuel; '
                  'left pod: now playing, or Waze\'s map. Nothing in the strip.',
        'widgets': widgets,
    }


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    fdir = root + '/apps/cluster_themes/hud/fonts/'
    names = ('gi_num', 'gi_speed', 'gi_gear', 'gi_am', 'gi_rpm', 'gi_mode', 'gi_info', 'gi_hdr', 'gi_tp', 'gi_tt', 'gi_lab',
             'gi_val', 'gi_unit', 'gi_peak', 'gi_range', 'gi_title', 'gi_artist', 'gi_time')
    fonts = {}
    for f in names:
        j = json.load(open(fdir + f + '.json'))
        fonts[f] = {'cellHeight': j['cellHeight'], 'glyphs': j['glyphs']}
    path = root + '/apps/cluster_themes/hud/layouts/giallo.json'
    with open(path, 'w') as f:
        json.dump(build(fonts), f, indent=2)
    print('wrote ' + path)
