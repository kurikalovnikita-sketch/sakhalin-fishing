import urllib.request, urllib.parse, json, datetime, math, re, ssl, threading
import xml.etree.ElementTree as ET
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.spinner import Spinner
from kivy.uix.button import Button
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.core.window import Window
from kivy.core.text import Label as CoreLabel
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.graphics import (Color, Line, Rectangle, RoundedRectangle, Ellipse,
                           PushMatrix, PopMatrix, Translate)

FORECAST_DAYS = 7
WEEKDAY_RU = ["Пн", "Вт", "Ср", "Чт", "Пт", "Сб", "Вс"]

WATER_BODIES = {
    "Море: залив Мордвинова (Взморье)": ("32061", 47.86, 142.50, 0.90, "морской"),
    "Море: залив Мордвинова (Лесное)": ("32061", 47.39, 142.72, 0.85, "морской"),
    "Море: залив Мордвинова (Охотское)": ("32061", 47.32, 142.78, 0.85, "морской"),
    "Море: Стародубское": ("32061", 47.15, 142.80, 0.90, "морской"),
    "Море: мыс Крильон (Анива)": ("32061", 46.08, 142.08, 0.95, "морской"),
    "Море: бухта Лососей (Анива)": ("32061", 46.48, 142.36, 0.90, "морской"),
    "Море: мыс Анива": ("32061", 46.03, 143.42, 0.95, "морской"),
    "Море: о. Монерон": ("32061", 46.25, 141.23, 0.90, "морской"),
    "Море: залив Терпения (Поронайск)": ("32098", 49.22, 144.65, 0.95, "морской"),
    "Море: мыс Терпения": ("32098", 48.87, 144.68, 1.00, "морской"),
    "Море: Татарский пролив (Холмск)": ("32121", 47.05, 142.05, 1.25, "морской"),
    "Море: Татарский пролив (Невельск)": ("32121", 46.67, 141.86, 1.25, "морской"),
    "Море: Татарский пролив (Александровск)": ("32057", 50.90, 142.16, 1.35, "морской"),
    "Море: Сахалинский залив (Оха)": ("32010", 53.58, 142.95, 1.80, "морской"),
    "Море: Ныйский залив (устье Тыми)": ("32010", 51.55, 143.25, 1.60, "морской"),
    "Море: залив Пильтун": ("32010", 52.85, 143.35, 1.70, "морской"),
    "Море: о. Шикотан (бухта Крабовая)": ("32165", 43.85, 146.80, 1.10, "морской"),
    "Море: о. Итуруп (Курильск)": ("32165", 45.25, 147.88, 1.00, "морской"),
    "Море: о. Кунашир (Южно-Курильск)": ("32165", 44.03, 145.86, 1.05, "морской"),
    "Река: Тымь": ("32098", 50.70, 142.60, 1.10, "река"),
    "Река: Поронай": ("32098", 49.20, 143.10, 1.15, "река"),
    "Река: Лютога": ("32061", 46.90, 142.70, 0.85, "река"),
    "Река: Найба": ("32061", 47.50, 142.80, 1.00, "река"),
    "Озеро: Тунайча": ("32061", 46.60, 143.20, 0.55, "озеро"),
    "Озеро: Буссе": ("32061", 46.50, 143.50, 0.70, "озеро"),
    "Озеро: Изменчивое": ("32061", 46.40, 143.30, 0.50, "озеро"),
    "Озеро: Лебяжье": ("32061", 46.30, 143.10, 0.50, "озеро"),
}

FISH_SPECIES = {
    "Корюшка": ((5, 15), ["весна", "осень"]), "Навага": ((0, 10), ["зима", "весна"]),
    "Камбала": ((10, 18), ["лето", "осень"]), "Сельдь": ((5, 12), ["весна"]),
    "Терпуг": ((8, 16), ["весна", "лето", "осень"]), "Тунец": ((14, 22), ["лето", "осень"]),
    "Минтай": ((2, 12), ["зима", "весна", "осень"]), "Треска": ((2, 12), ["зима", "весна", "осень"]),
    "Палтус": ((5, 15), ["лето", "осень"]), "Морской окунь": ((6, 15), ["весна", "лето", "осень"]),
    "Скумбрия": ((12, 20), ["лето", "осень"]), "Голец": ((5, 15), ["весна", "осень", "зима"]),
    "Горбуша": ((15, 20), ["лето", "осень"]), "Кета": ((12, 18), ["лето", "осень"]),
    "Нерка": ((10, 16), ["лето"]), "Кижуч": ((10, 16), ["осень"]),
    "Кунджа": ((8, 15), ["весна", "осень"]), "Мальма": ((8, 15), ["весна", "лето"]),
    "Щука": ((10, 18), ["весна", "осень"]), "Язь": ((12, 20), ["лето", "осень"]),
}

FISH_KEYWORDS = {
    "Корюшка": ["корюшка", "малоротка", "зубарь"], "Навага": ["навага"],
    "Камбала": ["камбала"], "Сельдь": ["сельдь"], "Терпуг": ["терпуг"],
    "Тунец": ["тунец", "тунцы"], "Минтай": ["минтай"], "Треска": ["треска"],
    "Палтус": ["палтус"], "Морской окунь": ["окунь"], "Скумбрия": ["скумбрия"],
    "Голец": ["голец"], "Горбуша": ["горбуша"], "Кета": ["кета"], "Нерка": ["нерка"],
    "Кижуч": ["кижуч"], "Кунджа": ["кунджа"], "Мальма": ["мальма"],
    "Щука": ["щука"], "Язь": ["язь"],
}

