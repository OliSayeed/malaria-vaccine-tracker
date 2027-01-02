#!/usr/bin/env python3
"""Share of each country's under-5s living in moderate- or high-transmission districts.

A district counts if its average P. falciparum prevalence in children aged 2-10, weighted
by where under-5s live, is at least 10% (WHO's threshold). Blank map pixels count as zero.

Inputs, downloaded to a cache folder outside the repo (about 400 MB):
- Malaria Atlas Project, August 2026 release: prevalence, 2019 and 2025 (data.malariaatlas.org)
- Malaria Atlas Project district boundaries (admin 2; admin 3 for Uganda)
- WorldPop R2025A, children aged 0-4 in 2025, 1 km (data.worldpop.org)
WHO's own 2019-based figures are typed in below from its allocation framework, Table 2.

Needs: pip install numpy rasterio
Run:   python3 scripts/estimate-transmission-share.py CACHE_FOLDER
Writes sources/transmission-area-shares.csv. Method and limits: reports/transmission-areas.md
"""
import csv, json, sys, urllib.parse, urllib.request
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
import rasterio
from rasterio.features import rasterize
from rasterio.warp import Resampling, reproject
from rasterio.windows import Window, from_bounds

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'sources' / 'transmission-area-shares.csv'
MAP = 'https://data.malariaatlas.org/geoserver'
POP = 'https://data.worldpop.org/GIS/AgeSex_structures/Global_2015_2030/R2025A/2025'
YEARS = (2019, 2025)

ISO = {
    'Angola': 'AGO', 'Benin': 'BEN', 'Botswana': 'BWA', 'Burkina Faso': 'BFA', 'Burundi': 'BDI',
    'Cameroon': 'CMR', 'Central African Republic': 'CAF', 'Chad': 'TCD', 'Comoros': 'COM',
    'Congo-Brazzaville': 'COG', "Côte d'Ivoire": 'CIV', 'Djibouti': 'DJI', 'DRC': 'COD',
    'Equatorial Guinea': 'GNQ', 'Eritrea': 'ERI', 'Eswatini': 'SWZ', 'Ethiopia': 'ETH',
    'Gabon': 'GAB', 'The Gambia': 'GMB', 'Ghana': 'GHA', 'Guinea': 'GIN', 'Guinea-Bissau': 'GNB',
    'Kenya': 'KEN', 'Liberia': 'LBR', 'Madagascar': 'MDG', 'Malawi': 'MWI', 'Mali': 'MLI',
    'Mauritania': 'MRT', 'Mozambique': 'MOZ', 'Namibia': 'NAM', 'Niger': 'NER', 'Nigeria': 'NGA',
    'Rwanda': 'RWA', 'São Tomé and Príncipe': 'STP', 'Senegal': 'SEN', 'Sierra Leone': 'SLE',
    'Somalia': 'SOM', 'South Africa': 'ZAF', 'South Sudan': 'SSD', 'Sudan': 'SDN',
    'Tanzania': 'TZA', 'Togo': 'TGO', 'Uganda': 'UGA', 'Zambia': 'ZMB', 'Zimbabwe': 'ZWE',
}
# The admin 2 layer has only 16 units for Uganda. (The DRC's 26 are provinces at both levels.)
ADMIN3 = {'UGA'}

# WHO, Framework for the allocation of limited malaria vaccine supply (July 2022), Table 2:
# births in 2023, in thousands, in districts of (moderate/high, below 10%) transmission.
WHO = {
    'AGO': (916, 297), 'BEN': (458, 0), 'BFA': (814, 0), 'BDI': (315, 208), 'CMR': (857, 91),
    'CAF': (179, 0), 'TCD': (454, 263), 'COG': (177, 0), 'CIV': (895, 0), 'COD': (3662, 180),
    'GNQ': (25, 0), 'ETH': (26, 3620), 'GAB': (58, 0), 'GHA': (549, 96), 'GIN': (526, 0),
    'GNB': (17, 54), 'KEN': (112, 1097), 'LBR': (172, 0), 'MDG': (76, 827), 'MWI': (395, 13),
    'MLI': (640, 244), 'MRT': (73, 86), 'MOZ': (1003, 237), 'NER': (920, 281),
    'NGA': (7209, 788), 'SLE': (215, 0), 'SOM': (126, 412), 'SSD': (492, 13), 'TGO': (279, 0),
    'UGA': (1593, 163), 'TZA': (536, 1783), 'ZMB': (409, 312),
}


