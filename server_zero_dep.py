"""
========================================================================================
 SERVIDOR MÓVIL STANDALONE CERO-DEPENDENCIAS (ZERO-DEPENDENCIES FOR ANDROID/TERMUX)
========================================================================================
No requiere 'pip install', no requiere SSL de pip, no requiere pandas ni flask.
Funciona al 100% con las librerías nativas estándar de Python:
 (http.server, urllib.request, re, json, csv, datetime, math).
Inicia en 0.1 segundos en cualquier Android o PC sin instalar ningún paquete.
========================================================================================
"""

import os
import sys
import json
import csv
import re
import datetime
import time
import threading
import urllib.request
from http.server import HTTPServer, ThreadingHTTPServer, SimpleHTTPRequestHandler

this_file = os.path.abspath(__file__)
this_dir = os.path.dirname(this_file)

# Detección inteligente y flexible de ROOT_DIR
if os.path.exists(os.path.join(this_dir, "data_vz")) or os.path.exists(os.path.join(this_dir, "config.py")):
    ROOT_DIR = this_dir
elif os.path.exists(os.path.join(this_dir, "..", "data_vz")) or os.path.exists(os.path.join(this_dir, "..", "config.py")):
    ROOT_DIR = os.path.abspath(os.path.join(this_dir, ".."))
elif os.path.exists(os.path.join(this_dir, "sniper", "data_vz")):
    ROOT_DIR = os.path.abspath(os.path.join(this_dir, "sniper"))
else:
    ROOT_DIR = this_dir

# Detección inteligente de STATIC_DIR
if os.path.exists(os.path.join(ROOT_DIR, "app_movil", "static")):
    STATIC_DIR = os.path.join(ROOT_DIR, "app_movil", "static")
elif os.path.exists(os.path.join(this_dir, "static")):
    STATIC_DIR = os.path.join(this_dir, "static")
elif os.path.exists(os.path.join(ROOT_DIR, "static")):
    STATIC_DIR = os.path.join(ROOT_DIR, "static")
else:
    STATIC_DIR = ROOT_DIR

print(f"[*] Directorio raíz detectado: {ROOT_DIR}")
print(f"[*] Carpeta web estática: {STATIC_DIR}")

# Cargar configuraciones de ruletas
CONFIG_PATH = os.path.join(ROOT_DIR, "config.py")
STATE_PATH = os.path.join(ROOT_DIR, "state_nuevas_ruletas.json")
LEDGER_PATH = os.path.join(ROOT_DIR, "ledger_nuevas_ruletas.csv")

# Parámetros del sistema
FIXED_STAKE_UNIT = 1.00
DEFAULT_BANKROLL = 200.0
QUARANTINE_MISSES = 0

RULETAS = {
    "Lotto Gato": {
        "file": os.path.join(ROOT_DIR, "lotto_gato.csv"),
        "title": "Lotto Gato",
        "lags": [18, 38, 14],
        "target_streaks": [1, 2, 5, 6],
        "wr_optimos": [1, 2, 5, 6],
        "rec_w": 4,
        "excl_today": True,
        "excl_24h": False,
        "dpd": 10,
        "close_hora": "7:10 PM",
        "k_cap": 3,
        "anti_clustering": False,
        "blacklist": [],
        "markov_snipers": {"14": "0", "27": "15", "3": "7"},
        "mirror_pairs": {},
        "payout": 30.0,
        "emoji": "🐱"
    },
    "Loto Chaima": {
        "file": os.path.join(ROOT_DIR, "loto_chaima.csv"),
        "title": "Loto Chaima",
        "lags": [49, 41, 35, 56, 61, 66, 71, 76],
        "wf_window": 1000,
        "wf_pool": 150,
        "wf_k_sel": 8,
        "target_streaks": [0, 1, 2, 3, 4, 5, 6],
        "wr_optimos": [0, 1, 2, 3, 4, 5, 6],
        "rec_w": 4,
        "excl_today": True,
        "excl_24h": True,
        "dpd": 12,
        "close_hora": "7:00 PM",
        "k_cap": 5,
        "anti_clustering": False,
        "blacklist": [],
        "markov_snipers": {"49": "15", "26": "6", "17": "42", "11": "52", "47": "53", "55": "0"},
        "mirror_pairs": {},
        "payout": 60.0,
        "emoji": "🏹"
    },
    "Guacharo Activo": {
        "file": os.path.join(ROOT_DIR, "data_vz", "guacharo_activo_2anios.csv"),
        "title": "Guacharo",
        "lags": [25, 15, 63, 41, 21, 27, 14, 58],
        "wf_window": 1000,
        "wf_pool": 150,
        "wf_k_sel": 8,
        "target_streaks": [1, 2, 3, 4, 6, 7, 8, 9],
        "wr_optimos": [1, 2, 3, 4, 6, 7, 8, 9],
        "rec_w": 4,
        "excl_today": True,
        "excl_24h": True,
        "dpd": 12,
        "close_hora": "7:00 PM",
        "k_cap": 5,
        "anti_clustering": False,
        "blacklist": ["75"],
        "markov_snipers": {"8": "67", "48": "33", "29": "2", "16": "39", "11": "63", "37": "15"},
        "mirror_pairs": {},
        "payout": 60.0,
        "emoji": "🦇"
    },
    "Gatazo": {
        "file": os.path.join(ROOT_DIR, "gatazo.csv"),
        "title": "Gatazo",
        "lags": [35, 9, 20, 42, 47, 52, 57, 62],
        "target_streaks": [1, 2, 4, 7, 9, 10],
        "wr_optimos": [1, 2, 4, 7, 9, 10],
        "rec_w": 4,
        "excl_today": True,
        "excl_24h": False,
        "dpd": 10,
        "close_hora": "7:40 PM",
        "k_cap": 5,
        "anti_clustering": False,
        "blacklist": ["11"],
        "markov_snipers": {"30": "63", "48": "21", "23": "42"},
        "mirror_pairs": {},
        "payout": 60.0,
        "emoji": "🐯"
    },
    "Monje Millonario": {
        "file": os.path.join(ROOT_DIR, "monje_millonario.csv"),
        "title": "Monje Millonario",
        "lags": [24, 42, 48, 31, 36, 41, 46, 51],
        "target_streaks": [0, 1, 2, 3, 4, 6, 7, 10],
        "wr_optimos": [0, 1, 2, 3, 4, 6, 7, 10],
        "rec_w": 4,
        "excl_today": True,
        "excl_24h": True,
        "dpd": 12,
        "close_hora": "7:05 PM",
        "k_cap": 5,
        "anti_clustering": False,
        "blacklist": ["75"],
        "markov_snipers": {},
        "mirror_pairs": {},
        "payout": 60.0,
        "emoji": "🧘‍♂️"
    },
    "Granja Millonaria - Granjazo": {
        "file": os.path.join(ROOT_DIR, "granja_millonaria_granjazo.csv"),
        "title": "Granjazo",
        "lags": [45, 26, 15],
        "target_streaks": [0, 1, 2, 3],
        "wr_optimos": [0, 1, 2, 3],
        "rec_w": 4,
        "excl_today": True,
        "excl_24h": False,
        "dpd": 10,
        "close_hora": "8:30 PM",
        "k_cap": 5,
        "anti_clustering": False,
        "blacklist": [],
        "markov_snipers": {},
        "mirror_pairs": {},
        "payout": 60.0,
        "emoji": "🚜"
    }
}

