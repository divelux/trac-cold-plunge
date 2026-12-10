# -*- coding: utf-8 -*-
"""Turns macro arguments into calc.py calls and the results into sentences.
Kept free of Trac imports so it can be tested on its own."""
import math

from tracplunge.calc import ice_needed, tub_volume

SAFETY = ("General education only, not medical advice. Start with short sessions, keep your head above "
          "the water and have someone nearby the first times. Talk to your doctor first if you have a heart "
          "condition or high blood pressure, are pregnant, or have Raynaud's.")


class PlungeError(ValueError):
    pass


def js_round(x):
    f = math.floor(x)
    return f + 1 if x - f >= 0.5 else f


def fmt(v):
    """Whole numbers from 10 up, one decimal below, thousands with commas."""
    if abs(v) >= 10:
        s = '{:,}'.format(int(js_round(v)))
    else:
        s = '{:.1f}'.format(js_round(v * 10) / 10.0)
        if s.endswith('.0'):
            s = s[:-2]
    return s


def _num(kw, key):
    v = kw.get(key)
    if v is None or str(v).strip() == '':
        return None
    try:
        return float(str(v).strip())
    except ValueError:
        raise PlungeError('%s must be a number, not "%s"' % (key, v))


def _units(kw):
    u = str(kw.get('unit') or kw.get('units') or 'us').lower()
    u = {'imperial': 'us', 'f': 'us', 'm': 'metric', 'si': 'metric', 'c': 'metric'}.get(u, u)
    if u not in ('us', 'metric'):
        raise PlungeError('unit must be us or metric')
    return u


def _call(fn, *a, **k):
    try:
        return fn(*a, **k)
    except ValueError as e:
        m = str(e)
        raise PlungeError(m[:1].upper() + m[1:])


def ice(args, kw):
    """[[PlungeIce(100,60,50)]] or [[PlungeIce(gallons=100,from=60,to=50,bag=10)]]."""
    kw = dict(kw)
    u = _units(kw)
    us = u == 'us'
    for key, v in zip((('gallons' if us else 'liters'), 'from', 'to'), args):
        kw.setdefault(key, v)
    vol = _num(kw, 'gallons' if us else 'liters')
    if vol is None:
        vol = _num(kw, 'volume')
    t1, t2 = _num(kw, 'from'), _num(kw, 'to')
    if vol is None or t1 is None or t2 is None:
        raise PlungeError('PlungeIce needs gallons, from and to (°F)' if us else 'PlungeIce needs liters, from and to (°C)')
    loss, bag = _num(kw, 'loss'), _num(kw, 'bag')
    opts = {'units': u}
    if loss is not None:
        opts['loss'] = loss / 100.0
    if bag is not None:
        opts['bag'] = bag
    r = _call(ice_needed, vol, t1, t2, **opts)
    deg, vu = ('°F', 'gal') if us else ('°C', 'L')
    answer = 'about %s %s of ice' % (fmt(r['ice']), r['ice_unit'])
    if r['bags'] is not None:
        answer += ' (%d bag%s of %s %s)' % (r['bags'], '' if r['bags'] == 1 else 's', fmt(bag), r['ice_unit'])
    heat = '%s BTU' % fmt(r['heat_btu']) if us else '%s kJ' % fmt(r['heat_kj'])
    details = ('%s %s of water from %s %s to %s %s, plus %s %% for heat from the air, the tub walls and the bather: '
               '%s to remove. The melted ice adds about %s %s of water, so leave room below the rim.'
               % (fmt(vol), vu, fmt(t1), deg, fmt(t2), deg, fmt(loss) if loss is not None else '20', heat,
                  fmt(r['water_rise']), r['water_rise_unit']))
    notes = []
    if r['below_ice_limit']:
        notes.append('Ice alone cannot take water much below 33 °F (0.5 °C); for colder water you need a chiller.')
    return {'answer': answer, 'details': details, 'notes': notes,
            'source': 'Heat balance estimate; real tubs gain heat at different rates. ' + SAFETY}


def tub(args, kw):
    """[[PlungeTub(rect,length=60,width=28,height=26,depth=22,body=170)]]."""
    kw = dict(kw)
    u = _units(kw)
    us = u == 'us'
    shape = str(kw.get('shape') or (args[0] if args else 'rect')).strip().lower()
    shape = {'rectangle': 'rect', 'square': 'rect', 'barrel': 'round', 'circle': 'round'}.get(shape, shape)
    opts = {'units': u}
    for k in ('diameter', 'length', 'width'):
        v = _num(kw, k)
        if v is not None:
            opts[k] = v
    h, d, body = _num(kw, 'height'), _num(kw, 'depth'), _num(kw, 'body')
    if body is not None:
        opts['body_weight'] = body
    if h is None or d is None:
        raise PlungeError('PlungeTub needs height and depth (water depth)')
    r = _call(tub_volume, shape, h, d, **opts)
    vu, lu, wu = r['volume_unit'], r['length_unit'], r['weight_unit']
    parts = ['%s %s to the brim.' % (fmt(r['brim']), vu)]
    if body:
        parts.append('A bather of %s %s displaces about %s %s, so pour %s %s: it stands %s %s deep before you get in.'
                     % (fmt(body), wu, fmt(r['displaced']), vu, fmt(r['fill']), vu, fmt(r['fill_depth']), lu))
    parts.append('Water weight %s %s; with the bather about %s %s on the floor under the tub.'
                 % (fmt(r['water_weight']), wu, fmt(r['floor_load']), 'lb/ft²' if us else 'kg/m²'))
    notes = ['The water depth is above the tub height: it will overflow.'] if r['overflow'] else []
    return {'answer': '%s %s' % (fmt(r['fill']), vu), 'details': ' '.join(parts), 'notes': notes,
            'source': 'Check the floor rating before you fill a tub indoors or on a deck.'}
