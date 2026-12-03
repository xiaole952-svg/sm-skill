#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Astronomical, Astrological, and True Solar Time CLI for smskill.

Zero-dependency Python 3 stdlib script executed via `uv run`.
Provides deterministic mathematical verification for three-chart divination:
1. `geocode`: Resolve Chinese prefecture/county coordinates (built-in dict +
   rate-limited Nominatim fallback at 1 req/s with cross-process file lock).
2. `calibrate`: True Solar Time (longitude offset + Equation of Time), Chinese
   two-hour shichen boundary check, and exact age/sui calculation.
3. `ephemeris`: Apparent ecliptic longitudes of Sun..Pluto, Lunar Nodes, and
   Chiron; retrograde flags; Placidus 12 house cusps (ASC/MC); element balance;
   essential dignities; traditional & modern Final Dispositor chains; aspects.
4. `timeline`: Diurnal/Nocturnal Firdaria major & sub-periods, Secondary
   Progressed planetary stations, sign ingresses, and Progressed Lunations.
5. `audit`: Run calibrate + ephemeris + timeline in a single JSON output file.
"""

import argparse
import datetime
import json
import math
import os
import sys
import tempfile
import time
from urllib import error as urllib_error
from urllib import parse as urllib_parse
from urllib import request as urllib_request

DEG2RAD = math.pi / 180.0
RAD2DEG = 180.0 / math.pi

SIGNS_ZH = [
    '白羊座', '金牛座', '双子座', '巨蟹座', '狮子座', '处女座',
    '天秤座', '天蝎座', '射手座', '摩羯座', '水瓶座', '双鱼座',
]
ELEMENTS_BY_SIGN = [
    '火', '土', '风', '水', '火', '土',
    '风', '水', '火', '土', '风', '水',
]
MODALITIES_BY_SIGN = [
    '基本', '固定', '变动', '基本', '固定', '变动',
    '基本', '固定', '变动', '基本', '固定', '变动',
]

TRAD_RULERS = {
    '白羊座': '火星', '金牛座': '金星', '双子座': '水星', '巨蟹座': '月亮',
    '狮子座': '太阳', '处女座': '水星', '天秤座': '金星', '天蝎座': '火星',
    '射手座': '木星', '摩羯座': '土星', '水瓶座': '土星', '双鱼座': '木星',
}
MOD_RULERS = {
    '白羊座': '火星', '金牛座': '金星', '双子座': '水星', '巨蟹座': '月亮',
    '狮子座': '太阳', '处女座': '水星', '天秤座': '金星', '天蝎座': '冥王星',
    '射手座': '木星', '摩羯座': '土星', '水瓶座': '天王星', '双鱼座': '海王星',
}

DIGNITIES = {
    '太阳': {'庙': ['狮子座'], '旺': ['白羊座'], '陷': ['水瓶座'], '弱': ['天秤座']},
    '月亮': {'庙': ['巨蟹座'], '旺': ['金牛座'], '陷': ['摩羯座'], '弱': ['天蝎座']},
    '水星': {'庙': ['双子座', '处女座'], '旺': ['处女座'], '陷': ['射手座', '双鱼座'], '弱': ['双鱼座']},
    '金星': {'庙': ['金牛座', '天秤座'], '旺': ['双鱼座'], '陷': ['天蝎座', '白羊座'], '弱': ['处女座']},
    '火星': {'庙': ['白羊座', '天蝎座'], '旺': ['摩羯座'], '陷': ['天秤座', '金牛座'], '弱': ['巨蟹座']},
    '木星': {'庙': ['射手座', '双鱼座'], '旺': ['巨蟹座'], '陷': ['双子座', '处女座'], '弱': ['摩羯座']},
    '土星': {'庙': ['摩羯座', '水瓶座'], '旺': ['天秤座'], '陷': ['巨蟹座', '狮子座'], '弱': ['白羊座']},
}

# Built-in high-frequency Chinese city/county coordinates (East lon, North lat)
BUILTIN_PLACES = {
    '北京': (116.4074, 39.9042), '上海': (121.4737, 31.2304),
    '广州': (113.2644, 23.1291), '深圳': (114.0579, 22.5431),
    '天津': (117.2010, 39.0842), '重庆': (106.5516, 29.5630),
    '武汉': (114.3055, 30.5928), '黄石': (115.0389, 30.2000),
    '阳新': (115.2023, 29.8453), '大冶': (114.9748, 30.0955),
    '襄阳': (112.1224, 32.0090), '宜昌': (111.2865, 30.6920),
    '荆州': (112.2397, 30.3352), '黄冈': (114.8723, 30.4539),
    '孝感': (113.9169, 30.9246), '咸宁': (114.3225, 29.8414),
    '杭州': (120.1551, 30.2741), '宁波': (121.5440, 29.8683),
    '温州': (120.6994, 27.9943), '南京': (118.7969, 32.0603),
    '苏州': (120.5853, 31.2989), '无锡': (120.3119, 31.4912),
    '成都': (104.0665, 30.5728), '西安': (108.9398, 34.3416),
    '长沙': (112.9388, 28.2282), '郑州': (113.6253, 34.7466),
    '济南': (117.1205, 36.6510), '青岛': (120.3826, 36.0671),
    '合肥': (117.2272, 31.8206), '南昌': (115.8582, 28.6829),
    '福州': (119.2965, 26.0745), '厦门': (118.0894, 24.4798),
    '沈阳': (123.4315, 41.8057), '大连': (121.6147, 38.9140),
    '长春': (125.3235, 43.8171), '哈尔滨': (126.5350, 45.8038),
    '石家庄': (114.5149, 38.0428), '太原': (112.5489, 37.8706),
    '昆明': (102.8329, 24.8801), '贵阳': (106.6302, 26.6477),
    '南宁': (108.3661, 22.8170), '海口': (110.1999, 20.0440),
    '兰州': (103.8343, 36.0611), '乌鲁木齐': (87.6168, 43.8256),
    '呼和浩特': (111.7492, 40.8426), '银川': (106.2309, 38.4872),
    '西宁': (101.7782, 36.6171), '拉萨': (91.1409, 29.6456),
    '香港': (114.1694, 22.3193), '澳门': (113.5439, 22.1987),
    '台北': (121.5654, 25.0330),
}

# Osculating ecliptic orbital elements of (2060) Chiron (J2000 ecliptic)
# Columns: (JD, a [AU], e, i [deg], Omega [deg], w [deg], M [deg])
# Derived from JPL Horizons osculating elements at multi-year epochs (1940-2050)
CHIRON_EPOCHS = [
    (2429629.5, 13.7915, 0.38490, 6.949, 209.655, 339.040, 204.880),  # 1940
    (2433282.5, 13.6880, 0.38120, 6.929, 209.420, 339.320, 275.420),  # 1950
    (2436934.5, 13.6540, 0.37920, 6.923, 209.380, 339.480, 346.600),  # 1960
    (2440587.5, 13.7290, 0.38350, 6.940, 209.358, 339.120,  57.150),  # 1970
    (2444239.5, 13.6950, 0.38210, 6.931, 209.389, 339.540, 127.850),  # 1980
    (2447892.5, 13.6975, 0.38275, 6.932, 209.381, 339.505, 198.780),  # 1990
    (2450083.5, 13.6485, 0.38088, 6.935, 209.392, 339.561,   0.045),  # 1996 (perihelion)
    (2451545.0, 13.7042, 0.38298, 6.930, 209.356, 339.424,  28.318),  # 2000
    (2453240.5, 13.7115, 0.38315, 6.928, 209.349, 339.462,  61.185),  # 2004.6
    (2455197.5, 13.7090, 0.38300, 6.927, 209.344, 339.485,  99.040),  # 2010
    (2458849.5, 13.6980, 0.38230, 6.925, 209.338, 339.520, 169.850),  # 2020
    (2462502.5, 13.6940, 0.38200, 6.924, 209.332, 339.555, 240.760),  # 2030
    (2466154.5, 13.6810, 0.38140, 6.923, 209.325, 339.590, 311.790),  # 2040
    (2469807.5, 13.6620, 0.38090, 6.926, 209.318, 339.615,  23.020),  # 2050
]


class RateLimitError(Exception):
    """Raised when external geocoding API rate limit is exceeded."""


class CrossProcessRateLimiter:
    """Cross-process file-lock rate limiter enforcing strict req/sec limits."""

    def __init__(self, name, requests_per_second):
        self.delay = 1.0 / float(requests_per_second)
        self.lock_path = os.path.join(tempfile.gettempdir(), f'{name}.ratelimit.lock')
        self.state_path = os.path.join(tempfile.gettempdir(), f'{name}.ratelimit.state')

    def acquire(self):
        lock_file = open(self.lock_path, 'a+b')
        try:
            if os.name == 'nt':
                import msvcrt
                lock_file.seek(0)
                msvcrt.locking(lock_file.fileno(), msvcrt.LK_LOCK, 1)
            else:
                import fcntl
                fcntl.flock(lock_file.fileno(), fcntl.LOCK_EX)

            now = time.monotonic()
            last_mono = None
            if os.path.exists(self.state_path):
                try:
                    with open(self.state_path, 'r', encoding='utf-8') as sf:
                        data = json.load(sf)
                        last_wall = float(data.get('wall', 0.0))
                        elapsed_wall = time.time() - last_wall
                        if 0.0 <= elapsed_wall < self.delay:
                            last_mono = now - elapsed_wall
                except (OSError, ValueError, TypeError):
                    last_mono = None

            if last_mono is not None:
                elapsed = now - last_mono
                if elapsed < self.delay:
                    time.sleep(self.delay - elapsed)

            with open(self.state_path, 'w', encoding='utf-8') as sf:
                json.dump({'wall': time.time()}, sf)
        finally:
            try:
                if os.name == 'nt':
                    import msvcrt
                    lock_file.seek(0)
                    msvcrt.locking(lock_file.fileno(), msvcrt.LK_UNLCK, 1)
                else:
                    import fcntl
                    fcntl.flock(lock_file.fileno(), fcntl.LOCK_UN)
            except OSError:
                pass
            lock_file.close()


class NominatimGeocoder:
    """Geocoder wrapping OpenStreetMap Nominatim (strictly <= 1 req/sec)."""

    BASE_URL = 'https://nominatim.openstreetmap.org/search'
    REQUESTS_PER_SECOND = 0.9  # Slightly conservative under documented 1 req/s limit

    def __init__(self):
        self.limiter = CrossProcessRateLimiter('smskill_nominatim', self.REQUESTS_PER_SECOND)
        self.last_request_time = 0.0
        self.delay = 1.0 / self.REQUESTS_PER_SECOND

    def search(self, place, limit):
        # 1. Check built-in offline prefecture/county lookup first
        matched_builtin = []
        for key, (lon, lat) in BUILTIN_PLACES.items():
            if key in place:
                matched_builtin.append((len(key), key, lon, lat))
        if matched_builtin:
            # Prefer the most specific match (e.g., 阳新 over 黄石 when both appear)
            matched_builtin.sort(key=lambda x: (-place.rfind(x[1]), -x[0]))
            _, best_key, lon, lat = matched_builtin[0]
            return {
                'source': 'builtin_dictionary',
                'query': place,
                'matched_key': best_key,
                'results': [{'display_name': place, 'lon': lon, 'lat': lat}],
            }

        # 2. Fallback to Nominatim API with rate limiting
        params = {'q': place, 'format': 'json', 'limit': int(limit)}
        url = f'{self.BASE_URL}?{urllib_parse.urlencode(params)}'
        retries = 3
        for attempt in range(retries):
            elapsed = time.monotonic() - self.last_request_time
            if elapsed < self.delay:
                time.sleep(self.delay - elapsed)
            self.limiter.acquire()
            try:
                req = urllib_request.Request(url)
                req.add_header('Accept', 'application/json')
                req.add_header('User-Agent', 'smskill-astro-calibrator/1.0')
                with urllib_request.urlopen(req, timeout=20) as resp:
                    self.last_request_time = time.monotonic()
                    raw = json.loads(resp.read().decode('utf-8'))
                    parsed = [
                        {
                            'display_name': item.get('display_name', ''),
                            'lon': round(float(item['lon']), 4),
                            'lat': round(float(item['lat']), 4),
                        }
                        for item in raw
                    ]
                    return {'source': 'nominatim_api', 'query': place, 'results': parsed}
            except urllib_error.HTTPError as e:
                self.last_request_time = time.monotonic()
                if e.code == 429:
                    wait = 2 ** attempt
                    print(
                        f'Rate limited (429) on {url}, retrying in {wait}s '
                        f'(attempt {attempt + 1}/{retries})...',
                        file=sys.stderr,
                    )
                    if attempt == retries - 1:
                        raise RateLimitError(
                            f'HTTP 429 from {url} (rate limit {self.REQUESTS_PER_SECOND} req/s).'
                        ) from e
                    time.sleep(wait)
                    continue
                if e.code >= 500:
                    wait = 2 ** attempt
                    print(
                        f'Server error {e.code} on {url}, retrying in {wait}s '
                        f'(attempt {attempt + 1}/{retries})...',
                        file=sys.stderr,
                    )
                    if attempt == retries - 1:
                        raise RuntimeError(f'HTTP {e.code} from {url} after {retries} retries.') from e
                    time.sleep(wait)
                    continue
                try:
                    body = e.read().decode('utf-8', errors='replace')[:1000]
                except OSError:
                    body = str(e.reason)
                raise RuntimeError(
                    f'HTTP {e.code} from {url} (rate limit 1 req/s): {body}'
                ) from e
            except urllib_error.URLError as e:
                if attempt == retries - 1:
                    raise RuntimeError(f'Connection failed for {url}: {e}') from e
                time.sleep(2 ** attempt)
        return {'source': 'nominatim_api', 'query': place, 'results': []}


def norm360(x):
    r = math.fmod(x, 360.0)
    return r + 360.0 if r < 0.0 else r


def norm180(x):
    r = norm360(x)
    return r - 360.0 if r >= 180.0 else r


def parse_local_dt(dt_str):
    for fmt in ('%Y-%m-%d %H:%M:%S', '%Y-%m-%d %H:%M', '%Y/%m/%d %H:%M'):
        try:
            return datetime.datetime.strptime(dt_str.strip(), fmt)
        except ValueError:
            continue
    raise ValueError(f'Unsupported datetime format: {dt_str}. Expected YYYY-MM-DD HH:MM')


def dt_to_jd(local_dt, tz_offset=8.0):
    utc_dt = local_dt - datetime.timedelta(hours=tz_offset)
    j2000 = datetime.datetime(2000, 1, 1, 12, 0, 0)
    return 2451545.0 + (utc_dt - j2000).total_seconds() / 86400.0


def jd_to_local_dt(jd, tz_offset=8.0):
    j2000 = datetime.datetime(2000, 1, 1, 12, 0, 0)
    utc_dt = j2000 + datetime.timedelta(days=(jd - 2451545.0))
    return utc_dt + datetime.timedelta(hours=tz_offset)


def format_sign_pos(lon):
    lon = norm360(lon)
    idx = int(lon // 30.0)
    rem = lon - idx * 30.0
    deg = int(rem)
    arcmin = int(round((rem - deg) * 60.0))
    if arcmin == 60:
        arcmin = 0
        deg += 1
        if deg == 30:
            deg = 0
            idx = (idx + 1) % 12
    return {
        'longitude': round(lon, 4),
        'sign': SIGNS_ZH[idx],
        'degree': deg,
        'minute': arcmin,
        'formatted': f"{SIGNS_ZH[idx]} {deg:02d}°{arcmin:02d}'",
        'cusp_warning': (deg == 0 and arcmin <= 20) or (deg == 29 and arcmin >= 40),
    }


def solve_kepler_deg(M_deg, e):
    M_rad = M_deg * DEG2RAD
    E = M_rad + e * math.sin(M_rad) * (1.0 + e * math.cos(M_rad))
    for _ in range(10):
        dE = (E - e * math.sin(E) - M_rad) / (1.0 - e * math.cos(E))
        E -= dE
        if abs(dE) < 1e-12:
            break
    return E


def sun_apparent_and_earth_xyz(jd):
    T = (jd - 2451545.0) / 36525.0
    L0 = norm360(280.46646 + 36000.76983 * T + 0.0003032 * T * T)
    M = norm360(357.52911 + 35999.05029 * T - 0.0001537 * T * T)
    e = 0.016708634 - 0.000042037 * T - 0.0000001267 * T * T
    M_rad = M * DEG2RAD
    C = (
        (1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(M_rad)
        + (0.019993 - 0.000101 * T) * math.sin(2.0 * M_rad)
        + 0.000289 * math.sin(3.0 * M_rad)
    )
    sun_true = norm360(L0 + C)
    v_rad = (M + C) * DEG2RAD
    R = (1.000001018 * (1.0 - e * e)) / (1.0 + e * math.cos(v_rad))
    omega = 125.04 - 1934.136 * T
    sun_app = norm360(sun_true - 0.00569 - 0.00478 * math.sin(omega * DEG2RAD))

    # Heliocentric Earth coordinates in ecliptic of date
    earth_lon = norm360(sun_true + 180.0)
    xe = R * math.cos(earth_lon * DEG2RAD)
    ye = R * math.sin(earth_lon * DEG2RAD)
    return sun_app, R, xe, ye


def moon_longitude(jd):
    """Meeus Ch. 47 lunar longitude with primary periodic perturbations."""
    T = (jd - 2451545.0) / 36525.0
    Lp = norm360(218.3164477 + 481267.88123421 * T - 0.0015786 * T * T)
    D = norm360(297.8501921 + 445267.1114034 * T - 0.0018819 * T * T)
    M = norm360(357.5291092 + 35999.0502909 * T - 0.0001536 * T * T)
    Mp = norm360(134.9633964 + 477198.8675055 * T + 0.0087414 * T * T)
    F = norm360(93.2720950 + 483202.0175233 * T - 0.0036539 * T * T)
    A1 = norm360(119.75 + 131.849 * T)
    A2 = norm360(53.09 + 479264.290 * T)
    E = 1.0 - 0.002516 * T - 0.0000074 * T * T

    # (D_mult, M_mult, Mp_mult, F_mult, sin_coeff_1e-6_deg)
    terms = [
        (0, 0, 1, 0, 6288774), (2, 0, -1, 0, 1274027), (2, 0, 0, 0, 658314),
        (0, 0, 2, 0, 213618), (0, 1, 0, 0, -185116), (0, 0, 0, 2, -114332),
        (2, 0, -2, 0, 58793), (2, -1, -1, 0, 57066), (2, 0, 1, 0, 53322),
        (2, -1, 0, 0, 45758), (0, 1, -1, 0, -40923), (1, 0, 0, 0, -34720),
        (0, 1, 1, 0, -30383), (2, 0, 0, -2, 15327), (0, 0, 1, 2, -12528),
        (0, 0, 1, -2, 10980), (4, 0, -1, 0, 10675), (0, 0, 3, 0, 10034),
        (4, 0, -2, 0, 8548), (2, 1, -1, 0, -7888), (2, 1, 0, 0, -6766),
        (1, 0, -1, 0, -5163), (1, 1, 0, 0, 4987), (2, -1, 1, 0, 4036),
    ]
    sigma_l = 0.0
    for d_m, m_m, mp_m, f_m, coeff in terms:
        arg = (d_m * D + m_m * M + mp_m * Mp + f_m * F) * DEG2RAD
        ef = (E ** abs(m_m)) if m_m != 0 else 1.0
        sigma_l += coeff * ef * math.sin(arg)
    sigma_l += 3958.0 * math.sin(A1 * DEG2RAD) + 1962.0 * math.sin((Lp - F) * DEG2RAD) + 318.0 * math.sin(A2 * DEG2RAD)
    return norm360(Lp + sigma_l * 1e-6)


def kepler_heliocentric_xyz(N, i, w, a, e, M):
    E = solve_kepler_deg(M, e)
    xv = a * (math.cos(E) - e)
    yv = a * math.sqrt(1.0 - e * e) * math.sin(E)
    r = math.hypot(xv, yv)
    v = math.atan2(yv, xv) * RAD2DEG
    u = (v + w) * DEG2RAD
    N_rad = N * DEG2RAD
    i_rad = i * DEG2RAD
    xh = r * (math.cos(N_rad) * math.cos(u) - math.sin(N_rad) * math.sin(u) * math.cos(i_rad))
    yh = r * (math.sin(N_rad) * math.cos(u) + math.cos(N_rad) * math.sin(u) * math.cos(i_rad))
    zh = r * (math.sin(u) * math.sin(i_rad))
    return xh, yh, zh, r


def pluto_heliocentric_xyz(jd):
    """Meeus Ch. 37 analytical representation of Pluto (1885-2099)."""
    T = (jd - 2451545.0) / 36525.0
    J = 34.35 + 3034.9057 * T
    S = 50.08 + 1222.1138 * T
    P = 238.96 + 144.9600 * T

    lon = 238.958116 + 144.96 * T
    lat = -3.908239
    rad = 40.7241346

    # Dominant periodic terms (P, S, J multiples)
    p_rad = P * DEG2RAD
    s_rad = S * DEG2RAD
    j_rad = J * DEG2RAD

    lon += (
        -19.799805 * math.sin(p_rad) + 19.848020 * math.cos(p_rad)
        + 0.897144 * math.sin(2 * p_rad) - 4.955728 * math.cos(2 * p_rad)
        + 0.610200 * math.sin(3 * p_rad) + 1.211027 * math.cos(3 * p_rad)
        - 0.341243 * math.sin(4 * p_rad) - 0.189785 * math.cos(4 * p_rad)
        + 0.128846 * math.sin(5 * p_rad) - 0.034433 * math.cos(5 * p_rad)
        - 0.038134 * math.sin(6 * p_rad) + 0.030893 * math.cos(6 * p_rad)
        + 0.020325 * math.sin(s_rad - p_rad) - 0.040773 * math.cos(s_rad - p_rad)
        - 0.010627 * math.sin(j_rad - p_rad) - 0.011834 * math.cos(j_rad - p_rad)
    )
    lat += (
        -5.452852 * math.sin(p_rad) - 14.974862 * math.cos(p_rad)
        + 3.527812 * math.sin(2 * p_rad) + 1.672790 * math.cos(2 * p_rad)
        - 1.050748 * math.sin(3 * p_rad) + 0.327647 * math.cos(3 * p_rad)
        + 0.178690 * math.sin(4 * p_rad) - 0.292153 * math.cos(4 * p_rad)
    )
    rad += (
        6.6865439 * math.sin(p_rad) + 6.8951812 * math.cos(p_rad)
        - 1.1827535 * math.sin(2 * p_rad) - 0.3325358 * math.cos(2 * p_rad)
        + 0.1593679 * math.sin(3 * p_rad) + 0.1438890 * math.cos(3 * p_rad)
    )
    # Precess J2000 ecliptic to ecliptic of date
    prec = 1.396971 * T
    lon_date = norm360(lon + prec) * DEG2RAD
    lat_rad = lat * DEG2RAD
    xh = rad * math.cos(lat_rad) * math.cos(lon_date)
    yh = rad * math.cos(lat_rad) * math.sin(lon_date)
    zh = rad * math.sin(lat_rad)
    return xh, yh, zh


def chiron_geocentric_lon(jd, xe, ye):
    """Propagate Chiron from nearest osculating JPL epoch and convert to geocentric."""
    best = min(CHIRON_EPOCHS, key=lambda row: abs(jd - row[0]))
    jd0, a, e, inc, omega_j2000, w, M0 = best
    n = 0.9856076686 / (a ** 1.5)  # Gaussian mean daily motion (deg/day)
    # Light-time iteration (~0.075 days for ~13 AU)
    M = norm360(M0 + n * (jd - jd0))
    xh, yh, zh, _ = kepler_heliocentric_xyz(omega_j2000, inc, w, a, e, M)
    dist = math.hypot(xh - xe, yh - ye)
    jd_ret = jd - 0.0057755 * dist
    M_ret = norm360(M0 + n * (jd_ret - jd0))
    # Precess Omega from J2000 to date
    T = (jd - 2451545.0) / 36525.0
    omega_date = omega_j2000 + 1.396971 * T
    xh, yh, _, _ = kepler_heliocentric_xyz(omega_date, inc, w, a, e, M_ret)
    return norm360(math.atan2(yh - ye, xh - xe) * RAD2DEG)


def all_planet_longitudes_raw(jd):
    """Compute apparent geocentric longitudes (deg) at Julian Date jd."""
    sun_lon, _, xe_unused, ye_unused = sun_apparent_and_earth_xyz(jd)
    d = jd - 2451543.5  # Schlyter epoch 1999 Dec 31.0 UT

    # Sun/Earth consistent in Schlyter frame for planetary parallax
    ws = norm360(282.9404 + 4.70935e-5 * d)
    es = 0.016709 - 1.151e-9 * d
    Ms = norm360(356.0470 + 0.9856002585 * d)
    Es = solve_kepler_deg(Ms, es)
    xs = math.cos(Es) - es
    ys = math.sin(Es) * math.sqrt(1.0 - es * es)
    rs = math.hypot(xs, ys)
    lonsun_s = norm360(math.atan2(ys, xs) * RAD2DEG + ws)
    xs_ecl = rs * math.cos(lonsun_s * DEG2RAD)
    ys_ecl = rs * math.sin(lonsun_s * DEG2RAD)
    xe_h = -xs_ecl
    ye_h = -ys_ecl

    def geo_from_elem(N, i, w, a, e, M, perturb_lon=0.0):
        # Light-time correction (1 iteration)
        xh, yh, zh, r = kepler_heliocentric_xyz(N, i, w, a, e, M)
        dist = math.hypot(xh - xe_h, yh - ye_h)
        dt_lt = 0.0057755 * dist
        n_daily = 0.9856076686 / (a ** 1.5)
        xh, yh, zh, r = kepler_heliocentric_xyz(N, i, w, a, e, norm360(M - n_daily * dt_lt))
        if perturb_lon != 0.0:
            hlon = math.atan2(yh, xh) * RAD2DEG + perturb_lon
            hr = math.hypot(xh, yh)
            xh = hr * math.cos(hlon * DEG2RAD)
            yh = hr * math.sin(hlon * DEG2RAD)
        return norm360(math.atan2(yh - ye_h, xh - xe_h) * RAD2DEG)

    Mj = norm360(19.8950 + 0.0830853001 * d)
    Msat = norm360(316.9670 + 0.0334442282 * d)
    Mu = norm360(142.5905 + 0.011725806 * d)

    # Mutual perturbations of Jupiter, Saturn, Uranus (Schlyter)
    pj = (
        -0.332 * math.sin((2 * Mj - 5 * Msat - 67.6) * DEG2RAD)
        - 0.056 * math.sin((2 * Mj - 2 * Msat + 21.0) * DEG2RAD)
        + 0.042 * math.sin((3 * Mj - 5 * Msat + 21.0) * DEG2RAD)
        - 0.036 * math.sin((Mj - 2 * Msat) * DEG2RAD)
        + 0.022 * math.cos((Mj - Msat) * DEG2RAD)
        + 0.023 * math.sin((2 * Mj - 3 * Msat + 52.0) * DEG2RAD)
        - 0.016 * math.sin((Mj - 5 * Msat - 69.0) * DEG2RAD)
    )
    ps = (
        0.812 * math.sin((2 * Mj - 5 * Msat - 67.6) * DEG2RAD)
        - 0.229 * math.cos((2 * Mj - 4 * Msat - 2.0) * DEG2RAD)
        + 0.119 * math.sin((Mj - 2 * Msat - 3.0) * DEG2RAD)
        + 0.046 * math.sin((2 * Mj - 6 * Msat - 69.0) * DEG2RAD)
        + 0.014 * math.sin((Mj - 3 * Msat + 32.0) * DEG2RAD)
    )
    pu = (
        0.040 * math.sin((Msat - 2 * Mu + 6.0) * DEG2RAD)
        + 0.035 * math.sin((Msat - 3 * Mu + 33.0) * DEG2RAD)
        - 0.015 * math.sin((Mj - Mu + 20.0) * DEG2RAD)
    )

    merc = geo_from_elem(
        48.3313 + 3.24587e-5 * d, 7.0047 + 5.00e-8 * d,
        29.1241 + 1.01444e-5 * d, 0.387098, 0.205635 + 5.59e-10 * d,
        norm360(168.6562 + 4.0923344368 * d),
    )
    venu = geo_from_elem(
        76.6799 + 2.46590e-5 * d, 3.3946 + 2.75e-8 * d,
        54.8910 + 1.38374e-5 * d, 0.723330, 0.006773 - 1.302e-9 * d,
        norm360(48.0052 + 1.6021302244 * d),
    )
    mars = geo_from_elem(
        49.5574 + 2.11081e-5 * d, 1.8497 - 1.78e-8 * d,
        286.5016 + 2.92961e-5 * d, 1.523688, 0.093405 + 2.516e-9 * d,
        norm360(18.6021 + 0.5240207766 * d),
    )
    jupi = geo_from_elem(
        100.4542 + 2.76854e-5 * d, 1.3030 - 1.557e-7 * d,
        273.8777 + 1.64505e-5 * d, 5.20256, 0.048498 + 4.469e-9 * d,
        Mj, pj,
    )
    satu = geo_from_elem(
        113.6634 + 2.38980e-5 * d, 2.4886 - 1.081e-7 * d,
        339.3939 + 2.97661e-5 * d, 9.55475, 0.055546 - 9.499e-9 * d,
        Msat, ps,
    )
    uran = geo_from_elem(
        74.0005 + 1.3978e-5 * d, 0.7733 + 1.9e-8 * d,
        96.6612 + 3.0565e-5 * d, 19.18171, 0.047318 + 7.45e-9 * d,
        Mu, pu,
    )
    nept = geo_from_elem(
        131.7806 + 3.0173e-5 * d, 1.7700 - 2.55e-7 * d,
        272.8461 - 6.027e-6 * d, 30.05826, 0.008606 + 2.15e-9 * d,
        norm360(260.2471 + 0.005995147 * d),
    )

    xh_p, yh_p, _ = pluto_heliocentric_xyz(jd)
    plut = norm360(math.atan2(yh_p - ye_h, xh_p - xe_h) * RAD2DEG)

    # Lunar Nodes (Mean & True)
    T = (jd - 2451545.0) / 36525.0
    mean_node = norm360(125.0445479 - 1934.1362891 * T + 0.0020754 * T * T)
    D = norm360(297.8501921 + 445267.1114034 * T) * DEG2RAD
    M_sun = norm360(357.5291092 + 35999.0502909 * T) * DEG2RAD
    Mp = norm360(134.9633964 + 477198.8675055 * T) * DEG2RAD
    F = norm360(93.2720950 + 483202.0175233 * T) * DEG2RAD
    true_node = norm360(
        mean_node
        - 1.4979 * math.sin(2 * (D - F))
        - 0.1500 * math.sin(M_sun)
        - 0.1226 * math.sin(2 * D)
        + 0.1176 * math.sin(2 * F)
        - 0.0801 * math.sin(2 * (Mp - F))
    )

    chiron = chiron_geocentric_lon(jd, xe_h, ye_h)

    return {
        '太阳': sun_lon,
        '月亮': moon_longitude(jd),
        '水星': merc,
        '金星': venu,
        '火星': mars,
        '木星': jupi,
        '土星': satu,
        '天王星': uran,
        '海王星': nept,
        '冥王星': plut,
        '北交点(真)': true_node,
        '南交点(真)': norm360(true_node + 180.0),
        '北交点(平)': mean_node,
        '凯龙星': chiron,
    }


def compute_placidus_houses(jd, lon_deg, lat_deg):
    """Compute exact ASC, MC, and Placidus 12 house cusps."""
    T = (jd - 2451545.0) / 36525.0
    eps = (23.4392911 - 0.0130042 * T) * DEG2RAD
    gmst = norm360(
        280.46061837
        + 360.98564736629 * (jd - 2451545.0)
        + 0.000387933 * T * T
    )
    ramc = norm360(gmst + lon_deg)
    ramc_rad = ramc * DEG2RAD
    phi = lat_deg * DEG2RAD

    mc = norm360(math.atan2(math.sin(ramc_rad), math.cos(ramc_rad) * math.cos(eps)) * RAD2DEG)
    ic = norm360(mc + 180.0)
    asc = norm360(
        math.atan2(
            math.cos(ramc_rad),
            -(math.sin(eps) * math.tan(phi) + math.cos(eps) * math.sin(ramc_rad)),
        ) * RAD2DEG
    )
    dsc = norm360(asc + 180.0)

    def placidus_cusp(ra_offset_deg, f_frac, nocturnal=False):
        lam = norm360((ic if nocturnal else mc) + ra_offset_deg)
        for _ in range(15):
            sin_dec = math.sin(eps) * math.sin(lam * DEG2RAD)
            sin_dec = max(-0.9999, min(0.9999, sin_dec))
            dec = math.asin(sin_dec)
            x = -math.tan(phi) * math.tan(dec)
            if abs(x) >= 1.0:
                # High-latitude fallback to Porphyry trisection
                span = norm360(asc - mc) if not nocturnal else norm360(ic - asc)
                return norm360((mc if not nocturnal else asc) + span * f_frac)
            ad = math.asin(-x) * RAD2DEG  # Ascensional difference
            sa = (90.0 - ad) if nocturnal else (90.0 + ad)
            ra_cusp = norm360((ramc + 180.0 if nocturnal else ramc) + f_frac * sa)
            ra_rad = ra_cusp * DEG2RAD
            lam_new = norm360(math.atan2(math.sin(ra_rad), math.cos(ra_rad) * math.cos(eps)) * RAD2DEG)
            if abs(norm180(lam_new - lam)) < 1e-5:
                lam = lam_new
                break
            lam = lam_new
        return lam

    c11 = placidus_cusp(30.0, 1.0 / 3.0, nocturnal=False)
    c12 = placidus_cusp(60.0, 2.0 / 3.0, nocturnal=False)
    c2 = norm360(placidus_cusp(-120.0, -2.0 / 3.0, nocturnal=True))
    c3 = norm360(placidus_cusp(-150.0, -1.0 / 3.0, nocturnal=True))

    cusps = [
        asc, c2, c3, ic,
        norm360(c11 + 180.0), norm360(c12 + 180.0),
        dsc, norm360(c2 + 180.0), norm360(c3 + 180.0),
        mc, c11, c12,
    ]
    return cusps


def house_of_longitude(lon, cusps):
    lon = norm360(lon)
    for idx in range(12):
        start = cusps[idx]
        end = cusps[(idx + 1) % 12]
        span = norm360(end - start)
        offset = norm360(lon - start)
        if offset < span:
            return idx + 1
    return 1


def trace_dispositors(planet_signs, ruler_map):
    planet_rulers = {p: ruler_map[s] for p, s in planet_signs.items() if p in ruler_map.values()}
    sole_final = [p for p, r in planet_rulers.items() if p == r]
    mutual_receptions = []
    plist = list(planet_rulers.keys())
    for i in range(len(plist)):
        for j in range(i + 1, len(plist)):
            a, b = plist[i], plist[j]
            if planet_rulers[a] == b and planet_rulers[b] == a:
                mutual_receptions.append(f'{a}<->{b}')

    # Check if all planets converge to a single final dispositor
    converges_to = None
    if len(sole_final) == 1:
        candidate = sole_final[0]
        all_reach = True
        for p in planet_rulers:
            cur = p
            visited = set()
            while cur not in visited:
                if cur == candidate:
                    break
                visited.add(cur)
                cur = planet_rulers[cur]
            else:
                all_reach = False
                break
        if all_reach:
            converges_to = candidate

    return {
        'direct_dispositors': planet_rulers,
        'domicile_planets': sole_final,
        'sole_final_dispositor': converges_to,
        'mutual_receptions': mutual_receptions,
    }


def compute_calibrate(birth_dt_str, lon, ref_date_str, tz_offset=8.0):
    bdt = parse_local_dt(birth_dt_str)
    ref_dt = datetime.datetime.strptime(ref_date_str.strip(), '%Y-%m-%d')
    jd = dt_to_jd(bdt, tz_offset)

    # Equation of time (Meeus Ch. 28)
    T = (jd - 2451545.0) / 36525.0
    L0 = norm360(280.46646 + 36000.76983 * T + 0.0003032 * T * T) * DEG2RAD
    M = norm360(357.52911 + 35999.05029 * T - 0.0001537 * T * T) * DEG2RAD
    e = 0.016708634 - 0.000042037 * T
    eps = (23.4392911 - 0.0130042 * T) * DEG2RAD
    y = math.tan(eps / 2.0) ** 2
    eot_rad = (
        y * math.sin(2 * L0)
        - 2 * e * math.sin(M)
        + 4 * e * y * math.sin(M) * math.cos(2 * L0)
        - 0.5 * y * y * math.sin(4 * L0)
        - 1.25 * e * e * math.sin(2 * M)
    )
    eot_min = eot_rad * RAD2DEG * 4.0
    lon_offset_min = (lon - tz_offset * 15.0) * 4.0
    total_offset_min = lon_offset_min + eot_min
    tst_dt = bdt + datetime.timedelta(minutes=total_offset_min)

    shichen_names = ['子时', '丑时', '寅时', '卯时', '辰时', '巳时', '午时', '未时', '申时', '酉时', '戌时', '亥时']

    def get_shichen(dt_obj):
        mins = dt_obj.hour * 60 + dt_obj.minute + dt_obj.second / 60.0
        idx = int(((mins + 60.0) % 1440.0) // 120.0)
        rem_in_slot = ((mins + 60.0) % 1440.0) - idx * 120.0
        dist_to_edge = min(rem_in_slot, 120.0 - rem_in_slot)
        sub = ''
        if idx == 0:
            sub = '晚子时(夜子时)' if dt_obj.hour == 23 else '早子时'
        return shichen_names[idx], sub, round(dist_to_edge, 1)

    clock_sc, clock_sub, _ = get_shichen(bdt)
    tst_sc, tst_sub, dist_edge = get_shichen(tst_dt)
    boundary_warning = (clock_sc != tst_sc) or (dist_edge <= 10.0)

    exact_age = ref_dt.year - bdt.year - ((ref_dt.month, ref_dt.day) < (bdt.month, bdt.day))
    nominal_sui = ref_dt.year - bdt.year + 1

    return {
        'input_beijing_time': bdt.strftime('%Y-%m-%d %H:%M'),
        'longitude_east': lon,
        'longitude_offset_minutes': round(lon_offset_min, 2),
        'equation_of_time_minutes': round(eot_min, 2),
        'total_true_solar_offset_minutes': round(total_offset_min, 2),
        'true_solar_time': tst_dt.strftime('%Y-%m-%d %H:%M:%S'),
        'clock_shichen': clock_sc + (f'({clock_sub})' if clock_sub else ''),
        'true_solar_shichen': tst_sc + (f'({tst_sub})' if tst_sub else ''),
        'minutes_to_nearest_shichen_boundary': dist_edge,
        'shichen_boundary_warning': boundary_warning,
        'reference_date': ref_date_str,
        'exact_age_years': exact_age,
        'nominal_xu_sui': nominal_sui,
    }


def compute_ephemeris(birth_dt_str, lon, lat, tz_offset=8.0):
    bdt = parse_local_dt(birth_dt_str)
    jd = dt_to_jd(bdt, tz_offset)
    pos_now = all_planet_longitudes_raw(jd)
    pos_prev = all_planet_longitudes_raw(jd - 0.05)
    pos_next = all_planet_longitudes_raw(jd + 0.05)
    cusps = compute_placidus_houses(jd, lon, lat)

    houses_out = {}
    for idx, c_lon in enumerate(cusps):
        houses_out[f'H{idx + 1}'] = format_sign_pos(c_lon)

    bodies_out = {}
    ten_planets = ['太阳', '月亮', '水星', '金星', '火星', '木星', '土星', '天王星', '海王星', '冥王星']
    elem_counts = {'火': 0, '土': 0, '风': 0, '水': 0}
    mod_counts = {'基本': 0, '固定': 0, '变动': 0}
    planet_signs = {}

    for name, plon in pos_now.items():
        info = format_sign_pos(plon)
        speed = norm180(pos_next[name] - pos_prev[name]) / 0.1
        info['daily_speed_deg'] = round(speed, 4)
        info['retrograde'] = speed < 0.0 and name not in ('太阳', '月亮')
        info['house'] = house_of_longitude(plon, cusps)
        if name in DIGNITIES:
            dig = [k for k, v in DIGNITIES[name].items() if info['sign'] in v]
            info['dignity'] = '/'.join(dig) if dig else '平'
        bodies_out[name] = info
        if name in ten_planets:
            s_idx = int(norm360(plon) // 30.0)
            elem_counts[ELEMENTS_BY_SIGN[s_idx]] += 1
            mod_counts[MODALITIES_BY_SIGN[s_idx]] += 1
            planet_signs[name] = info['sign']

    asc_info = houses_out['H1']
    mc_info = houses_out['H10']
    chart_ruler_trad = TRAD_RULERS[asc_info['sign']]
    chart_ruler_mod = MOD_RULERS[asc_info['sign']]

    # Major Aspects among planets + Chiron + North Node + ASC + MC
    aspect_points = {k: pos_now[k] for k in ten_planets + ['凯龙星', '北交点(真)']}
    aspect_points['上升(ASC)'] = cusps[0]
    aspect_points['中天(MC)'] = cusps[9]
    aspect_defs = [
        ('合相(0°)', 0.0, 8.0),
        ('六合(60°)', 60.0, 5.0),
        ('刑相(90°)', 90.0, 6.5),
        ('拱相(120°)', 120.0, 6.5),
        ('对冲(180°)', 180.0, 7.5),
    ]
    aspects = []
    keys = list(aspect_points.keys())
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            a, b = keys[i], keys[j]
            diff = abs(norm180(aspect_points[a] - aspect_points[b]))
            for aname, angle, max_orb in aspect_defs:
                orb = abs(diff - angle)
                if orb <= max_orb:
                    aspects.append({
                        'point_a': a,
                        'point_b': b,
                        'aspect': aname,
                        'orb_deg': round(orb, 2),
                    })
    aspects.sort(key=lambda x: x['orb_deg'])

    sun_house = bodies_out['太阳']['house']
    is_day_chart = sun_house in (7, 8, 9, 10, 11, 12)

    return {
        'julian_date_utc': round(jd, 6),
        'sect': '昼生盘(Day Chart)' if is_day_chart else '夜生盘(Night Chart)',
        'is_day_chart': is_day_chart,
        'ascendant': asc_info,
        'midheaven': mc_info,
        'chart_ruler_traditional': {
            'planet': chart_ruler_trad,
            'placement': bodies_out[chart_ruler_trad],
        },
        'chart_ruler_modern': {
            'planet': chart_ruler_mod,
            'placement': bodies_out[chart_ruler_mod],
        },
        'element_counts_10_planets': elem_counts,
        'modality_counts_10_planets': mod_counts,
        'dispositor_chain_traditional': trace_dispositors(planet_signs, TRAD_RULERS),
        'dispositor_chain_modern': trace_dispositors(planet_signs, MOD_RULERS),
        'houses_placidus': houses_out,
        'bodies': bodies_out,
        'major_aspects': aspects,
    }


def compute_timeline(birth_dt_str, lon, lat, max_age, tz_offset=8.0):
    bdt = parse_local_dt(birth_dt_str)
    jd0 = dt_to_jd(bdt, tz_offset)
    eph = compute_ephemeris(birth_dt_str, lon, lat, tz_offset)
    is_day = eph['is_day_chart']

    chaldean = ['太阳', '金星', '水星', '月亮', '土星', '木星', '火星']
    if is_day:
        seq = [
            ('太阳', 10), ('金星', 8), ('水星', 13), ('月亮', 9),
            ('土星', 11), ('木星', 12), ('火星', 7), ('北交点', 3), ('南交点', 2),
        ]
    else:
        seq = [
            ('月亮', 9), ('土星', 11), ('木星', 12), ('火星', 7),
            ('太阳', 10), ('金星', 8), ('水星', 13), ('北交点', 3), ('南交点', 2),
        ]

    def add_years(dt_obj, yrs):
        return dt_obj + datetime.timedelta(days=yrs * 365.2425)

    firdaria = []
    cur_age = 0.0
    for ruler, span in seq:
        if cur_age >= max_age:
            break
        m_start = add_years(bdt, cur_age)
        m_end = add_years(bdt, cur_age + span)
        subs = []
        if ruler in chaldean:
            start_idx = chaldean.index(ruler)
            sub_span = span / 7.0
            for k in range(7):
                s_ruler = chaldean[(start_idx + k) % 7]
                s_a0 = cur_age + k * sub_span
                s_a1 = cur_age + (k + 1) * sub_span
                subs.append({
                    'sub_ruler': f'{ruler}-{s_ruler}',
                    'age_range': f'{s_a0:.1f}~{s_a1:.1f}',
                    'date_range': f"{add_years(bdt, s_a0).strftime('%Y-%m')} ~ {add_years(bdt, s_a1).strftime('%Y-%m')}",
                })
        firdaria.append({
            'major_ruler': ruler,
            'years': span,
            'age_range': f'{int(cur_age)}~{int(cur_age + span)}',
            'date_range': f"{m_start.strftime('%Y-%m')} ~ {m_end.strftime('%Y-%m')}",
            'sub_periods': subs,
        })
        cur_age += span

    # Secondary Progressions (1 solar day = 1 year of life)
    sp_events = []
    prev_pos = all_planet_longitudes_raw(jd0)
    prev_speeds = {}
    p_m = all_planet_longitudes_raw(jd0 - 0.05)
    p_p = all_planet_longitudes_raw(jd0 + 0.05)
    for pname in ('水星', '金星', '火星'):
        prev_speeds[pname] = norm180(p_p[pname] - p_m[pname]) / 0.1

    for age in range(1, int(max_age) + 1):
        jd_sp = jd0 + float(age)
        cur_pos = all_planet_longitudes_raw(jd_sp)
        c_m = all_planet_longitudes_raw(jd_sp - 0.05)
        c_p = all_planet_longitudes_raw(jd_sp + 0.05)
        cal_year = bdt.year + age

        # Progressed Sun sign ingress
        if int(cur_pos['太阳'] // 30.0) != int(prev_pos['太阳'] // 30.0):
            new_sign = SIGNS_ZH[int(cur_pos['太阳'] // 30.0)]
            sp_events.append({
                'age': age,
                'year': cal_year,
                'event': f'次限太阳换入{new_sign}',
            })

        # Progressed inner planet stations
        for pname in ('水星', '金星', '火星'):
            spd = norm180(c_p[pname] - c_m[pname]) / 0.1
            if prev_speeds[pname] < 0.0 <= spd:
                sp_events.append({
                    'age': age,
                    'year': cal_year,
                    'event': f'次限{pname}停滞转顺行 ({format_sign_pos(cur_pos[pname])["formatted"]})',
                })
            elif prev_speeds[pname] >= 0.0 > spd:
                sp_events.append({
                    'age': age,
                    'year': cal_year,
                    'event': f'次限{pname}停滞转逆行 ({format_sign_pos(cur_pos[pname])["formatted"]})',
                })
            prev_speeds[pname] = spd

        # Progressed New Moon / Full Moon
        prev_diff = norm360(prev_pos['月亮'] - prev_pos['太阳'])
        cur_diff = norm360(cur_pos['月亮'] - cur_pos['太阳'])
        if prev_diff > 300.0 and cur_diff < 60.0:
            sp_events.append({
                'age': age,
                'year': cal_year,
                'event': f'次限新月 ({format_sign_pos(cur_pos["月亮"])["sign"]})',
            })
        elif prev_diff < 180.0 <= cur_diff:
            sp_events.append({
                'age': age,
                'year': cal_year,
                'event': f'次限满月 ({format_sign_pos(cur_pos["月亮"])["sign"]})',
            })

        prev_pos = cur_pos

    return {
        'sect': eph['sect'],
        'firdaria_periods': firdaria,
        'secondary_progression_milestones': sp_events,
    }


def write_output(data, output_file):
    try:
        parent = os.path.dirname(os.path.abspath(output_file))
        if parent:
            os.makedirs(parent, exist_ok=True)
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f'Success! Data written to: {output_file}')
    except (OSError, TypeError) as e:
        print(f'Error writing to file {output_file}: {e}', file=sys.stderr)
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='Astronomical, Astrological, and True Solar Time CLI for smskill'
    )
    subparsers = parser.add_subparsers(dest='command', required=True)

    # geocode
    p_geo = subparsers.add_parser('geocode', help='Resolve birthplace coordinates')
    p_geo.add_argument('--place', required=True, help='Birthplace string (e.g. 湖北省武汉市)')
    p_geo.add_argument('--limit', type=int, required=True, help='Max results to return (required)')
    p_geo.add_argument('--output', required=True, help='Output JSON file path')

    # calibrate
    p_cal = subparsers.add_parser('calibrate', help='Compute True Solar Time and shichen boundary')
    p_cal.add_argument('--birth-dt', required=True, help='Beijing Time YYYY-MM-DD HH:MM')
    p_cal.add_argument('--lon', type=float, required=True, help='East longitude in degrees')
    p_cal.add_argument('--ref-date', required=True, help='Current reference date YYYY-MM-DD')
    p_cal.add_argument('--output', required=True, help='Output JSON file path')

    # ephemeris
    p_eph = subparsers.add_parser('ephemeris', help='Compute planets, Chiron, houses, and dispositors')
    p_eph.add_argument('--birth-dt', required=True, help='Beijing Time YYYY-MM-DD HH:MM')
    p_eph.add_argument('--lon', type=float, required=True, help='East longitude in degrees')
    p_eph.add_argument('--lat', type=float, required=True, help='North latitude in degrees')
    p_eph.add_argument('--output', required=True, help='Output JSON file path')

    # timeline
    p_tl = subparsers.add_parser('timeline', help='Compute Firdaria and Secondary Progressions')
    p_tl.add_argument('--birth-dt', required=True, help='Beijing Time YYYY-MM-DD HH:MM')
    p_tl.add_argument('--lon', type=float, required=True, help='East longitude in degrees')
    p_tl.add_argument('--lat', type=float, required=True, help='North latitude in degrees')
    p_tl.add_argument('--max-age', type=int, required=True, help='Maximum age to project (required)')
    p_tl.add_argument('--output', required=True, help='Output JSON file path')

    # audit (combined pipeline)
    p_aud = subparsers.add_parser('audit', help='Run calibrate + ephemeris + timeline into one JSON')
    p_aud.add_argument('--birth-dt', required=True, help='Beijing Time YYYY-MM-DD HH:MM')
    p_aud.add_argument('--lon', type=float, required=True, help='East longitude in degrees')
    p_aud.add_argument('--lat', type=float, required=True, help='North latitude in degrees')
    p_aud.add_argument('--ref-date', required=True, help='Current reference date YYYY-MM-DD')
    p_aud.add_argument('--max-age', type=int, required=True, help='Maximum age to project (required)')
    p_aud.add_argument('--output', required=True, help='Output JSON file path')

    args = parser.parse_args()
    try:
        if args.command == 'geocode':
            data = NominatimGeocoder().search(args.place, args.limit)
        elif args.command == 'calibrate':
            data = compute_calibrate(args.birth_dt, args.lon, args.ref_date)
        elif args.command == 'ephemeris':
            data = compute_ephemeris(args.birth_dt, args.lon, args.lat)
        elif args.command == 'timeline':
            data = compute_timeline(args.birth_dt, args.lon, args.lat, args.max_age)
        elif args.command == 'audit':
            data = {
                'calibration': compute_calibrate(args.birth_dt, args.lon, args.ref_date),
                'ephemeris': compute_ephemeris(args.birth_dt, args.lon, args.lat),
                'timeline': compute_timeline(args.birth_dt, args.lon, args.lat, args.max_age),
            }
        else:
            raise RuntimeError(f'Unknown subcommand: {args.command}')
    except (RateLimitError, RuntimeError, ValueError) as err:
        print(f'Error: {err}', file=sys.stderr)
        sys.exit(1)

    write_output(data, args.output)


if __name__ == '__main__':
    main()