ANIMALS_MASTER = {
    "0": "DELFÍN", "00": "BALLENA", "1": "CARNERO", "2": "TORO", "3": "CIEMPIÉS",
    "4": "ALACRÁN", "5": "LEÓN", "6": "RANA", "7": "PERICO", "8": "RATÓN",
    "9": "ÁGUILA", "10": "TIGRE", "11": "GATO", "12": "CABALLO", "13": "MONO",
    "14": "PALOMA", "15": "ZORRO", "16": "OSO", "17": "PAVO", "18": "BURRO",
    "19": "CHIVO", "20": "COCHINO", "21": "GALLO", "22": "CAMELLO", "23": "CEBRA",
    "24": "IGUANA", "25": "GALLINA", "26": "VACA", "27": "PERRO", "28": "ZAMURO",
    "29": "ELEFANTE", "30": "CAIMÁN", "31": "LAPA", "32": "ARDILLA", "33": "PESCADO",
    "34": "VENADO", "35": "JIRAFA", "36": "CULEBRA", "37": "TORTUGA", "38": "BÚFALO",
    "39": "LECHUZA", "40": "AVISPA", "41": "CANGURO", "42": "TUCÁN", "43": "MARIPOSA",
    "44": "CHIGÜIRE", "45": "GARZA", "46": "PUMA", "47": "PAVO REAL", "48": "PUERCOESPÍN",
    "49": "PEREZA", "50": "CANARIO", "51": "PELICANO", "52": "PULPO", "53": "CARACOL",
    "54": "GRILLO", "55": "OSO HORMIGUERO", "56": "TIBURÓN", "57": "PATO", "58": "HORMIGA",
    "59": "PANTERA", "60": "CAMALEÓN", "61": "COLIBRÍ", "62": "CACHICAMO", "63": "CANGREJO",
    "64": "GAVILÁN", "65": "ARAÑA", "66": "LOBO", "67": "AVESTRUZ", "68": "JAGUAR",
    "69": "CONEJO", "70": "BISONTE", "71": "GUACAMAYA", "72": "GORILA", "73": "HIPOPÓTAMO",
    "74": "TURPIAL", "75": "CODORNIZ", "76": "MANTIS"
}


def read_csv_series(fpath):
    """Lee un CSV de ruleta devolviendo una lista de diccionarios con fecha, hora, numero y animal."""
    rows = []
    if not os.path.exists(fpath):
        return rows
    try:
        with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
            reader = csv.reader(f)
            header = next(reader, None)
            if not header:
                return rows
            h_map = {col.strip().lower(): idx for idx, col in enumerate(header)}
            f_idx = h_map.get("fecha", 0)
            h_idx = h_map.get("hora", 1)
            n_idx = h_map.get("numero", 2)
            a_idx = h_map.get("animal", 3)
            
            for r in reader:
                if len(r) > max(f_idx, h_idx, n_idx):
                    raw_n = str(r[n_idx]).strip()
                    num = raw_n if raw_n in ("00", "0") else (raw_n.lstrip("0") or "0")
                    anim = str(r[a_idx]).strip() if len(r) > a_idx else ""
                    rows.append({
                        "fecha": str(r[f_idx]).strip(),
                        "hora": str(r[h_idx]).strip(),
                        "numero": num,
                        "animal": anim
                    })
        try:
            rows.sort(key=lambda x: (x.get("fecha", ""), parse_hora_to_minutes(x.get("hora", ""))))
        except Exception:
            pass
    except Exception as e:
        print(f"Error leyendo {fpath}: {e}")
    return rows


def get_ruleta_filepath(r_name):
    """Localiza el archivo CSV real sin importar cómo se haya descomprimido en el celular."""
    cfg = RULETAS[r_name]
    fname = os.path.basename(cfg["file"])
    candidates = [
        cfg["file"],
        os.path.join(ROOT_DIR, "data_vz", fname),
        os.path.join(ROOT_DIR, fname),
        os.path.join(this_dir, "data_vz", fname),
        os.path.join(this_dir, "sniper", "data_vz", fname),
        os.path.join(this_dir, "..", "data_vz", fname),
        os.path.join(this_dir, fname),
        os.path.join(this_dir, "sniper", fname),
    ]
    for c in candidates:
        if os.path.exists(c) and os.path.getsize(c) > 0:
            return c
    return cfg["file"]


def calcular_peso_agente_pure(r_name, streak, trigger_miss):
    """Agente evaluador por ruleta: devuelve (peso_1_10, label_corto)."""
    cfg = RULETAS.get(r_name, {})
    payout = cfg.get("payout", 30)
    wr_optimos = cfg.get("wr_optimos", [1])

    # Dim 1 - Posicion en racha (0-4 pts)
    if streak in wr_optimos:
        s_racha = 4
    elif streak <= 1:
        s_racha = 3
    elif streak <= 5:
        s_racha = 2
    elif streak <= 20:
        s_racha = 1
    else:
        s_racha = 0

    # Dim 2 - Factor de payout (0-3 pts)
    s_payout = 3 if payout >= 60 else (2 if payout >= 40 else 1)

    # Dim 3 - Rebote post-misses
    if trigger_miss == 0:
        s_miss = 3
    elif trigger_miss <= 2:
        s_miss = 2
    elif trigger_miss <= 5:
        s_miss = 1
    else:
        s_miss = 0

    total = min(10, max(1, s_racha + s_payout + s_miss))
    return total, f"P:{total}/10"


def _select_lag_candidates(nums, idx, active_lags, excl_set, k_cap):
    """Selecciona candidatos únicos por prioridad de lags excluyendo filtros activos."""
    cands = []
    for l in active_lags:
        if idx >= l:
            x = nums[idx - l]
            if x not in excl_set and x not in cands:
                cands.append(x)
                if k_cap and len(cands) == k_cap:
                    break
    return cands