def files(cache, iso):
    return (cache / f'{iso}_districts.json', [cache / f'{iso}_{a}.tif' for a in ('00', '01')])


def downloads(cache):
    for y in YEARS:
        q = [('service', 'WCS'), ('version', '2.0.1'), ('request', 'GetCoverage'),
             ('coverageId', 'Malaria__202608_Global_Pf_Parasite_Rate'), ('format', 'image/geotiff'),
             ('subset', 'Lat(-36,28)'), ('subset', 'Long(-26,60)'),
             ('subset', f'time("{y}-01-01T00:00:00.000Z")')]
        yield f'{MAP}/Malaria/ows?{urllib.parse.urlencode(q)}', cache / f'pfpr_{y}.tif'
    for iso in ISO.values():
        districts, pops = files(cache, iso)
        layer = f'Admin_Units:202403_Global_Admin_{3 if iso in ADMIN3 else 2}'
        q = dict(service='WFS', version='2.0.0', request='GetFeature', typeNames=layer,
                 outputFormat='application/json', cql_filter=f"iso='{iso}'")
        yield f'{MAP}/Admin_Units/ows?{urllib.parse.urlencode(q)}', districts
        for a, p in zip(('00', '01'), pops):
            name = f'{iso.lower()}_t_{a}_2025_CN_1km_R2025A_UA_v1.tif'
            yield f'{POP}/{iso}/v1/1km_ua/constrained/{name}', p


def fetch(job):
    url, path = job
    if not path.exists():
        with urllib.request.urlopen(url, timeout=120) as r:
            data = r.read()
        part = path.with_suffix('.part')
        part.write_bytes(data)
        part.rename(path)


def shares(args):
    """{year: {threshold: share of under-5s in districts at or above it}}"""
    cache, iso = args
    districts, pops = files(cache, iso)
    shapes = [f['geometry'] for f in json.loads(districts.read_text())['features']]
    children = 0
    for p in pops:
        with rasterio.open(p) as s:
            x = s.read(1)
            x[~np.isfinite(x) | (x < 0)] = 0
            children = children + x
            transform, crs, b = s.transform, s.crs, s.bounds
    zone = rasterize([(g, k + 1) for k, g in enumerate(shapes)], out_shape=children.shape,
                     transform=transform, fill=0, dtype='int32')
    keep = (children > 0) & (zone > 0)
    z, p = zone[keep], children[keep].astype('f8')
    per_district = np.bincount(z, p, len(shapes) + 1)
    result = {}
    for y in YEARS:
        with rasterio.open(cache / f'pfpr_{y}.tif') as s:
            w = from_bounds(b.left - .1, b.bottom - .1, b.right + .1, b.top + .1, s.transform)
            w = w.round_offsets().round_lengths().intersection(Window(0, 0, s.width, s.height))
            src = s.read(1, window=w).astype('f4')
            src[src < 0] = 0  # blank
            grid = np.zeros(children.shape, 'f4')
            reproject(src, grid, src_transform=s.window_transform(w), src_crs=s.crs,
                      dst_transform=transform, dst_crs=crs, resampling=Resampling.nearest)
        mean = np.bincount(z, p * grid[keep], len(shapes) + 1) / np.maximum(per_district, 1e-9)
        result[y] = {t: per_district[mean >= t].sum() / p.sum() for t in (.08, .10, .12)}
    return result


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    cache = Path(sys.argv[1]).resolve()
    if cache == ROOT or ROOT in cache.parents:
        sys.exit('Use a cache folder outside the repo.')
    cache.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(fetch, downloads(cache)))
    with ProcessPoolExecutor(3) as pool:
        results = list(pool.map(shares, [(cache, i) for i in ISO.values()]))
    with OUT.open('w', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(['country', 'who_2019', 'ours_2019', 'ours_2025',
                    'ours_2025_if_12pct_threshold', 'ours_2025_if_8pct_threshold'])
        for (name, iso), r in zip(ISO.items(), results):
            who = f'{WHO[iso][0] / sum(WHO[iso]):.2f}' if iso in WHO else ''
            w.writerow([name, who] + [f'{v:.2f}' for v in
                       (r[2019][.10], r[2025][.10], r[2025][.12], r[2025][.08])])
    print(f'Wrote {OUT.relative_to(ROOT)}: {len(results)} countries')


if __name__ == '__main__':
    main()
