# -*- coding: utf-8 -*-
"""Completes the season log from points.json at build time.

season.json is written by hand after an analysis, so it stops whenever the
syncs stop. Any finished gameweek without a completed entry is filled in here
from the FPL numbers. season.json itself is never changed.
"""
CHIPS = {'wildcard': 'Wildcard', 'freehit': 'Free Hit',
         'bboost': 'Bench Boost', '3xc': 'Triple Captain'}


def fill(season, points):
    season = dict(season)
    log = {e['gw']: e for e in season.get('log', [])}
    for g in (points or {}).get('team', {}).get('byGw', []):
        old = log.get(g['gw'])
        if g['prov'] or (old and old.get('state') == 'complete'):
            continue
        diff = g['points'] - (g['avg'] or 0)
        new = dict(old or {})
        paid_for = g['hit'] // 4            # the last N transfers cost 4 points each
        moves = g.get('moves', [])
        new.update({
            'gw': g['gw'], 'state': 'complete', 'points': g['points'],
            'deadline': g.get('deadline'), 'rank': g['rank'], 'benchPoints': g['bench'],
            'squadValue': round(g['value'] - g['bank'], 1), 'bank': g['bank'],
            'captain': g['captain'], 'vice': g.get('vice'),
            'chip': CHIPS.get(g['chip'], g['chip']),
            'transfers': [{'out': m['out'], 'in': m['in'], 'state': 'applied',
                           'cost': 4 if i >= len(moves) - paid_for else 0}
                          for i, m in enumerate(moves)],
            'headline': f"{g['points']} points, {diff:+d} on the {g['avg']}-point average. "
                        f"Overall rank {g['rank']:,}.",
        })
        if old:
            new['notes'] = ['Advice before the deadline: ' + old.get('headline', '')] + old.get('notes', [])
        else:
            new['notes'] = ['Filled in from the FPL API. No written review for this gameweek.']
        log[g['gw']] = new
    season['log'] = [log[k] for k in sorted(log)]
    return season