def get_current_streaks(r_name):
    cfg = RULETAS[r_name]
    fpath = get_ruleta_filepath(r_name)
    rows = read_csv_series(fpath)
    if len(rows) < 40:
        return 0, 0, {}

    nums = [r["numero"] for r in rows]
    animals = {r["numero"]: r["animal"] for r in rows}
    dates = [r["fecha"] for r in rows]
    N = len(nums)

    lags = cfg["lags"]
    rec_w = cfg["rec_w"]
    excl_today = cfg.get("excl_today", False)
    excl_24h = cfg.get("excl_24h", False)
    dpd = cfg.get("dpd", 12)
    k_cap = cfg.get("k_cap", 0)
    use_anti = cfg["anti_clustering"]
    blacklist = set(cfg["blacklist"])
    target_streaks = cfg.get("target_streaks", [1])

    wf_window = cfg.get("wf_window", 0)
    wf_pool = cfg.get("wf_pool", 150)
    wf_k_sel = cfg.get("wf_k_sel", 8)
    wf_hits = [0] * (wf_pool + 1) if wf_window else None
    active_lags = list(lags)

    streak = 0
    trigger_misses = 0
    cur_d = None
    seen_today = set()
    prev_was_repeat = False

    min_k = max(max(lags) if lags else 0, rec_w, dpd if excl_24h else 0, 65) + 1
    if wf_window:
        min_k = max(min_k, 160)

    for i in range(N):
        if wf_hits is not None and i > 0:
            prev_i = i - 1
            prev_val = nums[prev_i]
            max_add = min(wf_pool, prev_i)
            for L in range(1, max_add + 1):
                if prev_val == nums[prev_i - L]:
                    wf_hits[L] += 1
            if i > wf_window:
                base_out = prev_i - wf_window
                for L in range(1, wf_pool + 1):
                    j_out = base_out + L
                    if j_out >= L and nums[j_out] == nums[j_out - L]:
                        wf_hits[L] -= 1

        actual = nums[i]
        d = dates[i]

        if d != cur_d:
            cur_d = d
            seen_today = set()
            prev_was_repeat = False
            if wf_hits is not None and i >= 200:
                w_start = max(0, i - wf_window)
                w_len = i - w_start
                m_l = min(wf_pool, w_len - 20)
                if m_l >= 10:
                    scores = [(-wf_hits[L] / max(1, i - (w_start + L)), L) for L in range(1, m_l + 1)]
                    scores.sort()
                    active_lags = [L for _, L in scores[:wf_k_sel]]

        if i >= min_k:
            excl_set = set(nums[max(0, i - rec_w) : i]) | blacklist
            if excl_today:
                excl_set |= seen_today
            if excl_24h and i >= dpd:
                excl_set.add(nums[i - dpd])

            cands_lag = _select_lag_candidates(nums, i, active_lags, excl_set, k_cap)
            skip_anti = bool(use_anti and prev_was_repeat)

            if cands_lag and not skip_anti:
                hit = (actual in cands_lag)
                if streak in target_streaks:
                    trigger_misses = 0 if hit else trigger_misses + 1
                streak = 0 if hit else streak + 1
            elif cands_lag and skip_anti:
                hit = (actual in cands_lag)
                streak = 0 if hit else streak + 1
                if streak in target_streaks:
                    trigger_misses += 1

        is_rep = (actual in seen_today)
        seen_today.add(actual)
        prev_was_repeat = is_rep

    # Actualizar ventana deslizante hasta N y detectar si el próximo sorteo pertenece al día en curso o mañana
    if wf_hits is not None and N > 0:
        prev_i = N - 1
        prev_val = nums[prev_i]
        max_add = min(wf_pool, prev_i)
        for L in range(1, max_add + 1):
            if prev_val == nums[prev_i - L]:
                wf_hits[L] += 1
        if N > wf_window:
            base_out = prev_i - wf_window
            for L in range(1, wf_pool + 1):
                j_out = base_out + L
                if j_out >= L and nums[j_out] == nums[j_out - L]:
                    wf_hits[L] -= 1

    last_date = dates[-1] if dates else ""
    last_row = rows[-1]
    today_str = datetime.date.today().strftime("%Y-%m-%d")
    close_min = parse_hora_to_minutes(cfg.get("close_hora", "7:00 PM"))
    last_min = parse_hora_to_minutes(last_row.get("hora", ""))
    next_is_new_day = (last_date < today_str) or (last_min >= close_min)

    if next_is_new_day:
        seen_today_now = set()
        if wf_hits is not None and N >= 200:
            w_start = max(0, N - wf_window)
            w_len = N - w_start
            m_l = min(wf_pool, w_len - 20)
            if m_l >= 10:
                scores = [(-wf_hits[L] / max(1, N - (w_start + L)), L) for L in range(1, m_l + 1)]
                scores.sort()
                active_lags = [L for _, L in scores[:wf_k_sel]]
    else:
        seen_today_now = set(seen_today)

    excl_now = set(nums[-rec_w:]) | blacklist
    if excl_today:
        excl_now |= seen_today_now
    if excl_24h and N >= dpd:
        excl_now.add(nums[-dpd])

    cands_lag_now = _select_lag_candidates(nums, N, active_lags, excl_now, k_cap)

    # Comprobar AntiCluster hoy
    day_nums = [nums[j] for j in range(N) if dates[j] == last_date]
    is_anti_blocked = bool(use_anti and len(day_nums) >= 2 and day_nums[-1] in day_nums[:-1])

    last_str = f"#{last_row['numero']} {last_row['animal']} ({last_row['hora']})"
    last_num_str = str(last_row["numero"]).strip()

    # Comprobar Markov Sniper & Espejo Sniper
    is_markov = False
    is_mirror = False
    markov_snipers = cfg.get("markov_snipers", {})
    mirror_pairs = cfg.get("mirror_pairs", {})

    if last_num_str in markov_snipers:
        target_num = str(markov_snipers[last_num_str]).strip()
        if target_num not in excl_now:
            is_markov = True
            cands = [target_num]
            anim_name = ANIMALS_MASTER.get(target_num, animals.get(target_num, "OBJETIVO"))
            cands_formatted = [{"numero": target_num, "animal": anim_name}]
        else:
            cands = cands_lag_now if not is_anti_blocked else []
            cands_formatted = [{"numero": c, "animal": ANIMALS_MASTER.get(c, animals.get(c, ""))} for c in cands]
    elif last_num_str in mirror_pairs and not cands_lag_now:
        target_num = str(mirror_pairs[last_num_str]).strip()
        if target_num not in excl_now:
            is_mirror = True
            cands = [target_num]
            anim_name = ANIMALS_MASTER.get(target_num, animals.get(target_num, "ESPEJO"))
            cands_formatted = [{"numero": target_num, "animal": anim_name}]
        else:
            cands = cands_lag_now if not is_anti_blocked else []
            cands_formatted = [{"numero": c, "animal": ANIMALS_MASTER.get(c, animals.get(c, ""))} for c in cands]
    else:
        cands = cands_lag_now if not is_anti_blocked else []
        cands_formatted = [{"numero": c, "animal": ANIMALS_MASTER.get(c, animals.get(c, ""))} for c in cands]

    return streak, trigger_misses, {
        "cands": cands_formatted,
        "is_markov": is_markov,
        "is_mirror": is_mirror,
        "is_anti_blocked": is_anti_blocked,
        "active_lags": active_lags,
        "last_str": last_str,
        "last_num": last_row["numero"],
        "last_animal": last_row["animal"],
        "last_hora": last_row["hora"]
    }


def normalize_hora_scraper(h_str):
    if not h_str:
        return ""
    h_str = h_str.strip().upper()
    m = re.match(r'^0?(\d{1,2}):(\d{2})\s*(AM|PM)?$', h_str)
    if m:
        hh, mm, ampm = m.groups()
        if ampm:
            return f"{int(hh)}:{mm} {ampm}"
        return f"{int(hh)}:{mm}"
    return h_str


def parse_hora_to_minutes(hora_str):
    try:
        parts = str(hora_str).strip().split()
        hm = parts[0].split(':')
        h = int(hm[0])
        m = int(hm[1])
        ampm = parts[1].upper() if len(parts) > 1 else ''
        if ampm == 'PM' and h < 12:
            h += 12
        elif ampm == 'AM' and h == 12:
            h = 0
        return h * 60 + m
    except Exception:
        return 0


def normalize_num_scraper(raw_n):
    if raw_n is None:
        return None
    s = str(raw_n).strip()
    if s.lower() in ["none", "null", "", "-", "--"]:
        return None
    if s in ["00", "0"]:
        return s
    return s.lstrip("0") or "0"


