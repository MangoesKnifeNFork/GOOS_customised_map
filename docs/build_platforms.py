"""Build platforms.json for the 'Pacific Ocean Observing Platforms' artifact from the
notebook's cached OceanOPS pages (data/raw/platform_<STATUS>_*.json).

Keeps every status (no recency cutoff) and the same region as the notebook.
Run from the GOOS folder:  python docs/build_platforms.py
Each row: [ref, lat, lon, country, type, status, networks, programme, agencies,
           last_report (YYYY-MM-DD or null), position_source, in_asean_box,
           deployment_date (YYYY-MM-DD or null; for planned platforms the planned date),
           ending_date (YYYY-MM-DD or null; set on closed platforms), ending_cause (text or null)]
The last two need pages downloaded with endingDate and endingCause.name in the notebook's INCLUDE.
"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / 'data' / 'raw'
OUT = Path(__file__).resolve().parent / 'platforms.json'

LAT_MIN, LAT_MAX = -60, 60
LON_WEST_EDGE, LON_EAST_EDGE = 90, -70
BOX = dict(lat_min=-12, lat_max=25, lon_min=92, lon_max=142)


def flatten(p):
    obs = p.get('latestObs') or {}
    depl = p.get('ptfDepl') or {}
    prog = p.get('program') or {}
    has_obs = obs.get('lat') is not None and obs.get('lon') is not None
    lat = obs['lat'] if has_obs else depl.get('lat')
    lon = obs['lon'] if has_obs else depl.get('lon')
    pos = 'latest obs' if has_obs else ('deployment' if lat is not None else None)
    nets = sorted({n['network']['nameShort'] for n in p.get('networkPtfs') or []
                   if n.get('network') and n['network'].get('nameShort')})
    ags = sorted({a['agency']['name'] for a in p.get('agencyPtfs') or []
                  if a.get('agency') and a['agency'].get('name')})
    return dict(
        ref=p.get('ref'),
        status=(p.get('ptfStatus') or {}).get('name'),
        type=((p.get('ptfModel') or {}).get('ptfType') or {}).get('name') or 'Unknown',
        networks=', '.join(nets),
        programme=prog.get('name'),
        country=(prog.get('country') or {}).get('name') or 'Unknown',
        agencies='; '.join(ags),
        lat=lat, lon=lon, pos=pos,
        last=(obs.get('obsDate') or '')[:10] or None,
        depl=(depl.get('deplDate') or '')[:10] or None,
        ended=(p.get('endingDate') or '')[:10] or None,
        cause=(p.get('endingCause') or {}).get('name'),
    )


rows, seen, no_pos, statuses = [], set(), Counter(), Counter()
files = sorted(RAW.glob('platform_*_[0-9]*.json'))
for f in files:
    for p in json.loads(f.read_text(encoding='utf-8'))['data']:
        r = flatten(p)
        if r['ref'] in seen:
            continue
        seen.add(r['ref'])
        if r['lat'] is None or r['lon'] is None:
            no_pos[r['status']] += 1
            continue
        if not (LAT_MIN <= r['lat'] <= LAT_MAX and (r['lon'] >= LON_WEST_EDGE or r['lon'] <= LON_EAST_EDGE)):
            continue
        box = BOX['lat_min'] <= r['lat'] <= BOX['lat_max'] and BOX['lon_min'] <= r['lon'] <= BOX['lon_max']
        statuses[r['status']] += 1
        rows.append([r['ref'], round(r['lat'], 3), round(r['lon'], 3), r['country'], r['type'], r['status'],
                     r['networks'], r['programme'], r['agencies'], r['last'], r['pos'], box, r['depl'], r['ended'], r['cause']])

with OUT.open('w', encoding='utf-8') as fh:
    fh.write('[\n' + ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(",", ":")) for r in rows) + '\n]\n')

print(f'{len(files)} pages, {len(seen)} platforms, {len(rows)} in region -> {OUT} ({OUT.stat().st_size/1e6:.1f} MB)')
print('In region by status:', dict(statuses))
print('No position (not mapped):', dict(no_pos))
print('Types:', Counter(r[4] for r in rows).most_common())
LAST = max(r[9] for r in rows if r[9])
print('Deployment date range:', min(r[12] for r in rows if r[12]), 'to', max(r[12] for r in rows if r[12]),
      '| missing:', sum(r[12] is None for r in rows), '| after retrieval:', Counter(r[5] for r in rows if r[12] and r[12] > LAST))
closed = [r for r in rows if r[5] == 'CLOSED']
print('Closed with an ending date:', sum(bool(r[13]) for r in closed), 'of', len(closed),
      '| ending causes:', Counter(r[14] for r in closed).most_common(8))
if closed and not any(r[13] for r in closed):
    print('WARNING: no ending dates. Re-download with REFRESH = True after adding endingDate to INCLUDE.')
print('Last report range:', min(r[9] for r in rows if r[9]), 'to', max(r[9] for r in rows if r[9]))