def get_fish_for_water(wb):
    atype = WATER_BODIES[wb][4]
    low = wb.lower()
    if atype == "река":
        if "тымь" in low or "поронай" in low:
            return ["Горбуша", "Кета", "Нерка", "Кижуч", "Голец", "Кунджа", "Мальма",
                    "Корюшка", "Камбала", "Щука", "Язь"]
        return ["Горбуша", "Кета", "Кижуч", "Голец", "Кунджа", "Мальма",
                "Корюшка", "Камбала", "Щука", "Язь"]
    if atype == "озеро":
        base = ["Корюшка", "Навага", "Камбала", "Сельдь",
                "Горбуша", "Кета", "Кижуч", "Голец", "Кунджа", "Мальма"]
        if "лебяжье" in low or "изменчивое" in low:
            base += ["Щука"]
        return base
    if any(k in low for k in ("шикотан", "итуруп", "кунашир")):
        return ["Тунец", "Терпуг", "Минтай", "Треска", "Палтус", "Морской окунь",
                "Скумбрия", "Камбала", "Сельдь", "Навага", "Корюшка",
                "Горбуша", "Кета", "Нерка", "Кижуч", "Голец", "Кунджа", "Мальма"]
    if "оха" in low or "ныйский" in low or "пильтун" in low:
        return ["Навага", "Корюшка", "Камбала", "Сельдь", "Терпуг", "Минтай",
                "Треска", "Палтус", "Морской окунь", "Горбуша", "Кета",
                "Нерка", "Голец", "Кунджа", "Мальма"]
    if "татарский" in low:
        return ["Навага", "Корюшка", "Камбала", "Сельдь", "Терпуг", "Минтай",
                "Треска", "Палтус", "Морской окунь", "Скумбрия",
                "Горбуша", "Кета", "Кижуч", "Голец", "Кунджа"]
    return ["Тунец", "Терпуг", "Минтай", "Треска", "Палтус", "Морской окунь",
            "Скумбрия", "Камбала", "Сельдь", "Навага", "Корюшка",
            "Горбуша", "Кета", "Кижуч", "Голец", "Кунджа", "Мальма"]

def fetch_url(url, timeout=8):
    ctx = ssl._create_unverified_context()
    req = urllib.request.Request(url, headers={"User-Agent": "SakhalinFishing/1.0"})
    with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def parse_gidromet(xml_text):
    try: root = ET.fromstring(xml_text)
    except Exception: return None
    for item in root.iter("item"):
        desc = item.findtext("description", "") or ""
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", desc)).strip()
        if not text: continue
        temp = None
        m = re.search(r"[Тт]емпература[^\d+\-]*([-+]?\d+)", text)
        if m: temp = float(m.group(1))
        else:
            m = re.findall(r"([-+]?\d+)\s*°", text)
            if m: temp = float(m[0])
        p = 750.0
        m = re.search(r"(\d{3})\s*мм\s*рт", text)
        if m: p = float(m.group(1))
        w = 3.0
        m = re.search(r"[Вв]етер[^\d]*(\d+)\s*м/с", text)
        if m: w = float(m.group(1))
        pr = 1.0 if ("дождь" in text.lower() or "снег" in text.lower()) else 0.0
        if temp is not None:
            return {"temp": temp, "pressure_mm": p, "wind_ms": w, "precip_mm": pr}
    return None

def get_weather_gidromet(sid):
    try: return parse_gidromet(fetch_url(f"http://meteoinfo.ru/rss/forecasts/{sid}", 5))
    except Exception: return None

def get_weather_openmeteo(lat, lon):
    q = urllib.parse.urlencode({"latitude": lat, "longitude": lon,
        "current": "temperature_2m,surface_pressure,wind_speed_10m,precipitation",
        "wind_speed_unit": "ms", "timezone": "auto"})
    for u in ("https://api.open-meteo.com/v1/forecast?", "http://api.open-meteo.com/v1/forecast?"):
        try:
            d = json.loads(fetch_url(u + q, 12))["current"]
            return {"temp": d["temperature_2m"], "pressure_mm": d["surface_pressure"] * 0.75006,
                    "wind_ms": d["wind_speed_10m"], "precip_mm": d["precipitation"]}
        except Exception: continue
    return None

def _parse_metno(raw_json, days=7):
    ts = json.loads(raw_json)["properties"]["timeseries"]
    times, temps, press, winds, precips = [], [], [], [], []
    for item in ts:
        t = datetime.datetime.fromisoformat(item["time"].replace("Z", "+00:00")) + datetime.timedelta(hours=11)
        det = item["data"]["instant"]["details"]
        times.append(t.isoformat()); temps.append(float(det.get("air_temperature", 0)))
        press.append(float(det.get("air_pressure_at_sea_level", 1013)) * 0.75006)
        winds.append(float(det.get("wind_speed", 0)))
        nxt = item["data"].get("next_1_hours") or item["data"].get("next_6_hours") or {}
        precips.append(float(nxt.get("details", {}).get("precipitation_amount", 0.0)))
    n = min(len(times), days * 24)
    return {"time": times[:n], "temperature_2m": temps[:n], "surface_pressure": press[:n],
            "wind_speed_10m": winds[:n], "precipitation": precips[:n], "source": "MET Norway"}

def _synthetic_forecast(days, cur):
    now = datetime.datetime.now().replace(minute=0, second=0, microsecond=0)
    times, temps, press, winds, precips = [], [], [], [], []
    bt = cur["temp"] if cur else 2.0; bp = cur["pressure_mm"] if cur else 750.0
    bw = cur["wind_ms"] if cur else 4.0; bpr = cur["precip_mm"] if cur else 0.0
    for h in range(days * 24):
        t = now + datetime.timedelta(hours=h); times.append(t.isoformat())
        temps.append(round(bt + 4.0 * math.sin((t.hour - 8) * math.pi / 12.0), 1))
        press.append(round(bp + 4.5 * math.sin(2 * math.pi * h / 72.0), 1))
        winds.append(round(max(0.5, bw * (0.8 + 0.4 * math.sin(h * 0.7))), 1))
        precips.append(round(bpr if (t.hour in (14, 15, 16) and bpr > 0) else 0.0, 1))
    return {"time": times, "temperature_2m": temps, "surface_pressure": press,
            "wind_speed_10m": winds, "precipitation": precips, "source": "Модельный резерв"}

def get_forecast(lat, lon, days=7, cur=None):
    q = urllib.parse.urlencode({"latitude": lat, "longitude": lon,
        "hourly": "temperature_2m,surface_pressure,wind_speed_10m,precipitation",
        "wind_speed_unit": "ms", "forecast_days": days, "timezone": "auto"})
    for u in ("https://api.open-meteo.com/v1/forecast?", "http://api.open-meteo.com/v1/forecast?",
              "https://api.open-meteo.com/v1/jma?"):
        try:
            h = json.loads(fetch_url(u + q, 12)).get("hourly")
            if h and h.get("time"): h["source"] = "Open-Meteo"; return h
        except Exception: continue
    try:
        return _parse_metno(fetch_url(f"https://api.met.no/weatherapi/locationforecast/2.0/compact?lat={lat}&lon={lon}", 15), days)
    except Exception: return _synthetic_forecast(days, cur)