def fetch_scraper_url(url, timeout=10):
    """Descarga URLs blindadas compatible con Android Termux (sin _ssl), Linux y Windows."""
    # 1. Intentar curl del sistema o curl_static (Requerido en Termux para evitar error <urlopen error unknown url type: https>)
    try:
        import subprocess
        curl_candidates = [
            "curl.exe" if sys.platform == "win32" else "curl",
            os.path.join(ROOT_DIR, "curl_static"),
            os.path.join(STATIC_DIR, "curl_static"),
            "curl_static",
            "./curl_static"
        ]
        ua = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        for c_cmd in curl_candidates:
            try:
                if os.path.exists(c_cmd) and sys.platform != "win32":
                    try:
                        os.chmod(c_cmd, 0o755)
                    except Exception:
                        pass
                cmd = [c_cmd, "-k", "-s", "-L", "--max-time", str(timeout), "-A", ua, url]
                p = subprocess.run(cmd, capture_output=True, timeout=timeout + 2)
                if p.stdout and len(p.stdout) > 20:
                    return p.stdout.decode('utf-8', errors='ignore')
            except Exception:
                continue
    except Exception:
        pass

    # 2. Fallback urllib nativo (para PC o entornos con módulo _ssl funcional)
    try:
        import urllib.request
        import ssl
        ctx = ssl.create_default_context()
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,application/json,*/*;q=0.8',
            'Accept-Language': 'es-ES,es;q=0.9,en;q=0.8'
        }
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as r:
            return r.read().decode('utf-8', errors='ignore')
    except Exception:
        return ""


def parse_tuazar_results_pure():
    """Descarga los resultados en vivo desde fuentes primarias blindadas (TripleGato API + ResultadosVenezuela).
    Mantiene el nombre para compatibilidad absoluta con todos los módulos y llamadas existentes."""
    extracted = {k: [] for k in RULETAS}
    today_iso = datetime.date.today().strftime("%Y-%m-%d")
    yest_iso = (datetime.date.today() - datetime.timedelta(days=1)).strftime("%Y-%m-%d")
    dates = [yest_iso, today_iso]

    # 1. TripleGato API (Lotto Gato y Gatazo)
    tg_map = [
        ("res-gato", "Lotto Gato"),
        ("res-gatazo", "Gatazo")
    ]
    for endpoint, ruleta_name in tg_map:
        for d_str in dates:
            url = f"https://triplegato.com/api/{endpoint}?fecha={d_str}"
            body = fetch_scraper_url(url, timeout=8)
            if not body:
                continue
            try:
                data = json.loads(body)
                if isinstance(data, list):
                    for item in data:
                        num = normalize_num_scraper(item.get("numero"))
                        if num is None:
                            continue
                        hora = normalize_hora_scraper(item.get("hora", ""))
                        anim = str(item.get("animal", "")).strip()
                        f_raw = str(item.get("fecha", "")).strip()
                        f_iso = d_str
                        if "/" in f_raw:
                            pts = f_raw.split("/")
                            if len(pts) == 3:
                                d, m, y = pts
                                f_iso = f"{y}-{int(m):02d}-{int(d):02d}"
                        extracted[ruleta_name].append({
                            "fecha": f_iso,
                            "hora": hora,
                            "numero": num,
                            "animal": anim,
                            "loteria": ruleta_name
                        })
            except Exception:
                pass

    # 2. ResultadosVenezuela (Loto Chaima, Monje Millonario, Guacharo Activo, Granjazo)
    rv_map = [
        ("loto-chaima", "Loto Chaima"),
        ("monje-millonario", "Monje Millonario"),
        ("guacharo-activo", "Guacharo Activo"),
        ("granjazo", "Granja Millonaria - Granjazo")
    ]
    meses_es = {
        'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4, 'mayo': 5, 'junio': 6,
        'julio': 7, 'agosto': 8, 'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12
    }
    card_pat = re.compile(
        r'card-time">\s*(\d{1,2}:\d{2}\s*(?:AM|PM|am|pm))\s*</div>.*?<div[^>]*>\s*(\d{1,2}|00)\s*</div>.*?<div[^>]*>\s*([A-Za-zÁÉÍÓÚáéíóúñÑ\s]+?)\s*</div>',
        re.DOTALL | re.IGNORECASE
    )

    for slug, ruleta_name in rv_map:
        url = f"https://resultadosvenezuela.com/lottery/{slug}"
        html = fetch_scraper_url(url, timeout=10)
        if not html:
            continue

        date_iso = today_iso
        m_d = re.search(r"(\d{1,2})\s+de\s+([A-Za-z]+)\s+de\s+(\d{4})", html, re.IGNORECASE)
        if m_d:
            d_num = int(m_d.group(1))
            m_name = m_d.group(2).lower()
            y_num = int(m_d.group(3))
            m_idx = meses_es.get(m_name, datetime.date.today().month)
            date_iso = f"{y_num}-{m_idx:02d}-{d_num:02d}"

        matches = card_pat.findall(html)
        for h_str, num_str, anim_str in matches:
            num = normalize_num_scraper(num_str)
            if num is None:
                continue
            hora = normalize_hora_scraper(h_str)
            anim = anim_str.strip()
            extracted[ruleta_name].append({
                "fecha": date_iso,
                "hora": hora,
                "numero": num,
                "animal": anim,
                "loteria": ruleta_name
            })

    # 3. Fallback a lottoresultados si Guacharo o Granjazo vienen vacíos
    if not extracted["Guacharo Activo"] or not extracted["Granja Millonaria - Granjazo"]:
        lr_map = [
            ("guacharo-activo", "Guacharo Activo"),
            ("el-granjazo-granja-millonaria", "Granja Millonaria - Granjazo")
        ]
        lr_pat = re.compile(
            r'result-item-time[^>]*>\s*(\d{1,2}:\d{2}\s*(?:AM|PM|am|pm))\s*</div>.*?<div[^>]*font-bold[^>]*>\s*(\d{1,2}|00)\s*</div>.*?<div[^>]*uppercase[^>]*>\s*([A-Za-zÁÉÍÓÚáéíóúñÑ\s]+?)\s*</div>',
            re.DOTALL | re.IGNORECASE
        )
        for slug, ruleta_name in lr_map:
            if extracted[ruleta_name]:
                continue
            url = f"https://www.lottoresultados.com/resultados/animalitos/{slug}"
            html = fetch_scraper_url(url, timeout=10)
            if not html:
                continue
            matches = lr_pat.findall(html)
            for h_str, num_str, anim_str in matches:
                num = normalize_num_scraper(num_str)
                if num is None:
                    continue
                extracted[ruleta_name].append({
                    "fecha": today_iso,
                    "hora": normalize_hora_scraper(h_str),
                    "numero": num,
                    "animal": anim_str.strip(),
                    "loteria": ruleta_name
                })

    # Ordenar cronológicamente ascendente de forma estricta
    for r_name in extracted:
        extracted[r_name].sort(key=lambda x: (x.get("fecha", ""), parse_hora_to_minutes(x.get("hora", ""))))

    return extracted


def get_ledger_write_path():
    for p in [LEDGER_PATH, os.path.join(this_dir, "ledger_nuevas_ruletas.csv"), os.path.join(ROOT_DIR, "ledger_nuevas_ruletas.csv")]:
        if os.path.exists(p):
            return p
    return LEDGER_PATH


def get_state_write_path():
    for p in [STATE_PATH, os.path.join(this_dir, "state_nuevas_ruletas.json"), os.path.join(ROOT_DIR, "state_nuevas_ruletas.json")]:
        if os.path.exists(p):
            return p
    return STATE_PATH


def load_state_pure():
    spath = get_state_write_path()
    if os.path.exists(spath):
        try:
            with open(spath, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {
        "bankroll": 232.0,
        "peak_bankroll": 240.0,
        "total_withdrawn": 734.0,
        "cycle_number": 5,
        "cycle_start_bankroll": 200.0,
        "pending_bets": {}
    }


def save_state_pure(state):
    spath = get_state_write_path()
    try:
        os.makedirs(os.path.dirname(os.path.abspath(spath)), exist_ok=True)
        tmp = spath + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(state, f, indent=2, ensure_ascii=False)
        os.replace(tmp, spath)
    except Exception as e:
        print(f"[-] Error guardando estado: {e}")


LEDGER_COLS = [
    "fecha", "hora", "ruleta", "candidatos", "cands_count", "zona_patron",
    "smart_mult", "stake_unit", "total_bet", "resultado", "condicion",
    "cobrado", "pnl", "saldo", "peak", "drawdown_pct"
]


def append_to_ledger_pure(row_dict):
    lpath = get_ledger_write_path()
    file_exists = os.path.exists(lpath) and os.path.getsize(lpath) > 0
    os.makedirs(os.path.dirname(os.path.abspath(lpath)), exist_ok=True)
    with open(lpath, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=LEDGER_COLS)
        if not file_exists:
            writer.writeheader()
        writer.writerow({c: row_dict.get(c, "") for c in LEDGER_COLS})


def update_csv_files_pure(live_data):
    """Actualiza los CSVs históricos de forma nativa sin pandas."""
    new_counts = {}
    for r_name, items in live_data.items():
        if not items:
            new_counts[r_name] = 0
            continue
        fpath = get_ruleta_filepath(r_name)

        existing_rows = read_csv_series(fpath)
        existing_keys = {f"{r['fecha']}_{r['hora']}" for r in existing_rows}

        added = 0
        new_to_append = []
        for it in items:
            k = f"{it['fecha']}_{it['hora']}"
            if k not in existing_keys:
                new_to_append.append(it)
                existing_keys.add(k)
                added += 1

        if new_to_append:
            file_exists = os.path.exists(fpath) and os.path.getsize(fpath) > 0
            os.makedirs(os.path.dirname(os.path.abspath(fpath)), exist_ok=True)
            with open(fpath, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                if not file_exists:
                    writer.writerow(["fecha", "dia", "hora", "numero", "animal", "loteria"])
                for it in new_to_append:
                    writer.writerow([it["fecha"], "", it["hora"], it["numero"], it["animal"], r_name])

        new_counts[r_name] = added
    return new_counts


def evaluate_and_update_all_pure(live_data):
    """
    1. Para cada ruleta, identifica los sorteos nuevos y los ordena cronológicamente.
    2. Procesa cada sorteo nuevo secuencialmente:
       a. Si había una apuesta pendiente para esa ruleta, la evalúa contra el sorteo.
          - Calcula PnL, actualiza bankroll/peak, y anota en ledger_nuevas_ruletas.csv.
          - Remueve la apuesta pendiente evaluada.
       b. Incorpora inmediatamente el sorteo a su CSV histórico en disco.
       c. Recalcula la racha e indicadores en vivo de esa ruleta.
       d. Si califica para disparar en el siguiente sorteo, registra una nueva pending_bet.
          (Permitiendo que si el lote trae más sorteos posteriores, el siguiente sorteo la evalúe).
       e. Si no califica, limpia cualquier pending_bet.
    3. Persiste el estado actualizado (bankroll, peak, pending_bets finales).
    """
    state = load_state_pure()
    if "pending_bets" not in state:
        state["pending_bets"] = {}
    bankroll = float(state.get("bankroll", 232.0))
    peak = float(state.get("peak_bankroll", max(240.0, bankroll)))
    color_bubbles = get_30d_color_bubbles(30)

    new_counts = {}

    for r_name, items in live_data.items():
        if r_name not in RULETAS:
            continue
        cfg = RULETAS[r_name]
        fpath = get_ruleta_filepath(r_name)
        existing_rows = read_csv_series(fpath)
        existing_keys = {f"{r['fecha']}_{r['hora']}" for r in existing_rows}

        new_to_append = []
        for it in (items or []):
            k = f"{it['fecha']}_{it['hora']}"
            if k not in existing_keys:
                new_to_append.append(it)
                existing_keys.add(k)

        new_counts[r_name] = len(new_to_append)
        if not new_to_append:
            continue

        # Orden cronológico estricto del lote
        new_to_append.sort(key=lambda x: (x.get("fecha", ""), parse_hora_to_minutes(x.get("hora", ""))))

        for it in new_to_append:
            salido_num = str(it.get("numero", "")).strip()
            salido_anim = str(it.get("animal", "")).strip()
            fecha_res = str(it.get("fecha", "")).strip()
            hora_res = str(it.get("hora", "")).strip()

                        # A. Evaluar apuesta pendiente si existía para esta ruleta
            if r_name in state["pending_bets"]:
                bet = state["pending_bets"].pop(r_name)
                # Si la apuesta fue generada en un día anterior, se descarta (caducada por cierre de jornada)
                bet_date = bet.get("created_at", "").split(" ")[0]
                if bet_date and bet_date < fecha_res:
                    print(f"[*] ⚠️ Apuesta pendiente caducada descartada para {r_name} (creada {bet_date}, sorteo {fecha_res})")
                    continue
                cands = [str(c) for c in bet.get("candidatos", [])]
                hit = (salido_num in cands)
                stake_unit = float(bet.get("stake_unit", FIXED_STAKE_UNIT))
                payout = float(bet.get("payout", cfg.get("payout", 30.0)))
                total_bet = float(bet.get("total_stake", len(cands) * stake_unit))

                cobrado = round(stake_unit * payout, 2) if hit else 0.0
                pnl = round(cobrado - total_bet, 2)
                bankroll = round(bankroll + pnl, 2)
                peak = max(peak, bankroll)
                dd_pct = ((peak - bankroll) / peak * 100.0) if peak > 0 else 0.0

                row_dict = {
                    "fecha": fecha_res,
                    "hora": hora_res,
                    "ruleta": r_name,
                    "candidatos": bet.get("candidatos_str", ", ".join(cands)),
                    "cands_count": bet.get("total_cands", len(cands)),
                    "zona_patron": bet.get("smart_label", "Canasta Rezagados"),
                    "smart_mult": 1.0,
                    "stake_unit": stake_unit,
                    "total_bet": total_bet,
                    "resultado": f"[{salido_num}] {salido_anim}",
                    "condicion": "🟢 GANADA" if hit else "🔴 PERDIDA",
                    "cobrado": cobrado,
                    "pnl": pnl,
                    "saldo": bankroll,
                    "peak": peak,
                    "drawdown_pct": round(dd_pct, 2)
                }
                append_to_ledger_pure(row_dict)
                print(f"[+] 🎯 JUGADA REGISTRADA AUTOMÁTICAMENTE: {r_name} {hora_res} -> {row_dict['condicion']} (PnL: {pnl})")

            # B. Escribir inmediatamente el sorteo a su CSV histórico
            os.makedirs(os.path.dirname(os.path.abspath(fpath)), exist_ok=True)
            file_exists = os.path.exists(fpath) and os.path.getsize(fpath) > 0
            with open(fpath, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                if not file_exists:
                    writer.writerow(["fecha", "dia", "hora", "numero", "animal", "loteria"])
                writer.writerow([it["fecha"], "", it["hora"], it["numero"], it["animal"], r_name])
                f.flush()

            # C. Recalcular estado y racha tras haber incorporado este sorteo
            stk, miss, info = get_current_streaks(r_name)
            is_markov = info.get("is_markov", False)
            is_mirror = info.get("is_mirror", False)
            is_anti = info.get("is_anti_blocked", False)
            cands = info.get("cands", [])
            target_streaks = cfg.get("target_streaks", [1])

            is_quar = bool(QUARANTINE_MISSES > 0 and miss >= QUARANTINE_MISSES)

            # D. Si califica para disparar en el siguiente sorteo, registrar señal pendiente
            if ((stk in target_streaks or is_markov or is_mirror) and not is_anti and not is_quar):
                if cands:
                    cands_nums = [str(c["numero"]) for c in cands]
                    p_ag, p_lbl = calcular_peso_agente_pure(r_name, stk, miss)
                    cands_str = ", ".join([f"#{c['numero']} {c['animal']} [{p_lbl}]" for c in cands])
                    cost = round(len(cands) * FIXED_STAKE_UNIT, 2)
                    premio = round(FIXED_STAKE_UNIT * cfg["payout"], 2)
                    state["pending_bets"][r_name] = {
                        "ruleta": r_name,
                        "candidatos": cands_nums,
                        "candidatos_str": cands_str,
                        "total_cands": len(cands),
                        "stake_unit": FIXED_STAKE_UNIT,
                        "total_stake": cost,
                        "posible_premio": premio,
                        "payout": cfg["payout"],
                        "peso_agente": p_ag,
                        "peso_label": p_lbl,
                        "smart_label": f"⚡ Markov Sniper [{p_lbl}]" if is_markov else (f"🪞 Espejo Directo [{p_lbl}]" if is_mirror else f"🎯 Canasta Rezagados [{p_lbl}]"),
                        "last_salido_str": info.get("last_str", "---"),
                        "created_at": datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")
                    }
                    print(f"[*] 🚨 NUEVA SEÑAL REGISTRADA PARA COMPRA: {r_name} -> {cands_str} (${cost} USD)")
            else:
                if r_name in state["pending_bets"]:
                    del state["pending_bets"][r_name]

    # Reevaluación final para ruletas que no recibieron sorteos nuevos en este ciclo
    for r_name, cfg in RULETAS.items():
        if new_counts.get(r_name, 0) == 0:
            stk, miss, info = get_current_streaks(r_name)
            is_markov = info.get("is_markov", False)
            is_mirror = info.get("is_mirror", False)
            is_anti = info.get("is_anti_blocked", False)
            cands = info.get("cands", [])
            target_streaks = cfg.get("target_streaks", [1])
            is_quar = bool(QUARANTINE_MISSES > 0 and miss >= QUARANTINE_MISSES)

            if ((stk in target_streaks or is_markov or is_mirror) and not is_anti and not is_quar):
                if cands and r_name not in state["pending_bets"]:
                    cands_nums = [str(c["numero"]) for c in cands]
                    p_ag, p_lbl = calcular_peso_agente_pure(r_name, stk, miss)
                    cands_str = ", ".join([f"#{c['numero']} {c['animal']} [{p_lbl}]" for c in cands])
                    cost = round(len(cands) * FIXED_STAKE_UNIT, 2)
                    premio = round(FIXED_STAKE_UNIT * cfg["payout"], 2)
                    state["pending_bets"][r_name] = {
                        "ruleta": r_name,
                        "candidatos": cands_nums,
                        "candidatos_str": cands_str,
                        "total_cands": len(cands),
                        "stake_unit": FIXED_STAKE_UNIT,
                        "total_stake": cost,
                        "posible_premio": premio,
                        "payout": cfg["payout"],
                        "peso_agente": p_ag,
                        "peso_label": p_lbl,
                        "smart_label": f"⚡ Markov Sniper [{p_lbl}]" if is_markov else (f"🪞 Espejo Directo [{p_lbl}]" if is_mirror else f"🎯 Canasta Rezagados [{p_lbl}]"),
                        "last_salido_str": info.get("last_str", "---"),
                        "created_at": datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")
                    }
            else:
                if r_name in state["pending_bets"]:
                    del state["pending_bets"][r_name]

    state["bankroll"] = bankroll
    state["peak_bankroll"] = peak
    save_state_pure(state)
    return new_counts



def read_today_ledger(date_str=None):
    """Lee el registro de operaciones del día desde ledger_nuevas_ruletas.csv sin pandas."""
    if not date_str:
        date_str = datetime.date.today().strftime("%Y-%m-%d")

    candidates = [
        LEDGER_PATH,
        os.path.join(ROOT_DIR, "ledger_nuevas_ruletas.csv"),
        os.path.join(this_dir, "ledger_nuevas_ruletas.csv"),
        os.path.join(this_dir, "sniper", "ledger_nuevas_ruletas.csv"),
        os.path.join(this_dir, "..", "ledger_nuevas_ruletas.csv"),
    ]
    fpath = None
    for c in candidates:
        if os.path.exists(c) and os.path.getsize(c) > 0:
            fpath = c
            break

    if not fpath:
        return [], {
            "ops_today": 0, "wins_today": 0, "inv_today": 0.0, "cob_today": 0.0, "pnl_today": 0.0, "win_rate_today": 0.0
        }

    ops = []
    inv_today = 0.0
    cob_today = 0.0
    wins_today = 0

    with open(fpath, "r", encoding="utf-8", errors="ignore") as f:
        reader = csv.DictReader(f)
        for r in reader:
            fec = str(r.get("fecha", "") or r.get("timestamp", "")).strip().split(" ")[0]
            # Mostrar operaciones de hoy o de ayer (ciclo actual)
            if fec == date_str:
                bet = float(r.get("total_bet", 0.0) or 0.0)
                if bet == 0.0:
                    cands_list = [c for c in str(r.get("candidatos", "")).split(",") if c.strip()]
                    bet = float(len(cands_list) * FIXED_STAKE_UNIT) if cands_list else FIXED_STAKE_UNIT
                cob = float(r.get("cobrado", 0.0) or 0.0)
                pnl = float(r.get("pnl", 0.0) or 0.0)
                saldo = float(r.get("saldo", 0.0) or 0.0)
                r_name = str(r.get("ruleta", "")).strip()

                inv_today += bet
                cob_today += cob
                if pnl > 0 or cob > 0:
                    wins_today += 1

                ops.append({
                    "fecha": fec,
                    "hora": str(r.get("hora", "")).strip(),
                    "ruleta": r_name,
                    "candidatos": str(r.get("candidatos", "")).strip(),
                    "cands_count": int(r.get("cands_count", 1) or 1),
                    "total_bet": bet,
                    "resultado": str(r.get("resultado", "")).strip(),
                    "cobrado": cob,
                    "pnl": pnl,
                    "saldo": saldo,
                    "emoji": RULETAS.get(r_name, {}).get("emoji", "🎲")
                })

    ops_today = len(ops)
    pnl_today = round(cob_today - inv_today, 2)
    win_rate = round((wins_today / ops_today * 100.0) if ops_today > 0 else 0.0, 1)

    stats = {
        "ops_today": ops_today,
        "wins_today": wins_today,
        "inv_today": round(inv_today, 2),
        "cob_today": round(cob_today, 2),
        "pnl_today": pnl_today,
        "win_rate_today": win_rate
    }
    return ops, stats


def sync_from_github_repo():
    """Descarga de forma atómica y segura los últimos sorteos procesados por GitHub Actions sin borrar cambios locales."""
    try:
        import shutil
        if not shutil.which("git"):
            return False
        if not os.path.exists(os.path.join(ROOT_DIR, ".git")):
            return False
        import subprocess
        # Si hay cambios locales en curso, no sobreescribir para no perder sorteos recién guardados
        status = subprocess.run(["git", "status", "--porcelain"], cwd=ROOT_DIR, capture_output=True, text=True, timeout=5)
        if status.returncode == 0 and status.stdout.strip():
            return False
        f_cmd = ["git", "fetch", "origin", "main"]
        res_f = subprocess.run(f_cmd, cwd=ROOT_DIR, capture_output=True, timeout=10)
        if res_f.returncode == 0:
            r_cmd = ["git", "reset", "--hard", "origin/main"]
            res_r = subprocess.run(r_cmd, cwd=ROOT_DIR, capture_output=True, timeout=5)
            if res_r.returncode == 0:
                print(f"[{datetime.datetime.now().strftime('%I:%M:%S %p')}] ☁️ Git sync automático completado con éxito.")
                return True
    except Exception:
        pass
    return False


def sync_from_pc():
    """Consulta la estación base local (PC) si está disponible en la LAN vía HTTP plano en 0.05s."""
    try:
        import urllib.request
        for pc_ip in ["192.168.1.12", "192.168.1.3", "192.168.1.2"]:
            url = f"http://{pc_ip}:8000/live_draws.json"
            try:
                req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=1.0) as r:
                    data = json.loads(r.read().decode('utf-8'))
                    if isinstance(data, dict) and any(data.values()):
                        evaluate_and_update_all_pure(data)
                        return True
            except Exception:
                continue
    except Exception:
        pass
    return False


_BUBBLES_CACHE = {}
_BUBBLES_CACHE_TIME = 0

def get_30d_color_bubbles(days_window=30):
    """Calcula dinámicamente el rendimiento a 30 días con caché en memoria y comparación ISO ultra-rápida."""
    global _BUBBLES_CACHE, _BUBBLES_CACHE_TIME
    now = time.time()
    if _BUBBLES_CACHE and (now - _BUBBLES_CACHE_TIME < 600):
        return _BUBBLES_CACHE

    cutoff_str = (datetime.datetime.now() - datetime.timedelta(days=days_window)).strftime("%Y-%m-%d")
    perf = {}
    for r_name, cfg in RULETAS.items():
        fpath = cfg.get("file", "")
        if not os.path.exists(fpath):
            fpath = get_ruleta_filepath(r_name)
        if not os.path.exists(fpath):
            continue
        try:
            records = read_csv_series(fpath)
            lags = cfg["lags"]
            rec_w = cfg["rec_w"]
            anti_clust = cfg.get("anti_clustering", False)
            payout = cfg["payout"]
            streaks = cfg.get("target_streaks", [1])
            
            streak = 0
            cost = 0.0
            rev = 0.0
            seen_today = set()
            last_f = None
            prev_rep = False
            
            min_i = max(lags) + rec_w
            for i in range(min_i, len(records)):
                rec = records[i]
                f = rec.get("fecha", "")
                if f < cutoff_str:
                    continue
                act = rec.get("numero", "")
                if f != last_f:
                    seen_today = set()
                    last_f = f
                    prev_rep = False
                
                recent_window = [r["numero"] for r in records[i-rec_w:i]]
                rec_set = set(recent_window)
                raw = [records[i-l]["numero"] for l in lags if i>=l]
                cands = sorted(list(set(raw) - rec_set))
                cnt = len(cands)
                is_rep = (act in seen_today)
                skip = (anti_clust and prev_rep)
                hit = (act in cands) if cnt > 0 else False
                
                if cnt > 0 and not skip:
                    if streak in streaks:
                        cost += cnt
                        if hit:
                            rev += payout
                    streak = 0 if hit else streak + 1
                elif cnt > 0 and skip:
                    streak = 0 if hit else streak + 1
                seen_today.add(act)
                prev_rep = is_rep
            perf[r_name] = rev - cost
        except Exception:
            perf[r_name] = 0.0
            
    sorted_r = sorted(perf.items(), key=lambda x: x[1], reverse=True)
    tiers = {}
    for rank, (r, pnl_val) in enumerate(sorted_r, 1):
        if rank <= 3:
            tiers[r] = {"rank": rank, "color": "VERDE", "emoji": "🟢", "stake": 1.50, "pnl_30d": round(pnl_val, 2), "color_hex": "#10b981", "badge": "🟢 $1.50"}
        elif rank <= 5:
            tiers[r] = {"rank": rank, "color": "AMARILLO", "emoji": "🟡", "stake": 1.00, "pnl_30d": round(pnl_val, 2), "color_hex": "#f59e0b", "badge": "🟡 $1.00"}
        else:
            tiers[r] = {"rank": rank, "color": "ROJO", "emoji": "🔴", "stake": 0.50, "pnl_30d": round(pnl_val, 2), "color_hex": "#ef4444", "badge": "🔴 $0.50"}
    
    _BUBBLES_CACHE = tiers
    _BUBBLES_CACHE_TIME = now
    return tiers


LAST_AUTO_SCRAPE_TIME = 0
SCRAPE_LOCK = threading.Lock()

def run_background_scrape_if_needed(min_interval=60):
    """Ejecuta una verificación en segundo plano si han pasado más de min_interval segundos."""
    global LAST_AUTO_SCRAPE_TIME
    now = time.time()
    if now - LAST_AUTO_SCRAPE_TIME >= min_interval:
        if SCRAPE_LOCK.acquire(blocking=False):
            def _do():
                global LAST_AUTO_SCRAPE_TIME
                try:
                    live_data = parse_tuazar_results_pure()
                    if live_data:
                        evaluate_and_update_all_pure(live_data)
                    LAST_AUTO_SCRAPE_TIME = time.time()
                except Exception:
                    pass
                finally:
                    SCRAPE_LOCK.release()
            threading.Thread(target=_do, daemon=True).start()


class SniperHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=STATIC_DIR, **kwargs)

    def address_string(self):
        return self.client_address[0]

    def log_message(self, format, *args):
        pass

    def do_GET(self):
        clean_path = self.path.split("?")[0]
        if clean_path == "/api/status":
            self.handle_api_status()
        elif clean_path == "/api/reporte":
            self.handle_api_reporte()
        elif clean_path == "/api/tuazar_bridge":
            # Sirve el HTML fresco de TuAzar al celular por HTTP puro
            url = "https://www.tuazar.com/loteria/animalitos/resultados/"
            try:
                import subprocess
                res = subprocess.run([("curl.exe" if sys.platform == "win32" else "curl"), "-k", "-s", "-A", "Mozilla/5.0", url], capture_output=True, timeout=10)
                html_bytes = res.stdout if len(res.stdout) > 2000 else b""
                if not html_bytes:
                    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
                    with urllib.request.urlopen(req, timeout=10) as r:
                        html_bytes = r.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html_bytes)))
                self.send_header("Cache-Control", "no-cache, no-store, must-revalidate, max-age=0")
                self.end_headers()
                self.wfile.write(html_bytes)
            except Exception as e:
                self.send_error(500, str(e))
        elif clean_path in ("/", "/index.html"):
            html_path = os.path.join(STATIC_DIR, "index.html")
            if not os.path.exists(html_path):
                html_path = os.path.join(ROOT_DIR, "index.html")
            try:
                with open(html_path, "rb") as f:
                    c = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(c)))
                self.send_header("Cache-Control", "no-cache, no-store, must-revalidate, max-age=0")
                self.send_header("Pragma", "no-cache")
                self.send_header("Expires", "0")
                self.end_headers()
                self.wfile.write(c)
            except Exception:
                super().do_GET()
        else:
            super().do_GET()

    def do_POST(self):
        clean_path = self.path.split("?")[0]
        if clean_path == "/api/sync":
            self.handle_api_sync()
        elif clean_path == "/api/ingresar_sorteo":
            self.handle_api_ingresar_sorteo()
        elif clean_path == "/api/clear_today_ledger":
            self.handle_api_clear_today_ledger()
        else:
            self.send_error(404, "Endpoint no encontrado")

    def handle_api_clear_today_ledger(self):
        """Elimina y archiva el registro de jugadas del día para no saturar la pantalla ni la memoria."""
        try:
            today_str = datetime.date.today().strftime("%Y-%m-%d")
            lpath = get_ledger_write_path()
            removed_count = 0
            if os.path.exists(lpath):
                archive_path = os.path.join(ROOT_DIR, "ledger_archive.csv")
                with open(lpath, "r", encoding="utf-8", errors="ignore") as f:
                    lines = f.readlines()
                
                if lines:
                    header = lines[0]
                    kept_lines = [header]
                    archived_lines = []
                    for line in lines[1:]:
                        if line.startswith(today_str):
                            archived_lines.append(line)
                            removed_count += 1
                        else:
                            kept_lines.append(line)
                    
                    if archived_lines:
                        file_exists = os.path.exists(archive_path) and os.path.getsize(archive_path) > 0
                        with open(archive_path, "a", encoding="utf-8") as af:
                            if not file_exists:
                                af.write(header)
                            af.writelines(archived_lines)
                    
                    with open(lpath, "w", encoding="utf-8") as f:
                        f.writelines(kept_lines)
            
            state = load_state_pure()
            state["last_ledger_purge"] = datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p")
            save_state_pure(state)
            
            self.send_json_response({
                "status": "ok", 
                "message": f"Registro diario vaciado con éxito ({removed_count} operaciones archivadas en el historial).",
                "removed_count": removed_count
            })
        except Exception as e:
            self.send_json_response({"status": "error", "message": str(e)}, 500)


    def handle_api_ingresar_sorteo(self):
        """Permite ingresar un resultado manualmente en 0.001s cuando no hay internet."""
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length)
            req_json = json.loads(post_data.decode('utf-8'))
            
            r_name = req_json.get("ruleta")
            numero = str(req_json.get("numero", "")).strip()
            animal = str(req_json.get("animal", "")).strip()
            hora = req_json.get("hora") or datetime.datetime.now().strftime("%I:%M %p").lstrip("0")
            fecha = req_json.get("fecha") or datetime.date.today().strftime("%Y-%m-%d")
            
            if not r_name or r_name not in RULETAS or not numero:
                self.send_json_response({"status": "error", "message": "Datos incompletos"}, 400)
                return
                
            # Procesar el nuevo sorteo localmente de inmediato
            live_data = {r_name: [{"fecha": fecha, "hora": hora, "numero": numero, "animal": animal}]}
            new_counts = evaluate_and_update_all_pure(live_data)
            
            self.send_json_response({"status": "ok", "message": f"Sorteo registrado: {r_name} {hora} -> #{numero} {animal}", "counts": new_counts})
        except Exception as e:
            self.send_json_response({"status": "error", "message": str(e)}, 500)


    



    def handle_api_status(self):
        try:
            state = {}
            if os.path.exists(STATE_PATH):
                with open(STATE_PATH, "r", encoding="utf-8") as f:
                    state = json.load(f)

            bankroll = state.get("bankroll", 240.0)
            withdrawn = state.get("total_withdrawn", 734.0)
            patrimonio = round(bankroll + withdrawn, 2)
            cycle_base = state.get("cycle_start_bankroll", 200.0)
            cycle_pnl = round(bankroll - cycle_base, 2)
            cycle_pct = round((cycle_pnl / cycle_base * 100.0) if cycle_base > 0 else 0.0, 1)

            active_signals = []
            radar_items = []
            color_bubbles = get_30d_color_bubbles(30)

            # 1. Incluir primero las apuestas pendientes que ya están en el estado
            state = load_state_pure()
            for r_name, pb in list(state.get("pending_bets", {}).items()):
                if r_name not in RULETAS:
                    continue
                cfg = RULETAS.get(r_name, {})
                burbuja = color_bubbles.get(r_name, {
                    "color": "AMARILLO", "emoji": "🟡", "stake": 1.00, "rank": 4, 
                    "badge": "🟡 $1.00", "pnl_30d": 0.0, "color_hex": "#f59e0b"
                })
                active_signals.append({
                    "ruleta": r_name,
                    "emoji": cfg.get("emoji", "🎯"),
                    "tipo": pb.get("smart_label", "🚨 Compra Activa"),
                    "candidatos": pb.get("candidatos", []),
                    "candidatos_str": pb.get("candidatos_str", ""),
                    "total_fichas": pb.get("total_cands", 1),
                    "stake_unit": float(pb.get("stake_unit", burbuja["stake"])),
                    "costo": float(pb.get("total_stake", 1.0)),
                    "premio_potencial": float(pb.get("posible_premio", 30.0)),
                    "payout": float(pb.get("payout", 30.0)),
                    "peso_agente": pb.get("peso_agente", 5),
                    "peso_label": pb.get("peso_label", "P:5/10"),
                    "ultimo_salido": pb.get("last_salido_str", "---"),
                    "burbuja": burbuja
                })

            for r_name, cfg in RULETAS.items():
                stk, miss, info = get_current_streaks(r_name)
                is_markov = info.get("is_markov", False)
                is_anti = info.get("is_anti_blocked", False)
                cands = info.get("cands", [])
                target_streaks = cfg.get("target_streaks", [1])

                if is_markov:
                    badge = "⚡ Markov Sniper"
                    conteo = "🚨 ¡DISPARAR MARKOV! (1)"
                    urg = 1
                elif stk in target_streaks and not is_anti:
                    badge = f"🔥 Racha {stk} (Objetivo)"
                    conteo = "🚨 ¡DISPARAR AHORA! (0)"
                    urg = 1
                elif is_anti:
                    badge = "🛡️ AntiCluster"
                    conteo = "🛡️ Bloqueado por Repetición"
                    urg = 3
                elif stk < min(target_streaks):
                    badge = "🟢 Racha 0" if stk == 0 else f"🟡 Racha {stk}"
                    conteo = f"⚠️ Falta {min(target_streaks) - stk} fallo"
                    urg = 2
                else:
                    badge = f"🟡 Racha {stk}"
                    conteo = f"💤 Espera reinicio ({stk})"
                    urg = 3

                p_agente, p_label = calcular_peso_agente_pure(r_name, stk, miss)
                burbuja = color_bubbles.get(r_name, {
                    "color": "AMARILLO", "emoji": "🟡", "stake": 1.00, "rank": 4, 
                    "badge": "🟡 $1.00", "pnl_30d": 0.0, "color_hex": "#f59e0b"
                })

                # Si no estaba ya en pending_bets, agregar si califica
                is_quar = bool(QUARANTINE_MISSES > 0 and miss >= QUARANTINE_MISSES)
                is_mirror = info.get("is_mirror", False)
                if ((stk in target_streaks or is_markov or is_mirror) and not is_anti and not is_quar) and r_name not in state.get("pending_bets", {}):
                    active_signals.append({
                        "ruleta": r_name,
                        "emoji": cfg["emoji"],
                        "tipo": f"⚡ Markov Sniper [{p_label}]" if is_markov else f"🎯 Canasta Rezagados [{p_label}]",
                        "candidatos": cands,
                        "candidatos_str": ", ".join([f"#{c['numero']} {c['animal']} [{p_label}]" for c in cands]),
                        "total_fichas": len(cands),
                        "stake_unit": burbuja["stake"],
                        "costo": round(len(cands) * burbuja["stake"], 2),
                        "premio_potencial": round(burbuja["stake"] * cfg["payout"], 2),
                        "payout": cfg["payout"],
                        "peso_agente": p_agente,
                        "peso_label": p_label,
                        "ultimo_salido": info.get("last_str", "---"),
                        "burbuja": burbuja
                    })

                c_str = ""
                if urg == 1:
                    if r_name in state.get("pending_bets", {}):
                        c_str = state["pending_bets"][r_name].get("candidatos_str", "")
                    elif cands:
                        c_str = ", ".join([f"#{c['numero']} {c['animal']} [{p_label}]" for c in cands])

                radar_items.append({
                    "ruleta": r_name,
                    "emoji": cfg["emoji"],
                    "payout": cfg["payout"],
                    "racha": stk,
                    "misses": miss,
                    "badge": badge,
                    "conteo_str": conteo,
                    "urgencia": urg,
                    "peso_agente": p_agente,
                    "peso_label": p_label,
                    "ultimo_salido": info.get("last_str", "---"),
                    "is_markov": False,
                    "is_anti_blocked": is_anti,
                    "burbuja": burbuja,
                    "candidatos_str": c_str
                })

            radar_items.sort(key=lambda x: (x["urgencia"], x["racha"]))

            recent_ledger, stats_today = read_today_ledger()

            resp = {
                "status": "ok",
                "timestamp": datetime.datetime.now().strftime("%Y-%m-%d %I:%M:%S %p"),
                "hora": datetime.datetime.now().strftime("%I:%M %p").lstrip("0"),
                "wallet": {
                    "bankroll": bankroll,
                    "withdrawn": withdrawn,
                    "patrimonio": patrimonio,
                    "cycle_num": state.get("cycle_number", 5),
                    "cycle_base": cycle_base,
                    "cycle_pnl": cycle_pnl,
                    "cycle_pct": cycle_pct,
                    "pnl_today": stats_today["pnl_today"],
                    "ops_today": stats_today["ops_today"],
                    "wins_today": stats_today["wins_today"],
                    "inv_today": stats_today["inv_today"],
                    "cob_today": stats_today["cob_today"],
                    "win_rate_today": stats_today["win_rate_today"]
                },
                "active_signals": active_signals,
                "radar_items": radar_items,
                "recent_ledger": recent_ledger
            }
            self.send_json_response(resp)
        except Exception as e:
            self.send_json_response({"status": "error", "message": str(e)}, 500)

    def handle_api_sync(self):
        try:
            sync_from_github_repo()
            live_data = parse_tuazar_results_pure()
            new_counts = evaluate_and_update_all_pure(live_data)
            self.send_json_response({
                "status": "ok",
                "total_new_draws": sum(new_counts.values()),
                "new_counts": new_counts,
                "synced_at": datetime.datetime.now().strftime("%I:%M:%S %p")
            })
        except Exception as e:
            self.send_json_response({"status": "error", "message": str(e)}, 500)

    def handle_api_reporte(self):
        try:
            candidates = [
                os.path.join(ROOT_DIR, "reporte_horario.py"),
                os.path.join(this_dir, "reporte_horario.py"),
                os.path.join(this_dir, "sniper", "reporte_horario.py"),
                os.path.join(this_dir, "..", "reporte_horario.py"),
            ]
            fpath = None
            for c in candidates:
                if os.path.exists(c):
                    fpath = c
                    break

            txt = ""
            if fpath:
                import importlib.util
                spec = importlib.util.spec_from_file_location("reporte_horario", fpath)
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)
                txt = mod.generate_hourly_report()
            else:
                txt = "## ⏱️ Reporte Táctico\n\nNo se localizó el generador reporte_horario.py."
            self.send_json_response({"status": "ok", "reporte": txt})
        except Exception as e:
            self.send_json_response({"status": "error", "message": str(e)}, 500)

    def send_json_response(self, data, code=200):
        try:
            body = json.dumps(data, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Cache-Control", "no-cache, no-store, must-revalidate, max-age=0")
            self.send_header("Pragma", "no-cache")
            self.send_header("Expires", "0")
            self.end_headers()
            self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception as e:
            print(f"[-] Error enviando JSON: {e}")


def start_background_auto_sync():
    """Hilo daemon que sincroniza con GitHub Actions automáticamente cada 60 segundos."""
    def _worker():
        time.sleep(3)
        while True:
            try:
                sync_from_github_repo()
            except Exception:
                pass
            time.sleep(60)

    t = threading.Thread(target=_worker, daemon=True)
    t.start()
    print("[*] 🤖 Auto-Pilot activado: sincronizando con GitHub cada 60 segundos.")


if __name__ == "__main__":
    import sys
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    port = int(os.environ.get("PORT", 5000))
    print("=" * 80)
    print(f"[*] SERVIDOR STANDALONE CERO-DEPENDENCIAS INICIADO EN PUERTO {port}")
    print(f"   • Abre en tu celular: http://localhost:{port}")
    print("   • No requiere 'pip install', corre con el Python nativo de Termux.")
    print("=" * 80)
    # Activar wake-lock de Termux automaticamente para que no se duerma con la pantalla apagada
    try:
        import subprocess
        subprocess.run(["termux-wake-lock"], capture_output=True, timeout=2)
        print("[*] 🔒 Termux Wake-Lock activado (operación continua en segundo plano).")
    except Exception:
        pass
    # Pre-calcular en RAM el rendimiento para respuesta inmediata de la API (< 10ms)
    try:
        get_30d_color_bubbles(30)
    except Exception:
        pass
    start_background_auto_sync()
    ThreadingHTTPServer.allow_reuse_address = True
    server = ThreadingHTTPServer(("0.0.0.0", port), SniperHandler)
    server.serve_forever()
