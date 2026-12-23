#!/usr/bin/env python3
"""Build data/daily.csv, monthly.csv and yearly.csv from SMARD's chart-data files.

Source: Bundesnetzagentur | SMARD.de (CC BY 4.0), day-ahead auction prices by bidding zone.
Default run re-reads the current and the previous year and keeps older rows as they are;
`--full` reads everything since January 2015. Standard library plus curl only.
"""
import csv, datetime as dt, json, subprocess, sys, time
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
BASE = 'https://www.smard.de/app/chart_data'
UA = 'DataHub (datahub.io)'
TZ = ZoneInfo('Europe/Berlin')
# SMARD series id -> (country, bidding zone); labels from SMARD's market_data_configuration.json
ZONES = {
    4170: ('Austria', 'AT'), 4996: ('Belgium', 'BE'), 261: ('Czechia', 'CZ'),
    252: ('Denmark (west)', 'DK1'), 253: ('Denmark (east)', 'DK2'), 254: ('France', 'FR'),
    4169: ('Germany and Luxembourg', 'DE-LU'),
    251: ('Germany, Austria and Luxembourg', 'DE-AT-LU'), 262: ('Hungary', 'HU'),
    255: ('Italy (north)', 'IT-North'), 256: ('Netherlands', 'NL'),
    4997: ('Norway (south)', 'NO2'), 257: ('Poland', 'PL'), 260: ('Slovenia', 'SI'),
    258: ('Sweden (south)', 'SE4'), 259: ('Switzerland', 'CH'),
}
LABELS = {4170: 'Österreich', 4996: 'Belgien', 261: 'Tschechien', 252: 'Dänemark 1', 253: 'Dänemark 2',
          254: 'Frankreich', 4169: 'Deutchland/Luxembourg', 251: 'Deutschland/Österreich/Luxemburg',
          262: 'Ungarn', 255: 'Italien (Nord)', 256: 'Niederlande', 4997: 'Norwegen 2', 257: 'Polen',
          260: 'Slowenien', 258: 'Schweden 4', 259: 'Schweiz'}


def get(path):
    for attempt in range(6):
        r = subprocess.run(['curl', '-sSf', '-m', '60', '-A', UA, BASE + path], capture_output=True)
        if r.returncode == 0 and r.stdout[:1] == b'{':
            time.sleep(0.3)
            return json.loads(r.stdout)
        time.sleep(5 * (attempt + 1))
    sys.exit(f'could not read {path}: {r.stderr.decode()[-200:]}')


def check_labels():
    """Stop if SMARD has renumbered its series."""
    cfg = get('/../chart_configuration/market_data_configuration.json')
    seen = {}

    def walk(o):
        if isinstance(o, dict):
            if o.get('data_id') in ZONES:
                seen[o['data_id']] = o['name'].replace('MM-Bausteine.', '')
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(cfg)
    assert seen == LABELS, {k: (seen.get(k), LABELS[k]) for k in LABELS if seen.get(k) != LABELS[k]}


# Before this date SMARD has Polish prices for scattered days only, so those rows are left out.
POLAND_FROM = {'day': '2019-11-20', 'month': '2019-12-01'}


def fetch(resolution, full):
    rows = {}
    for sid, (country, zone) in ZONES.items():
        chunks = get(f'/{sid}/DE/index_{resolution}.json')['timestamps']
        if not full:                                         # one file per calendar year
            chunks = chunks[-2:] if dt.datetime.now(TZ).month == 1 else chunks[-1:]
        for ts in chunks:
            for ms, price in get(f'/{sid}/DE/{sid}_DE_{resolution}_{ts}.json')['series']:
                if price is None:
                    continue
                day = dt.datetime.fromtimestamp(ms / 1000, TZ).date()
                if resolution != 'day':
                    assert day.day == 1, day
                if day.year < 2015 or (zone == 'PL' and day.isoformat() < POLAND_FROM[resolution]):
                    continue
                rows[(day.isoformat(), country, zone)] = f'{price:.2f}'
    return rows


def write(name, col, rows, extra=()):
    with open(DATA / f'{name}.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow([col, 'country', 'bidding_zone', 'price_eur_per_mwh', *extra])
        w.writerows(rows)
    print(name, len(rows), rows[0][0], rows[-1][0])


def main():
    full = '--full' in sys.argv or not (DATA / 'daily.csv').exists()
    check_labels()
    DATA.mkdir(exist_ok=True)
    today = dt.datetime.now(TZ).date()
    done = {}
    for resolution, name, col in (('day', 'daily', 'date'), ('month', 'monthly', 'month')):
        new = fetch(resolution, full)
        path = DATA / f'{name}.csv'
        if not full and path.exists():
            with open(path) as f:
                old = {(r[col], r['country'], r['bidding_zone']): r['price_eur_per_mwh'] for r in csv.DictReader(f)}
            new = {**old, **new}
        last = today.isoformat() if resolution == 'day' else (today.replace(day=1) - dt.timedelta(days=1)).isoformat()
        new = {k: v for k, v in new.items() if k[0] <= last}    # finished months only
        assert all(-500 <= float(v) <= 4000 for v in new.values())
        write(name, col, [(*k, v) for k, v in sorted(new.items())])
        done[resolution] = new
    years = {}
    for (day, country, zone), v in done['day'].items():
        years.setdefault((day[:4], country, zone), []).append(float(v))
    write('yearly', 'year', [(*k, f'{sum(v) / len(v):.2f}', len(v)) for k, v in sorted(years.items())], ['days'])


main()