def _harmonic_tides(times, scale=1.0):
    epoch = datetime.datetime(2000, 1, 1, 12, 0); out = []
    for t in times:
        d = (t.replace(tzinfo=None) - epoch).total_seconds() / 86400.0; T = d / 36525.0
        s = (218.3164477 + 481267.88123421 * T) % 360.0
        h = (280.4664567 + 36000.76982779 * T) % 360.0
        p = (83.3532465 + 4069.0137287 * T) % 360.0
        N = (125.0445550 - 1934.1361849 * T) % 360.0
        val = scale * (
            0.58 * math.cos(math.radians(2 * s - 2 * h)) + 0.22 * math.cos(math.radians(2 * h)) +
            0.11 * math.cos(math.radians(2 * s - 2 * h - N + p)) +
            0.18 * math.cos(math.radians(h + s + 90.0)) + 0.12 * math.cos(math.radians(h - 2 * s + 90.0)))
        out.append(round(val, 3))
    return out

def get_tide_data(lat, lon, times, scale):
    q = urllib.parse.urlencode({"latitude": lat, "longitude": lon, "hourly": "sea_level_height_msl",
                                "forecast_days": min(FORECAST_DAYS, 16), "timezone": "auto"})
    for u in ("https://marine-api.open-meteo.com/v1/marine?", "http://marine-api.open-meteo.com/v1/marine?"):
        try:
            data = json.loads(fetch_url(u + q, 8)).get("hourly", {})
            vals = data.get("sea_level_height_msl")
            if vals and any(v is not None for v in vals):
                out = [round(float(vals[i]), 3) if i < len(vals) and vals[i] is not None else None for i in range(len(times))]
                if all(v is not None for v in out): return {"heights": out, "source": "Open-Meteo Marine (MSL)"}
        except Exception: continue
    return {"heights": _harmonic_tides(times, scale), "source": f"Расчёт (гармоники, {scale:.2f} м)"}

def tide_state_text(dh):
    if dh is None: return "—"
    if dh > 0.025: return "прилив"
    if dh > 0.005: return "слабый прилив"
    if dh < -0.025: return "отлив"
    if dh < -0.005: return "слабый отлив"
    return "стоячая вода"

def get_forum_reports(fish, water_body):
    words = FISH_KEYWORDS.get(fish, [fish.lower()])
    wword = water_body.split(":")[-1].strip().split()[0].lower(); mentions = 0
    for url in ("https://sakh.online/news/", "https://forum.godfish.ru/"):
        try:
            html = fetch_url(url, 4).lower()
            if any(k in html for k in words) and wword in html: mentions += 1
        except Exception: continue
    return 1.0 + 0.03 * min(mentions, 3)

def get_season(dt=None):
    m = (dt or datetime.datetime.now()).month
    return "зима" if m in (12, 1, 2) else "весна" if m in (3, 4, 5) else "лето" if m in (6, 7, 8) else "осень"

def get_moon_phase(dt=None):
    ph = ((dt or datetime.datetime.now()).date() - datetime.date(2000, 1, 6)).days % 29.530588853
    if ph < 1.85 or ph > 27.68: return "новолуние", 0.9
    if ph < 5.54: return "растущий серп", 0.7
    if ph < 9.23: return "первая четверть", 0.8
    if ph < 12.92: return "растущая луна", 0.6
    if ph < 16.61: return "полнолуние", 0.9
    if ph < 20.30: return "убывающая луна", 0.6
    if ph < 23.99: return "последняя четверть", 0.8
    return "убывающий серп", 0.7

def calculate_bite_index(w, fish, when=None, tide_dh=None, area_type="морской"):
    season = get_season(when); score, mx = 0, 0
    mx += 25; p = w["pressure_mm"]
    if 740 <= p <= 755: score += 25
    elif 730 <= p < 740 or 755 < p <= 765: score += 15
    elif p < 730 or p > 770: score -= 10
    else: score += 5
    mx += 20; wind = w["wind_ms"]; wlim = 8.0 if area_type == "морской" else 10.0
    if wind < 3: score += 20
    elif wind < 5: score += 15
    elif wind < wlim: score += 8
    else: score -= 12
    mx += 15; pr = w["precip_mm"]
    if pr == 0: score += 15
    elif pr < 1: score += 10
    elif pr < 3: score += 5
    else: score -= 5
    mx += 20; t = w["temp"]; t_min, t_max = FISH_SPECIES[fish][0]
    if t_min <= t <= t_max: score += 20
    elif t_min - 5 <= t < t_min or t_max < t <= t_max + 5: score += 10
    mx += 10
    if season in FISH_SPECIES[fish][1]: score += 10
    mx += 10; score += int(10 * get_moon_phase(when)[1])
    mx += 10
    if tide_dh is not None:
        score += 10 if tide_dh > 0.025 else 7 if tide_dh > 0.005 else 4 if tide_dh < -0.025 else 6 if tide_dh < -0.005 else 5
    else: score += 5
    return max(0, min(100, (score / mx) * 100))

def draw_txt(text, size, pos, color):
    lbl = CoreLabel(text=text, font_size=size); lbl.refresh()
    Color(*color); Rectangle(texture=lbl.texture, pos=pos, size=lbl.texture.size)

class DailyChart(Widget):
    def __init__(self, **kw):
        super().__init__(**kw); self.daily_data = []; self.selected_day = 0; self.on_select = None
        self.bind(size=self._redraw, pos=self._redraw)
    def set_data(self, data):
        self.daily_data = data; self.selected_day = 0; self._redraw()
    def _redraw(self, *a):
        self.canvas.clear(); w, h = self.width, self.height
        if w < 10 or h < 10: return
        pl, pr, pt, pb = dp(36), dp(12), dp(26), dp(34); pw, ph = w - pl - pr, h - pt - pb
        with self.canvas:
            PushMatrix(); Translate(self.x, self.y, 0)
            Color(0.12, 0.14, 0.18, 1); RoundedRectangle(pos=(0, 0), size=(w, h), radius=[dp(8)])
            draw_txt("ПОСУТОЧНЫЙ ИНДЕКС КЛЁВА (столбцы — средний, линия — тренд)", dp(8.5), (dp(10), h - dp(15)), (0.85, 0.92, 1, 1))
            for val in (0, 20, 40, 60, 80, 100):
                y = pb + ph * val / 100; Color(0.3, 0.35, 0.42, 0.5)
                Line(points=[pl, y, pl + pw, y], width=1)
                draw_txt(f"{val}%", dp(8), (dp(4), y - dp(5)), (0.7, 0.75, 0.8, 1))
            if self.daily_data:
                n = len(self.daily_data); step = pw / n; bw = step * 0.52; trend = []
                for i, d in enumerate(self.daily_data):
                    cx = pl + step * i + step / 2; avg, mx, mn = d["avg"], d["max"], d["min"]
                    bh, mxh, mnh = ph * avg / 100, ph * mx / 100, ph * mn / 100
                    trend.extend([cx, pb + bh])
                    Color(0.2, 0.75, 0.4, 0.85) if avg >= 60 else (Color(0.9, 0.75, 0.2, 0.85) if avg >= 40 else Color(0.85, 0.3, 0.3, 0.85))
                    RoundedRectangle(pos=(cx - bw / 2, pb), size=(bw, max(bh, 1)), radius=[dp(3)])
                    Color(0.95, 0.95, 1, 1); Ellipse(pos=(cx - dp(3), pb + mxh - dp(3)), size=(dp(6), dp(6)))
                    Color(0.45, 0.7, 1, 0.95); Ellipse(pos=(cx - dp(2.5), pb + mnh - dp(2.5)), size=(dp(5), dp(5)))
                    if i == self.selected_day:
                        Color(1, 1, 1, 0.95)
                        Line(rounded_rectangle=(pl + step * i + 2, pb - 2, step - 4, ph + 4, dp(4)), width=1.8)
                    wd = WEEKDAY_RU[d["date"].weekday()]; lbl = f"{wd} {d['date'].strftime('%d.%m')}"
                    draw_txt(lbl, dp(8), (cx - dp(20), dp(10)), (0.85, 0.88, 0.92, 1))
                    draw_txt(f"{avg:.0f}%", dp(8), (cx - dp(10), pb + bh + dp(4)), (1, 1, 1, 1))
                    draw_txt(f"макс {mx:.0f}", dp(7), (cx - dp(16), pb + mxh + dp(12)), (0.85, 0.9, 1, 0.9))
                if len(trend) >= 4:
                    Color(1.0, 0.75, 0.2, 0.95); Line(points=trend, width=2.2)
            PopMatrix()
    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos): touch._ds = (touch.x - self.x, touch.y - self.y)
        return False
    def on_touch_up(self, touch):
        if not self.collide_point(*touch.pos) or not self.daily_data: return False
        lx, ly = touch.x - self.x, touch.y - self.y; st = getattr(touch, "_ds", (lx, ly))
        if abs(lx - st[0]) > dp(14) or abs(ly - st[1]) > dp(14): return False
        pl, pr = dp(36), dp(12); step = (self.width - pl - pr) / len(self.daily_data)
        idx = max(0, min(len(self.daily_data) - 1, int((lx - pl) // step)))
        self.selected_day = idx; self._redraw()
        if self.on_select: self.on_select(idx)
        return True

class HourlyChart(Widget):
    def __init__(self, **kw):
        super().__init__(**kw); self.hours = []; self.day_label = ""; self.selected_hour = 0; self.on_select_hour = None
        self.bind(size=self._redraw, pos=self._redraw)
    def set_data(self, hours, label, selected_hour=0):
        self.hours = hours; self.day_label = label; self.selected_hour = selected_hour; self._redraw()
    def set_selected_hour(self, idx):
        if self.hours: self.selected_hour = max(0, min(len(self.hours) - 1, idx)); self._redraw()
    def _redraw(self, *a):
        self.canvas.clear(); w, h = self.width, self.height
        if w < 10 or h < 10: return
        pl, pr, pt, pb = dp(34), dp(10), dp(22), dp(26); pw, ph = w - pl - pr, h - pt - pb
        with self.canvas:
            PushMatrix(); Translate(self.x, self.y, 0)
            Color(0.12, 0.14, 0.18, 1); RoundedRectangle(pos=(0, 0), size=(w, h), radius=[dp(8)])
            draw_txt(self.day_label or "Почасовой график клёва", dp(9), (dp(10), h - dp(15)), (0.9, 0.95, 1, 1))
            for val in (0, 20, 40, 60, 80, 100):
                y = pb + ph * val / 100; Color(0.3, 0.35, 0.42, 0.5)
                Line(points=[pl, y, pl + pw, y], width=1)
                draw_txt(f"{val}%", dp(8), (dp(4), y - dp(5)), (0.7, 0.75, 0.8, 1))
            if self.hours:
                n = len(self.hours); step = pw / n; pts = []
                for i, hr in enumerate(self.hours):
                    x = pl + step * i + step / 2; bh = ph * hr["index"] / 100; pts.extend([x, pb + bh])
                    Color(0.2, 0.75, 0.4, 0.45) if hr["index"] >= 60 else (Color(0.9, 0.75, 0.2, 0.45) if hr["index"] >= 40 else Color(0.85, 0.3, 0.3, 0.45))
                    Rectangle(pos=(x - step * 0.35, pb), size=(step * 0.7, max(bh, 1)))
                    if i == self.selected_hour:
                        Color(1, 1, 1, 0.25); Rectangle(pos=(x - step * 0.48, pb), size=(step * 0.96, ph))
                        Color(1, 1, 1, 0.95); Line(points=[x, pb, x, pb + ph], width=1.2)
                if len(pts) >= 4:
                    Color(0.6, 0.85, 1, 1); Line(points=pts, width=2)
                for i, hr in enumerate(self.hours):
                    x = pl + step * i + step / 2; y = pb + ph * hr["index"] / 100
                    if i == self.selected_hour:
                        Color(1, 0.9, 0.3, 1); Ellipse(pos=(x - dp(4), y - dp(4)), size=(dp(8), dp(8)))
                    else:
                        Color(1, 1, 1, 1); Ellipse(pos=(x - dp(2), y - dp(2)), size=(dp(4), dp(4)))
                for i, hr in enumerate(self.hours):
                    if i % 4 == 0:
                        x = pl + step * i + step / 2
                        draw_txt(f"{hr['hour']:02d}", dp(8), (x - dp(8), dp(6)), (0.8, 0.85, 0.9, 1))
            PopMatrix()
    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos): touch._hs = (touch.x - self.x, touch.y - self.y)
        return False
    def on_touch_up(self, touch):
        if not self.collide_point(*touch.pos) or not self.hours: return False
        lx, ly = touch.x - self.x, touch.y - self.y; st = getattr(touch, "_hs", (lx, ly))
        if abs(lx - st[0]) > dp(14) or abs(ly - st[1]) > dp(14): return False
        pl, pr = dp(34), dp(10); step = (self.width - pl - pr) / len(self.hours)
        idx = max(0, min(len(self.hours) - 1, int((lx - pl) // step)))
        self.selected_hour = idx; self._redraw()
        if self.on_select_hour: self.on_select_hour(idx)
        return True

class TideChart(Widget):
    def __init__(self, **kw):
        super().__init__(**kw); self.hours = []; self.day_label = ""; self.selected_hour = 0; self.on_select_hour = None
        self.bind(size=self._redraw, pos=self._redraw)
    def set_data(self, hours, label, selected_hour=0):
        self.hours = hours; self.day_label = label; self.selected_hour = selected_hour; self._redraw()
    def set_selected_hour(self, idx):
        if self.hours: self.selected_hour = max(0, min(len(self.hours) - 1, idx)); self._redraw()
    def _redraw(self, *a):
        self.canvas.clear(); w, h = self.width, self.height
        if w < 10 or h < 10: return
        pl, pr, pt, pb = dp(42), dp(10), dp(24), dp(26); pw, ph = w - pl - pr, h - pt - pb
        with self.canvas:
            PushMatrix(); Translate(self.x, self.y, 0)
            Color(0.12, 0.14, 0.18, 1); RoundedRectangle(pos=(0, 0), size=(w, h), radius=[dp(8)])
            draw_txt(self.day_label or "График приливов / отливов", dp(9), (dp(10), h - dp(16)), (0.75, 0.92, 1, 1))
            if self.hours:
                hs = [hr["tide_m"] for hr in self.hours]; vmin, vmax = min(hs), max(hs)
                if vmax - vmin < 0.05: vmax = vmin + 0.1
                padr = max(0.08, (vmax - vmin) * 0.12); vmin -= padr; vmax += padr
                def y_of(v): return pb + ph * (v - vmin) / (vmax - vmin)
                y0 = y_of(0.0); Color(0.5, 0.6, 0.7, 0.6); Line(points=[pl, y0, pl + pw, y0], width=1)
                for f in (0.0, 0.25, 0.5, 0.75, 1.0):
                    v = vmin + (vmax - vmin) * f; y = y_of(v)
                    Color(0.3, 0.35, 0.42, 0.4); Line(points=[pl, y, pl + pw, y], width=1)
                    draw_txt(f"{v:+.1f}м", dp(7), (dp(3), y - dp(5)), (0.7, 0.78, 0.85, 1))
                step = pw / len(self.hours); pts = []
                for i, hr in enumerate(self.hours):
                    x = pl + step * i + step / 2; pts.extend([x, y_of(hr["tide_m"])])
                for i, hr in enumerate(self.hours):
                    x = pl + step * i + step / 2; y = y_of(hr["tide_m"])
                    Color(0.2, 0.65, 0.95, 0.35) if hr.get("tide_dh", 0) > 0 else Color(0.35, 0.4, 0.55, 0.28)
                    Rectangle(pos=(x - step * 0.35, min(y, y0)), size=(step * 0.7, max(abs(y - y0), 1)))
                Color(0.45, 0.85, 1, 1); Line(points=pts, width=2.2)
                for i, hr in enumerate(self.hours):
                    x = pl + step * i + step / 2; y = y_of(hr["tide_m"])
                    if i == self.selected_hour:
                        Color(1, 1, 1, 0.22); Rectangle(pos=(x - step * 0.48, pb), size=(step * 0.96, ph))
                        Color(1, 0.9, 0.3, 1); Line(points=[x, pb, x, pb + ph], width=1.2)
                        Ellipse(pos=(x - dp(4), y - dp(4)), size=(dp(8), dp(8)))
                    if hr.get("tide_mark") == "ПВ":
                        Color(0.2, 1.0, 0.55, 1); Ellipse(pos=(x - dp(3.5), y - dp(3.5)), size=(dp(7), dp(7)))
                        draw_txt("ПВ", dp(7), (x - dp(7), y + dp(6)), (0.2, 1.0, 0.55, 1))
                    elif hr.get("tide_mark") == "МВ":
                        Color(1.0, 0.55, 0.25, 1); Ellipse(pos=(x - dp(3.5), y - dp(3.5)), size=(dp(7), dp(7)))
                        draw_txt("МВ", dp(7), (x - dp(7), y - dp(14)), (1.0, 0.55, 0.25, 1))
                    else:
                        Color(0.9, 0.95, 1, 1); Ellipse(pos=(x - dp(1.8), y - dp(1.8)), size=(dp(3.6), dp(3.6)))
                for i, hr in enumerate(self.hours):
                    if i % 4 == 0:
                        x = pl + step * i + step / 2
                        draw_txt(f"{hr['hour']:02d}", dp(8), (x - dp(8), dp(6)), (0.8, 0.85, 0.9, 1))
            PopMatrix()
    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos): touch._ts = (touch.x - self.x, touch.y - self.y)
        return False
    def on_touch_up(self, touch):
        if not self.collide_point(*touch.pos) or not self.hours: return False
        lx, ly = touch.x - self.x, touch.y - self.y; st = getattr(touch, "_ts", (lx, ly))
        if abs(lx - st[0]) > dp(14) or abs(ly - st[1]) > dp(14): return False
        pl, pr = dp(42), dp(10); step = (self.width - pl - pr) / len(self.hours)
        idx = max(0, min(len(self.hours) - 1, int((lx - pl) // step)))
        self.selected_hour = idx; self._redraw()
        if self.on_select_hour: self.on_select_hour(idx)
        return True

class FishingApp(App):
    def build(self):
        Window.clearcolor = (0.07, 0.09, 0.12, 1); self.title = "Клёв Сахалин"
        root = BoxLayout(orientation="vertical", padding=dp(6), spacing=dp(5))
        root.add_widget(Label(text="[b]Клёв, приливы и морские участки — Сахалин[/b]", markup=True,
                              font_size=dp(15), size_hint_y=None, height=dp(28), color=(0.85, 0.92, 1, 1)))
        sel = BoxLayout(size_hint_y=None, height=dp(42), spacing=dp(5))
        init_wb = list(WATER_BODIES.keys())[0]
        init_fish = get_fish_for_water(init_wb)
        self.water_spinner = Spinner(text=init_wb, values=list(WATER_BODIES.keys()),
                                     font_size=dp(10), background_color=(0.18, 0.25, 0.35, 1))
        self.fish_spinner = Spinner(text=init_fish[0], values=init_fish,
                                    font_size=dp(11), background_color=(0.18, 0.25, 0.35, 1))
        self.water_spinner.bind(text=self._on_water_change)
        sel.add_widget(self.water_spinner); sel.add_widget(self.fish_spinner); root.add_widget(sel)
        self.btn = Button(text="Рассчитать прогноз на 7 дней", size_hint_y=None, height=dp(40),
                          font_size=dp(13), background_color=(0.15, 0.45, 0.75, 1), bold=True)
        self.btn.bind(on_release=self.start_fetch); root.add_widget(self.btn)

        scroll = ScrollView(do_scroll_x=False)
        self.content = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(8), padding=dp(4))
        self.content.bind(minimum_height=self.content.setter("height"))
        self.result_label = Label(text="Выберите водоём/морской участок и рыбу, затем нажмите «Рассчитать прогноз».",
                                  markup=True, font_size=dp(11), halign="left", valign="top", size_hint_y=None,
                                  text_size=(Window.width - dp(30), None), color=(0.88, 0.92, 0.96, 1))
        self.result_label.bind(texture_size=self._upd_h); self.content.add_widget(self.result_label)

        day_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=dp(40), spacing=dp(6))
        self.prev_btn = Button(text="<", size_hint_x=None, width=dp(44), font_size=dp(18),
                               background_color=(0.22, 0.32, 0.45, 1))
        self.prev_btn.bind(on_release=lambda *a: self.step_day(-1))
        self.day_btn = Button(text="Выбрать день ▼", font_size=dp(12),
                              background_color=(0.20, 0.35, 0.55, 1), bold=True)
        self.day_btn.bind(on_release=lambda *a: self.open_day_popup())
        self.next_btn = Button(text=">", size_hint_x=None, width=dp(44), font_size=dp(18),
                               background_color=(0.22, 0.32, 0.45, 1))
        self.next_btn.bind(on_release=lambda *a: self.step_day(1))
        day_row.add_widget(self.prev_btn); day_row.add_widget(self.day_btn); day_row.add_widget(self.next_btn)
        self.content.add_widget(day_row)

        self.day_avg_label = Label(text="Средний клёв за день: —", markup=True,
                                   font_size=dp(11.5), color=(1.0, 0.92, 0.6, 1),
                                   halign="left", valign="top", size_hint_y=None,
                                   text_size=(Window.width - dp(30), None))
        self.day_avg_label.bind(texture_size=self._upd_h)
        self.content.add_widget(self.day_avg_label)

        self.daily_title = Label(text="[b]График посуточного индекса клёва[/b]", markup=True,
                                 size_hint_y=None, height=dp(20), font_size=dp(12), color=(1.0, 0.85, 0.45, 1))
        self.content.add_widget(self.daily_title)
        self.daily_chart = DailyChart(size_hint_y=None, height=dp(225)); self.daily_chart.on_select = self.on_day_selected
        self.content.add_widget(self.daily_chart)

        self.hour_title = Label(text="[b]Почасовой индекс клёва (выбранный день)[/b]", markup=True,
                                size_hint_y=None, height=dp(22), font_size=dp(12), color=(0.75, 0.88, 1, 1))
        self.content.add_widget(self.hour_title)
        self.hourly_chart = HourlyChart(size_hint_y=None, height=dp(195))
        self.hourly_chart.on_select_hour = self.on_hour_selected; self.content.add_widget(self.hourly_chart)
        self.hour_detail_label = Label(text="Нажмите на графике, чтобы выбрать час.", markup=True, font_size=dp(11),
                                       halign="left", valign="top", size_hint_y=None,
                                       text_size=(Window.width - dp(30), None), color=(0.95, 0.95, 0.8, 1))
        self.hour_detail_label.bind(texture_size=self._upd_h); self.content.add_widget(self.hour_detail_label)

        self.tide_title = Label(text="[b]График приливов / отливов[/b]", markup=True,
                                size_hint_y=None, height=dp(22), font_size=dp(12), color=(0.7, 0.92, 1, 1))
        self.content.add_widget(self.tide_title)
        self.tide_chart = TideChart(size_hint_y=None, height=dp(195))
        self.tide_chart.on_select_hour = self.on_hour_selected; self.content.add_widget(self.tide_chart)
        self.hourly_table_label = Label(text="", markup=True, font_size=dp(10), halign="left", valign="top",
                                        size_hint_y=None, text_size=(Window.width - dp(30), None), color=(0.85, 0.90, 0.96, 1))
        self.hourly_table_label.bind(texture_size=self._upd_h); self.content.add_widget(self.hourly_table_label)

        scroll.add_widget(self.content); root.add_widget(scroll)
        def on_w(inst, width):
            tw = (width - dp(30), None)
            self.result_label.text_size = tw; self.day_avg_label.text_size = tw
            self.hour_detail_label.text_size = tw; self.hourly_table_label.text_size = tw
        scroll.bind(width=on_w)
        self._daily_data = None; self._selected_day_idx = 0; self._selected_hour_idx = 0
        return root

    def _on_water_change(self, sp, text):
        fish_list = get_fish_for_water(text)
        self.fish_spinner.values = fish_list
        if self.fish_spinner.text not in fish_list:
            self.fish_spinner.text = fish_list[0]

    def _upd_h(self, inst, ts): inst.height = max(dp(20), ts[1])

    def start_fetch(self, *a):
        self.btn.disabled = True; self.btn.text = "Загрузка данных..."
        self.result_label.text = "Получаем погоду, прогноз на 7 дней, приливы и сводки..."
        self.day_btn.text = "Загрузка... ▼"; self.day_avg_label.text = "Средний клёв за день: —"
        self.daily_chart.set_data([]); self.hourly_chart.set_data([], ""); self.tide_chart.set_data([], "")
        self.hourly_table_label.text = ""; self.hour_detail_label.text = ""
        threading.Thread(target=self._worker, daemon=True).start()

    def _worker(self):
        wb = self.water_spinner.text; fish = self.fish_spinner.text
        sid, lat, lon, tscale, atype = WATER_BODIES[wb]
        avail = get_fish_for_water(wb)
        if fish not in avail: fish = avail[0]
        weather = get_weather_gidromet(sid); src = "Гидрометцентр России"
        if not weather: weather = get_weather_openmeteo(lat, lon); src = "Open-Meteo"
        if not weather: weather = {"temp": 2.0, "pressure_mm": 750.0, "wind_ms": 4.0, "precip_mm": 0.0}; src = "Резерв (нет сети)"
        hourly = get_forecast(lat, lon, FORECAST_DAYS, weather); fsrc = hourly.get("source", "Open-Meteo")
        times = [datetime.datetime.fromisoformat(t) for t in hourly["time"]]
        tide_info = get_tide_data(lat, lon, times, tscale); theights = tide_info["heights"]; tsrc = tide_info["source"]
        corr = get_forum_reports(fish, wb); cur = calculate_bite_index(weather, fish, area_type=atype)
        hrows = []
        for i, t in enumerate(times):
            th = theights[i]
            dh = (theights[i + 1] - th) if i + 1 < len(theights) else ((th - theights[i - 1]) if i > 0 else None)
            w = {"temp": hourly["temperature_2m"][i], "pressure_mm": hourly["surface_pressure"][i] * 0.75006,
                 "wind_ms": hourly["wind_speed_10m"][i], "precip_mm": hourly["precipitation"][i]}
            hrows.append({"time": t, "hour": t.hour, "index": calculate_bite_index(w, fish, t, dh, atype),
                          "tide_m": th, "tide_dh": dh or 0.0, "tide_state": tide_state_text(dh), "tide_mark": "", **w})
        for i in range(len(hrows)):
            cur_h = hrows[i]["tide_m"]
            pv = hrows[i - 1]["tide_m"] if i > 0 else cur_h
            nv = hrows[i + 1]["tide_m"] if i + 1 < len(hrows) else cur_h
            if cur_h >= pv and cur_h > nv: hrows[i]["tide_mark"] = "ПВ"
            elif cur_h <= pv and cur_h < nv: hrows[i]["tide_mark"] = "МВ"
        dmap = {}
        for r in hrows: dmap.setdefault(r["time"].date(), []).append(r)
        ddata = []
        for d in sorted(dmap):
            rows = dmap[d]; inds = [r["index"] for r in rows]
            mx = max(inds); best = rows[inds.index(mx)]; hs = [r["tide_m"] for r in rows]
            ddata.append({"date": d, "avg": sum(inds) / len(inds), "max": mx, "min": min(inds),
                          "best_time": best["time"], "hours": rows, "tide_min": min(hs), "tide_max": max(hs),
                          "tide_marks": [f"{r['hour']:02d}:00 {r['tide_mark']}" for r in rows if r["tide_mark"]]})
        Clock.schedule_once(lambda dt: self._update_ui(wb, fish, atype, weather, src, fsrc, cur, corr, ddata, tsrc))

    def _update_ui(self, wb, fish, atype, weather, src, fsrc, cur, corr, ddata, tsrc):
        self.btn.disabled = False; self.btn.text = "Рассчитать прогноз на 7 дней"
        adj = min(100, cur * corr); season = get_season(); moon = get_moon_phase()[0]
        tmin, tmax = FISH_SPECIES[fish][0]
        verdict = ("[color=#44dd66]ОТЛИЧНЫЙ КЛЁВ[/color]" if adj >= 80 else
                   "[color=#aadd44]ХОРОШИЙ КЛЁВ[/color]" if adj >= 60 else
                   "[color=#ffcc44]УМЕРЕННЫЙ КЛЁВ[/color]" if adj >= 40 else "[color=#ff6666]СЛАБЫЙ КЛЁВ[/color]")
        lines = [f"[b]Участок:[/b] {wb} ({atype})", f"[b]Рыба:[/b] {fish} (оптимум {tmin}–{tmax}°C)",
                 f"[b]Погода сейчас:[/b] {src}", f"[b]Прогноз на 7 дн.:[/b] {fsrc}", f"[b]Приливы:[/b] {tsrc}", "",
                 f"Сейчас: t={weather['temp']}°C | P={weather['pressure_mm']:.1f} мм | ветер={weather['wind_ms']} м/с | осадки={weather['precip_mm']} мм",
                 f"[b]Индекс клёва сейчас:[/b] {cur:.0f}% (сводки x{corr:.2f}: [b]{adj:.0f}%[/b]) — {verdict}",
                 f"Сезон: {season} | Луна: {moon}", "", "[b]Посуточный индекс клёва:[/b]",
                 "[color=#99ccff]Дата   День  Средн. Макс. Мин. Пик   Прилив (мин/макс)[/color]"]
        for d in ddata:
            wd = WEEKDAY_RU[d["date"].weekday()]
            lines.append(f"{d['date'].strftime('%d.%m')}  {wd}   {d['avg']:>3.0f}%  {d['max']:>3.0f}% {d['min']:>3.0f}% "
                         f"{d['best_time'].strftime('%H:%M')}  {d['tide_min']:+.2f}/{d['tide_max']:+.2f} м")
        peak = max(ddata, key=lambda x: x["max"]); avgw = sum(d["avg"] for d in ddata) / len(ddata)
        lines += ["", f"[b]Средний за неделю:[/b] {avgw:.0f}% | [b]Лучший день:[/b] {peak['date'].strftime('%d.%m')} "
                      f"({WEEKDAY_RU[peak['date'].weekday()]}) — до {peak['max']:.0f}% в {peak['best_time'].strftime('%H:%M')}"]
        self.result_label.text = "\n".join(lines); self._daily_data = ddata
        self.daily_chart.set_data(ddata)
        bidx = ddata.index(peak); self._selected_day_idx = bidx
        self.daily_chart.selected_day = bidx; self.daily_chart._redraw()
        self.on_day_selected(bidx)

    def open_day_popup(self):
        if not self._daily_data: return
        box = BoxLayout(orientation="vertical", spacing=dp(6), padding=dp(8))
        scroll = ScrollView(); list_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(6))
        list_box.bind(minimum_height=list_box.setter("height"))
        for idx, d in enumerate(self._daily_data):
            wd = WEEKDAY_RU[d["date"].weekday()]; ds = d["date"].strftime("%d.%m")
            bg = (0.18, 0.55, 0.32, 1) if d["avg"] >= 60 else ((0.55, 0.48, 0.15, 1) if d["avg"] >= 40 else (0.55, 0.22, 0.22, 1))
            mark = "  * выбран" if idx == self._selected_day_idx else ""
            b = Button(text=f"{wd} {ds}  |  средн. {d['avg']:.0f}%  |  макс. {d['max']:.0f}% в {d['best_time'].strftime('%H:%M')}{mark}",
                       size_hint_y=None, height=dp(46), font_size=dp(11.5), background_color=bg)
            b.bind(on_release=lambda inst, i=idx: self._pick_day_from_popup(i, popup))
            list_box.add_widget(b)
        scroll.add_widget(list_box); box.add_widget(scroll)
        close_btn = Button(text="Закрыть", size_hint_y=None, height=dp(40), font_size=dp(13), background_color=(0.25, 0.3, 0.38, 1))
        box.add_widget(close_btn)
        popup = Popup(title="Выбор дня прогноза", content=box, size_hint=(0.92, 0.72), background_color=(0.10, 0.13, 0.18, 1))
        close_btn.bind(on_release=popup.dismiss); popup.open()

    def _pick_day_from_popup(self, idx, popup):
        popup.dismiss(); self.on_day_selected(idx)

    def step_day(self, delta):
        if not self._daily_data: return
        self.on_day_selected((self._selected_day_idx + delta) % len(self._daily_data))

    def on_day_selected(self, idx):
        if not self._daily_data: return
        idx = max(0, min(len(self._daily_data) - 1, idx)); self._selected_day_idx = idx
        d = self._daily_data[idx]; wd = WEEKDAY_RU[d["date"].weekday()]; ds = d["date"].strftime("%d.%m")
        self.day_btn.text = f"День: {wd} {ds} ▼"
        self.daily_chart.selected_day = idx; self.daily_chart._redraw()
        ac = "#66ee88" if d["avg"] >= 60 else ("#ffdd55" if d["avg"] >= 40 else "#ff7777")
        self.day_avg_label.text = (f"[b]Средний за день:[/b] [color={ac}]{d['avg']:.0f}%[/color]   "
                                   f"Макс: {d['max']:.0f}% ({d['best_time'].strftime('%H:%M')})   Мин: {d['min']:.0f}%")
        hrs = d["hours"]; ph = max(hrs, key=lambda r: r["index"])["hour"]; self._selected_hour_idx = ph
        self.hourly_chart.set_data(hrs, f"Почасовой клёв — {wd} {ds}", ph)
        ms = ", ".join(d["tide_marks"]) if d["tide_marks"] else "без экстремумов"
        self.tide_chart.set_data(hrs, f"Приливы — {wd} {ds}", ph)
        self.hour_title.text = f"[b]Почасовой индекс клёва — {wd} {ds}[/b]"
        self.tide_title.text = f"[b]Приливы / отливы — {wd} {ds}[/b]  [size=11]ПВ/МВ: {ms}[/size]"
        self.on_hour_selected(ph)
        tbl = [f"[b]Почасовой индекс клёва и прилив — {wd} {ds}:[/b]",
               "[color=#99ccff]Час   Клёв   Прилив   Состояние       t°C   P     Ветер[/color]"]
        for r in hrs:
            mk = f" {r['tide_mark']}" if r["tide_mark"] else ""
            ic = "#66ee88" if r["index"] >= 60 else ("#ffdd55" if r["index"] >= 40 else "#ff7777")
            tbl.append(f"{r['hour']:02d}:00  [color={ic}]{r['index']:>3.0f}%[/color]  {r['tide_m']:+.2f}м{mk:<3}  "
                       f"{r['tide_state']:<15} {r['temp']:>4.1f}  {r['pressure_mm']:>5.1f}  {r['wind_ms']:>4.1f}")
        self.hourly_table_label.text = "\n".join(tbl)

    def on_hour_selected(self, hidx):
        if not self._daily_data: return
        hrs = self._daily_data[self._selected_day_idx]["hours"]
        hidx = max(0, min(len(hrs) - 1, hidx)); self._selected_hour_idx = hidx
        self.hourly_chart.set_selected_hour(hidx); self.tide_chart.set_selected_hour(hidx)
        r = hrs[hidx]; ic = "#66ee88" if r["index"] >= 60 else ("#ffdd55" if r["index"] >= 40 else "#ff7777")
        mk = f" [{r['tide_mark']}]" if r["tide_mark"] else ""
        self.hour_detail_label.text = (f"[b]Выбран час {r['hour']:02d}:00[/b] -> клёв [color={ic}]{r['index']:.0f}%[/color] | "
                                       f"прилив {r['tide_m']:+.2f} м{mk} ({r['tide_state']}) | "
                                       f"t={r['temp']:.1f}°C, P={r['pressure_mm']:.1f} мм, ветер={r['wind_ms']:.1f} м/с")

if __name__ == "__main__":
    FishingApp().run()
